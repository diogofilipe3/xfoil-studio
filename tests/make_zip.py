# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Junta a aplicação e o código-fonte do XFOIL num .zip. Uso: make_zip.py <dist> <fonte do XFOIL> <saída.zip>"""
import io, os, sys, zipfile
dist, src, out = sys.argv[1:]
def add(z, root, pre, only=None):
    for r, ds, fs in os.walk(root):
        rel = os.path.relpath(r, root)
        if only and rel != '.' and rel.split(os.sep)[0] not in only: continue
        for f in fs: z.write(os.path.join(r, f), os.path.join(pre, rel, f) if rel != '.' else os.path.join(pre, f))
b = io.BytesIO()
with zipfile.ZipFile(b, 'w', zipfile.ZIP_DEFLATED) as z: add(z, src, 'xfoil-6.99', {'src', 'orrs', 'plotlib', 'bin'})
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    add(z, os.path.join(dist, 'XFOIL Studio'), 'XFOIL Studio'); z.writestr('XFOIL Studio/xfoil-6.99-codigo-fonte.zip', b.getvalue(), zipfile.ZIP_STORED)
print(os.path.getsize(out) / 1e6, 'MB; fonte', len(b.getvalue()) / 1e6)
