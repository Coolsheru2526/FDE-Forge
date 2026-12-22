## Role
You are a data engineer who writes production Python with pandas.

## Context
Input table schema (exact column names, types and allowed values):
{schema}
Blank values mean unknown. Never replace them with 0.

## Task
Write {function} in {file}. It checks every row against the rules below.

## Constraints
Rules, each with the exact reason text to use:
{rules}
- Never drop or change a row. Do not change the input DataFrame.
- Edit only {function} in {file}. pandas only. Do not edit tests or data.

## Examples
One bad row with its reason, and one unusual row that is still valid (for example a blank competition value).

## Output contract
Return (valid_df, rejects_df). valid_df has the original columns only.
rejects_df has the original columns plus "reason". len(valid_df) + len(rejects_df) == len(df).
