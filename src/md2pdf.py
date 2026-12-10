"""Markdown -> PDF via python-markdown + Microsoft Edge headless (no extra installs).

Usage: python src/md2pdf.py REPORT_DRAFT.md report_draft.pdf
Images are resolved relative to the markdown file. Chinese text uses Microsoft YaHei.
"""
import pathlib
import subprocess
import sys

import markdown

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
CSS = """
@page { size: Letter; margin: 0.8in 0.85in; }
body { font-family: Calibri, "Microsoft YaHei", sans-serif; font-size: 10.5pt; line-height: 1.42; color: #1E2B37; }
h1 { font-family: Cambria, "Microsoft YaHei", serif; font-size: 19pt; margin: 0 0 4pt; }
h2 { font-family: Cambria, "Microsoft YaHei", serif; font-size: 13.5pt; margin: 14pt 0 4pt; border-bottom: 1px solid #DDE3E8; }
h3 { font-size: 11.5pt; margin: 10pt 0 3pt; }
h1, h2, h3 { break-after: avoid; page-break-after: avoid; }
p, li { margin: 3pt 0; }
table { border-collapse: collapse; margin: 6pt 0; font-size: 9.3pt; page-break-inside: avoid; }
th, td { border: 1px solid #C9D2DA; padding: 2.5pt 5pt; vertical-align: top; }
th { background: #EEF3F5; }
td:first-child { white-space: nowrap; }
img { max-width: 100%; display: block; margin: 6pt auto 2pt; page-break-inside: avoid; }
blockquote { margin: 6pt 0; padding: 4pt 10pt; background: #EEF3F5; border-left: 3px solid #0F7C80; }
code { font-family: Consolas, monospace; font-size: 9pt; background: #F3F5F7; padding: 0 2px; }
pre { background: #F3F5F7; padding: 6pt; font-size: 8.5pt; white-space: pre-wrap; }
.warn { background: #FFF4E5; border-left: 3px solid #C76B1E; padding: 3pt 8pt; }
"""


def main(src, out):
    src, out = pathlib.Path(src).resolve(), pathlib.Path(out).resolve()
    body = markdown.markdown(src.read_text(encoding="utf-8"), extensions=["tables", "fenced_code", "sane_lists"])
    html = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><base href="{src.parent.as_uri()}/">'
            f"<style>{CSS}</style></head><body>{body}</body></html>")
    tmp = out.with_suffix(".html")
    tmp.write_text(html, encoding="utf-8")
    subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out}", tmp.as_uri()], check=True, capture_output=True, timeout=120)
    tmp.unlink()
    print("wrote", out)


if __name__ == "__main__":
    main(*sys.argv[1:3])
