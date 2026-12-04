"""Run the REAL program, then write run_preview.html from its actual output (no tests shown).
Nothing in the HTML is typed by hand: every transcript below is produced by executing the code."""
import html, io, os, re, subprocess, sys, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import smart_electricity_bill as seb

SCENARIOS = [
    ("1. Normal run (README examples)", ["3", "80", "150", "250"]),
    ("2. Boundary run (0, 100, 101, 200, 201 units)", ["5", "0", "100", "101", "200", "201"]),
    ("3. Invalid input run (bad count, negative, text, blank)", ["abc", "0", "4", "80", "-5", "xyz", "250"]),
    ("4. All households invalid", ["3", "-1", "abc", ""]),
]

def run(answers):
    lines, it = [], iter(answers)
    cur = {"buf": ""}
    def fake_input(prompt=""):
        a = next(it)
        lines.append(("prompt", prompt + a))   # prompt + the typed answer, like a real terminal
        return a
    def out(s=""):
        for ln in str(s).split("\n"):
            lines.append(("out", ln))
    results = seb.main(fake_input, out)
    return lines, results

def render(lines):
    rows = []
    for kind, text in lines:
        t = html.escape(text)
        if kind == "prompt":
            p, _, a = text.rpartition(": ")
            rows.append(f'<span class="p">{html.escape(p)}: </span><span class="in">{html.escape(a)}</span>')
        elif "Invalid" in text: rows.append(f'<span class="err">{t}</span>')
        elif "Rs." in text: rows.append(f'<span class="ok">{t}</span>')
        elif text.startswith("====="): rows.append(f'<span class="hd">{t}</span>')
        else: rows.append(t)
    return "\n".join(rows)

sections, checks = [], []
for title, answers in SCENARIOS:
    lines, res = run(answers)
    sections.append(f"<h2>{html.escape(title)}</h2><div class='inputs'>Inputs typed: <code>{html.escape(' | '.join(a if a else '(blank)' for a in answers))}</code></div><pre class='term'>{render(lines)}</pre>"
                    f"<div class='meta'>Valid bills: {res['bills']} &nbsp;|&nbsp; Total revenue: Rs. {res['total_revenue']}</div>")

now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

css = """body{background:#0B1F3A;color:#E2E8F0;font-family:system-ui,Segoe UI,Arial,sans-serif;margin:0;padding:0 0 3rem}
.wrap{max-width:980px;margin:0 auto;padding:0 1rem}header{background:linear-gradient(90deg,#2563EB,#F59E0B,#DC2626);height:6px}
h1{margin:1.5rem 0 .2rem}h2{margin:2rem 0 .4rem;color:#F59E0B;font-size:1.15rem}.sub{color:#94A3B8;margin-bottom:1rem}
pre.term{background:#0F172A;border:1px solid #1E293B;border-radius:10px;padding:14px;overflow:auto;font:13px/1.5 Consolas,Menlo,monospace;color:#E2E8F0;margin:.4rem 0}
.p{color:#94A3B8}.in{color:#38BDF8;font-weight:bold}.ok{color:#86EFAC}.err{color:#FCA5A5}.hd{color:#FDE68A;font-weight:bold}
.inputs,.meta{color:#94A3B8;font-size:.9rem}code{color:#38BDF8}
.cards{display:flex;gap:12px;flex-wrap:wrap;margin:1rem 0}.card{background:#0F172A;border:1px solid #1E293B;border-radius:10px;padding:10px 18px}
.card b{font-size:1.5rem;display:block}"""
doc = f"""<!doctype html><meta charset='utf-8'><title>Assessment Run Preview</title><style>{css}</style><header></header><div class='wrap'>
<h1>Smart Electricity Bill Calculator: Program Run</h1>
<div class='sub'>Generated {now} by executing <code>smart_electricity_bill.py</code>. Output is real, not typed by hand. Error messages appear only where the input was invalid.</div>
<div class='cards'><div class='card'><b>{len(SCENARIOS)}</b>program runs</div></div>
{''.join(sections)}</div>"""
open(os.path.join(ROOT, "run_preview.html"), "w", encoding="utf-8").write(doc)
print("run_preview.html written")
