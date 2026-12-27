"""Render the CV with left-aligned entry titles and justified descriptions."""
from pathlib import Path
import subprocess

from rendercv.renderer.pdf_png import get_typst_compiler

root = Path(__file__).resolve().parent
source = root / "cv.yaml"
output = root / "build"
subprocess.run([
    "rendercv", "render", "cv.yaml", "--output-folder", "build",
    "--dont-generate-markdown", "--dont-generate-html", "--dont-generate-png",
    "--dont-generate-pdf",
], cwd=root, check=True)

# RenderCV 2.8 puts titles in the first cell and descriptions in a separate row.
# Scope the paragraph setting to that cell so dates and body text keep their styles.
typ = output / "Trinh_Bui_Quang_Minh_CV.typ"
content = typ.read_text(encoding="utf-8")
for entry in ("education-entry", "regular-entry"):
    cell = f"#{entry}(\n  [\n"
    if cell not in content:
        raise ValueError(f"Missing RenderCV title cell for {entry}")
    content = content.replace(cell, cell + "    #set par(justify: false)\n")
typ.write_text(content, encoding="utf-8")
compiler = get_typst_compiler(source, output)
compiler.compile(input=typ, format="pdf", output=typ.with_suffix(".pdf"))
