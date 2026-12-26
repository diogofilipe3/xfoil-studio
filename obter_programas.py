# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Descarrega os programas de cálculo dos sites oficiais e põe-nos no sítio certo.

Não vêm neste repositório: são de outros autores e têm licenças próprias (ver TERCEIROS.md).
Cada ficheiro é conferido (SHA-256) antes de ser usado. Só precisa do Python.

Uso:  python obter_programas.py                descarrega e extrai o que faltar
      python obter_programas.py --de <pasta>   usa os .zip que já lá estiverem
"""
import argparse, hashlib, io, os, sys, urllib.request, zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
# nome, tamanho, licença, endereço, SHA-256, [(ficheiro dentro do .zip, destino)]
PROGRAMAS = [
    ("XFOIL 6.99", 4, "GPL 2 ou posterior", "https://web.mit.edu/drela/Public/web/xfoil/XFOIL6.99.zip",
     "e13e8fe5cc38d8ac2626e9d3b17643bdcfaa63791619f042afdaa7cd103bcb08", [("xfoil.exe", "app/engine/xfoil.exe")]),
]


def ler(url, pasta, sha):
    nome = url.rsplit("/", 1)[1]
    if pasta and os.path.isfile(os.path.join(pasta, nome)):
        with open(os.path.join(pasta, nome), "rb") as f:
            d = f.read()
    else:
        print("   a descarregar", url)
        with urllib.request.urlopen(url, timeout=60) as r:
            d = r.read()
    h = hashlib.sha256(d).hexdigest()
    if h != sha:
        sys.exit(f"   ERRO: {nome} não é o ficheiro esperado.\n   SHA-256 {h}\n   Não foi usado. O autor pode ter publicado outra versão.")
    return d


def main():
    a = argparse.ArgumentParser(description="Descarrega os programas de cálculo dos sites oficiais.")
    a.add_argument("--de", metavar="PASTA", help="pasta onde já estão os .zip")
    pasta = a.parse_args().de
    for nome, mb, lic, url, sha, fs in PROGRAMAS:
        falta = [(o, os.path.join(AQUI, *d.split("/"))) for o, d in fs if not os.path.isfile(os.path.join(AQUI, *d.split("/")))]
        if not falta:
            print(f"{nome}: já está")
            continue
        print(f"{nome} ({mb} MB, licença {lic})")
        with zipfile.ZipFile(io.BytesIO(ler(url, pasta, sha))) as z:
            for o, d in falta:
                os.makedirs(os.path.dirname(d), exist_ok=True)
                with open(d + ".tmp", "wb") as f:
                    f.write(z.read(o))
                os.replace(d + ".tmp", d)
                print("   ", os.path.relpath(d, AQUI))
    print("Pronto. Abre a aplicação com:  python app/run.py")


if __name__ == "__main__":
    main()
