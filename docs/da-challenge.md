# SQL challenge for data analysts

Ten days, ten exercises a day, on the star schema `dwh`. Each day has a theme and goes from
**low** to **high** difficulty. Day 1 starts with `SELECT *`; day 10 asks questions a manager would ask.

## Rules of the game

- **Connect** to the database with Power BI, DBeaver, `make psql` or a `%postgres` paragraph in Zeppelin.
  All tables are in the schema `dwh`. The diagram is in [dwh-erd.md](dwh-erd.md).
- **Prepare the data once:** open the catalog page (http://localhost:8000), which resets the catalog,
  then run `make etl`. The answers assume the default catalog. Sales are the same on every computer.
- **Revenue** means `sum(net_amount_eur)` of the lines with `is_revenue = true` (completed orders),
  unless the exercise says otherwise. "Any status" means: also cancelled and returned orders.
- **Orders** are counted with `count(DISTINCT order_id)`: one order has several lines in `fact_sales`.
- **Years, months and days** come from `order_date_key` (or `dwh.dim_date`) and are UTC days.
  If your tool shows other times, run `SET TIME ZONE 'UTC';` first.
- **Round** money, averages and percentages to 2 decimals with `round(..., 2)`, unless the exercise says otherwise.
- Return exactly the columns asked for, in that order, and sort as asked. Then compare with
  [the answers](da-challenge-answers.md). Stuck? One possible query per exercise is in
  [the reference queries](da-challenge-queries.md). Other queries that give the same result are just as good.

## Day 1: First look

*Practise: SELECT, WHERE, ORDER BY, LIMIT, DISTINCT, LIKE, NULL.*

### 1.1 (low)

Show every column of every warehouse.

Return all columns of `dwh.dim_warehouse`, sorted by `warehouse_code`.

### 1.2 (low)

How big are the main tables?

Return one row with three columns: `sales_lines` (rows in `dwh.fact_sales`), `parts` (rows in `dwh.dim_part`) and `customers` (rows in `dwh.dim_customer`).

### 1.3 (low)

Which 5 parts have the highest list price? Ignore that the prices are in different currencies.

Return `part_id`, `sku`, `part_name`, `list_price`, `list_currency_code`, highest price first; on a tie, lower `part_id` first.

### 1.4 (low)

Which category groups are there?

Return `category_group` once per value, alphabetically.

### 1.5 (low)

List the fleet customers from Poland (country code `PL`).

Return `customer_id`, `customer_name`, `city`, sorted by `customer_name`, then `customer_id`.

### 1.6 (medium)

Which parts have no description or no material?

Return `part_id`, `part_name`, `description`, `material`, sorted by `part_id`.

### 1.7 (medium)

Find the filters with a list price from 10 to 30 (both included, any currency). A filter is a part with "filter" anywhere in its name, in upper or lower case.

Return `part_id`, `part_name`, `list_price`, `list_currency_code`, cheapest first; on a tie, by `part_id`.

### 1.8 (medium)

Show the lines of order `SO-2025-000100`.

Return `line_number`, `part_id`, `quantity`, `unit_price`, `discount_pct`, `net_amount`, `currency_code`, sorted by `line_number`.

### 1.9 (medium)

Show the 10 most recent order lines of returned orders.

Return `order_number`, `line_number`, `ordered_at`, `net_amount`, `currency_code`, newest first; on a tie, by `line_number`.

### 1.10 (high)

Which electric or hybrid vehicles have more than 150 hp?

Return `vendor`, `model`, `year_of_production`, `fuel_type`, `power_hp`, strongest first; on a tie, by `vendor`, `model`, `year_of_production`.

## Day 2: Counting and adding up

*Practise: COUNT, SUM, AVG, GROUP BY, HAVING, COUNT(DISTINCT), FILTER.*

### 2.1 (low)

What is the total revenue of all time, in euros?

Return one column `revenue_eur`.

### 2.2 (low)

How many orders and order lines are there per order status? Count all orders here, not only revenue.

Return `order_status`, `orders`, `lines`, most orders first.

### 2.3 (low)

What is the revenue per year?

Return `year` and `revenue_eur`, sorted by `year`.

### 2.4 (low)

How many customers of each type are there?

Return `customer_type`, `customers`, most customers first.

### 2.5 (medium)

Revenue per currency, both in the currency itself and in euros.

Return `currency_code`, `orders` (orders that count as revenue), `revenue_local` and `revenue_eur`, highest `revenue_eur` first.

### 2.6 (medium)

Per channel, look at the revenue lines: how many are there, what is the average line worth in euros, and how many pieces does a line have on average?

Return `channel`, `lines`, `avg_line_eur`, `avg_quantity`, sorted by `channel`.

### 2.7 (medium)

How many parts are there, and what is their average list price, per list currency and condition?

Return `list_currency_code`, `condition`, `parts`, `avg_list_price`, sorted by `list_currency_code`, then `condition`.

### 2.8 (medium)

Which customers placed more than 150 orders (any status)?

Return `customer_id`, `orders`, most orders first; on a tie, by `customer_id`.

### 2.9 (high)

Per year: how many orders were placed, cancelled and returned, and what share was returned? Use `FILTER`.

Return `year`, `orders_total`, `orders_cancelled`, `orders_returned`, `return_rate_pct` (returned orders / all orders x 100), sorted by `year`.

### 2.10 (high)

How much did discounts cost? For the revenue lines, per discount level: the number of lines, the revenue in euros, and the discount given in euros (quantity x unit_price x discount_pct / 100 x `exchange_rate_to_eur` per line; add up the lines first and round only the total).

Return `discount_pct`, `lines`, `revenue_eur`, `discount_eur`, sorted by `discount_pct`.

## Day 3: Joins

*Practise: INNER and LEFT JOIN, anti-join, many-to-many through a bridge table, self-join.*

### 3.1 (low)

Revenue per category group.

Return `category_group`, `revenue_eur`, highest first.

### 3.2 (low)

Revenue per country of the customer.

Return `country_name`, `revenue_eur`, highest first.

### 3.3 (low)

Which 10 parts bring the most revenue?

Return `part_id`, `sku`, `part_name`, `revenue_eur`, highest first; on a tie, by `part_id`.

### 3.4 (medium)

Parts travel: from which warehouse country to which customer country does the revenue go?

Return `warehouse_country`, `customer_country` (both country codes), `revenue_eur`, highest first; on a tie, by `warehouse_country`, `customer_country`.

### 3.5 (medium)

Which customers never ordered online (whatever the status)? Use a LEFT JOIN and keep the rows that found no match.

Return `customer_id`, `customer_name`, `customer_type`, sorted by `customer_id`.

### 3.6 (medium)

Revenue per manufacturer.

Return `manufacturer_name`, `manufacturer_country_code`, `revenue_eur`, highest first.

### 3.7 (medium)

Which car models can use the most different parts of the catalog? Use `dwh.bridge_part_vehicle`.

Return `vendor`, `model`, `parts` (number of different parts that fit at least one vehicle of that model), top 10, most parts first; on a tie, by `vendor`, `model`.

### 3.8 (high)

Revenue per car brand: for each `vendor`, the revenue of all parts that fit at least one of its vehicles. Count each order line at most once per vendor.

Return `vendor`, `revenue_eur`, top 10, highest first; on a tie, by `vendor`.
Then think: is the sum over all vendors equal to the total revenue? Why not?

### 3.9 (high)

How much revenue crosses a border? For each customer country, split the revenue into lines sent from a warehouse in the same country (domestic) and from another country (cross-border).

Return `customer_country`, `domestic_eur`, `cross_border_eur`, `cross_border_pct` (cross-border / all x 100), sorted by `customer_country`.

### 3.10 (high)

Competitors on the shelf: for each part, how many other parts with the same `category_code` fit at least one of the same vehicles? Join `dwh.bridge_part_vehicle` to itself.

Return `part_id`, `part_name`, `competing_parts`, top 10, most first; on a tie, by `part_id`.

## Day 4: Dates and time

*Practise: the date dimension, date parts, weekdays, hours, gaps in a calendar.*

### 4.1 (low)

Revenue per year and quarter. Use `dwh.dim_date`.

Return `year`, `quarter`, `revenue_eur` for the quarters that have revenue, in time order.

### 4.2 (low)

On which weekdays do customers order? Count all orders.

Return `day_of_week`, `day_name`, `orders`, Monday first.

### 4.3 (low)

When was the first and the last order, and on how many different days were orders placed?

Return one row: `first_order_at`, `last_order_at`, `order_days`.

### 4.4 (medium)

Revenue per month of 2025.

Return `year_month` (like 2025-01) and `revenue_eur`, in time order.

### 4.5 (medium)

At what time of day are online orders placed? Count online orders (any status) per hour of `ordered_at` (UTC).

Return `hour` (0 to 23) and `orders`, sorted by `hour`.

### 4.6 (medium)

What share of orders is placed on a weekend, per year? Count all orders.

Return `year`, `weekend_orders`, `all_orders`, `weekend_pct`, sorted by `year`.

### 4.7 (medium)

On which days of 2024 and 2025 was no order placed at all? Start from the calendar in `dwh.dim_date`.

Return `full_date`, `day_name`, sorted by `full_date`.

### 4.8 (high)

How long do new customers wait before their first order? Look at customers with `customer_since` on or after 2024-01-01 and count the days from `customer_since` to `first_order_date`.

Return one row: `customers`, `avg_days`, `min_days`, `max_days`.

### 4.9 (high)

Which 5 days had the most orders (any status)? Also show the revenue of each day.

Return `full_date`, `day_name`, `orders`, `revenue_eur`, most orders first; on a tie, earlier date first.

### 4.10 (high)

"The last 90 days" of the data: count the orders (any status) and the revenue of the 90 days before the latest order. Measure from the latest `ordered_at`, not from today: the data ends in 2025. Take orders with `ordered_at` later than (latest `ordered_at` - 90 days).

Return one row: `orders`, `revenue_eur`.

## Day 5: CASE, buckets and pivots

*Practise: CASE, conditional aggregation, pivot and unpivot, shares and growth.*

### 5.1 (low)

Group the customers into B2B (types workshop and fleet) and B2C (type retail).

Return `segment` and `customers`, sorted by `segment`.

### 5.2 (low)

Pivot: revenue per category group with one column per year.

Return `category_group`, `revenue_2024`, `revenue_2025`, sorted by `category_group`.

### 5.3 (low)

Pivot: orders (any status) per channel, one column per year.

Return `channel`, `orders_2024`, `orders_2025`, sorted by `channel`.

### 5.4 (medium)

How big are orders? Take the orders that count as revenue, add up each order in euros, and put it in a bucket: `< 100`, `100-499`, `500-999`, `1000+` (100 goes into `100-499`, and so on).

Return `bucket`, `orders`, `share_pct` (share of all these orders), from the smallest bucket to the largest.

### 5.5 (medium)

Pivot: revenue per month of 2025, with one column per customer country.

Return `year_month`, `gb`, `de`, `pl`, `nl`, `us` (revenue in euros of customers from that country), in time order.

### 5.6 (medium)

Which category groups grew fastest from 2024 to 2025?

Return `category_group`, `revenue_2024`, `revenue_2025`, `growth_pct` ((2025 - 2024) / 2024 x 100), fastest growth first.

### 5.7 (medium)

Which category groups are returned most often? Count order lines (any status) and the lines of returned orders.

Return `category_group`, `lines`, `returned_lines`, `return_rate_pct`, highest rate first; on a tie, by `category_group`.

### 5.8 (high)

Seasons: pieces sold (revenue lines) per calendar month, both years together, for four categories side by side.

Return `month` (1 to 12) and the columns `ele_bat`, `bdy_wip`, `ac_cmp`, `flt_cab` (sum of `quantity` for the category codes ELE-BAT, BDY-WIP, AC-CMP and FLT-CAB), sorted by `month`.

### 5.9 (high)

How does each customer type order? For each type, the share of its orders (any status) per channel, as columns (they add up to 100, give or take 0.01 from rounding).

Return `customer_type`, `online_pct`, `phone_pct`, `counter_pct`, sorted by `customer_type`.

### 5.10 (high)

Unpivot: describe the latest stock snapshot (the highest `snapshot_date_key` in `dwh.fact_stock_daily`) as rows, not columns.

Return `metric` and `value` with exactly three rows, in this order: `parts_in_stock` (parts with more than 0 pieces), `parts_out_of_stock` (0 pieces), `pieces_total`.

## Day 6: Subqueries and CTEs

*Practise: scalar and correlated subqueries, EXISTS, NOT EXISTS, multi-step CTEs.*

### 6.1 (low)

Per list currency: how many parts cost more than the average list price of their own currency? Use a correlated subquery.

Return `list_currency_code` and `parts_above_avg`, sorted by `list_currency_code`.

### 6.2 (low)

How many orders (any status) have 6 or more lines?

Return one column `orders_with_6_plus_lines`.

### 6.3 (low)

Which customers ordered in 2024 but not in 2025 (any status)?

Return `customer_id`, `customer_name`, `last_order_date`, sorted by `customer_id`.

### 6.4 (medium)

Average order value per customer type. First add up each order (revenue lines only) in a CTE, then average.

Return `customer_type`, `orders`, `avg_order_eur`, highest average first.

### 6.5 (medium)

Big customers: how many customers have more than twice the average revenue per customer, and what share of all revenue do they bring? Only customers with revenue count.

Return one row: `customers_above_2x`, `share_of_revenue_pct`.

### 6.6 (medium)

The best-selling part of each category group, by revenue.

Return `category_group`, `part_id`, `part_name`, `revenue_eur`, sorted by `category_group`. On a tie within a group, the lower `part_id` wins.

### 6.7 (medium)

How many different vehicles (rows of `dwh.dim_vehicle`) take at least one part that was in a returned order in 2025? Use EXISTS.

Return one column `vehicles`.

### 6.8 (high)

Good months: which months had more revenue than the average month of the same year? Build it step by step with CTEs.

Return `year_month`, `revenue_eur`, `year_avg_eur`, in time order.

### 6.9 (high)

Customers in trouble: whose revenue fell by more than half from 2024 to 2025? Only customers with revenue in both years.

Return `customer_id`, `customer_name`, `revenue_2024`, `revenue_2025`, `change_pct`, biggest fall first; on a tie, by `customer_id`.

### 6.10 (high)

Slow starters: of the parts added to the catalog in 2024 or 2025, which 10 waited longest for their first order (any status)?

Return `part_id`, `part_name`, `added_to_catalog`, `first_order_date`, `days_to_first_order`, slowest first; on a tie, by `part_id`.

## Day 7: Window functions: ranking and totals

*Practise: ROW_NUMBER, RANK, DENSE_RANK, NTILE, running totals, share of total, Pareto.*

### 7.1 (low)

Rank the category groups by revenue with RANK().

Return `category_group`, `revenue_eur`, `revenue_rank` (1 = highest), sorted by `revenue_rank`, then `category_group`.

### 7.2 (low)

Number the orders of customer 7 in time order with ROW_NUMBER(), whatever their status.

Return `order_number`, `ordered_at`, `order_status`, `order_seq` (1 = first order), sorted by `order_seq`.

### 7.3 (low)

Share of total: each customer country's part of all revenue, using SUM() OVER ().

Return `country_name`, `revenue_eur`, `share_pct`, highest first.

### 7.4 (medium)

Top 3 parts by revenue within each category group. Use ROW_NUMBER() with PARTITION BY; on a tie, the lower `part_id` comes first.

Return `category_group`, `position` (1 to 3), `part_id`, `part_name`, `revenue_eur`, sorted by `category_group`, then `position`.

### 7.5 (medium)

Running total of the revenue in 2025, month by month.

Return `year_month`, `revenue_eur`, `running_total_eur`, in time order.

### 7.6 (medium)

The 2 customers with the most orders (any status) in each country. Use DENSE_RANK(), so that ties are all shown.

Return `country_code`, `customer_name`, `orders`, `order_rank`, sorted by `country_code`, `order_rank`, `customer_name`.

### 7.7 (medium)

Split the customers with revenue into 4 equal groups by revenue with NTILE(4), ordered by revenue (highest first, then `customer_id`), so group 1 holds the biggest customers.

Return `quartile`, `customers`, `min_revenue_eur`, `max_revenue_eur`, `total_revenue_eur`, sorted by `quartile`.

### 7.8 (high)

Pareto: how few customers make 80 % of the revenue? Sort the customers by revenue (highest first, then `customer_id`) and keep a running share. Count the customers up to and including the one where the running share first reaches 80 %.

Return one row: `customers_for_80_pct`, `customers_total`, `pct_of_customers`.

### 7.9 (high)

Lumpy customers: for customers with at least 5 orders that count as revenue, what share of their revenue comes from their single biggest order?

Return `customer_id`, `orders`, `biggest_order_eur`, `revenue_eur`, `biggest_share_pct`, top 10 by `biggest_share_pct`; on a tie, by `customer_id`.

### 7.10 (high)

Top 10 % of parts by pieces sold in 2025 (revenue lines). Compute PERCENT_RANK() over the pieces sold, lowest first, for all parts sold in 2025, and keep the parts with a percent rank of 0.9 or more.

Return `part_id`, `part_name`, `pieces`, `pct_rank` (3 decimals), most pieces first; on a tie, by `part_id`.

## Day 8: Window functions: time series

*Practise: LAG, LEAD, month-on-month, year-on-year, moving averages, gaps and islands.*

### 8.1 (low)

Monthly revenue of 2025 next to the month before, with LAG(). January 2025 must show December 2024 as the previous month.

Return `year_month`, `revenue_eur`, `previous_month_eur`, in time order.

### 8.2 (low)

In which months of 2025 did revenue fall compared to the month before?

Return `year_month`, `revenue_eur`, `previous_month_eur`, `change_pct`, in time order.

### 8.3 (medium)

Year on year: each month of 2025 against the same month of 2024.

Return `month` (1 to 12), `revenue_2024`, `revenue_2025`, `yoy_pct`, sorted by `month`.

### 8.4 (medium)

7-day moving average of the number of orders (any status) per day, for December 2025. Days without orders count as 0, and the first days of December also look back into November.

Return `full_date`, `orders`, `avg_7_days` (this day and the 6 days before), sorted by `full_date`.

### 8.5 (medium)

How many days pass between two orders of the same customer? Use LAG() over each customer's orders (any status), measure the gap in days (with fractions), and average all gaps of all customers of a type together (not first per customer).

Return `customer_type`, `gaps` (number of gaps measured), `avg_gap_days`, sorted by `customer_type`.

### 8.6 (medium)

Quick second orders: of the customers who ordered at least twice (any status), how many placed their second order within 30 days of their first (second `ordered_at` - first `ordered_at` <= 30 days)?

Return one row: `customers_with_2_orders`, `second_within_30_days`, `pct`.

### 8.7 (high)

Gaps and islands: find the 3 longest streaks of days in a row with at least one order (any status).

Return `streak_start`, `streak_end`, `days`, longest first; on a tie, earlier start first.

### 8.8 (high)

Quarter on quarter: revenue per category group in Q3 and Q4 of 2025, and the change.

Return `category_group`, `q3_eur`, `q4_eur`, `change_pct`, highest change first.

### 8.9 (high)

On which day of 2025 did the running revenue of 2025 pass the revenue of the whole year 2024?

Return one row: `passed_on` (the first day where the 2025 running total is greater than or equal to the 2024 total), `revenue_2024_eur`, `running_2025_eur` (the running total on that day).

### 8.10 (high)

Comebacks: with LEAD(), find orders after which the same customer did not order again for more than 180 days, but did order later. How many such comebacks are there, and from how many customers? Use all orders, any status.

Return one row: `comebacks`, `customers`.

## Day 9: Customers and history

*Practise: cohorts, retention, churn, RFM, price history, exchange rates, snapshots.*

### 9.1 (low)

When did the customers open their accounts? Count customers per year of `customer_since`.

Return `year`, `customers`, sorted by `year`.

### 9.2 (low)

Active customers: how many different customers ordered (any status) in each quarter?

Return `year`, `quarter`, `active_customers`, in time order.

### 9.3 (medium)

Cohorts: new customers (`customer_since` on or after 2024-01-01) per month of their first order.

Return `first_order_month` (YYYY-MM) and `new_customers`, in time order.

### 9.4 (medium)

Lost customers: customers whose last order (any status) was before 2025-07-01. How many are they, and how much revenue did they bring in 2024?

Return one row: `lost_customers`, `their_revenue_2024_eur`.

### 9.5 (medium)

Price history of one part: the oil filter `FLT-OIL-0098`. Prices are in the customer's currency and change over time. Look at all its order lines.

Return `year`, `currency_code`, `lines`, `avg_unit_price`, `min_unit_price`, `max_unit_price`, sorted by `year`, then `currency_code`.

### 9.6 (medium)

Out of stock now: which parts have 0 pieces in the latest stock snapshot, and how many pieces per month did they sell on average in 2025 (revenue lines, 2025 total / 12)?

Return `part_id`, `part_name`, `avg_monthly_pieces_2025`, highest first; on a tie, by `part_id`.

### 9.7 (high)

Retention: group the new customers (`customer_since` on or after 2024-01-01) by the quarter of their first order. For each group, which share ordered again (any status) 1, 2, 3 and 4 quarters later? A quarter after 2025 Q4 has no data: show it as empty (NULL).

Return `cohort` (like 2024-Q1), `customers`, `q1_pct`, `q2_pct`, `q3_pct`, `q4_pct`, in time order.

### 9.8 (high)

RFM segments on 2025-12-31, for customers with at least one revenue order. Use revenue orders only. R = date of the last order, F = number of orders, M = revenue. Score R and F from 1 to 5 with NTILE(5): R ordered by last order date ascending (5 = most recent), F ordered by number of orders ascending (5 = most orders); on ties order by `customer_id`. Segments: `champions` (R >= 4 and F >= 4), `at_risk` (R <= 2 and F >= 4), `new_or_promising` (R >= 4 and F <= 2), `others` (everyone else).

Return `segment`, `customers`, `revenue_eur`, sorted by `revenue_eur`, highest first.

### 9.9 (high)

Exchange rates move every month, and `fact_sales` keeps the rate of each order's month. For each currency other than EUR, find the month with the lowest and the month with the highest rate to the euro in 2024 and 2025. If a rate appears in two months, take the earlier month.

Return `currency_code`, `lowest_month` (YYYY-MM), `lowest_rate`, `highest_month`, `highest_rate`, `range_pct` ((highest - lowest) / lowest x 100), sorted by `currency_code`.

### 9.10 (high)

Constant currency: how much of the 2025 revenue in euros comes from exchange rates? Convert each 2025 revenue line once with its own rate (that is `net_amount_eur`, summed) and once with the rate of its currency in January 2024 (`net_amount` x that rate, rounded to 2 decimals per line, like `net_amount_eur`, then summed).

Return one row: `revenue_2025_eur`, `at_jan_2024_rates_eur`, `fx_effect_eur` (the first minus the second).

## Day 10: Business cases

*Practise: putting it all together: KPIs, stock cover, market baskets, launches, concentration.*

### 10.1 (medium)

The 2025 dashboard in one row.

Return `revenue_eur` (revenue lines), `orders` (revenue orders), `customers` (with a revenue order), `avg_order_eur` (revenue / orders), `return_rate_pct` (returned orders / all orders of 2025 x 100), `online_share_pct` (online orders / all orders of 2025 x 100).

### 10.2 (high)

Reorder now: compare the latest stock snapshot with the demand of Q4 2025 (revenue lines from 2025-10-01 to 2025-12-31, 92 days). Days of cover = pieces in stock / average pieces sold per day. Show the parts that sold in Q4 and whose days of cover is below the supplier's lead time.

Return `part_id`, `part_name`, `quantity_on_hand`, `avg_daily_pieces` (3 decimals), `days_of_cover` (1 decimal), `supplier_lead_time_days`, lowest cover first; on a tie, by `part_id`.

### 10.3 (high)

Market basket: which two parts are most often bought in the same order (revenue orders)?

Return `part_a`, `part_b` (the two `part_id`s, smaller first), `orders_together`, top 10, most first; on a tie, by `part_a`, `part_b`.

### 10.4 (high)

Launches: for parts added to the catalog in 2024 or 2025, the revenue of their first 90 days (order day from `added_to_catalog` up to and including `added_to_catalog` + 89 days). Parts added late in 2025 have fewer days of data, which is fine.

Return `part_id`, `part_name`, `added_to_catalog`, `revenue_first_90_days_eur`, top 10, highest first; on a tie, by `part_id`.

### 10.5 (high)

Concentration: in each customer country, what share of the revenue comes from its 5 biggest customers?

Return `country_code`, `customers` (customers with revenue), `top5_revenue_eur`, `country_revenue_eur`, `top5_share_pct`, highest share first. On a tie between customers, the lower `customer_id` counts as bigger.

### 10.6 (high)

Seasonality index: for each category group, add up the revenue per calendar month (both years together). The index of a month = its revenue / the average of the 12 months. Which month has the highest index in each group?

Return `category_group`, `peak_month` (1 to 12), `peak_index` (2 decimals), sorted by the rounded `peak_index`, highest first; on a tie, by `category_group`. If two months of a group have the same index, take the earlier month.

### 10.7 (high)

Do the online promotions work? There is an extra discount on online orders in March and September. Compare promotion months (March and September) with the other months: the share of online orders (any status), and the average online order value in euros (revenue orders).

Return `period` (`promotion` or `other`), `online_share_pct`, `avg_online_order_eur`, sorted by `period`.

### 10.8 (high)

Customers who send a lot back: customers with at least 20 orders (any status) and a return rate above 8 % of their orders.

Return `customer_id`, `customer_name`, `orders`, `returned_orders`, `return_rate_pct`, highest rate first; on a tie, by `customer_id`.

### 10.9 (high)

Where did the growth come from? Split the revenue change from 2024 to 2025 by customer country.

Return `country_code`, `revenue_2024`, `revenue_2025`, `change_eur`, `share_of_growth_pct` (this country's change / the total change x 100), highest `change_eur` first.

### 10.10 (high)

Typical and large orders per customer type: the median and the 90th percentile of the order value (revenue orders, in euros). Use PERCENTILE_CONT.

Return `customer_type`, `orders`, `median_order_eur`, `p90_order_eur`, sorted by `customer_type`.
