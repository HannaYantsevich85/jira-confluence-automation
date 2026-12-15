# Calculate Compound Interest

Use `tools/compound_interest.py` when a user needs the final amount and interest earned for a principal with a stated annual rate, compounding frequency, and duration.

## Invocation

Run the script from the repository root with four positional arguments:

```bash
python3 tools/compound_interest.py <principal> <annual_rate_percent> <compounds_per_year> <total_years>
```

- Enter the annual rate as a percentage, such as `7.34` for 7.34%, not as a decimal fraction.
- Enter compounds per year as a positive integer, such as `12` for monthly compounding.
- Enter duration in years; fractional years are supported. Convert months to a fraction of a year (for example, 8 years and 7 months is `8.5833333333`).
- Principal, rate, and duration must be finite, non-negative numbers.

## Presenting Results

- Report both values printed by the script: `Final amount` and `Interest earned`.
- Preserve the script's two-decimal-place formatting and dollar labels.
- Keep the distinction clear: the final amount includes the principal; interest earned is the amount above the principal.
- Do not assume a rate, compounding frequency, or duration that the user has not supplied. Ask for missing inputs or state any user-approved assumption.
