"""Check that every committed figure is reproduced from the committed run
directories: regenerate figures/ and figures/diagrams/ into a temporary
directory with scripts/make_figures.py and scripts/make_diagrams.py and compare
each file byte for byte.

Data files (the CSV behind every figure, FIGURE_SOURCES.csv, the draw.io
sources) must be identical everywhere. PNG and PDF images are identical only
with the same matplotlib and FreeType build as the reference environment, so
they are compared only when AEGIS_STRICT_FIGURES=1 (PDF CreationDate and
ModDate entries excluded); otherwise they are regenerated and counted. Exit 1
on any difference that is checked."""
import glob, os, re, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FIG = os.path.join(ROOT, "figures")
PDF_DATES = re.compile(rb"/(CreationDate|ModDate) *\(D:[^)]*\)")


def content(path):
    data = open(path, "rb").read()
    return PDF_DATES.sub(b"", data) if path.endswith(".pdf") else data


with tempfile.TemporaryDirectory() as out:
    env = dict(os.environ, FIGURES_OUT=out)
    for script in ("make_figures.py", "make_diagrams.py"):
        subprocess.run([sys.executable, os.path.join(ROOT, "scripts", script)], check=True, cwd=ROOT,
                       env=env, stdout=subprocess.DEVNULL)
    committed = sorted(os.path.relpath(p, FIG) for p in glob.glob(os.path.join(FIG, "**", "*.*"), recursive=True))
    generated = sorted(os.path.relpath(p, out) for p in glob.glob(os.path.join(out, "**", "*.*"), recursive=True))
    strict = os.environ.get("AEGIS_STRICT_FIGURES") == "1"
    is_image = lambda p: p.endswith((".png", ".pdf"))
    bad = sorted(set(committed) ^ set(generated))
    differ = [p for p in sorted(set(committed) & set(generated))
              if content(os.path.join(FIG, p)) != content(os.path.join(out, p))]
    bad += [p for p in differ if strict or not is_image(p)]
    n_data = sum(not is_image(p) for p in committed)
    n_img = len(committed) - n_data
if bad:
    print("MISMATCH:", ", ".join(p for p in bad if not is_image(p)) or "-", "| images:",
          ", ".join(p for p in bad if is_image(p)) or "-"); sys.exit(1)
if strict:
    print(f"{len(committed)} figure files byte-identical (strict: {n_data} data, {n_img} images)")
else:
    print(f"{n_data} figure data files identical; {n_img} images regenerated, "
          f"{n_img - len(differ)} byte-identical (images compared only with AEGIS_STRICT_FIGURES=1)")
