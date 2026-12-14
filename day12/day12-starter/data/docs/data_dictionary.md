# Data Dictionary: Rossmann sales data

## Store
A unique ID for each store, from 1 to 1115. It is the join key between train.csv and store.csv.

## Date and DayOfWeek
Date is the calendar day of the record. DayOfWeek runs from 1 for Monday to 7 for Sunday.

## Sales
The turnover of a store on a given day, in euros. Sales is the target the forecast predicts. Days with Open equal to 0 always have zero sales.

## Customers
The number of customers on a given day, counted from till receipts.

## Open
An indicator for whether the store was open: 0 means closed, 1 means open.

## StateHoliday
Indicates a state holiday. a means public holiday, b means Easter holiday, c means Christmas, and 0 means no state holiday. Normally all stores are closed on state holidays, with a few exceptions.

## SchoolHoliday
Indicates whether the store on that date was affected by the closure of public schools: 1 means yes, 0 means no.

## StoreType
Distinguishes between four different store models: a, b, c and d. The meaning of each letter is not published in the dataset.

## Assortment
Describes the assortment level: a means basic, b means extra, c means extended.

## CompetitionDistance
Distance in metres to the nearest competitor store. A few stores have no value, which usually means no known competitor.

## CompetitionOpenSinceMonth and CompetitionOpenSinceYear
The approximate year and month when the nearest competitor opened. Many values are missing.

## Promo
Indicates whether a store is running a daily promo on that day: 1 means yes.

## Promo2
A continuing and consecutive promotion for some stores: 0 means the store is not participating, 1 means it is participating.

## Promo2SinceWeek and Promo2SinceYear
The calendar week and year when the store started participating in Promo2. They are empty for stores with Promo2 equal to 0.

## PromoInterval
The consecutive intervals in which Promo2 is started, naming the months the promotion is started anew. For example Feb,May,Aug,Nov means each round starts in February, May, August and November of any given year for that store.
