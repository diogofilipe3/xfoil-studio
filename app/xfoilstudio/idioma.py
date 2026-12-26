# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Língua da aplicação / App language. O código tem os textos em português; textos_en.py tem a versão inglesa de cada um."""
import os

from PySide6.QtCore import QLocale, QSettings

SETTINGS = ("XFOIL Studio", "XFOIL Studio")
LANGS = (("pt", "Português"), ("en", "English"))


def _choose():
    """A escolha guardada; sem ela, português para quem já usava a aplicação e a língua do Windows para os outros."""
    v = os.environ.get("FOIL_LANG", "")                     # os testes escolhem a língua assim, sem tocar nas preferências
    if v in ("pt", "en"):
        return v
    st = QSettings(*SETTINGS)
    v = str(st.value("lang", ""))
    if v not in ("pt", "en"):
        v = "pt" if st.allKeys() or QLocale.system().language() == QLocale.Language.Portuguese else "en"
        st.setValue("lang", v)
    return v


LANG = _choose()
if LANG == "en":
    from .textos_en import EN
else:
    EN = {}
_PT = {v: k for k, v in EN.items()}


def _t(s):
    """O texto na língua escolhida."""
    return EN.get(s, s)


def original(s):
    """O texto em português, que é o que se guarda nas preferências para servir nas duas línguas."""
    return _PT.get(s, s)
