"""Check that committed figures are regenerated from committed result runs.

All figure source CSVs, source manifests and editable draw.io diagrams must
match exactly. PNG/PDF rendering can vary across Matplotlib/FreeType builds;
those are checked byte-for-byte only in the pinned reference environment with
AEGIS_STRICT_FIGURES=1. They are always regenerated to ensure the render path
completes. Exit 1 on any mismatch that is expected to be deterministic.
"""
import glob
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FIG = os.path.join(ROOT, "figures")
PDF_DATES = re.compile(rb"/(CreationDate|ModDate) *\(D:[^)]*\)")


def content(path):
    data = open(path, "rb").read()
    return PDF_DATES.sub(b"", data) if path.endswith(".pdf") else data


with tempfile.TemporaryDirectory() as out:
    env = dict(os.environ, FIGURES_OUT=out)
    for script in ("make_figures.py", "make_diagrams.py"):
        subprocess.run(
            [sys.executable, os.path.join(ROOT, "scripts", script)],
            check=True, cwd=ROOT, env=env, stdout=subprocess.DEVNULL
        )

    committed = sorted(
        os.path.relpath(p, FIG)
        for p in glob.glob(os.path.join(FIG, "**", "*.*"), recursive=True)
    )
    generated = sorted(
        os.path.relpath(p, out)
        for p in glob.glob(os.path.join(out, "**", "*.*"), recursive=True)
    )
    strict = os.environ.get("AEGIS_STRICT_FIGURES") == "1"
    is_image = lambda p: p.endswith((".png", ".pdf"))
    missing_or_extra = sorted(set(committed) ^ set(generated))
    common = sorted(set(committed) & set(generated))
    differ = [
        p for p in common
        if content(os.path.join(FIG, p)) != content(os.path.join(out, p))
    ]
    bad = missing_or_extra + [
        p for p in differ if strict or not is_image(p)
    ]
    n_data = sum(not is_image(p) for p in committed)
    n_images = len(committed) - n_data

if bad:
    print(
        "MISMATCH:",
        ", ".join(p for p in bad if not is_image(p)) or "-",
        "| images:",
        ", ".join(p for p in bad if is_image(p)) or "-"
    )
    sys.exit(1)

if strict:
    print(f"{len(committed)} files byte-identical (strict: {n_data} data, {n_images} images)")
else:
    n_same_images = sum(p not in differ for p in committed if is_image(p))
    print(
        f"{n_data} figure data/source files identical; "
        f"{n_images} images regenerated, {n_same_images} byte-identical "
        "(image byte comparison requires AEGIS_STRICT_FIGURES=1)"
    )
