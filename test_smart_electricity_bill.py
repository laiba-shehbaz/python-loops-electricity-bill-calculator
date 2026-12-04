"""pytest suite for smart_electricity_bill.py

Test categories (per lab checklist):
    NORMAL   - typical valid input
    BOUNDARY - values on / next to the tier edges (0, 1, 100, 101, 200, 201)
    INVALID  - negatives, non-numeric text, wrong types
"""
import pytest

from smart_electricity_bill import (
    calculate_bill,
    main,
    parse_household_count,
    parse_units,
    print_report,
    process_households,
    summarize,
)


def make_input(answers):
    """Return an input() stand-in that feeds ``answers`` one at a time."""
    it = iter(answers)
    return lambda prompt="": next(it)


# ===========================================================================
# calculate_bill - NORMAL
# ===========================================================================
@pytest.mark.parametrize(
    "units, expected",
    [
        (80, 800),     # tier 1 only        (README example 1)
        (150, 1750),   # tier 1 + tier 2    (README example 2)
        (250, 3500),   # all three tiers    (README example 3)
        (50, 500),
        (175, 1000 + 75 * 15),
        (300, 1000 + 1500 + 100 * 20),
    ],
)
def test_calculate_bill_normal(units, expected):
    assert calculate_bill(units) == expected


# ===========================================================================
# calculate_bill - BOUNDARY
# ===========================================================================
@pytest.mark.parametrize(
    "units, expected",
    [
        (0, 0),          # lowest valid value
        (1, 10),         # first billable unit
        (99, 990),       # just below tier-1 limit
        (100, 1000),     # exactly the tier-1 limit
        (101, 1015),     # first unit in tier 2
        (199, 2485),     # just below tier-2 limit
        (200, 2500),     # exactly the tier-2 limit
        (201, 2520),     # first unit in tier 3
        (10_000, 2500 + 9_800 * 20),  # very large consumption
    ],
)
def test_calculate_bill_boundary(units, expected):
    assert calculate_bill(units) == expected


def test_bill_is_continuous_across_tier_edges():
    """Crossing a tier edge must never make the bill go down or jump wildly."""
    assert calculate_bill(100) - calculate_bill(99) == 10
    assert calculate_bill(101) - calculate_bill(100) == 15
    assert calculate_bill(200) - calculate_bill(199) == 15
    assert calculate_bill(201) - calculate_bill(200) == 20


def test_bill_is_monotonic():
    bills = [calculate_bill(u) for u in range(0, 400)]
    assert bills == sorted(bills)


# ===========================================================================
# calculate_bill - INVALID
# ===========================================================================
@pytest.mark.parametrize("units", [-1, -100, -10_000])
def test_calculate_bill_negative_raises_value_error(units):
    with pytest.raises(ValueError):
        calculate_bill(units)


@pytest.mark.parametrize("units", ["80", None, 12.5, [100], True, False])
def test_calculate_bill_wrong_type_raises_type_error(units):
    with pytest.raises(TypeError):
        calculate_bill(units)


# ===========================================================================
# parse_units
# ===========================================================================
@pytest.mark.parametrize("text, expected", [("80", 80), (" 150 ", 150), ("0", 0), ("200", 200)])
def test_parse_units_valid(text, expected):
    assert parse_units(text) == expected


@pytest.mark.parametrize("text", ["-5", "abc", "", "   ", "12.5", "1e3", "10 20"])
def test_parse_units_invalid(text):
    with pytest.raises(ValueError):
        parse_units(text)


# ===========================================================================
# parse_household_count
# ===========================================================================
@pytest.mark.parametrize("text, expected", [("1", 1), ("3", 3), (" 10 ", 10)])
def test_parse_household_count_valid(text, expected):
    assert parse_household_count(text) == expected


@pytest.mark.parametrize("text", ["0", "-2", "two", "", "1.5"])
def test_parse_household_count_invalid(text):
    with pytest.raises(ValueError):
        parse_household_count(text)


# ===========================================================================
# summarize
# ===========================================================================
def test_summarize_normal():
    stats = summarize([800, 1750, 3500])
    assert stats["count"] == 3
    assert stats["total"] == 6050
    assert stats["average"] == pytest.approx(6050 / 3)
    assert stats["highest"] == 3500
    assert stats["highest_household"] == 3


def test_summarize_single_bill_boundary():
    stats = summarize([500])
    assert (stats["count"], stats["total"], stats["highest"], stats["highest_household"]) == (1, 500, 500, 1)


def test_summarize_empty_list_is_safe():
    stats = summarize([])
    assert stats == {"count": 0, "total": 0, "average": 0.0, "highest": 0, "highest_household": None}


def test_summarize_tie_reports_first_household():
    assert summarize([900, 900])["highest_household"] == 1


# ===========================================================================
# process_households (for loop + accumulator + continue)
# ===========================================================================
def test_process_households_normal_matches_readme_example():
    out = []
    results = process_households(3, make_input(["80", "150", "250"]), out.append)
    assert results["bills"] == [800, 1750, 3500]
    assert results["total_revenue"] == 6050
    assert results["skipped"] == 0
    assert results["processed"] == 3
    assert any("Rs. 1750" in line for line in out)


def test_process_households_single_household_boundary():
    results = process_households(1, make_input(["100"]), lambda *_: None)
    assert results["bills"] == [1000]
    assert results["total_revenue"] == 1000


def test_process_households_skips_negative_and_continues():
    out = []
    results = process_households(3, make_input(["80", "-5", "250"]), out.append)
    assert results["bills"] == [800, 3500]
    assert results["total_revenue"] == 4300
    assert results["skipped"] == 1
    assert any("Invalid units" in line for line in out)


def test_process_households_skips_non_numeric():
    results = process_households(2, make_input(["abc", "150"]), lambda *_: None)
    assert results["bills"] == [1750]
    assert results["skipped"] == 1


def test_process_households_all_invalid_gives_zero_revenue():
    results = process_households(3, make_input(["x", "-1", ""]), lambda *_: None)
    assert results["bills"] == []
    assert results["total_revenue"] == 0
    assert results["skipped"] == 3


def test_process_households_zero_households_does_nothing():
    results = process_households(0, make_input([]), lambda *_: None)
    assert results["total_revenue"] == 0
    assert results["processed"] == 0


# ===========================================================================
# print_report / main (end-to-end)
# ===========================================================================
def test_print_report_contents():
    out = []
    results = {"bills": [800, 1750, 3500], "total_revenue": 6050, "skipped": 0, "processed": 3}
    print_report(results, out.append)
    text = "\n".join(out)
    assert "MONTHLY REVENUE REPORT" in text
    assert "Total Revenue: Rs. 6050" in text
    assert "Skipped" not in text  # no invalid entries -> no skipped message
    assert "Highest Bill: Rs. 3500 (Household 3)" in text
    assert "Average Bill: Rs. 2016.67" in text


def test_print_report_with_no_valid_bills_omits_average():
    out = []
    print_report({"bills": [], "total_revenue": 0, "skipped": 2, "processed": 2}, out.append)
    text = "\n".join(out)
    assert "Total Revenue: Rs. 0" in text
    assert "Skipped (invalid): 2" in text  # shown only because entries were invalid
    assert "Average Bill" not in text


def test_main_end_to_end():
    out = []
    results = main(make_input(["3", "80", "150", "250"]), out.append)
    assert results["total_revenue"] == 6050
    assert "Total Revenue: Rs. 6050" in "\n".join(out)


def test_main_reprompts_on_invalid_household_count():
    out = []
    results = main(make_input(["0", "abc", "-3", "2", "100", "200"]), out.append)
    assert results["processed"] == 2
    assert results["total_revenue"] == 1000 + 2500
    assert sum("Invalid input!" in line for line in out) == 3
