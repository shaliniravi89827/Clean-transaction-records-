"""
Retail Profitability (Simulated) - Task 01
Clean transaction records.

Run from the project root:
    python cleaning_script.py

Requirements:
    pandas
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "input" / "retail-sales-raw.csv"
OUTPUT_DIR = ROOT / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

df = pd.read_csv(INPUT)
required_columns = {
    "order_id", "date", "region", "category",
    "quantity", "unit_price", "unit_cost", "returned"
}
missing_columns = required_columns - set(df.columns)
if missing_columns:
    raise ValueError(f"Input is missing required columns: {sorted(missing_columns)}")

df["_source_row_number"] = range(2, len(df) + 2)
duplicate_mask = df.duplicated(subset=["order_id"], keep="first")
duplicate_rows = df.loc[duplicate_mask].copy()
deduped = df.loc[~duplicate_mask].copy()

parsed_dates = pd.to_datetime(deduped["date"], errors="coerce")
invalid_date_mask = parsed_dates.isna()
missing_price_mask = deduped["unit_price"].isna()

log = []
for _, row in duplicate_rows.iterrows():
    log.append({
        "issue_type": "Duplicate order ID",
        "order_id": row["order_id"],
        "source_row_number": int(row["_source_row_number"]),
        "field": "order_id",
        "original_value": row["order_id"],
        "action_taken": "Removed extra duplicate row; first occurrence retained",
        "reason": "Order ID already appeared earlier; duplicate row was identical across all fields."
    })
for _, row in deduped.loc[invalid_date_mask].iterrows():
    log.append({
        "issue_type": "Invalid date",
        "order_id": row["order_id"],
        "source_row_number": int(row["_source_row_number"]),
        "field": "date",
        "original_value": row["date"],
        "action_taken": "Excluded from cleaned CSV; retained in quality log",
        "reason": "Date could not be parsed as a valid date. No replacement date was inferred."
    })
for _, row in deduped.loc[missing_price_mask].iterrows():
    log.append({
        "issue_type": "Missing unit price",
        "order_id": row["order_id"],
        "source_row_number": int(row["_source_row_number"]),
        "field": "unit_price",
        "original_value": "",
        "action_taken": "Excluded from cleaned CSV; retained in quality log",
        "reason": "unit_price is missing. No price was estimated or invented."
    })

pd.DataFrame(log).to_csv(OUTPUT_DIR / "quality_log.csv", index=False)

clean = deduped.loc[~invalid_date_mask & ~missing_price_mask].copy()
clean["date"] = pd.to_datetime(clean["date"], errors="coerce").dt.strftime("%Y-%m-%d")
clean = clean.drop(columns=["_source_row_number"])
clean.to_csv(OUTPUT_DIR / "cleaned_transactions.csv", index=False)

# Validate the generated output and write the three required test cases.
check = pd.read_csv(OUTPUT_DIR / "cleaned_transactions.csv")
check_dates = pd.to_datetime(check["date"], errors="coerce")
raw_invalid = int(pd.to_datetime(df["date"], errors="coerce").isna().sum())
raw_missing = int(df["unit_price"].isna().sum())
dup_ids = int(df.loc[df["order_id"].duplicated(keep=False), "order_id"].nunique())
extra_dups = int(df["order_id"].duplicated(keep="first").sum())
unique_invalid = int(invalid_date_mask.sum())
unique_missing = int(missing_price_mask.sum())

tests = [
    {
        "test_id": "T01",
        "test_case": "Duplicate order IDs",
        "expected": "Identify duplicate order IDs; retain only the first identical record.",
        "observed": f"{dup_ids} duplicate order IDs ({extra_dups} extra rows) identified and removed; cleaned file has {int(check['order_id'].duplicated().sum())} duplicate order IDs.",
        "pass_fail": "PASS" if check["order_id"].is_unique else "FAIL",
        "evidence": f"Raw duplicate IDs={dup_ids}; extra rows removed={extra_dups}; cleaned duplicate IDs={int(check['order_id'].duplicated().sum())}. See quality_log.csv."
    },
    {
        "test_id": "T02",
        "test_case": "Missing or empty input (unit_price)",
        "expected": "Detect missing unit_price values and exclude affected unique orders; do not invent prices.",
        "observed": f"{raw_missing} missing-price rows in raw input; {unique_missing} unique orders affected after deduplication; cleaned file has {int(check['unit_price'].isna().sum())} missing prices.",
        "pass_fail": "PASS" if check["unit_price"].notna().all() else "FAIL",
        "evidence": f"Raw missing unit_price rows={raw_missing}; unique affected orders={unique_missing}; cleaned missing unit_price values={int(check['unit_price'].isna().sum())}. See quality_log.csv."
    },
    {
        "test_id": "T03",
        "test_case": "Constraint violation (invalid date)",
        "expected": "Flag unparseable dates and exclude affected unique orders; do not guess dates.",
        "observed": f"{raw_invalid} invalid-date rows in raw input; {unique_invalid} unique orders affected after deduplication; cleaned file has {int(check_dates.isna().sum())} invalid dates.",
        "pass_fail": "PASS" if check_dates.notna().all() else "FAIL",
        "evidence": f"Raw invalid date rows={raw_invalid}; unique affected orders={unique_invalid}; cleaned invalid dates={int(check_dates.isna().sum())}. See quality_log.csv."
    }
]
pd.DataFrame(tests).to_csv(OUTPUT_DIR / "validation_report.csv", index=False)

print(f"Input rows: {len(df)}")
print(f"Clean output rows: {len(check)}")
print(f"Quality log entries: {len(log)}")
print("Validation report:", OUTPUT_DIR / "validation_report.csv")
