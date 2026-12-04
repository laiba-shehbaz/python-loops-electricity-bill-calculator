"""Smart Electricity Bill Calculator.

Topic: for loop, range(), accumulators, conditional statements inside loops,
refactored so the business logic lives in small, testable functions.

Rates are fictional and intended for programming practice only:
    - First 100 units         : Rs. 10 per unit
    - Next 100 units (101-200): Rs. 15 per unit
    - Units above 200         : Rs. 20 per unit
"""

# ---------------------------------------------------------------------------
# Constants (single source of truth for the tariff)
# ---------------------------------------------------------------------------
TIER_1_LIMIT = 100
TIER_2_LIMIT = 200
RATE_TIER_1 = 10
RATE_TIER_2 = 15
RATE_TIER_3 = 20


# ---------------------------------------------------------------------------
# Pure logic functions
# ---------------------------------------------------------------------------
def calculate_bill(units):
    """Return the electricity bill (Rs.) for a whole number of units.

    Rates are progressive: each rate applies only to the units in its tier.

    Raises:
        TypeError:  if ``units`` is not an integer (``bool`` is rejected too).
        ValueError: if ``units`` is negative.
    """
    if isinstance(units, bool) or not isinstance(units, int):
        raise TypeError("units must be an integer")
    if units < 0:
        raise ValueError("units must be non-negative")

    if units <= TIER_1_LIMIT:
        return units * RATE_TIER_1
    elif units <= TIER_2_LIMIT:
        return (TIER_1_LIMIT * RATE_TIER_1) + ((units - TIER_1_LIMIT) * RATE_TIER_2)
    else:
        return (
            (TIER_1_LIMIT * RATE_TIER_1)
            + ((TIER_2_LIMIT - TIER_1_LIMIT) * RATE_TIER_2)
            + ((units - TIER_2_LIMIT) * RATE_TIER_3)
        )


def parse_units(text):
    """Convert raw user input to a validated, non-negative integer.

    Raises:
        ValueError: if the text is not a whole number or is negative.
    """
    try:
        units = int(str(text).strip())
    except ValueError:
        raise ValueError(f"'{text}' is not a whole number") from None
    if units < 0:
        raise ValueError("units must be non-negative")
    return units


def parse_household_count(text):
    """Convert raw input to a household count that is at least 1.

    Raises:
        ValueError: if the text is not a whole number or is less than 1.
    """
    try:
        count = int(str(text).strip())
    except ValueError:
        raise ValueError(f"'{text}' is not a whole number") from None
    if count < 1:
        raise ValueError("number of households must be at least 1")
    return count


def summarize(bills):
    """Return a dict summary of a list of valid bills.

    Keys: count, total, average, highest, highest_household (1-based index
    within ``bills``). An empty list yields zeros / ``None``.
    """
    if not bills:
        return {
            "count": 0,
            "total": 0,
            "average": 0.0,
            "highest": 0,
            "highest_household": None,
        }
    highest = max(bills)
    return {
        "count": len(bills),
        "total": sum(bills),
        "average": sum(bills) / len(bills),
        "highest": highest,
        "highest_household": bills.index(highest) + 1,
    }


# ---------------------------------------------------------------------------
# Interactive layer
# ---------------------------------------------------------------------------
def process_households(households, input_func=input, output_func=print):
    """Run the for-loop over all households and return a results dict.

    ``input_func`` / ``output_func`` are injectable so the loop can be tested
    without a keyboard or a console.

    Returns:
        dict with ``bills`` (valid bills in order), ``total_revenue``,
        ``skipped`` (count of invalid entries) and ``processed`` (households
        visited).
    """
    total_revenue = 0  # accumulator: must exist before the loop starts
    bills = []
    skipped = 0

    for household in range(1, households + 1):
        output_func(f"\n--- Household {household} ---")
        raw = input_func("Enter electricity units consumed: ")

        try:
            units = parse_units(raw)
        except ValueError as error:
            output_func(f"Invalid units! {error}. Household skipped.")
            skipped += 1
            continue  # skip to the next household

        bill = calculate_bill(units)
        output_func(f"Units Consumed: {units}")
        output_func(f"Electricity Bill: Rs. {bill}")

        total_revenue += bill
        bills.append(bill)

    return {
        "bills": bills,
        "total_revenue": total_revenue,
        "skipped": skipped,
        "processed": households,
    }


def print_report(results, output_func=print):
    """Print the monthly revenue report for a ``process_households`` result."""
    stats = summarize(results["bills"])
    output_func("\n===== MONTHLY REVENUE REPORT =====")
    output_func(f"Households Visited: {results['processed']}")
    output_func(f"Valid Bills: {stats['count']}")
    if results["skipped"]:  # show this line only when something was invalid
        output_func(f"Skipped (invalid): {results['skipped']}")
    output_func(f"Total Revenue: Rs. {results['total_revenue']}")
    if stats["count"]:
        output_func(f"Average Bill: Rs. {stats['average']:.2f}")
        output_func(
            f"Highest Bill: Rs. {stats['highest']} "
            f"(Household {stats['highest_household']})"
        )


def main(input_func=input, output_func=print):
    """Program entry point."""
    output_func("===== ELECTRICITY BILL SYSTEM =====")

    while True:
        raw = input_func("Enter the number of households: ")
        try:
            households = parse_household_count(raw)
            break
        except ValueError as error:
            output_func(f"Invalid input! {error}. Please try again.")

    results = process_households(households, input_func, output_func)
    print_report(results, output_func)
    return results


if __name__ == "__main__":
    main()
