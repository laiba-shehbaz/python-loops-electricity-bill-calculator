<p align="center"><img src="assets/banner.png" alt="Smart Electricity Bill Calculator banner" width="100%"></p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/python-3.10%2B-2563EB">
  <img alt="Tests" src="https://img.shields.io/badge/pytest-59%20passed-16A34A">
  <img alt="Coverage" src="https://img.shields.io/badge/coverage-99%25-16A34A">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-F59E0B">
</p>

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Program%20Run%20Preview-2563eb?style=for-the-badge&logo=githubpages&logoColor=white)](https://laiba-shehbaz.github.io/python-loops-electricity-bill-calculator/preview.html)

# Python Loops — Smart Electricity Bill Calculator

A console program that uses a `for` loop, `range()`, an accumulator and conditional statements to compute tiered electricity bills for many households. This version is **refactored into functions** and is covered by an automated **pytest** suite (normal, boundary and invalid cases).

> **Note:** All rates are fictional and for programming practice only.

## Table of contents
1. [Lab checklist status](#1-lab-checklist-status)
2. [Scenario and billing rules](#2-scenario-and-billing-rules)
3. [Project structure](#3-project-structure)
4. [Methodology](#4-methodology)
5. [Program flowchart](#5-program-flowchart)
6. [Function reference](#6-function-reference)
7. [Test strategy](#7-test-strategy)
8. [Results](#8-results)
9. [Sample runs](#9-sample-runs)
10. [How to run](#10-how-to-run)
11. [Improvements over the original](#11-improvements-over-the-original)
12. [Student practice challenges: answers](#12-student-practice-challenges-answers)
13. [Learning outcomes](#13-learning-outcomes)
14. [References](#14-references)

## 1. Lab checklist status

| # | Requirement | Status | Evidence |
|---|---|:---:|---|
| 1 | Move logic into functions | ✅ | `calculate_bill`, `parse_units`, `parse_household_count`, `summarize`, `process_households`, `print_report`, `main` in [`smart_electricity_bill.py`](smart_electricity_bill.py) |
| 2 | Create `test_*.py` | ✅ | [`test_smart_electricity_bill.py`](test_smart_electricity_bill.py) |
| 3 | Normal + boundary + invalid tests | ✅ | 18 normal, 16 boundary, 25 invalid cases ([section 7](#7-test-strategy)) |
| 4 | `pytest -v` all green | ✅ | 59 passed, 0 failed ([`docs/pytest_output.txt`](docs/pytest_output.txt)) |
| 4 | Push to GitHub | ⏳ | Repository is committed locally and ready; run the push commands in [section 10](#push-to-github) with your own account |

## 2. Scenario and billing rules

An electricity company must bill many households. Instead of repeating code per household, a `for` loop processes each one and an accumulator tracks total revenue.

| Consumption | Rate |
|---|---:|
| First 100 units | Rs. 10 / unit |
| Units 101–200 | Rs. 15 / unit |
| Units above 200 | Rs. 20 / unit |

Rates are **progressive**: each rate applies only to the units inside its tier.

![Bill curve](assets/bill_curve.png)

| Units | Calculation | Bill |
|---:|---|---:|
| 80 | 80 × 10 | Rs. 800 |
| 150 | 100 × 10 + 50 × 15 | Rs. 1,750 |
| 250 | 100 × 10 + 100 × 15 + 50 × 20 | Rs. 3,500 |

![Tier breakdown](assets/tier_breakdown.png)

![Marginal rate](assets/marginal_rate.png)

## 3. Project structure

```text
python-loops-electricity-bill-calculator/
├── smart_electricity_bill.py        # program (logic in functions)
├── test_smart_electricity_bill.py   # pytest suite (59 test cases)
├── README.md
├── requirements.txt
├── pytest.ini
├── LICENSE
├── .gitignore
├── .github/workflows/tests.yml      # CI: runs pytest on push
├── scripts/generate_assets.py       # rebuilds every figure from real code and test results
├── assets/                          # banner, charts, flowchart, terminal captures
└── docs/                            # raw pytest output, coverage, real program runs, junit.xml
```

![Architecture](assets/architecture.png)

## 4. Methodology

1. **Analyse the original script.** All logic (input, validation, billing, report) ran at module level, so it could not be imported or tested without typing at the keyboard.
2. **Separate concerns.**
   - *Pure logic* (no `input()` / `print()`): `calculate_bill`, `parse_units`, `parse_household_count`, `summarize`.
   - *Interactive layer*: `process_households`, `print_report`, `main`. These accept `input_func` and `output_func` arguments, so tests can feed answers and capture output (dependency injection, no mocking library needed).
3. **Keep the loop concepts.** The `for ... in range(1, n + 1)` loop, the `total_revenue` accumulator and the `continue` on invalid input are all still present in `process_households`.
4. **Design tests first by category.** Each function gets normal, boundary and invalid cases (section 7).
5. **Verify.** Run `pytest -v` and `pytest --cov`; visuals in this README are generated from the real function and the real `junit.xml`, not hand-typed.

## 5. Program flowchart

![Flowchart](assets/flowchart.png)

## 6. Function reference

| Function | Purpose | Raises |
|---|---|---|
| `calculate_bill(units)` | Progressive bill for an `int` number of units | `TypeError` (non-int, bool), `ValueError` (negative) |
| `parse_units(text)` | Text → non-negative `int` | `ValueError` |
| `parse_household_count(text)` | Text → `int >= 1` | `ValueError` |
| `summarize(bills)` | `count`, `total`, `average`, `highest`, `highest_household`; safe for an empty list | — |
| `process_households(n, input_func, output_func)` | The `for` loop, accumulator and `continue` | — |
| `print_report(results, output_func)` | Prints the revenue report | — |
| `main(input_func, output_func)` | Entry point; re-prompts until the household count is valid | — |

## 7. Test strategy

| Category | Meaning | Examples |
|---|---|---|
| **Normal** | Typical valid input | 80, 150, 250 units → 800 / 1750 / 3500; full run of 3 households |
| **Boundary** | Tier edges and extremes | 0, 1, 99, **100**, **101**, 199, **200**, **201**, 10 000 units; single household; empty bill list; tie for highest |
| **Invalid** | Bad input must be rejected safely | −1, −100; `"abc"`, `""`, `"12.5"`, `"1e3"`; `None`, `True`, `12.5`; household count `0`, `-2`, `"two"` |

Extra property tests: the bill never decreases as units rise, and the marginal cost across each tier edge is exactly Rs. 10 → 15 → 20.

![Test results](assets/test_results.png)

## 8. Results

Command: `pytest -v --cov=smart_electricity_bill --cov-report=term-missing` (Python 3.12.3, pytest 9.2.0). Full log: [`docs/pytest_output.txt`](docs/pytest_output.txt).

```text
_______________ coverage: platform linux, python 3.12.3-final-0 ________________

Name                        Stmts   Miss  Cover   Missing
---------------------------------------------------------
smart_electricity_bill.py      80      1    99%   184
---------------------------------------------------------
TOTAL                          80      1    99%
============================== 59 passed in 0.13s ==============================
```

| Metric | Value |
|---|---:|
| Test cases collected | 59 |
| Passed | **59** |
| Failed | 0 |
| Statement coverage | 99 % (the one missed line is `main()` under `if __name__ == "__main__":`, exercised by the sample runs below) |

## 9. Sample runs

Both captures come from actually running the program with piped input (`docs/sample_run_*.txt`). Because the input is piped, the typed answers are not echoed on screen.

**Normal run** — inputs `3, 80, 150, 250`

![Normal run](assets/terminal_normal.png)

**Invalid input run** — inputs `abc, 0, 4, 80, -5, xyz, 250`: the household count is re-requested twice, then two bad unit entries are skipped via `continue`.

![Invalid run](assets/terminal_invalid.png)

## 10. How to run

```bash
# 1. clone and enter the project
git clone https://github.com/<your-username>/python-loops-electricity-bill-calculator.git
cd python-loops-electricity-bill-calculator

# 2. (optional) virtual environment
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate

# 3. install test dependencies
pip install pytest pytest-cov

# 4. run the program
python smart_electricity_bill.py

# 5. run the tests
pytest -v
```

### Push to GitHub

Create an empty repository named `python-loops-electricity-bill-calculator` on github.com, then:

```bash
git remote add origin https://github.com/<your-username>/python-loops-electricity-bill-calculator.git
git branch -M main
git push -u origin main
```

Suggested commit message for a single-commit submission: `Refactor bill calculator into functions and add pytest suite`.

### Regenerate the visuals (optional)

```bash
pip install matplotlib
python -m pytest -q --junitxml=docs/junit.xml
python scripts/generate_assets.py
```

## 11. Improvements over the original

| Original behaviour | Now |
|---|---|
| Everything at module level; untestable | Logic in functions; interactive parts take injectable I/O |
| `int(input())` crashed on text such as `abc` | `parse_units` rejects it; household is skipped and counted |
| `Households Processed` counted skipped households too | Report shows *Households Visited*, *Valid Bills* and *Skipped* separately |
| Household count of 0 or negative silently did nothing | Re-prompts until the count is ≥ 1 |
| Magic numbers (100, 10, 15 …) repeated | Named constants for tier limits and rates |
| No average or highest bill | `summarize()` provides average and highest bill (with household number) |

## 12. Student practice challenges: answers

1. **Validate households > 0** — `parse_household_count`, re-prompted in `main`.
2. **Handle non-numeric input with `try`/`except`** — `parse_units` and `parse_household_count` catch `ValueError`.
3. **Count successful bills** — `summarize(...)["count"]` → *Valid Bills*.
4. **Highest bill** — `summarize(...)["highest"]`.
5. **Average bill (valid entries only)** — `summarize(...)["average"]`.
6. **Household with the highest bill** — `summarize(...)["highest_household"]` (first one in a tie).
7. **Why initialise `total_revenue` before the loop?** If it were created inside the loop it would reset to 0 on every pass and only the last bill would survive; if it were never created, `total_revenue += bill` would raise `UnboundLocalError` / `NameError`.
8. **`continue` vs `break`** — `continue` skips the rest of the *current* iteration and moves to the next household; `break` ends the *whole* loop, so remaining households would never be processed.

## 13. Learning outcomes

- Use `for` loops and `range()` to automate repetitive work.
- Use `if/elif/else` to model tiered rules.
- Keep a running total with an accumulator; skip bad entries with `continue`.
- Refactor script code into small, single-purpose, reusable functions.
- Write pytest tests with `parametrize`, `pytest.raises` and `pytest.approx`.
- Design normal, boundary and invalid test cases and read a coverage report.


---
**Author:** Laiba Shehbaz
**Assignment: Program 2 — Smart Electricity Bill Calculator (for loop, `range()`, accumulators, conditional statements).**
