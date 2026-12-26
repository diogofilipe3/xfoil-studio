# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Downloads the calculation programs from the official sites and puts them in the right place.

They are not in this repository: they belong to other authors and have their own licenses (see THIRD_PARTY.md).
Each file is checked (SHA-256) before it is used. Only Python is needed.

Usage:  python get_programs.py                   downloads and extracts whatever is missing
        python get_programs.py --from <folder>   uses the .zip files already there
"""
import argparse, hashlib, io, os, sys, urllib.request, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
# name, size in MB, license, address, SHA-256, [(file inside the .zip, destination)]
PROGRAMS = [
    ("XFOIL 6.99", 4, "GPL 2 or later", "https://web.mit.edu/drela/Public/web/xfoil/XFOIL6.99.zip",
     "e13e8fe5cc38d8ac2626e9d3b17643bdcfaa63791619f042afdaa7cd103bcb08", [("xfoil.exe", "app/engine/xfoil.exe")]),
]


def fetch(url, folder, sha):
    name = url.rsplit("/", 1)[1]
    if folder and os.path.isfile(os.path.join(folder, name)):
        with open(os.path.join(folder, name), "rb") as f:
            d = f.read()
    else:
        print("   downloading", url)
        with urllib.request.urlopen(url, timeout=60) as r:
            d = r.read()
    h = hashlib.sha256(d).hexdigest()
    if h != sha:
        sys.exit(f"   ERROR: {name} is not the expected file.\n   SHA-256 {h}\n   It was not used. The author may have published another version.")
    return d


def main():
    a = argparse.ArgumentParser(description="Downloads the calculation programs from the official sites.")
    a.add_argument("--from", dest="folder", metavar="FOLDER", help="folder that already has the .zip files")
    folder = a.parse_args().folder
    for name, mb, lic, url, sha, fs in PROGRAMS:
        missing = [(o, os.path.join(HERE, *d.split("/"))) for o, d in fs if not os.path.isfile(os.path.join(HERE, *d.split("/")))]
        if not missing:
            print(f"{name}: already there")
            continue
        print(f"{name} ({mb} MB, license {lic})")
        with zipfile.ZipFile(io.BytesIO(fetch(url, folder, sha))) as z:
            for o, d in missing:
                os.makedirs(os.path.dirname(d), exist_ok=True)
                with open(d + ".tmp", "wb") as f:
                    f.write(z.read(o))
                os.replace(d + ".tmp", d)
                print("   ", os.path.relpath(d, HERE))
    print("Done. Open the app with:  python app/run.py")


if __name__ == "__main__":
    main()
