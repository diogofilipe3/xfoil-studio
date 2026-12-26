# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Controla o xfoil.exe original. Nenhum cálculo aerodinâmico é feito aqui.

Cada pedido corre numa sessão nova do XFOIL que repete a receita do perfil
(origem + operações). Assim a geometria nunca passa por um ficheiro de 6 casas
decimais entre a edição e o cálculo.
"""
from __future__ import annotations

import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import asdict, dataclass, field

import numpy as np

from .idioma import _t

NO_WINDOW = 0x08000000 if os.name == "nt" else 0
MAX_PANELS = 494        # IQX - 6 no XFOIL 6.99
MAX_COORDS = 480


class XfoilError(Exception):
    pass


class Cancelled(XfoilError):
    pass


def default_exe() -> str:
    base = getattr(sys, "_MEIPASS", None) or os.path.join(os.path.dirname(__file__), "..")
    return os.path.abspath(os.path.join(base, "engine", "xfoil.exe"))


# --------------------------------------------------------------------------
# Dados de entrada
# --------------------------------------------------------------------------

@dataclass
class Source:
    """Origem do perfil: código NACA ou coordenadas (TE -> extradorso -> LE -> TE)."""
    kind: str = "naca"
    code: str = "4412"
    name: str = "NACA 4412"
    coords: list | None = None


@dataclass
class Paneling:
    n: int = 160
    bunch: float = 1.0
    te_le: float = 0.15
    refine: float = 0.2
    top: tuple = (1.0, 1.0)
    bot: tuple = (1.0, 1.0)
    use_file_points: bool = False    # PCOP em vez de PANE


@dataclass
class Design:
    source: Source = field(default_factory=Source)
    ops: list = field(default_factory=list)     # [{"type":..., ...}]
    paneling: Paneling = field(default_factory=Paneling)

    def to_dict(self):
        return asdict(self)

    @staticmethod
    def from_dict(d):
        p = dict(d["paneling"])
        p["top"], p["bot"] = tuple(p["top"]), tuple(p["bot"])
        return Design(Source(**d["source"]), list(d["ops"]), Paneling(**p))

    @property
    def has_flap(self):
        # Um LOAD posterior apaga a charneira, por isso só conta o que vem depois.
        flap = False
        for op in self.ops:
            if op["type"] == "flap":
                flap = True
            elif op["type"] in ("coords", "inverse", "blend"):
                flap = False
        return flap


@dataclass
class Conditions:
    viscous: bool = True
    re: float = 1e6
    mach: float = 0.0
    type: int = 1
    ncrit: float = 9.0
    xtr_top: float = 1.0
    xtr_bot: float = 1.0
    iter: int = 100
    vaccel: float = 0.01
    damp: bool = False
    xcm: float = 0.25
    ycm: float = 0.0


# --------------------------------------------------------------------------
# Ficheiros de coordenadas
# --------------------------------------------------------------------------

def _floats(line):
    out = []
    for tok in line.replace(",", " ").replace(";", " ").split():
        try:
            v = float(tok.replace("D", "E").replace("d", "e"))
        except ValueError:
            return None
        if not math.isfinite(v):
            return None
        out.append(v)
    return out


def parse_airfoil(text: str, fallback=_t("Perfil")):
    """Lê formatos Selig, Lednicer, simples, ISES e MSES. Devolve (nome, coords)."""
    lines = [l.strip() for l in text.replace("\r", "\n").split("\n")]
    lines = [l for l in lines if l and l[0] not in "#!"]
    if not lines:
        raise ValueError(_t("O ficheiro está vazio."))
    name = fallback
    first = _floats(lines[0])
    if first is None or len(first) < 2:
        name = lines[0] or fallback
        lines = lines[1:]
    if lines and len(_floats(lines[0]) or []) >= 4:      # domínio ISES/MSES
        lines = lines[1:]
    pts = []
    for l in lines:
        v = _floats(l)
        if v is None or len(v) < 2:
            if pts:
                break
            continue
        if v[0] == 999.0:                                # separador MSES
            break
        pts.append((v[0], v[1]))
    if len(pts) < 5:
        raise ValueError(_t("Não encontrei coordenadas suficientes neste ficheiro."))
    a = np.array(pts, float)

    # Lednicer: 1.ª linha = nº de pontos por superfície, depois LE->TE duas vezes
    nu, nl = a[0]
    if nu > 1.5 and nl > 1.5 and abs(nu - round(nu)) < 1e-6 and abs(nl - round(nl)) < 1e-6 \
            and int(nu + nl) <= len(a) - 1:
        nu, nl = int(nu), int(nl)
        up, lo = a[1:1 + nu], a[1 + nu:1 + nu + nl]
        if np.allclose(up[0], lo[0], atol=1e-9):
            lo = lo[1:]
        a = np.vstack([up[::-1], lo])

    keep = np.ones(len(a), bool)
    keep[1:] = np.any(np.abs(np.diff(a, axis=0)) > 1e-9, axis=1)
    a = a[keep]
    # XFOIL ordena no sentido anti-horário a partir do TE superior
    x, y = a[:, 0], a[:, 1]
    if 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y) < 0:
        a = a[::-1]
    if len(a) > MAX_COORDS:
        idx = np.unique(np.round(np.linspace(0, len(a) - 1, MAX_COORDS)).astype(int))
        a = a[idx]
    return name.strip()[:48], a


def read_airfoil(path):
    with open(path, "r", encoding="latin-1") as f:
        return parse_airfoil(f.read(), os.path.splitext(os.path.basename(path))[0])


def write_coords(path, coords, header="airfoil"):
    with open(path, "w", newline="\n") as f:
        f.write(header + "\n")
        for x, y in coords:
            f.write(f"{x:12.8f} {y:12.8f}\n")


def _clean_name(s):
    s = s.encode("ascii", "replace").decode().replace("?", "_").strip()
    return s[:48] or "airfoil"


# --------------------------------------------------------------------------
# Receita -> comandos XFOIL
# --------------------------------------------------------------------------

def g(v):
    """Número em formato que o leitor Fortran do XFOIL aceita."""
    return f"{float(v):.8g}" if abs(v) >= 1e-4 or v == 0 else f"{float(v):.10f}"


def op_commands(op, k, wd, pan_cmd):
    t = op["type"]

    def gdes(*c):
        return ["GDES", *c, ""]

    if t == "tset":
        return gdes(f"TSET {g(op['t'])} {g(op['c'])}")
    if t == "tfac":
        return gdes(f"TFAC {g(op['t'])} {g(op['c'])}")
    if t == "high":
        return gdes(f"HIGH {g(op['t'])} {g(op['c'])}")
    if t == "lera":
        return gdes(f"LERA {g(op['f'])} {g(op['d'])}")
    if t == "tgap":
        return gdes(f"TGAP {g(op['gap'])} {g(op['d'])}")
    if t == "flap":
        return gdes(f"FLAP {g(op['x'])} 999 {g(op['deg'])}", g(op["yt"]))
    if t == "adeg":
        return gdes(f"ADEG {g(op['deg'])}")
    if t == "tran":
        return gdes(f"TRAN {g(op['dx'])} {g(op['dy'])}")
    if t == "scal":
        return gdes(f"SCAL 0 {g(op['x'])} {g(op['y'])}")
    if t == "lins":
        return gdes(f"LINS {g(op['x1'])} {g(op['f1'])} {g(op['x2'])} {g(op['f2'])}")
    if t == "dero":
        return gdes("DERO")
    if t == "unit":
        return gdes("UNIT")
    if t == "cadd":
        return gdes(f"CADD {g(op['angle'])} {int(op['spline'])} -0.1 1.1")
    if t in ("camber", "loading"):
        cmd = "INPC" if t == "camber" else "INPP"
        pts = [f"{g(x)} {g(y)}" for x, y in op["points"]]
        return gdes("CAMB", cmd, *pts, "", "ADD", "")
    if t == "blend":
        fn = f"blend{k}.dat"
        write_coords(os.path.join(wd, fn), op["coords"])
        return [pan_cmd, "INTE", "C", "F", fn, g(op["frac"]), "blend"]
    if t == "coords":
        fn = f"edit{k}.dat"
        write_coords(os.path.join(wd, fn), op["coords"])
        return [f"LOAD {fn}"]
    if t == "inverse":
        fn = f"qspec{k}.dat"
        with open(os.path.join(wd, fn), "w", newline="\n") as f:
            for s, q in op["q"]:
                f.write(f"{s:.8f} {q:.8f}\n")
        c = [pan_cmd, "OPER", f"ALFA {g(op['alpha'])}", "", "MDES"]
        if op.get("symm"):
            c.append("SYMM")
        c += ["READ", fn]
        c += ["FILT"] * int(op.get("filt", 0))
        c += ["EXEC"]
        if op.get("symm"):
            c.append("SYMM")
        return c + [""]
    raise ValueError(t)


def design_commands(d: Design, wd):
    p = d.paneling
    pan = "PCOP" if p.use_file_points else "PANE"
    cmds = ["PLOP", "G", ""]
    ppar = ["PPAR", f"N {int(min(p.n, MAX_PANELS))}", f"P {g(p.bunch)}", f"T {g(p.te_le)}",
            f"R {g(p.refine)}", f"XT {g(p.top[0])} {g(p.top[1])}",
            f"XB {g(p.bot[0])} {g(p.bot[1])}", "", ""]
    if d.source.kind == "naca":
        cmds.append(f"NACA {d.source.code}")
    else:
        write_coords(os.path.join(wd, "source.dat"), d.source.coords)
        cmds.append("LOAD source.dat")
    cmds += ppar
    for k, op in enumerate(d.ops):
        cmds += op_commands(op, k, wd, pan)
    cmds.append(pan)
    cmds.append(f"NAME {_clean_name(d.source.name)}")
    return cmds


def oper_commands(c: Conditions):
    cmds = [f"XYCM {g(c.xcm)} {g(c.ycm)}", "OPER", f"MACH {g(c.mach)}"]
    if c.viscous:
        cmds += [f"VISC {g(c.re)}", f"TYPE {c.type}", f"ITER {int(c.iter)}", "VPAR",
                 f"N {g(c.ncrit)}", f"XTR {g(c.xtr_top)} {g(c.xtr_bot)}",
                 f"VACC {g(c.vaccel)}", ""]
        if c.damp:
            cmds.append("DAMP")
    else:
        cmds += [f"TYPE {c.type}"]
    return cmds


# --------------------------------------------------------------------------
# Execução
# --------------------------------------------------------------------------

class Job:
    """Permite cancelar processos em curso a partir de outra thread."""

    def __init__(self):
        self._procs = set()
        self._lock = threading.Lock()
        self.cancelled = False

    def add(self, p):
        with self._lock:
            if self.cancelled:
                p.kill()
            self._procs.add(p)

    def remove(self, p):
        with self._lock:
            self._procs.discard(p)

    def cancel(self):
        with self._lock:
            self.cancelled = True
            for p in self._procs:
                try:
                    p.kill()
                except OSError:
                    pass


class Session:
    """Pasta temporária + execução de um guião."""

    def __init__(self, exe):
        self.exe = exe
        self.wd = tempfile.mkdtemp(prefix="xfoilstudio_")

    def __enter__(self):
        return self

    def __exit__(self, *a):
        shutil.rmtree(self.wd, ignore_errors=True)

    def path(self, name):
        return os.path.join(self.wd, name)

    def read(self, name):
        with open(self.path(name), encoding="latin-1") as f:
            return f.read()

    def run(self, cmds, job=None, timeout=60, poll=None):
        script = "\n".join(cmds + [""] * 6 + ["QUIT"]) + "\n"
        try:
            p = subprocess.Popen([self.exe], cwd=self.wd, stdin=subprocess.PIPE,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 creationflags=NO_WINDOW)
        except OSError as e:
            raise XfoilError(_t("Não consegui iniciar o XFOIL em:\n{0}\n\n{1}").format(self.exe, e))
        if job:
            job.add(p)
        box = {}
        th = threading.Thread(target=lambda: box.update(out=p.communicate(script.encode("ascii", "replace"))[0]),
                              daemon=True)
        th.start()
        t0, timed_out = time.time(), False
        while th.is_alive():
            th.join(0.05)
            if poll:
                poll()
            if time.time() - t0 > timeout:
                timed_out = True
                p.kill()
                th.join(2)
                break
        if job:
            job.remove(p)
            if job.cancelled:
                raise Cancelled(_t("Cancelado."))
        out = (box.get("out") or b"").decode("latin-1").replace("\r\n", "\n")
        self.last = dict(script=script, output=out, rc=p.returncode, timed_out=timed_out)
        return out


# --------------------------------------------------------------------------
# Leitura de resultados
# --------------------------------------------------------------------------

BL_QUANTITIES = ("H", "CF", "N", "CT", "CD", "RT", "UE")


def parse_vplo(text):
    """Ficheiro do VPLO/DUMP: secções (extradorso, intradorso) separadas por linhas vazias."""
    secs, cur = [], []
    for l in text.splitlines() + [""]:
        v = None if l.lstrip().startswith("#") else _floats(l)
        if v and len(v) >= 2:
            cur.append(v[:2])
        elif cur:
            secs.append(np.array(cur))
            cur = []
    return secs


def load_table(text, min_cols):
    rows = []
    for l in text.splitlines():
        v = _floats(l)
        if v and len(v) >= min_cols:
            rows.append(v[:min_cols])
    return np.array(rows, float).reshape(-1, min_cols)


POLAR_KEYS = {"alpha": "alpha", "CL": "cl", "CD": "cd", "CDp": "cdp", "CM": "cm",
              "Cpmin": "cpmin", "XCpmin": "xcpmin", "Chinge": "chinge",
              "Top_Xtr": "xtr_top", "Bot_Xtr": "xtr_bot"}


def parse_polar(text):
    """Lê um ficheiro de polar do XFOIL. Devolve (cabeçalho, {coluna: array})."""
    head = {}
    m = re.search(r"Calculated polar for:\s*(.*)", text)
    if m:
        head["name"] = re.sub(r"\s+\d+ elements\s*$", "", m.group(1)).strip()
    m = re.search(r"Mach =\s*([\d.]+)\s+Re =\s*([\d.]+)\s*e\s*(\d+)\s+Ncrit =\s*([\d.]+)", text)
    if m:
        head.update(mach=float(m.group(1)), re=float(m.group(2)) * 10 ** int(m.group(3)),
                    ncrit=float(m.group(4)))
    m = re.search(r"xtrf =\s*([\d.]+)\s*\(top\)\s*([\d.]+)", text)
    if m:
        head.update(xtr_top=float(m.group(1)), xtr_bot=float(m.group(2)))
    m = re.search(r"^\s*(\d)\s+(\d)\s+(Reynolds|Re)", text, re.M)
    if m:
        head["type"] = {("1", "1"): 1, ("2", "2"): 2, ("3", "1"): 3}.get((m.group(1), m.group(2)), 1)
    keys, cols = None, {}
    lines = text.splitlines()
    for i, l in enumerate(lines):
        if re.match(r"\s*alpha\s+CL\s+CD", l):
            h = l.replace("Top Xtr", "Top_Xtr").replace("Bot Xtr", "Bot_Xtr").split()
            keys = [POLAR_KEYS.get(k, k) for k in h]
            rows = []
            for r in lines[i + 1:]:
                v = _floats(r)
                if v and len(v) >= 5:
                    rows.append(v)
            w = min([len(r) for r in rows], default=0)
            a = np.array([r[:w] for r in rows], float).reshape(-1, w)
            for j, k in enumerate(keys[:w]):
                cols[k] = a[:, j]
            break
    if keys is None:
        raise ValueError(_t("Este ficheiro não parece ser uma polar do XFOIL."))
    return head, cols


def _with_exact_le(xy, te):
    """Insere o bordo de ataque real (ponto da curva mais afastado do bordo de fuga)."""
    k = int(np.argmax(np.hypot(*(xy - te).T)))
    k = min(max(k, 2), len(xy) - 3)
    p = xy[k - 2:k + 3]
    t = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    tt = np.linspace(t[1], t[3], 801)
    f = np.stack([np.polyval(np.polyfit(t, p[:, j], 4), tt) for j in (0, 1)], 1)
    m = int(np.argmax(np.hypot(*(f - te).T)))
    left = xy[:k + 1] if tt[m] > t[2] else xy[:k]
    right = xy[k + 1:] if tt[m] >= t[2] else xy[k:]
    return np.vstack([left, f[m], right]), len(left)


def geometry_params(xy):
    """Espessura e curvatura para mostrar no ecrã. O XFOIL tem as suas próprias rotinas."""
    te = 0.5 * (xy[0] + xy[-1])
    xy, i = _with_exact_le(xy, te)
    le = xy[i]
    ch = te - le
    c = float(np.hypot(*ch))
    ex, ey = ch / c, np.array([-ch[1], ch[0]]) / c
    q = (xy - le) / c
    u, v = q @ ex, q @ ey
    xs = 0.5 * (1 - np.cos(np.linspace(0, math.pi, 401)))
    up = np.interp(xs, u[:i + 1][::-1], v[:i + 1][::-1])
    lo = np.interp(xs, u[i:], v[i:])
    th, cam = up - lo, 0.5 * (up + lo)
    it, ic = int(np.argmax(th)), int(np.argmax(np.abs(cam)))
    return dict(chord=c, thickness=float(th[it]), x_thickness=float(xs[it]),
                camber=float(cam[ic]), x_camber=float(xs[ic]),
                te_gap=float(np.hypot(*(xy[0] - xy[-1]))) / c, xs=xs, camber_line=cam, half=th / 2,
                le=le)


def _num(pat, text, last=True):
    m = re.findall(pat, text)
    if not m:
        return None
    try:
        return float(m[-1] if last else m[0])
    except ValueError:
        return None


NUM = r"\s*(-?[\d.]+(?:E[+-]?\d+)?)"


def parse_bend(text):
    out = {}
    for key, pat in (("area", r"Area\s*="), ("perimeter", r"Slen\s*="),
                     ("xc", r"centroid\s+Xc\s*="), ("yc", r"centroid\s+Yc\s*="),
                     ("iyy", r"solid Iyy\s*="), ("iyy_t", r"skin\s+Iyy/t\s*="),
                     ("ixx", r"solid Ixx\s*="), ("ixx_t", r"skin\s+Ixx/t\s*="),
                     ("wx", r"solid Ixx/\(Y-Yc\)\s*="), ("wx_t", r"skin Ixx/t\(Y-Yc\)\s*="),
                     ("wy", r"solid Iyy/\(X-Xc\)\s*="), ("wy_t", r"skin Iyy/t\(X-Xc\)\s*="),
                     ("j", r"solid J\s*="), ("j_t", r"skin\s+J/t\s*=")):
        v = _num(pat + NUM, text)
        if v is not None:
            out[key] = v
    return out


# --------------------------------------------------------------------------
# API
# --------------------------------------------------------------------------

class Engine:
    def __init__(self, exe=None):
        self.exe = exe or default_exe()
        self.last = None          # último guião e saída, para o registo
        self.on_run = None

    def _log(self, s, title):
        self.last = dict(title=title, **s.last)
        if self.on_run:
            self.on_run(self.last)

    # -- geometria ---------------------------------------------------------
    def geometry(self, d: Design, job=None):
        with Session(self.exe) as s:
            cmds = design_commands(d, s.wd) + ["SAVE panel.dat", "BEND"]
            out = s.run(cmds, job, timeout=30)
            self._log(s, _t("Geometria"))
            try:
                _, xy = parse_airfoil(s.read("panel.dat"))
            except (OSError, ValueError):
                raise XfoilError(_t("O XFOIL não conseguiu gerar este perfil. Verifica o código NACA, o ficheiro ou a última modificação."))
            if len(xy) < 10 or not np.all(np.isfinite(xy)):
                raise XfoilError(_t("A geometria resultante não é válida."))
            gp = geometry_params(xy)
            gp["n"] = len(xy)
            return dict(xy=xy, params=gp, bend=parse_bend(out))

    def export(self, d: Design, path, fmt="SAVE"):
        with Session(self.exe) as s:
            s.run(design_commands(d, s.wd) + [f"{fmt} out.dat"], timeout=30)
            self._log(s, _t("Exportar perfil"))
            if not os.path.exists(s.path("out.dat")):
                raise XfoilError(_t("O XFOIL não gravou o ficheiro."))
            shutil.copyfile(s.path("out.dat"), path)

    # -- ponto único -------------------------------------------------------
    def point(self, d: Design, c: Conditions, mode="ALFA", value=0.0, probes=(), job=None):
        """mode: ALFA, CL ou CLI."""
        res = self._point(d, c, [f"{mode} {g(value)}"], probes, job)
        if res["converged"] or not c.viscous:
            return res
        # Aproximação gradual, como recomenda o manual do XFOIL
        if mode == "ALFA":
            step = 0.5 if abs(value) > 1 else 0.25
            n = max(1, int(abs(value) / step))
            ramp = [f"ALFA {g(value * i / n)}" for i in range(n)]
        else:
            n = max(2, int(abs(value) / 0.1))
            ramp = [f"{mode} {g(value * i / n)}" for i in range(n)]
        res2 = self._point(d, c, ramp + [f"{mode} {g(value)}"], probes, job)
        res2["ramped"] = True
        return res2

    def _point(self, d, c, run_cmds, probes, job):
        with Session(self.exe) as s:
            cmds = design_commands(d, s.wd) + oper_commands(c) + ["CINC"]
            cmds += run_cmds[:-1]
            cmds += ["PACC", "pol.txt", "", run_cmds[-1], "PACC", "CPWR cp.txt"]
            if c.viscous:
                cmds += ["DUMP bl.txt", "VPLO"]
                for q in BL_QUANTITIES:
                    cmds += [q, f"DUMP v{q}.txt"]
                cmds.append("")
            for x, y in probes:
                cmds.append(f"VELS {g(x)} {g(y)}")
            if d.has_flap:
                cmds.append("FMOM")
            out = s.run(cmds, job, timeout=40 + 3 * len(run_cmds))
            self._log(s, _t("Ponto de análise"))
            if s.last["timed_out"]:
                raise XfoilError(_t("O XFOIL ficou bloqueado neste ponto e foi interrompido. Costuma acontecer com formas irregulares: revê a "
                                    "última modificação do perfil ou aplica «Suavizar cantos» na Geometria."))
            res = dict(converged=False, viscous=c.viscous, ramped=False, output=out)
            try:
                _, cols = parse_polar(s.read("pol.txt"))
            except (OSError, ValueError):
                cols = {}
            if len(cols.get("alpha", [])):
                res.update({k: float(v[-1]) for k, v in cols.items()}, converged=True)
            if c.viscous:
                m = re.findall(r"^\s*(\d+)\s+rms:\s*(\S+)", out, re.M)
                if m:
                    res["iterations"], res["rms"] = int(m[-1][0]), m[-1][1]
            if not res["converged"]:
                return res
            res["cp"] = load_table(s.read("cp.txt"), 3)
            if c.viscous:
                # s, x, y, Ue/V, delta*, theta, Cf, H
                res["bl"] = load_table(s.read("bl.txt"), 8)
                res["vplo"] = {}
                for q in BL_QUANTITIES:
                    try:
                        res["vplo"][q] = parse_vplo(s.read(f"v{q}.txt"))
                    except OSError:
                        pass
                # Cp invíscido ao mesmo alfa, para a linha tracejada do XFOIL
                ci = Conditions(**{**asdict(c), "viscous": False, "type": 1})
                s.run(design_commands(d, s.wd) + oper_commands(ci) +
                           [f"ALFA {g(res['alpha'])}", "CPWR cpi.txt"], job, timeout=30)
                try:
                    res["cp_inv"] = load_table(s.read("cpi.txt"), 3)
                except OSError:
                    pass
            v = re.findall(r"u/Uinf =" + NUM + r"\s+v/Uinf =" + NUM + r"\s+q/Uinf =" + NUM +
                           r"\s+Cp\s+=" + NUM, out)
            res["probes"] = [tuple(map(float, r)) for r in v]
            if d.has_flap:
                for key, pat in (("hinge_m", "Hinge moment/span"), ("hinge_fx", r"x-Force\s+/span"),
                                 ("hinge_fy", r"y-Force\s+/span")):
                    res[key] = _num(pat + r"\s*=" + NUM, out)
            return res

    # -- polares -----------------------------------------------------------
    @staticmethod
    def sweep_values(a0, a1, da):
        da = abs(da)
        n = int(math.floor((a1 - a0) / da + 1e-6)) + 1
        return [round(a0 + i * da, 6) for i in range(max(n, 1))]

    def polar(self, d: Design, c: Conditions, a0, a1, da, var="ALFA", retry=True,
              progress=None, job=None):
        """Varre alfa (ou CL). Devolve (cabeçalho, colunas, valores não convergidos)."""
        if a1 < a0:
            a0, a1 = a1, a0
        targets = self.sweep_values(a0, a1, da)
        if len(targets) > 700:
            raise XfoilError(_t("Demasiados pontos: aumenta o passo ou reduz o intervalo."))
        key = "alpha" if var == "ALFA" else "cl"
        # Começa no valor mais próximo de zero e afasta-se para cada lado
        i0 = int(np.argmin(np.abs(targets)))
        up, down = targets[i0:], targets[:i0][::-1]
        points, head = {}, {}

        def collect(s, name):
            nonlocal head
            try:
                h, cols = parse_polar(s.read(name))
            except (OSError, ValueError):
                return
            head = h or head
            for i in range(len(cols.get("alpha", []))):
                row = {k: float(v[i]) for k, v in cols.items()}
                hit = min(targets, key=lambda t: abs(t - row[key]))
                if abs(hit - row[key]) < 0.0015:
                    points[hit] = row
            if progress:
                progress(dict(points), len(targets))

        def cols_of():
            ks = sorted(points)
            names = list(points[ks[0]]) if ks else []
            return {n: np.array([points[k][n] for k in ks]) for n in names}

        opts = ["CINC"] + (["HINC"] if d.has_flap else [])
        with Session(self.exe) as s:
            base = design_commands(d, s.wd) + oper_commands(c) + opts
            cmds = base + ["PACC", "pol.txt", ""]
            cmds += [f"{var} {g(v)}" for v in up]
            if down:
                cmds += (["INIT"] if c.viscous else []) + [f"{var} {g(v)}" for v in down]
            last = [0.0]

            def poll():
                if time.time() - last[0] > 0.25:
                    last[0] = time.time()
                    collect(s, "pol.txt")

            s.run(cmds, job, timeout=60 + 6 * len(targets), poll=poll)
            self._log(s, f"Polar Re={c.re:g}")
            crashed = s.last["timed_out"] or s.last["rc"] != 0
            collect(s, "pol.txt")

        missing = [t for t in targets if t not in points]
        if c.viscous and missing and (retry or crashed) and points:
            # Cada ponto em falta: arranque limpo num vizinho convergido, passos de um quarto
            for m in missing:
                ok = sorted(points, key=lambda t: abs(t - m))[:1]
                if not ok or abs(ok[0] - m) > 4 * abs(da) + 1e-9:
                    continue
                n = max(2, int(round(4 * abs(m - ok[0]) / abs(da))))
                path = [ok[0] + (m - ok[0]) * i / n for i in range(n + 1)]
                with Session(self.exe) as s:
                    base = design_commands(d, s.wd) + oper_commands(c) + opts
                    s.run(base + [f"{var} {g(v)}" for v in path[:-1]] +
                          ["PACC", "pol.txt", "", f"{var} {g(m)}"], job, timeout=60)
                    collect(s, "pol.txt")
        return head, cols_of(), [t for t in targets if t not in points]

    # -- projeto inverso ---------------------------------------------------
    def qspec(self, d: Design, alpha, job=None):
        """Distribuição de velocidade q/V(s) atual, tal como o MDES a vê."""
        with Session(self.exe) as s:
            pan = "PCOP" if d.paneling.use_file_points else "PANE"
            s.run(design_commands(d, s.wd) + [pan, "OPER", f"ALFA {g(alpha)}", "", "MDES", "WRIT", "q.dat"],
                  job, timeout=30)
            self._log(s, _t("Ler distribuição de velocidade"))
            try:
                q = load_table(s.read("q.dat"), 2)
            except OSError:
                q = np.empty((0, 2))
            if len(q) < 10:
                raise XfoilError(_t("O MDES não devolveu a distribuição de velocidade."))
            return q


def polar_summary(cols):
    """Grandezas características lidas da polar calculada."""
    a, cl, cd = cols.get("alpha"), cols.get("cl"), cols.get("cd")
    if a is None or len(a) < 2:
        return {}
    r = {}
    i = int(np.argmax(cl))
    r["clmax"], r["a_clmax"], r["clmax_edge"] = float(cl[i]), float(a[i]), i == len(cl) - 1
    n = int(np.argmin(cl))
    if cl[n] < 0:       # força para baixo
        r["clmin"], r["a_clmin"], r["clmin_edge"] = float(cl[n]), float(a[n]), n in (0, len(cl) - 1)
    if cd is not None and np.any(cd > 0):
        j = int(np.argmin(np.where(cd > 0, cd, np.inf)))
        r["cdmin"], r["cl_cdmin"] = float(cd[j]), float(cl[j])
        with np.errstate(divide="ignore", invalid="ignore"):
            ld = np.where(cd > 0, cl / cd, -np.inf)
            pf = np.where((cd > 0) & (cl > 0), np.abs(cl) ** 1.5 / cd, -np.inf)
        k = int(np.argmax(ld))
        r["ldmax"], r["a_ldmax"], r["cl_ldmax"] = float(ld[k]), float(a[k]), float(cl[k])
        r["pfmax"] = float(np.max(pf))
        k = int(np.argmin(np.where(np.isfinite(ld), ld, np.inf)))
        if ld[k] < 0 and np.isfinite(ld[k]):
            r["ldmin"], r["a_ldmin"] = float(ld[k]), float(a[k])
    z = np.where(np.diff(np.sign(cl)) != 0)[0]
    if len(z):
        k = z[0]
        if cl[k + 1] != cl[k]:
            r["alpha0"] = float(a[k] - cl[k] * (a[k + 1] - a[k]) / (cl[k + 1] - cl[k]))
    lin = (a >= -2) & (a <= 4)
    if lin.sum() >= 3:
        r["cla"] = float(np.polyfit(a[lin], cl[lin], 1)[0])
    return r
