"""Build preview.html from the real README.md (images embedded as base64, so it opens anywhere)."""
import base64, os, re, markdown
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
md = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
html = markdown.markdown(md, extensions=["tables", "fenced_code", "toc"])
def embed(m):
    p = os.path.join(ROOT, m.group(1))
    return 'src="data:image/png;base64,' + base64.b64encode(open(p, "rb").read()).decode() + '"'
html = re.sub(r'src="(assets/[^"]+)"', embed, html)
css = """body{font-family:system-ui,Segoe UI,Arial,sans-serif;max-width:920px;margin:2rem auto;padding:0 1rem;color:#0B1F3A;line-height:1.6}
img{max-width:100%;border-radius:8px}table{border-collapse:collapse;margin:1rem 0;width:100%}th,td{border:1px solid #CBD5E1;padding:6px 10px}
th{background:#DBEAFE}pre{background:#0F172A;color:#E2E8F0;padding:12px;border-radius:8px;overflow:auto}code{font-family:Consolas,monospace}
h1,h2{border-bottom:2px solid #F59E0B;padding-bottom:4px}blockquote{border-left:4px solid #F59E0B;margin-left:0;padding-left:1rem;color:#475569}"""
open(os.path.join(ROOT, "preview.html"), "w", encoding="utf-8").write(f"<!doctype html><meta charset='utf-8'><title>README Preview</title><style>{css}</style>{html}")
