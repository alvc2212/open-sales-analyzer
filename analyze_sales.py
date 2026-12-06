#!/usr/bin/env python3
"""Summarise CSV sales data without third-party dependencies."""

import argparse
import csv
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

REQUIRED_COLUMNS = {"date", "product", "units", "unit_price", "unit_cost"}
CENT = Decimal("0.01")


def money(value):
    """Round an amount to two decimal places using standard financial rounding."""
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def decimal_value(raw, field, line):
    try:
        value = Decimal(raw.strip().replace(",", "."))
    except (InvalidOperation, AttributeError) as exc:
        raise ValueError(f"Line {line}: invalid {field}: {raw!r}") from exc
    if not value.is_finite() or value < 0:
        raise ValueError(f"Line {line}: {field} must be a non-negative finite number")
    return value


def load_sales(path):
    """Load a comma- or semicolon-delimited CSV with validated fields."""
    with Path(path).open("r", encoding="utf-8-sig", newline="") as handle:
        sample = handle.read(4096)
        handle.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;")
            delimiter = dialect.delimiter
        except csv.Error:
            delimiter = ","
        reader = csv.DictReader(handle, delimiter=delimiter)
        if not reader.fieldnames:
            raise ValueError("The CSV file is empty or has no header")
        reader.fieldnames = [name.strip() for name in reader.fieldnames]
        missing = REQUIRED_COLUMNS - set(reader.fieldnames)
        if missing:
            raise ValueError("Missing required columns: " + ", ".join(sorted(missing)))
        sales = []
        for line, row in enumerate(reader, start=2):
            try:
                sale_date = date.fromisoformat((row["date"] or "").strip())
            except (ValueError, AttributeError) as exc:
                raise ValueError(f"Line {line}: date must use YYYY-MM-DD") from exc
            product = (row["product"] or "").strip()
            if not product:
                raise ValueError(f"Line {line}: product cannot be empty")
            try:
                units = int((row["units"] or "").strip())
            except (ValueError, AttributeError) as exc:
                raise ValueError(f"Line {line}: units must be a whole number") from exc
            if units <= 0:
                raise ValueError(f"Line {line}: units must be greater than zero")
            unit_price = decimal_value(row["unit_price"], "unit_price", line)
            unit_cost = decimal_value(row["unit_cost"], "unit_cost", line)
            revenue = money(unit_price * units)
            cost = money(unit_cost * units)
            sales.append({
                "date": sale_date,
                "product": product,
                "units": units,
                "revenue": revenue,
                "cost": cost,
            })
        if not sales:
            raise ValueError("The CSV has no sales rows")
        return sales


def summarize(sales, key):
    """Aggregate sales by a key such as month or product."""
    totals = defaultdict(lambda: {"units": 0, "revenue": Decimal("0"), "cost": Decimal("0")})
    for sale in sales:
        group = key(sale)
        total = totals[group]
        total["units"] += sale["units"]
        total["revenue"] += sale["revenue"]
        total["cost"] += sale["cost"]
    for total in totals.values():
        total["profit"] = total["revenue"] - total["cost"]
        total["margin_pct"] = (total["profit"] / total["revenue"] * 100).quantize(
            CENT, rounding=ROUND_HALF_UP
        ) if total["revenue"] else Decimal("0.00")
    return dict(totals)


def write_csv(path, key_name, groups):
    with Path(path).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow([key_name, "units", "revenue", "cost", "gross_profit", "gross_margin_pct"])
        for group, values in groups:
            writer.writerow([
                group, values["units"], f'{values["revenue"]:.2f}',
                f'{values["cost"]:.2f}', f'{values["profit"]:.2f}',
                f'{values["margin_pct"]:.2f}',
            ])


def analyze(input_path, output_dir):
    sales = load_sales(input_path)
    monthly = summarize(sales, lambda sale: sale["date"].strftime("%Y-%m"))
    products = summarize(sales, lambda sale: sale["product"])
    overall = summarize(sales, lambda _sale: "all")["all"]
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(output_dir / "monthly_summary.csv", "month", sorted(monthly.items()))
    write_csv(output_dir / "product_summary.csv", "product", sorted(products.items()))
    report = [
        "# Sales analysis report", "", "All amounts are in the same currency as the input file.", "",
        f'- Sales rows: **{len(sales)}**',
        f'- Units sold: **{overall["units"]}**',
        f'- Revenue: **{overall["revenue"]:.2f}**',
        f'- Direct product costs: **{overall["cost"]:.2f}**',
        f'- Gross profit: **{overall["profit"]:.2f}**',
        f'- Gross margin: **{overall["margin_pct"]:.2f}%**',
        "", "## Monthly performance", "",
        "| Month | Revenue | Gross profit | Gross margin |",
        "| --- | ---: | ---: | ---: |",
    ]
    for month, values in sorted(monthly.items()):
        report.append(f'| {month} | {values["revenue"]:.2f} | {values["profit"]:.2f} | {values["margin_pct"]:.2f}% |')
    report += ["", "## Product performance", "",
               "| Product | Units | Revenue | Gross profit | Gross margin |",
               "| --- | ---: | ---: | ---: | ---: |"]
    for product, values in sorted(products.items()):
        report.append(f'| {product} | {values["units"]} | {values["revenue"]:.2f} | {values["profit"]:.2f} | {values["margin_pct"]:.2f}% |')
    report += ["", "**Note:** Gross profit is revenue minus direct product costs. It is not net profit; overhead, taxes and other expenses are not included.", ""]
    (output_dir / "report.md").write_text("\n".join(report), encoding="utf-8")
    return overall


def main(argv=None):
    parser = argparse.ArgumentParser(description="Create sales performance reports from a CSV file.")
    parser.add_argument("csv_file", help="CSV with date,product,units,unit_price,unit_cost")
    parser.add_argument("--out", default="reports", help="Output folder (default: reports)")
    args = parser.parse_args(argv)
    try:
        results = analyze(args.csv_file, args.out)
    except (ValueError, OSError) as exc:
        parser.exit(status=1, message=f"Error: {exc}\n")
    print(f'Done. Revenue: {results["revenue"]:.2f}; gross profit: {results["profit"]:.2f}; gross margin: {results["margin_pct"]:.2f}%')
    print(f'Reports saved to: {Path(args.out).resolve()}')


if __name__ == "__main__":
    main()
