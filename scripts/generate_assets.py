"""Generate README visuals from the REAL code and REAL pytest results (docs/junit.xml)."""
import os, sys, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon
from smart_electricity_bill import calculate_bill, RATE_TIER_1, RATE_TIER_2, RATE_TIER_3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")
NAVY, BLUE, AMBER, RED, GREEN, GREY = "#0B1F3A", "#2563EB", "#F59E0B", "#DC2626", "#16A34A", "#64748B"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})

# 1. Banner -----------------------------------------------------------------
fig = plt.figure(figsize=(12, 3.4), dpi=150)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 12); ax.set_ylim(0, 3.4); ax.axis("off")
ax.add_patch(plt.Rectangle((0, 0), 12, 3.4, color=NAVY))
for i, c in enumerate([BLUE, AMBER, RED]):
    ax.add_patch(plt.Rectangle((0, 0.0 + i * 0.0), 12, 0.12, color=c, alpha=0 if i else 1))
ax.add_patch(plt.Rectangle((0, 0), 4, 0.12, color=BLUE)); ax.add_patch(plt.Rectangle((4, 0), 4, 0.12, color=AMBER)); ax.add_patch(plt.Rectangle((8, 0), 4, 0.12, color=RED))
bolt = [(1.55, 2.75), (0.95, 1.55), (1.35, 1.55), (1.1, 0.6), (1.95, 1.9), (1.5, 1.9), (1.85, 2.75)]
ax.add_patch(Polygon(bolt, closed=True, color=AMBER))
ax.text(2.6, 2.15, "Smart Electricity Bill Calculator", color="white", fontsize=27, fontweight="bold", va="center")
ax.text(2.6, 1.55, "Python loops  \u00b7  tiered billing  \u00b7  functions  \u00b7  pytest", color="#CBD5E1", fontsize=14, va="center")
for i, (t, c) in enumerate([("Tier 1: Rs. 10", BLUE), ("Tier 2: Rs. 15", AMBER), ("Tier 3: Rs. 20", RED)]):
    ax.add_patch(FancyBboxPatch((2.6 + i * 2.2, 0.55), 2.0, 0.45, boxstyle="round,pad=0.02,rounding_size=0.12", color=c))
    ax.text(3.6 + i * 2.2, 0.775, t, color="white", ha="center", va="center", fontsize=11, fontweight="bold")
fig.savefig(f"{OUT}/banner.png"); plt.close(fig)

# 2. Tariff + bill curve ----------------------------------------------------
units = list(range(0, 351))
bills = [calculate_bill(u) for u in units]
fig, ax = plt.subplots(figsize=(9, 5), dpi=150)
ax.plot(units, bills, color=BLUE, lw=2.5)
ax.axvspan(0, 100, color=BLUE, alpha=.08); ax.axvspan(100, 200, color=AMBER, alpha=.10); ax.axvspan(200, 350, color=RED, alpha=.08)
for x, t in [(50, "Tier 1\nRs. 10/unit"), (150, "Tier 2\nRs. 15/unit"), (275, "Tier 3\nRs. 20/unit")]:
    ax.text(x, max(bills) * .93, t, ha="center", va="top", fontsize=10, color=NAVY, fontweight="bold")
pts = [(80, "80 \u2192 Rs. 800"), (150, "150 \u2192 Rs. 1,750"), (250, "250 \u2192 Rs. 3,500")]
for u, lab in pts:
    ax.scatter([u], [calculate_bill(u)], color=NAVY, zorder=5)
    ax.annotate(lab, (u, calculate_bill(u)), textcoords="offset points", xytext=(8, -16), fontsize=9)
ax.set_xlabel("Units consumed"); ax.set_ylabel("Bill (Rs.)"); ax.set_title("Progressive billing: bill vs. units consumed", fontweight="bold", color=NAVY)
ax.grid(alpha=.25); fig.tight_layout(); fig.savefig(f"{OUT}/bill_curve.png"); plt.close(fig)

# 3. Stacked tier contribution ---------------------------------------------
samples = [50, 100, 150, 200, 250, 300]
t1 = [min(u, 100) * RATE_TIER_1 for u in samples]
t2 = [max(0, min(u, 200) - 100) * RATE_TIER_2 for u in samples]
t3 = [max(0, u - 200) * RATE_TIER_3 for u in samples]
assert [a + b + c for a, b, c in zip(t1, t2, t3)] == [calculate_bill(u) for u in samples]  # cross-check vs real function
fig, ax = plt.subplots(figsize=(9, 5), dpi=150)
x = range(len(samples)); lbl = [str(s) for s in samples]
ax.bar(lbl, t1, color=BLUE, label="Tier 1 (Rs. 10)"); ax.bar(lbl, t2, bottom=t1, color=AMBER, label="Tier 2 (Rs. 15)")
ax.bar(lbl, t3, bottom=[a + b for a, b in zip(t1, t2)], color=RED, label="Tier 3 (Rs. 20)")
for i, u in enumerate(samples):
    ax.text(i, calculate_bill(u) + 60, f"Rs. {calculate_bill(u):,}", ha="center", fontsize=9, fontweight="bold", color=NAVY)
ax.set_xlabel("Units consumed"); ax.set_ylabel("Bill (Rs.)"); ax.set_title("Where each rupee comes from (tier breakdown)", fontweight="bold", color=NAVY)
ax.legend(frameon=False); ax.grid(axis="y", alpha=.25); fig.tight_layout(); fig.savefig(f"{OUT}/tier_breakdown.png"); plt.close(fig)

# 4. Marginal rate step chart ----------------------------------------------
marg = [calculate_bill(u) - calculate_bill(u - 1) for u in range(1, 301)]
fig, ax = plt.subplots(figsize=(9, 3.6), dpi=150)
ax.step(range(1, 301), marg, where="post", color=NAVY, lw=2.5)
ax.fill_between(range(1, 301), marg, step="post", color=BLUE, alpha=.15)
ax.set_xlabel("Unit number"); ax.set_ylabel("Cost of that unit (Rs.)"); ax.set_yticks([10, 15, 20])
ax.set_title("Marginal cost per unit (computed from calculate_bill)", fontweight="bold", color=NAVY)
ax.grid(alpha=.25); fig.tight_layout(); fig.savefig(f"{OUT}/marginal_rate.png"); plt.close(fig)

# 5. Test results from REAL junit.xml --------------------------------------
CATS = {  # function-name -> category (documented in the test file's section headers)
 "test_calculate_bill_normal": "Normal", "test_calculate_bill_boundary": "Boundary",
 "test_bill_is_continuous_across_tier_edges": "Boundary", "test_bill_is_monotonic": "Normal",
 "test_calculate_bill_negative_raises_value_error": "Invalid", "test_calculate_bill_wrong_type_raises_type_error": "Invalid",
 "test_parse_units_valid": "Normal", "test_parse_units_invalid": "Invalid",
 "test_parse_household_count_valid": "Normal", "test_parse_household_count_invalid": "Invalid",
 "test_summarize_normal": "Normal", "test_summarize_single_bill_boundary": "Boundary",
 "test_summarize_empty_list_is_safe": "Boundary", "test_summarize_tie_reports_first_household": "Boundary",
 "test_process_households_normal_matches_readme_example": "Normal", "test_process_households_single_household_boundary": "Boundary",
 "test_process_households_skips_negative_and_continues": "Invalid", "test_process_households_skips_non_numeric": "Invalid",
 "test_process_households_all_invalid_gives_zero_revenue": "Invalid", "test_process_households_zero_households_does_nothing": "Boundary",
 "test_print_report_contents": "Normal", "test_print_report_with_no_valid_bills_omits_average": "Boundary",
 "test_main_end_to_end": "Normal", "test_main_reprompts_on_invalid_household_count": "Invalid"}
root = ET.parse(os.path.join(ROOT, "docs", "junit.xml")).getroot()
counts = {"Normal": [0, 0], "Boundary": [0, 0], "Invalid": [0, 0]}  # [passed, failed]
for tc in root.iter("testcase"):
    name = tc.get("name").split("[")[0]
    failed = tc.find("failure") is not None or tc.find("error") is not None
    counts[CATS[name]][1 if failed else 0] += 1
tot_pass = sum(v[0] for v in counts.values()); tot_fail = sum(v[1] for v in counts.values())
print("test counts", counts, "pass", tot_pass, "fail", tot_fail)
with open(os.path.join(ROOT, "docs", "test_counts.txt"), "w") as f:
    f.write(f"{counts}\npassed={tot_pass} failed={tot_fail}\n")
fig, axs = plt.subplots(1, 2, figsize=(10, 4), dpi=150, gridspec_kw={"width_ratios": [1.3, 1]})
cats = list(counts); vals = [counts[c][0] for c in cats]
b = axs[0].bar(cats, vals, color=[BLUE, AMBER, RED])
for r, v in zip(b, vals): axs[0].text(r.get_x() + r.get_width() / 2, v + .4, str(v), ha="center", fontweight="bold")
axs[0].set_title("Passing tests by category", fontweight="bold", color=NAVY); axs[0].set_ylabel("Test cases")
axs[1].pie([tot_pass, tot_fail] if tot_fail else [tot_pass], labels=["Passed", "Failed"][: 2 if tot_fail else 1],
           colors=[GREEN, RED][: 2 if tot_fail else 1], startangle=90, wedgeprops={"width": .38}, textprops={"fontsize": 10})
axs[1].text(0, 0, f"{tot_pass}/{tot_pass + tot_fail}\npassed", ha="center", va="center", fontsize=14, fontweight="bold", color=NAVY)
axs[1].set_title("Overall result (pytest -v)", fontweight="bold", color=NAVY)
fig.tight_layout(); fig.savefig(f"{OUT}/test_results.png"); plt.close(fig)

# 6. Flowchart --------------------------------------------------------------
def box(ax, x, y, w, h, text, color, shape="rect"):
    if shape == "dia":
        ax.add_patch(Polygon([(x, y + h / 2), (x + w / 2, y + h), (x + w, y + h / 2), (x + w / 2, y)], closed=True, fc=color, ec=NAVY, lw=1.5))
    else:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=color, ec=NAVY, lw=1.5))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8.5, color=NAVY, fontweight="bold")
def arrow(ax, p, q, label=None, rad=0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=12, color=NAVY, lw=1.4, connectionstyle=f"arc3,rad={rad}"))
    if label: ax.text((p[0] + q[0]) / 2 + .1, (p[1] + q[1]) / 2 + .08, label, fontsize=8, color=RED, fontweight="bold")
fig, ax = plt.subplots(figsize=(10, 12), dpi=150); ax.set_xlim(0, 10); ax.set_ylim(0, 12); ax.axis("off")
LB, LY, LG, LR = "#DBEAFE", "#FEF3C7", "#DCFCE7", "#FEE2E2"
box(ax, 3.5, 11.1, 3, .6, "START", LG)
box(ax, 3, 10.0, 4, .7, "Ask: number of households\n(parse_household_count)", LB)
box(ax, 3.25, 8.7, 3.5, 1.0, "count >= 1\nand whole number?", LY, "dia")
box(ax, 3, 7.5, 4, .65, "total_revenue = 0   (accumulator)", LB)
box(ax, 3.25, 6.2, 3.5, 1.0, "More households?\nfor h in range(1, n+1)", LY, "dia")
box(ax, 3, 5.0, 4, .65, "Read units (parse_units)", LB)
box(ax, 3.25, 3.7, 3.5, 1.0, "Valid whole number\n>= 0 ?", LY, "dia")
box(ax, 3, 2.55, 4, .65, "bill = calculate_bill(units)", LB)
box(ax, 3, 1.5, 4, .65, "total_revenue += bill ; save bill", LB)
box(ax, 7.4, 3.85, 2.4, .7, "Print error\nskipped += 1\ncontinue", LR)
box(ax, 0.2, 8.85, 2.5, .7, "Print error,\nask again", LR)
box(ax, 7.2, 6.35, 2.6, .7, "print_report()\ntotal / avg / highest", LG)
box(ax, 7.4, 4.9 - 3.9 + 3.9 - 4.0 + 0.0, 0.0, 0.0, "", LG) if False else None
box(ax, 7.2, 5.3, 2.6, .0, "", LG) if False else None
box(ax, 7.4, 7.6, 2.4, .6, "END", LG)
arrow(ax, (5, 11.1), (5, 10.7)); arrow(ax, (5, 10.0), (5, 9.7))
arrow(ax, (5, 8.7), (5, 8.15), "Yes"); arrow(ax, (3.25, 9.2), (2.7, 9.2), "No"); arrow(ax, (1.45, 9.55), (1.45, 10.35)); arrow(ax, (1.45, 10.35), (3, 10.35))
arrow(ax, (5, 7.5), (5, 7.2)); arrow(ax, (5, 6.2), (5, 5.65), "Yes"); arrow(ax, (6.75, 6.7), (7.2, 6.7), "No")
arrow(ax, (5, 5.0), (5, 4.7)); arrow(ax, (5, 3.7), (5, 3.2), "Yes"); arrow(ax, (6.75, 4.2), (7.4, 4.2), "No")
arrow(ax, (5, 2.55), (5, 2.15)); arrow(ax, (5, 1.5), (5, .9)); arrow(ax, (5, .9), (1.2, .9)); arrow(ax, (1.2, .9), (1.2, 6.7)); arrow(ax, (1.2, 6.7), (3.25, 6.7))
arrow(ax, (8.6, 3.85), (8.6, .9)); arrow(ax, (8.6, .9), (1.2, .9))
arrow(ax, (8.5, 7.05), (8.5, 7.6))
fig.tight_layout(); fig.savefig(f"{OUT}/flowchart.png"); plt.close(fig)

# 7. Architecture diagram ---------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 4.6), dpi=150); ax.set_xlim(0, 10); ax.set_ylim(0, 4.6); ax.axis("off")
box(ax, .2, 1.7, 1.8, 1.2, "User\n(keyboard)", LG)
box(ax, 2.6, 1.7, 2.0, 1.2, "main()\nprocess_households()\nprint_report()", LB)
box(ax, 5.3, 3.0, 2.0, .9, "parse_units()\nparse_household_count()", LY)
box(ax, 5.3, 1.75, 2.0, .9, "calculate_bill()", LY)
box(ax, 5.3, .5, 2.0, .9, "summarize()", LY)
box(ax, 8.0, 1.7, 1.8, 1.2, "pytest\n59 tests", LR)
for a, b_ in [((2.0, 2.3), (2.6, 2.3)), ((4.6, 2.6), (5.3, 3.4)), ((4.6, 2.3), (5.3, 2.2)), ((4.6, 2.0), (5.3, .95))]: arrow(ax, a, b_)
arrow(ax, (8.0, 2.2), (7.3, 2.2)); arrow(ax, (8.0, 2.6), (7.3, 3.3)); arrow(ax, (8.0, 1.9), (7.3, .95))
ax.text(5, 4.35, "Layers: input/output (left)  \u2192  pure logic (middle)  \u2190  automated tests (right)", ha="center", fontsize=10, color=NAVY, fontweight="bold")
fig.tight_layout(); fig.savefig(f"{OUT}/architecture.png"); plt.close(fig)

# 8. Terminal screenshot of REAL run ---------------------------------------
for name, src in [("terminal_normal", "sample_run_normal.txt"), ("terminal_invalid", "sample_run_invalid.txt")]:
    text = open(os.path.join(ROOT, "docs", src)).read().rstrip()
    lines = text.split("\n")
    h = .26 * len(lines) + .9
    fig = plt.figure(figsize=(9, h), dpi=150, facecolor="#0F172A"); ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off"); ax.set_xlim(0, 9); ax.set_ylim(0, h)
    for i, c in enumerate(["#EF4444", "#F59E0B", "#22C55E"]): ax.add_patch(plt.Circle((.3 + i * .25, h - .3), .07, color=c))
    ax.text(4.5, h - .3, f"$ python smart_electricity_bill.py   ({src})", color="#94A3B8", ha="center", va="center", fontsize=8, family="monospace")
    for i, ln in enumerate(lines):
        col = "#FCA5A5" if "Invalid" in ln else ("#86EFAC" if "Rs." in ln else "#E2E8F0")
        ax.text(.3, h - .75 - i * .26, ln, color=col, fontsize=8, family="monospace", va="center")
    fig.savefig(f"{OUT}/{name}.png", facecolor=fig.get_facecolor()); plt.close(fig)
print("assets done")
