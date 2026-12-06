# Open Sales Analyzer

A small, free, open-source Python tool for analysing sales data from CSV files. Designed for students, small businesses and anyone learning basic business analytics.

**What it does**

- Computes total revenue, direct product costs, gross profit and gross margin.
- Groups results by month and by product.
- Exports two summary CSV files and one readable Markdown report.
- Uses only the Python standard library: no extra packages required.
- Supports comma- or semicolon-separated files, with decimal points or commas in numeric fields.

> **Scope:** This tool calculates *gross profit*, not net profit. It does not account for rent, salaries, taxes, financing or other overheads. It is intended for simple exploratory analysis, not accounting compliance.

## Quick start

1. Install [Python 3.11 or newer](https://www.python.org/downloads/).
2. Download or clone this repository.
3. Open a terminal in the project folder.
4. Run:

```bash
python analyze_sales.py data/example_sales.csv --out reports
```

On Windows, if `python` is not recognised, try `py` instead.

The program creates:

```text
reports/
  monthly_summary.csv
  product_summary.csv
  report.md
```

Open `report.md` in a text editor, or import the summary CSV files into Excel or other spreadsheet software.

## Input format

The CSV must contain these column names:

| Column | Meaning | Example |
| --- | --- | --- |
| `date` | Date in YYYY-MM-DD format | `2026-01-03` |
| `product` | Product label | `Notebook` |
| `units` | Positive whole number of units sold | `8` |
| `unit_price` | Selling price per unit | `6.50` |
| `unit_cost` | Direct cost per unit | `2.50` |

Example:

```csv
date,product,units,unit_price,unit_cost
2026-01-03,Notebook,8,6.50,2.50
2026-01-05,Pen,30,1.20,0.40
```

The example data in `data/example_sales.csv` is **synthetic** and does not represent a real business. All monetary values are interpreted as being in the same currency; the program does not perform currency conversions. For decimal commas, use a semicolon (`;`) as the CSV delimiter.

## How calculations work

For each sales row:

- **Revenue** = units × unit price
- **Direct cost** = units × unit cost
- **Gross profit** = revenue − direct cost
- **Gross margin (%)** = gross profit ÷ revenue × 100 (when revenue is not zero)

The program rounds each transaction line's revenue and direct cost to two decimal places before summarising. It reports 0% margin when total revenue is zero; that value is a display convention, not a mathematically defined ratio.

## Run the tests

```bash
python -m unittest discover -s tests -v
```

## Roadmap / possible improvements

- Optional charts for monthly performance.
- More input checks and locale support.
- Additional metrics such as average order size, if order IDs are provided.
- Accessible documentation in more languages.

Ideas and pull requests are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

MIT. See [LICENSE](LICENSE).
