# Promotion write-up for the Rossmann client

> Team: trainer sample answer
> Data: data/raw/train_eda.csv, 62 stores, 1 Jan 2013 to 31 Jul 2015, open days with sales only.
> Rule: say "is associated with", "goes with" or "is higher on". Never claim a cause.
> Each answer: 2 to 4 sentences, with at least one number from your tables.
> Check it: python -m src.claims results/promo_writeup.md

## Q1 How much higher are sales on promo days?
Comparing like with like (same store, same weekday, Monday to Friday, no state holiday), sales on promo days are higher by a median of 33.9% per store. The plain average of all days shows 8,391 vs 6,498 euros (+29%), but that mixes Saturdays and Sundays, when promos never run. This is an association: the regional office picks promo days, and we do not know how it picks them.

## Q2 Which stores benefit most from promos, and which least?
The highest lifts are store 368 (type d, 74.7%) and store 405 (type a, 74.0%). The lowest are store 353 (type b, 10.7%) and store 769 (type b, 11.8%). Every one of the 62 stores sells more on promo days; none has a negative lift.

## Q3 Does the promo lift differ by store type?
Yes. The median lift is 44.9% for type d, 39.0% for type c, 32.8% for type a and 14.4% for type b. Type b stores already have the highest sales (10,336 euros a day), so the same promo goes with a smaller percentage gain there.

## Q4 Do stores in Promo2 sell more or less than other stores?
Stores in Promo2 sell less: 6,680 vs 8,136 euros a day across all types, and lower within every store type (for example type c: 6,149 vs 8,992). This does not show that Promo2 hurts sales. Weaker stores may have been chosen for Promo2. We would need sales before and after joining to say more.

## Insight A
Store-days within 500 m of a competitor have the highest average sales (8,927 euros vs 6,795 over 5 km). Close competition goes with busy city locations; it is not a reason to open next to a rival.

## Insight B
December has the highest average sales (9,010 euros a day vs 6,834 in January). Plan stock and staff for December from November.

## Insight C
Sunday shows 11,062 euros a day, but only 10 of the 62 stores open on Sundays and 9 of them are type b. The Sunday number describes those stores, not Sundays in general.

## Assumptions and exclusions
- Excluded 8,630 closed days and 3 open days with zero sales (48,115 rows kept).
- "Holiday" means a state holiday (StateHoliday not "0"). School holidays are kept.
- 9 of the 62 stores have no data from July to December 2014. We use averages per store-day, not totals.
