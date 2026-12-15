# Data dictionary: the kept store-days table

What `src.dashboard_data.load_kept()` returns: 48,115 rows, one row per store per open day with sales,
62 stores, 1 Jan 2013 to 31 Jul 2015. Built from `data/raw/train_eda.csv` joined with `data/raw/store_eda.csv` on Store.
Checked against the data with `python -m scripts.check_docs`.

| Column | Type | Meaning | Allowed values or range in the data | Empty allowed? |
|---|---|---|---|---|
| Store | whole number | Store id. Join key between the two files. | 1 to 1113 in this sample (any 1 to 1115 is valid) | No |
| DayOfWeek | whole number | Day of the week of Date. | 1 = Monday to 7 = Sunday | No |
| Date | date | The calendar day of the row. | 2013-01-01 to 2015-07-31 | No |
| Sales | whole number | Turnover of the store that day, in euros. | 599 to 38,722 (rows with 0 sales are left out) | No |
| Customers | whole number | Number of customers that day, from till receipts. | 78 to 5,494 | No |
| Open | whole number | Was the store open? | Always 1 here: closed days are left out | No |
| Promo | whole number | Did a daily promo run that day? | 0 or 1 | No |
| StateHoliday | text | State holiday that day. | 0 = none, a = public, b = Easter, c = Christmas | No |
| SchoolHoliday | whole number | Were public schools closed that day? | 0 or 1 | No |
| StoreType | text | Store model. Meaning of the letters is not published. | a, b, c, d | No |
| Assortment | text | Assortment level of the store. | a = basic, b = extra, c = extended | No |
| CompetitionDistance | decimal number | Metres to the nearest competitor store. | 50 to 46,590 | Yes: 622 rows have no known competitor |
| CompetitionOpenSinceMonth | decimal number | Month the nearest competitor opened. | 1 to 12 | Yes: 18,046 rows (date unknown) |
| CompetitionOpenSinceYear | decimal number | Year the nearest competitor opened. | 1900 to 2015 (1900 looks like a placeholder) | Yes: 18,046 rows |
| Promo2 | whole number | Does the store take part in the long-running Promo2? | 0 or 1 | No |
| Promo2SinceWeek | decimal number | Calendar week the store joined Promo2. | 1 to 48 | Yes: 21,276 rows (stores not in Promo2) |
| Promo2SinceYear | decimal number | Year the store joined Promo2. | 2009 to 2014 | Yes: 21,276 rows |
| PromoInterval | text | Months in which Promo2 restarts. | Jan,Apr,Jul,Oct / Feb,May,Aug,Nov / Mar,Jun,Sept,Dec | Yes: stores not in Promo2 |

Why some whole numbers are "decimal number": pandas stores a column with empty cells as decimals,
so CompetitionOpenSinceYear shows 2013.0, not 2013.
