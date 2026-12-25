"""Build the PDF with centered highlight text and inline bullet markers."""
from pathlib import Path
import subprocess
import re

from rendercv.renderer.pdf_png import get_typst_compiler

source = Path("cv.yaml").resolve()
output = Path("build").resolve()
subprocess.run([
    "rendercv", "render", str(source), "--output-folder", str(output),
    "--dont-generate-markdown", "--dont-generate-html", "--dont-generate-png",
    "--dont-generate-pdf",
], check=True)
typ, = output.glob("*.typ")
content = typ.read_text(encoding="utf-8")
# Keep only the heading in the date grid. Render the list below both columns.
entry = re.compile(
    r"(?P<head>^#(?:regular|education)-entry\(\n  \[.*?)(?P<items>\n    - .*?)"
    r"(?P<date>\n  \],\n  \[.*?^\),?)", re.M | re.S
)


def full_width(match):
    return match["head"] + match["date"] + "\n\n" + match["items"].strip().replace("\n    - ", "\n- ")


content = entry.sub(full_width, content)
rules = """
#show list: it => block(breakable: true, {
  set align(center)
  let gap = 5pt
  for item in it.children {
    block(width: 100%, above: gap, below: 4pt)[#align(center)[•#h(0.4em)#item.body]]
  }
  v(4pt)
})
"""
header = "\n= "
if header not in content:
    raise ValueError("Missing CV header")
content = content.replace(header, rules + header, 1)
content = content.replace("== Technical Projects", rules.replace("5pt", "6pt") + "== Technical Projects")

for section in ("Technical Skills", "Coursera Certifications (2026)", "Additional"):
    title = "== " + section
    start = content.index(title) + len(title)
    end = content.find("\n== ", start)
    if end == -1:
        end = len(content)
    rows = content[start:end].strip().split("\n\n")
    content = content[:start] + "\n\n" + "\n\n".join("- " + row for row in rows) + "\n\n" + content[end:]
typ.write_text(content, encoding="utf-8")
compiler = get_typst_compiler(source, output)
compiler.compile(input=typ, format="pdf", output=typ.with_suffix(".pdf"))
