# Retail Profitability (Simulated) — Task 01
## Clean transaction records

### Objective
Inspect the supplied retail transaction records for duplicate order IDs, invalid dates, and missing unit prices. Produce a cleaned CSV, a quality log, and validation evidence.

### Inputs
- `input/retail-sales-raw.csv` — supplied practice dataset (525 rows, 8 columns).
- `input/validation-template.csv` — supplied three-case validation template.

No real customer records, credentials, or production systems were used.

### Tools
- Python 3
- pandas

Install dependency:
```bash
python -m pip install pandas
```

### Reproduce
From this project folder, run:
```bash
python cleaning_script.py
```
The script reads `input/retail-sales-raw.csv` and writes these files to `output/`:
- `cleaned_transactions.csv`
- `quality_log.csv`
- `validation_report.csv`

### Cleaning steps and decisions
1. Check the required columns are present.
2. Identify repeated `order_id` values. The repeated records in this input were identical across all columns, so keep the first occurrence and remove subsequent copies.
3. Parse `date` using pandas. Unparseable dates are not corrected by guessing; affected unique orders are excluded from the cleaned CSV and recorded in the quality log.
4. Identify missing `unit_price` values. Prices are not imputed or invented; affected unique orders are excluded from the cleaned CSV and recorded in the quality log.
5. Validate that the cleaned output has unique order IDs, valid dates, and no missing unit prices.

### Results from supplied input
- Input rows: 525
- Duplicate order IDs: 25 distinct IDs; 25 extra rows removed
- Invalid date rows in raw input: 12; 10 unique orders after deduplication
- Missing unit-price rows in raw input: 10; 8 unique orders after deduplication
- One unique order (`ORD-0086`) has both an invalid date and a missing unit price.
- Cleaned output rows: 483
- Quality log entries: 43

The counts overlap because `ORD-0086` has two data-quality issues. The cleaned output contains one row per order ID, with valid dates and non-missing unit prices.

### Validation
See `output/validation_report.csv` for three tests. Each test records the expected result, observed result, PASS/FAIL status, and evidence. See `evidence/validation_evidence.txt` for a concise run summary.

### Assumptions
- `order_id` is intended to uniquely identify one transaction.
- Repeated order IDs in this supplied file represent duplicate records only when the rows are identical. The 25 repeated records found were exact duplicates.
- A date is valid if pandas can parse it as a date.
- `unit_price` is required for a transaction to be included in the clean output.
- Source row numbers in `quality_log.csv` refer to physical CSV line numbers, with the header as line 1.

### Limitations
- Invalid dates and missing prices cannot be reliably repaired without an authoritative source; these records are excluded rather than guessed.
- This task checks transaction-record quality only. It does not verify whether prices or costs are commercially correct, nor does it calculate or certify profitability.
- Other fields (such as region/category capitalization) are preserved as supplied because they are outside this task's stated cleaning requirements.
- The dataset is a simulated practice input; results should not be interpreted as real business performance.

### Files
- `input/` — original supplied files
- `output/` — cleaned data and quality/validation logs
- `evidence/` — validation summary
- `cleaning_script.py` — reproducible cleaning workflow
