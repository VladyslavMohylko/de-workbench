"""The SQL challenge for data analysts: 10 days x 10 exercises on the dwh schema.

"make docs" runs every reference query against the database and writes:
  docs/da-challenge.md          the exercises
  docs/da-challenge-answers.md  the expected result of each exercise
  docs/da-challenge-queries.md  one possible query for each exercise

The data is generated with a fixed seed, so the results are the same on every
computer, as long as the catalog was not edited before the last "make etl".
"""

import datetime
import decimal
import json
import sys
from pathlib import Path

import psycopg2

LEVEL = {"L": "low", "M": "medium", "H": "high"}

DAYS = [
    ("First look", "SELECT, WHERE, ORDER BY, LIMIT, DISTINCT, LIKE, NULL"),
    ("Counting and adding up", "COUNT, SUM, AVG, GROUP BY, HAVING, COUNT(DISTINCT), FILTER"),
    ("Joins", "INNER and LEFT JOIN, anti-join, many-to-many through a bridge table, self-join"),
    ("Dates and time", "the date dimension, date parts, weekdays, hours, gaps in a calendar"),
    ("CASE, buckets and pivots", "CASE, conditional aggregation, pivot and unpivot, shares and growth"),
    ("Subqueries and CTEs", "scalar and correlated subqueries, EXISTS, NOT EXISTS, multi-step CTEs"),
    ("Window functions: ranking and totals", "ROW_NUMBER, RANK, DENSE_RANK, NTILE, running totals, share of total, Pareto"),
    ("Window functions: time series", "LAG, LEAD, month-on-month, year-on-year, moving averages, gaps and islands"),
    ("Customers and history", "cohorts, retention, churn, RFM, price history, exchange rates, snapshots"),
    ("Business cases", "putting it all together: KPIs, stock cover, market baskets, launches, concentration"),
]

# (day, level, question, reference SQL)
EXERCISES = [
    # ------------------------------------------------------------ day 1
    (1, "L", """Show every column of every warehouse.
Return all columns of `dwh.dim_warehouse`, sorted by `warehouse_code`.""",
     """SELECT *
FROM dwh.dim_warehouse
ORDER BY warehouse_code;"""),
    (1, "L", """How big are the main tables?
Return one row with three columns: `sales_lines` (rows in `dwh.fact_sales`), `parts` (rows in `dwh.dim_part`) and `customers` (rows in `dwh.dim_customer`).""",
     """SELECT (SELECT count(*) FROM dwh.fact_sales)   AS sales_lines,
       (SELECT count(*) FROM dwh.dim_part)     AS parts,
       (SELECT count(*) FROM dwh.dim_customer) AS customers;"""),
    (1, "L", """Which 5 parts have the highest list price? Ignore that the prices are in different currencies.
Return `part_id`, `sku`, `part_name`, `list_price`, `list_currency_code`, highest price first; on a tie, lower `part_id` first.""",
     """SELECT part_id, sku, part_name, list_price, list_currency_code
FROM dwh.dim_part
ORDER BY list_price DESC, part_id
LIMIT 5;"""),
    (1, "L", """Which category groups are there?
Return `category_group` once per value, alphabetically.""",
     """SELECT DISTINCT category_group
FROM dwh.dim_part
ORDER BY category_group;"""),
    (1, "L", """List the fleet customers from Poland (country code `PL`).
Return `customer_id`, `customer_name`, `city`, sorted by `customer_name`, then `customer_id`.""",
     """SELECT customer_id, customer_name, city
FROM dwh.dim_customer
WHERE country_code = 'PL'
  AND customer_type = 'fleet'
ORDER BY customer_name, customer_id;"""),
    (1, "M", """Which parts have no description or no material?
Return `part_id`, `part_name`, `description`, `material`, sorted by `part_id`.""",
     """SELECT part_id, part_name, description, material
FROM dwh.dim_part
WHERE description IS NULL
   OR material IS NULL
ORDER BY part_id;"""),
    (1, "M", """Find the filters with a list price from 10 to 30 (both included, any currency). A filter is a part with "filter" anywhere in its name, in upper or lower case.
Return `part_id`, `part_name`, `list_price`, `list_currency_code`, cheapest first; on a tie, by `part_id`.""",
     """SELECT part_id, part_name, list_price, list_currency_code
FROM dwh.dim_part
WHERE part_name ILIKE '%filter%'
  AND list_price BETWEEN 10 AND 30
ORDER BY list_price, part_id;"""),
    (1, "M", """Show the lines of order `SO-2025-000100`.
Return `line_number`, `part_id`, `quantity`, `unit_price`, `discount_pct`, `net_amount`, `currency_code`, sorted by `line_number`.""",
     """SELECT line_number, part_id, quantity, unit_price, discount_pct, net_amount, currency_code
FROM dwh.fact_sales
WHERE order_number = 'SO-2025-000100'
ORDER BY line_number;"""),
    (1, "M", """Show the 10 most recent order lines of returned orders.
Return `order_number`, `line_number`, `ordered_at`, `net_amount`, `currency_code`, newest first; on a tie, by `line_number`.""",
     """SELECT order_number, line_number, ordered_at, net_amount, currency_code
FROM dwh.fact_sales
WHERE order_status = 'returned'
ORDER BY ordered_at DESC, line_number
LIMIT 10;"""),
    (1, "H", """Which electric or hybrid vehicles have more than 150 hp?
Return `vendor`, `model`, `year_of_production`, `fuel_type`, `power_hp`, strongest first; on a tie, by `vendor`, `model`, `year_of_production`.""",
     """SELECT vendor, model, year_of_production, fuel_type, power_hp
FROM dwh.dim_vehicle
WHERE fuel_type IN ('electric', 'hybrid')
  AND power_hp > 150
ORDER BY power_hp DESC, vendor, model, year_of_production;"""),

    # ------------------------------------------------------------ day 2
    (2, "L", """What is the total revenue of all time, in euros?
Return one column `revenue_eur`.""",
     """SELECT round(sum(net_amount_eur), 2) AS revenue_eur
FROM dwh.fact_sales
WHERE is_revenue;"""),
    (2, "L", """How many orders and order lines are there per order status? Count all orders here, not only revenue.
Return `order_status`, `orders`, `lines`, most orders first.""",
     """SELECT order_status,
       count(DISTINCT order_id) AS orders,
       count(*)                 AS lines
FROM dwh.fact_sales
GROUP BY order_status
ORDER BY orders DESC;"""),
    (2, "L", """What is the revenue per year?
Return `year` and `revenue_eur`, sorted by `year`.""",
     """SELECT extract(year FROM ordered_at)::integer AS year,
       round(sum(net_amount_eur), 2)         AS revenue_eur
FROM dwh.fact_sales
WHERE is_revenue
GROUP BY 1
ORDER BY 1;"""),
    (2, "L", """How many customers of each type are there?
Return `customer_type`, `customers`, most customers first.""",
     """SELECT customer_type, count(*) AS customers
FROM dwh.dim_customer
GROUP BY customer_type
ORDER BY customers DESC, customer_type;"""),
    (2, "M", """Revenue per currency, both in the currency itself and in euros.
Return `currency_code`, `orders` (orders that count as revenue), `revenue_local` and `revenue_eur`, highest `revenue_eur` first.""",
     """SELECT currency_code,
       count(DISTINCT order_id)      AS orders,
       round(sum(net_amount), 2)     AS revenue_local,
       round(sum(net_amount_eur), 2) AS revenue_eur
FROM dwh.fact_sales
WHERE is_revenue
GROUP BY currency_code
ORDER BY revenue_eur DESC;"""),
    (2, "M", """Per channel, look at the revenue lines: how many are there, what is the average line worth in euros, and how many pieces does a line have on average?
Return `channel`, `lines`, `avg_line_eur`, `avg_quantity`, sorted by `channel`.""",
     """SELECT channel,
       count(*)                      AS lines,
       round(avg(net_amount_eur), 2) AS avg_line_eur,
       round(avg(quantity), 2)       AS avg_quantity
FROM dwh.fact_sales
WHERE is_revenue
GROUP BY channel
ORDER BY channel;"""),
    (2, "M", """How many parts are there, and what is their average list price, per list currency and condition?
Return `list_currency_code`, `condition`, `parts`, `avg_list_price`, sorted by `list_currency_code`, then `condition`.""",
     """SELECT list_currency_code, condition,
       count(*)                  AS parts,
       round(avg(list_price), 2) AS avg_list_price
FROM dwh.dim_part
GROUP BY list_currency_code, condition
ORDER BY list_currency_code, condition;"""),
    (2, "M", """Which customers placed more than 150 orders (any status)?
Return `customer_id`, `orders`, most orders first; on a tie, by `customer_id`.""",
     """SELECT customer_id, count(DISTINCT order_id) AS orders
FROM dwh.fact_sales
GROUP BY customer_id
HAVING count(DISTINCT order_id) > 150
ORDER BY orders DESC, customer_id;"""),
    (2, "H", """Per year: how many orders were placed, cancelled and returned, and what share was returned? Use `FILTER`.
Return `year`, `orders_total`, `orders_cancelled`, `orders_returned`, `return_rate_pct` (returned orders / all orders x 100), sorted by `year`.""",
     """SELECT extract(year FROM ordered_at)::integer AS year,
       count(DISTINCT order_id) AS orders_total,
       count(DISTINCT order_id) FILTER (WHERE order_status = 'cancelled') AS orders_cancelled,
       count(DISTINCT order_id) FILTER (WHERE order_status = 'returned')  AS orders_returned,
       round(100.0 * count(DISTINCT order_id) FILTER (WHERE order_status = 'returned')
             / count(DISTINCT order_id), 2) AS return_rate_pct
FROM dwh.fact_sales
GROUP BY 1
ORDER BY 1;"""),
    (2, "H", """How much did discounts cost? For the revenue lines, per discount level: the number of lines, the revenue in euros, and the discount given in euros (quantity x unit_price x discount_pct / 100 x `exchange_rate_to_eur` per line; add up the lines first and round only the total).
Return `discount_pct`, `lines`, `revenue_eur`, `discount_eur`, sorted by `discount_pct`.""",
     """SELECT discount_pct,
       count(*)                      AS lines,
       round(sum(net_amount_eur), 2) AS revenue_eur,
       round(sum(quantity * unit_price * discount_pct / 100 * exchange_rate_to_eur), 2) AS discount_eur
FROM dwh.fact_sales
WHERE is_revenue
GROUP BY discount_pct
ORDER BY discount_pct;"""),

    # ------------------------------------------------------------ day 3
    (3, "L", """Revenue per category group.
Return `category_group`, `revenue_eur`, highest first.""",
     """SELECT p.category_group, round(sum(f.net_amount_eur), 2) AS revenue_eur
FROM dwh.fact_sales AS f
JOIN dwh.dim_part   AS p ON p.part_id = f.part_id
WHERE f.is_revenue
GROUP BY p.category_group
ORDER BY revenue_eur DESC, p.category_group;"""),
    (3, "L", """Revenue per country of the customer.
Return `country_name`, `revenue_eur`, highest first.""",
     """SELECT c.country_name, round(sum(f.net_amount_eur), 2) AS revenue_eur
FROM dwh.fact_sales   AS f
JOIN dwh.dim_customer AS c ON c.customer_id = f.customer_id
WHERE f.is_revenue
GROUP BY c.country_name
ORDER BY revenue_eur DESC, c.country_name;"""),
    (3, "L", """Which 10 parts bring the most revenue?
Return `part_id`, `sku`, `part_name`, `revenue_eur`, highest first; on a tie, by `part_id`.""",
     """SELECT p.part_id, p.sku, p.part_name, round(sum(f.net_amount_eur), 2) AS revenue_eur
FROM dwh.fact_sales AS f
JOIN dwh.dim_part   AS p ON p.part_id = f.part_id
WHERE f.is_revenue
GROUP BY p.part_id, p.sku, p.part_name
ORDER BY revenue_eur DESC, p.part_id
LIMIT 10;"""),
    (3, "M", """Parts travel: from which warehouse country to which customer country does the revenue go?
Return `warehouse_country`, `customer_country` (both country codes), `revenue_eur`, highest first; on a tie, by `warehouse_country`, `customer_country`.""",
     """SELECT w.country_code AS warehouse_country,
       c.country_code AS customer_country,
       round(sum(f.net_amount_eur), 2) AS revenue_eur
FROM dwh.fact_sales    AS f
JOIN dwh.dim_warehouse AS w ON w.warehouse_code = f.warehouse_code
JOIN dwh.dim_customer  AS c ON c.customer_id = f.customer_id
WHERE f.is_revenue
GROUP BY 1, 2
ORDER BY revenue_eur DESC, 1, 2;"""),
    (3, "M", """Which customers never ordered online (whatever the status)? Use a LEFT JOIN and keep the rows that found no match.
Return `customer_id`, `customer_name`, `customer_type`, sorted by `customer_id`.""",
     """SELECT c.customer_id, c.customer_name, c.customer_type
FROM dwh.dim_customer AS c
LEFT JOIN dwh.fact_sales AS f ON f.customer_id = c.customer_id AND f.channel = 'online'
WHERE f.customer_id IS NULL
ORDER BY c.customer_id;"""),
    (3, "M", """Revenue per manufacturer.
Return `manufacturer_name`, `manufacturer_country_code`, `revenue_eur`, highest first.""",
     """SELECT p.manufacturer_name, p.manufacturer_country_code, round(sum(f.net_amount_eur), 2) AS revenue_eur
FROM dwh.fact_sales AS f
JOIN dwh.dim_part   AS p ON p.part_id = f.part_id
WHERE f.is_revenue
GROUP BY 1, 2
ORDER BY revenue_eur DESC, 1;"""),
    (3, "M", """Which car models can use the most different parts of the catalog? Use `dwh.bridge_part_vehicle`.
Return `vendor`, `model`, `parts` (number of different parts that fit at least one vehicle of that model), top 10, most parts first; on a tie, by `vendor`, `model`.""",
     """SELECT v.vendor, v.model, count(DISTINCT b.part_id) AS parts
FROM dwh.dim_vehicle         AS v
JOIN dwh.bridge_part_vehicle AS b ON b.vehicle_id = v.vehicle_id
GROUP BY v.vendor, v.model
ORDER BY parts DESC, v.vendor, v.model
LIMIT 10;"""),
    (3, "H", """Revenue per car brand: for each `vendor`, the revenue of all parts that fit at least one of its vehicles. Count each order line at most once per vendor.
Return `vendor`, `revenue_eur`, top 10, highest first; on a tie, by `vendor`.
Then think: is the sum over all vendors equal to the total revenue? Why not?""",
     """WITH vendor_part AS (
    SELECT DISTINCT v.vendor, b.part_id
    FROM dwh.bridge_part_vehicle AS b
    JOIN dwh.dim_vehicle         AS v ON v.vehicle_id = b.vehicle_id
)
SELECT vp.vendor, round(sum(f.net_amount_eur), 2) AS revenue_eur
FROM dwh.fact_sales AS f
JOIN vendor_part    AS vp ON vp.part_id = f.part_id
WHERE f.is_revenue
GROUP BY vp.vendor
ORDER BY revenue_eur DESC, vp.vendor
LIMIT 10;"""),
    (3, "H", """How much revenue crosses a border? For each customer country, split the revenue into lines sent from a warehouse in the same country (domestic) and from another country (cross-border).
Return `customer_country`, `domestic_eur`, `cross_border_eur`, `cross_border_pct` (cross-border / all x 100), sorted by `customer_country`.""",
     """SELECT c.country_code AS customer_country,
       round(sum(f.net_amount_eur) FILTER (WHERE w.country_code =  c.country_code), 2) AS domestic_eur,
       round(sum(f.net_amount_eur) FILTER (WHERE w.country_code <> c.country_code), 2) AS cross_border_eur,
       round(100 * sum(f.net_amount_eur) FILTER (WHERE w.country_code <> c.country_code)
             / sum(f.net_amount_eur), 2) AS cross_border_pct
FROM dwh.fact_sales    AS f
JOIN dwh.dim_customer  AS c ON c.customer_id = f.customer_id
JOIN dwh.dim_warehouse AS w ON w.warehouse_code = f.warehouse_code
WHERE f.is_revenue
GROUP BY c.country_code
ORDER BY c.country_code;"""),
    (3, "H", """Competitors on the shelf: for each part, how many other parts with the same `category_code` fit at least one of the same vehicles? Join `dwh.bridge_part_vehicle` to itself.
Return `part_id`, `part_name`, `competing_parts`, top 10, most first; on a tie, by `part_id`.""",
     """WITH pairs AS (
    SELECT DISTINCT b1.part_id, b2.part_id AS other_part_id
    FROM dwh.bridge_part_vehicle AS b1
    JOIN dwh.bridge_part_vehicle AS b2 ON b2.vehicle_id = b1.vehicle_id AND b2.part_id <> b1.part_id
    JOIN dwh.dim_part AS p1 ON p1.part_id = b1.part_id
    JOIN dwh.dim_part AS p2 ON p2.part_id = b2.part_id AND p2.category_code = p1.category_code
)
SELECT p.part_id, p.part_name, count(*) AS competing_parts
FROM pairs
JOIN dwh.dim_part AS p ON p.part_id = pairs.part_id
GROUP BY p.part_id, p.part_name
ORDER BY competing_parts DESC, p.part_id
LIMIT 10;"""),

    # ------------------------------------------------------------ day 4
    (4, "L", """Revenue per year and quarter. Use `dwh.dim_date`.
Return `year`, `quarter`, `revenue_eur` for the quarters that have revenue, in time order.""",
     """SELECT d.year, d.quarter, round(sum(f.net_amount_eur), 2) AS revenue_eur
FROM dwh.fact_sales AS f
JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
WHERE f.is_revenue
GROUP BY d.year, d.quarter
ORDER BY d.year, d.quarter;"""),
    (4, "L", """On which weekdays do customers order? Count all orders.
Return `day_of_week`, `day_name`, `orders`, Monday first.""",
     """SELECT d.day_of_week, d.day_name, count(DISTINCT f.order_id) AS orders
FROM dwh.fact_sales AS f
JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
GROUP BY d.day_of_week, d.day_name
ORDER BY d.day_of_week;"""),
    (4, "L", """When was the first and the last order, and on how many different days were orders placed?
Return one row: `first_order_at`, `last_order_at`, `order_days`.""",
     """SELECT min(ordered_at)                 AS first_order_at,
       max(ordered_at)                 AS last_order_at,
       count(DISTINCT order_date_key)  AS order_days
FROM dwh.fact_sales;"""),
    (4, "M", """Revenue per month of 2025.
Return `year_month` (like 2025-01) and `revenue_eur`, in time order.""",
     """SELECT d.year_month, round(sum(f.net_amount_eur), 2) AS revenue_eur
FROM dwh.fact_sales AS f
JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
WHERE f.is_revenue AND d.year = 2025
GROUP BY d.year_month
ORDER BY d.year_month;"""),
    (4, "M", """At what time of day are online orders placed? Count online orders (any status) per hour of `ordered_at` (UTC).
Return `hour` (0 to 23) and `orders`, sorted by `hour`.""",
     """SELECT extract(hour FROM ordered_at)::integer AS hour,
       count(DISTINCT order_id)              AS orders
FROM dwh.fact_sales
WHERE channel = 'online'
GROUP BY 1
ORDER BY 1;"""),
    (4, "M", """What share of orders is placed on a weekend, per year? Count all orders.
Return `year`, `weekend_orders`, `all_orders`, `weekend_pct`, sorted by `year`.""",
     """SELECT d.year,
       count(DISTINCT f.order_id) FILTER (WHERE d.is_weekend) AS weekend_orders,
       count(DISTINCT f.order_id)                             AS all_orders,
       round(100.0 * count(DISTINCT f.order_id) FILTER (WHERE d.is_weekend)
             / count(DISTINCT f.order_id), 2)                 AS weekend_pct
FROM dwh.fact_sales AS f
JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
GROUP BY d.year
ORDER BY d.year;"""),
    (4, "M", """On which days of 2024 and 2025 was no order placed at all? Start from the calendar in `dwh.dim_date`.
Return `full_date`, `day_name`, sorted by `full_date`.""",
     """SELECT d.full_date, d.day_name
FROM dwh.dim_date AS d
WHERE d.full_date BETWEEN '2024-01-01' AND '2025-12-31'
  AND NOT EXISTS (SELECT 1 FROM dwh.fact_sales AS f WHERE f.order_date_key = d.date_key)
ORDER BY d.full_date;"""),
    (4, "H", """How long do new customers wait before their first order? Look at customers with `customer_since` on or after 2024-01-01 and count the days from `customer_since` to `first_order_date`.
Return one row: `customers`, `avg_days`, `min_days`, `max_days`.""",
     """SELECT count(*)                                         AS customers,
       round(avg(first_order_date - customer_since), 2) AS avg_days,
       min(first_order_date - customer_since)           AS min_days,
       max(first_order_date - customer_since)           AS max_days
FROM dwh.dim_customer
WHERE customer_since >= '2024-01-01';"""),
    (4, "H", """Which 5 days had the most orders (any status)? Also show the revenue of each day.
Return `full_date`, `day_name`, `orders`, `revenue_eur`, most orders first; on a tie, earlier date first.""",
     """SELECT d.full_date, d.day_name,
       count(DISTINCT f.order_id) AS orders,
       round(sum(f.net_amount_eur) FILTER (WHERE f.is_revenue), 2) AS revenue_eur
FROM dwh.fact_sales AS f
JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
GROUP BY d.full_date, d.day_name
ORDER BY orders DESC, d.full_date
LIMIT 5;"""),
    (4, "H", """"The last 90 days" of the data: count the orders (any status) and the revenue of the 90 days before the latest order. Measure from the latest `ordered_at`, not from today: the data ends in 2025. Take orders with `ordered_at` later than (latest `ordered_at` - 90 days).
Return one row: `orders`, `revenue_eur`.""",
     """WITH latest AS (SELECT max(ordered_at) AS at FROM dwh.fact_sales)
SELECT count(DISTINCT f.order_id) AS orders,
       round(sum(f.net_amount_eur) FILTER (WHERE f.is_revenue), 2) AS revenue_eur
FROM dwh.fact_sales AS f, latest
WHERE f.ordered_at > latest.at - interval '90 days';"""),

    # ------------------------------------------------------------ day 5
    (5, "L", """Group the customers into B2B (types workshop and fleet) and B2C (type retail).
Return `segment` and `customers`, sorted by `segment`.""",
     """SELECT CASE WHEN customer_type IN ('workshop', 'fleet') THEN 'B2B' ELSE 'B2C' END AS segment,
       count(*) AS customers
FROM dwh.dim_customer
GROUP BY 1
ORDER BY 1;"""),
    (5, "L", """Pivot: revenue per category group with one column per year.
Return `category_group`, `revenue_2024`, `revenue_2025`, sorted by `category_group`.""",
     """SELECT p.category_group,
       round(sum(f.net_amount_eur) FILTER (WHERE d.year = 2024), 2) AS revenue_2024,
       round(sum(f.net_amount_eur) FILTER (WHERE d.year = 2025), 2) AS revenue_2025
FROM dwh.fact_sales AS f
JOIN dwh.dim_part   AS p ON p.part_id = f.part_id
JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
WHERE f.is_revenue
GROUP BY p.category_group
ORDER BY p.category_group;"""),
    (5, "L", """Pivot: orders (any status) per channel, one column per year.
Return `channel`, `orders_2024`, `orders_2025`, sorted by `channel`.""",
     """SELECT f.channel,
       count(DISTINCT f.order_id) FILTER (WHERE d.year = 2024) AS orders_2024,
       count(DISTINCT f.order_id) FILTER (WHERE d.year = 2025) AS orders_2025
FROM dwh.fact_sales AS f
JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
GROUP BY f.channel
ORDER BY f.channel;"""),
    (5, "M", """How big are orders? Take the orders that count as revenue, add up each order in euros, and put it in a bucket: `< 100`, `100-499`, `500-999`, `1000+` (100 goes into `100-499`, and so on).
Return `bucket`, `orders`, `share_pct` (share of all these orders), from the smallest bucket to the largest.""",
     """WITH orders AS (
    SELECT order_id, sum(net_amount_eur) AS order_eur
    FROM dwh.fact_sales
    WHERE is_revenue
    GROUP BY order_id
)
SELECT CASE WHEN order_eur < 100  THEN '< 100'
            WHEN order_eur < 500  THEN '100-499'
            WHEN order_eur < 1000 THEN '500-999'
            ELSE '1000+' END AS bucket,
       count(*) AS orders,
       round(100.0 * count(*) / sum(count(*)) OVER (), 2) AS share_pct
FROM orders
GROUP BY 1
ORDER BY min(order_eur);"""),
    (5, "M", """Pivot: revenue per month of 2025, with one column per customer country.
Return `year_month`, `gb`, `de`, `pl`, `nl`, `us` (revenue in euros of customers from that country), in time order.""",
     """SELECT d.year_month,
       round(sum(f.net_amount_eur) FILTER (WHERE c.country_code = 'GB'), 2) AS gb,
       round(sum(f.net_amount_eur) FILTER (WHERE c.country_code = 'DE'), 2) AS de,
       round(sum(f.net_amount_eur) FILTER (WHERE c.country_code = 'PL'), 2) AS pl,
       round(sum(f.net_amount_eur) FILTER (WHERE c.country_code = 'NL'), 2) AS nl,
       round(sum(f.net_amount_eur) FILTER (WHERE c.country_code = 'US'), 2) AS us
FROM dwh.fact_sales   AS f
JOIN dwh.dim_date     AS d ON d.date_key = f.order_date_key
JOIN dwh.dim_customer AS c ON c.customer_id = f.customer_id
WHERE f.is_revenue AND d.year = 2025
GROUP BY d.year_month
ORDER BY d.year_month;"""),
    (5, "M", """Which category groups grew fastest from 2024 to 2025?
Return `category_group`, `revenue_2024`, `revenue_2025`, `growth_pct` ((2025 - 2024) / 2024 x 100), fastest growth first.""",
     """WITH y AS (
    SELECT p.category_group,
           sum(f.net_amount_eur) FILTER (WHERE d.year = 2024) AS r2024,
           sum(f.net_amount_eur) FILTER (WHERE d.year = 2025) AS r2025
    FROM dwh.fact_sales AS f
    JOIN dwh.dim_part   AS p ON p.part_id = f.part_id
    JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
    WHERE f.is_revenue
    GROUP BY p.category_group
)
SELECT category_group,
       round(r2024, 2) AS revenue_2024,
       round(r2025, 2) AS revenue_2025,
       round(100 * (r2025 - r2024) / r2024, 2) AS growth_pct
FROM y
ORDER BY growth_pct DESC, category_group;"""),
    (5, "M", """Which category groups are returned most often? Count order lines (any status) and the lines of returned orders.
Return `category_group`, `lines`, `returned_lines`, `return_rate_pct`, highest rate first; on a tie, by `category_group`.""",
     """SELECT p.category_group,
       count(*) AS lines,
       count(*) FILTER (WHERE f.order_status = 'returned') AS returned_lines,
       round(100.0 * count(*) FILTER (WHERE f.order_status = 'returned') / count(*), 2) AS return_rate_pct
FROM dwh.fact_sales AS f
JOIN dwh.dim_part   AS p ON p.part_id = f.part_id
GROUP BY p.category_group
ORDER BY return_rate_pct DESC, p.category_group;"""),
    (5, "H", """Seasons: pieces sold (revenue lines) per calendar month, both years together, for four categories side by side.
Return `month` (1 to 12) and the columns `ele_bat`, `bdy_wip`, `ac_cmp`, `flt_cab` (sum of `quantity` for the category codes ELE-BAT, BDY-WIP, AC-CMP and FLT-CAB), sorted by `month`.""",
     """SELECT d.month,
       sum(f.quantity) FILTER (WHERE p.category_code = 'ELE-BAT') AS ele_bat,
       sum(f.quantity) FILTER (WHERE p.category_code = 'BDY-WIP') AS bdy_wip,
       sum(f.quantity) FILTER (WHERE p.category_code = 'AC-CMP')  AS ac_cmp,
       sum(f.quantity) FILTER (WHERE p.category_code = 'FLT-CAB') AS flt_cab
FROM dwh.fact_sales AS f
JOIN dwh.dim_part   AS p ON p.part_id = f.part_id
JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
WHERE f.is_revenue
GROUP BY d.month
ORDER BY d.month;"""),
    (5, "H", """How does each customer type order? For each type, the share of its orders (any status) per channel, as columns (they add up to 100, give or take 0.01 from rounding).
Return `customer_type`, `online_pct`, `phone_pct`, `counter_pct`, sorted by `customer_type`.""",
     """WITH o AS (
    SELECT DISTINCT f.order_id, c.customer_type, f.channel
    FROM dwh.fact_sales   AS f
    JOIN dwh.dim_customer AS c ON c.customer_id = f.customer_id
)
SELECT customer_type,
       round(100.0 * count(*) FILTER (WHERE channel = 'online')  / count(*), 2) AS online_pct,
       round(100.0 * count(*) FILTER (WHERE channel = 'phone')   / count(*), 2) AS phone_pct,
       round(100.0 * count(*) FILTER (WHERE channel = 'counter') / count(*), 2) AS counter_pct
FROM o
GROUP BY customer_type
ORDER BY customer_type;"""),
    (5, "H", """Unpivot: describe the latest stock snapshot (the highest `snapshot_date_key` in `dwh.fact_stock_daily`) as rows, not columns.
Return `metric` and `value` with exactly three rows, in this order: `parts_in_stock` (parts with more than 0 pieces), `parts_out_of_stock` (0 pieces), `pieces_total`.""",
     """WITH latest AS (
    SELECT *
    FROM dwh.fact_stock_daily
    WHERE snapshot_date_key = (SELECT max(snapshot_date_key) FROM dwh.fact_stock_daily)
), totals AS (
    SELECT count(*) FILTER (WHERE quantity_on_hand > 0) AS in_stock,
           count(*) FILTER (WHERE quantity_on_hand = 0) AS out_of_stock,
           sum(quantity_on_hand)                        AS pieces
    FROM latest
)
SELECT m.metric, m.value
FROM totals
CROSS JOIN LATERAL (VALUES (1, 'parts_in_stock', in_stock),
                           (2, 'parts_out_of_stock', out_of_stock),
                           (3, 'pieces_total', pieces)) AS m (position, metric, value)
ORDER BY m.position;"""),

    # ------------------------------------------------------------ day 6
    (6, "L", """Per list currency: how many parts cost more than the average list price of their own currency? Use a correlated subquery.
Return `list_currency_code` and `parts_above_avg`, sorted by `list_currency_code`.""",
     """SELECT p.list_currency_code, count(*) AS parts_above_avg
FROM dwh.dim_part AS p
WHERE p.list_price > (SELECT avg(p2.list_price)
                      FROM dwh.dim_part AS p2
                      WHERE p2.list_currency_code = p.list_currency_code)
GROUP BY p.list_currency_code
ORDER BY p.list_currency_code;"""),
    (6, "L", """How many orders (any status) have 6 or more lines?
Return one column `orders_with_6_plus_lines`.""",
     """SELECT count(*) AS orders_with_6_plus_lines
FROM (SELECT order_id
      FROM dwh.fact_sales
      GROUP BY order_id
      HAVING count(*) >= 6) AS big_orders;"""),
    (6, "L", """Which customers ordered in 2024 but not in 2025 (any status)?
Return `customer_id`, `customer_name`, `last_order_date`, sorted by `customer_id`.""",
     """SELECT c.customer_id, c.customer_name, c.last_order_date
FROM dwh.dim_customer AS c
WHERE EXISTS     (SELECT 1 FROM dwh.fact_sales AS f
                  WHERE f.customer_id = c.customer_id AND f.order_date_key BETWEEN 20240101 AND 20241231)
  AND NOT EXISTS (SELECT 1 FROM dwh.fact_sales AS f
                  WHERE f.customer_id = c.customer_id AND f.order_date_key BETWEEN 20250101 AND 20251231)
ORDER BY c.customer_id;"""),
    (6, "M", """Average order value per customer type. First add up each order (revenue lines only) in a CTE, then average.
Return `customer_type`, `orders`, `avg_order_eur`, highest average first.""",
     """WITH orders AS (
    SELECT f.order_id, c.customer_type, sum(f.net_amount_eur) AS order_eur
    FROM dwh.fact_sales   AS f
    JOIN dwh.dim_customer AS c ON c.customer_id = f.customer_id
    WHERE f.is_revenue
    GROUP BY f.order_id, c.customer_type
)
SELECT customer_type, count(*) AS orders, round(avg(order_eur), 2) AS avg_order_eur
FROM orders
GROUP BY customer_type
ORDER BY avg_order_eur DESC;"""),
    (6, "M", """Big customers: how many customers have more than twice the average revenue per customer, and what share of all revenue do they bring? Only customers with revenue count.
Return one row: `customers_above_2x`, `share_of_revenue_pct`.""",
     """WITH per_customer AS (
    SELECT customer_id, sum(net_amount_eur) AS revenue
    FROM dwh.fact_sales
    WHERE is_revenue
    GROUP BY customer_id
)
SELECT count(*) FILTER (WHERE revenue > 2 * (SELECT avg(revenue) FROM per_customer)) AS customers_above_2x,
       round(100 * sum(revenue) FILTER (WHERE revenue > 2 * (SELECT avg(revenue) FROM per_customer))
             / sum(revenue), 2) AS share_of_revenue_pct
FROM per_customer;"""),
    (6, "M", """The best-selling part of each category group, by revenue.
Return `category_group`, `part_id`, `part_name`, `revenue_eur`, sorted by `category_group`. On a tie within a group, the lower `part_id` wins.""",
     """WITH per_part AS (
    SELECT p.category_group, p.part_id, p.part_name, sum(f.net_amount_eur) AS revenue
    FROM dwh.fact_sales AS f
    JOIN dwh.dim_part   AS p ON p.part_id = f.part_id
    WHERE f.is_revenue
    GROUP BY p.category_group, p.part_id, p.part_name
)
SELECT DISTINCT ON (category_group) category_group, part_id, part_name, round(revenue, 2) AS revenue_eur
FROM per_part
ORDER BY category_group, revenue DESC, part_id;"""),
    (6, "M", """How many different vehicles (rows of `dwh.dim_vehicle`) take at least one part that was in a returned order in 2025? Use EXISTS.
Return one column `vehicles`.""",
     """SELECT count(*) AS vehicles
FROM dwh.dim_vehicle AS v
WHERE EXISTS (
    SELECT 1
    FROM dwh.bridge_part_vehicle AS b
    JOIN dwh.fact_sales          AS f ON f.part_id = b.part_id
    WHERE b.vehicle_id = v.vehicle_id
      AND f.order_status = 'returned'
      AND f.order_date_key BETWEEN 20250101 AND 20251231
);"""),
    (6, "H", """Good months: which months had more revenue than the average month of the same year? Build it step by step with CTEs.
Return `year_month`, `revenue_eur`, `year_avg_eur`, in time order.""",
     """WITH monthly AS (
    SELECT d.year, d.year_month, sum(f.net_amount_eur) AS revenue
    FROM dwh.fact_sales AS f
    JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
    WHERE f.is_revenue
    GROUP BY d.year, d.year_month
), yearly AS (
    SELECT year, avg(revenue) AS avg_revenue
    FROM monthly
    GROUP BY year
)
SELECT m.year_month, round(m.revenue, 2) AS revenue_eur, round(y.avg_revenue, 2) AS year_avg_eur
FROM monthly AS m
JOIN yearly  AS y ON y.year = m.year
WHERE m.revenue > y.avg_revenue
ORDER BY m.year_month;"""),
    (6, "H", """Customers in trouble: whose revenue fell by more than half from 2024 to 2025? Only customers with revenue in both years.
Return `customer_id`, `customer_name`, `revenue_2024`, `revenue_2025`, `change_pct`, biggest fall first; on a tie, by `customer_id`.""",
     """WITH y AS (
    SELECT customer_id,
           sum(net_amount_eur) FILTER (WHERE order_date_key < 20250101)  AS r2024,
           sum(net_amount_eur) FILTER (WHERE order_date_key >= 20250101) AS r2025
    FROM dwh.fact_sales
    WHERE is_revenue
    GROUP BY customer_id
)
SELECT c.customer_id, c.customer_name,
       round(y.r2024, 2) AS revenue_2024,
       round(y.r2025, 2) AS revenue_2025,
       round(100 * (y.r2025 - y.r2024) / y.r2024, 2) AS change_pct
FROM y
JOIN dwh.dim_customer AS c ON c.customer_id = y.customer_id
WHERE y.r2024 > 0 AND y.r2025 > 0
  AND y.r2025 < y.r2024 / 2
ORDER BY change_pct, c.customer_id;"""),
    (6, "H", """Slow starters: of the parts added to the catalog in 2024 or 2025, which 10 waited longest for their first order (any status)?
Return `part_id`, `part_name`, `added_to_catalog`, `first_order_date`, `days_to_first_order`, slowest first; on a tie, by `part_id`.""",
     """WITH first_order AS (
    SELECT f.part_id, min(d.full_date) AS first_order_date
    FROM dwh.fact_sales AS f
    JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
    GROUP BY f.part_id
)
SELECT p.part_id, p.part_name, p.added_to_catalog, fo.first_order_date,
       fo.first_order_date - p.added_to_catalog AS days_to_first_order
FROM dwh.dim_part  AS p
JOIN first_order   AS fo ON fo.part_id = p.part_id
WHERE p.added_to_catalog >= '2024-01-01'
ORDER BY days_to_first_order DESC, p.part_id
LIMIT 10;"""),

    # ------------------------------------------------------------ day 7
    (7, "L", """Rank the category groups by revenue with RANK().
Return `category_group`, `revenue_eur`, `revenue_rank` (1 = highest), sorted by `revenue_rank`, then `category_group`.""",
     """SELECT p.category_group,
       round(sum(f.net_amount_eur), 2) AS revenue_eur,
       rank() OVER (ORDER BY sum(f.net_amount_eur) DESC) AS revenue_rank
FROM dwh.fact_sales AS f
JOIN dwh.dim_part   AS p ON p.part_id = f.part_id
WHERE f.is_revenue
GROUP BY p.category_group
ORDER BY revenue_rank, p.category_group;"""),
    (7, "L", """Number the orders of customer 7 in time order with ROW_NUMBER(), whatever their status.
Return `order_number`, `ordered_at`, `order_status`, `order_seq` (1 = first order), sorted by `order_seq`.""",
     """SELECT order_number, ordered_at, order_status,
       row_number() OVER (ORDER BY ordered_at, order_id) AS order_seq
FROM (SELECT DISTINCT order_id, order_number, ordered_at, order_status
      FROM dwh.fact_sales
      WHERE customer_id = 7) AS o
ORDER BY order_seq;"""),
    (7, "L", """Share of total: each customer country's part of all revenue, using SUM() OVER ().
Return `country_name`, `revenue_eur`, `share_pct`, highest first.""",
     """SELECT c.country_name,
       round(sum(f.net_amount_eur), 2) AS revenue_eur,
       round(100 * sum(f.net_amount_eur) / sum(sum(f.net_amount_eur)) OVER (), 2) AS share_pct
FROM dwh.fact_sales   AS f
JOIN dwh.dim_customer AS c ON c.customer_id = f.customer_id
WHERE f.is_revenue
GROUP BY c.country_name
ORDER BY revenue_eur DESC;"""),
    (7, "M", """Top 3 parts by revenue within each category group. Use ROW_NUMBER() with PARTITION BY; on a tie, the lower `part_id` comes first.
Return `category_group`, `position` (1 to 3), `part_id`, `part_name`, `revenue_eur`, sorted by `category_group`, then `position`.""",
     """WITH ranked AS (
    SELECT p.category_group, p.part_id, p.part_name,
           sum(f.net_amount_eur) AS revenue,
           row_number() OVER (PARTITION BY p.category_group
                              ORDER BY sum(f.net_amount_eur) DESC, p.part_id) AS position
    FROM dwh.fact_sales AS f
    JOIN dwh.dim_part   AS p ON p.part_id = f.part_id
    WHERE f.is_revenue
    GROUP BY p.category_group, p.part_id, p.part_name
)
SELECT category_group, position, part_id, part_name, round(revenue, 2) AS revenue_eur
FROM ranked
WHERE position <= 3
ORDER BY category_group, position;"""),
    (7, "M", """Running total of the revenue in 2025, month by month.
Return `year_month`, `revenue_eur`, `running_total_eur`, in time order.""",
     """SELECT d.year_month,
       round(sum(f.net_amount_eur), 2) AS revenue_eur,
       round(sum(sum(f.net_amount_eur)) OVER (ORDER BY d.year_month), 2) AS running_total_eur
FROM dwh.fact_sales AS f
JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
WHERE f.is_revenue AND d.year = 2025
GROUP BY d.year_month
ORDER BY d.year_month;"""),
    (7, "M", """The 2 customers with the most orders (any status) in each country. Use DENSE_RANK(), so that ties are all shown.
Return `country_code`, `customer_name`, `orders`, `order_rank`, sorted by `country_code`, `order_rank`, `customer_name`.""",
     """WITH ranked AS (
    SELECT c.country_code, c.customer_name,
           count(DISTINCT f.order_id) AS orders,
           dense_rank() OVER (PARTITION BY c.country_code ORDER BY count(DISTINCT f.order_id) DESC) AS order_rank
    FROM dwh.fact_sales   AS f
    JOIN dwh.dim_customer AS c ON c.customer_id = f.customer_id
    GROUP BY c.country_code, c.customer_id, c.customer_name
)
SELECT country_code, customer_name, orders, order_rank
FROM ranked
WHERE order_rank <= 2
ORDER BY country_code, order_rank, customer_name;"""),
    (7, "M", """Split the customers with revenue into 4 equal groups by revenue with NTILE(4), ordered by revenue (highest first, then `customer_id`), so group 1 holds the biggest customers.
Return `quartile`, `customers`, `min_revenue_eur`, `max_revenue_eur`, `total_revenue_eur`, sorted by `quartile`.""",
     """WITH per_customer AS (
    SELECT customer_id, sum(net_amount_eur) AS revenue
    FROM dwh.fact_sales
    WHERE is_revenue
    GROUP BY customer_id
), q AS (
    SELECT revenue, ntile(4) OVER (ORDER BY revenue DESC, customer_id) AS quartile
    FROM per_customer
)
SELECT quartile, count(*) AS customers,
       round(min(revenue), 2) AS min_revenue_eur,
       round(max(revenue), 2) AS max_revenue_eur,
       round(sum(revenue), 2) AS total_revenue_eur
FROM q
GROUP BY quartile
ORDER BY quartile;"""),
    (7, "H", """Pareto: how few customers make 80 % of the revenue? Sort the customers by revenue (highest first, then `customer_id`) and keep a running share. Count the customers up to and including the one where the running share first reaches 80 %.
Return one row: `customers_for_80_pct`, `customers_total`, `pct_of_customers`.""",
     """WITH per_customer AS (
    SELECT customer_id, sum(net_amount_eur) AS revenue
    FROM dwh.fact_sales
    WHERE is_revenue
    GROUP BY customer_id
), running AS (
    SELECT customer_id,
           sum(revenue) OVER (ORDER BY revenue DESC, customer_id) / sum(revenue) OVER () AS running_share,
           row_number() OVER (ORDER BY revenue DESC, customer_id) AS position
    FROM per_customer
)
SELECT min(position) AS customers_for_80_pct,
       (SELECT count(*) FROM per_customer) AS customers_total,
       round(100.0 * min(position) / (SELECT count(*) FROM per_customer), 2) AS pct_of_customers
FROM running
WHERE running_share >= 0.8;"""),
    (7, "H", """Lumpy customers: for customers with at least 5 orders that count as revenue, what share of their revenue comes from their single biggest order?
Return `customer_id`, `orders`, `biggest_order_eur`, `revenue_eur`, `biggest_share_pct`, top 10 by `biggest_share_pct`; on a tie, by `customer_id`.""",
     """WITH orders AS (
    SELECT customer_id, order_id, sum(net_amount_eur) AS order_eur
    FROM dwh.fact_sales
    WHERE is_revenue
    GROUP BY customer_id, order_id
)
SELECT customer_id,
       count(*)                AS orders,
       round(max(order_eur), 2) AS biggest_order_eur,
       round(sum(order_eur), 2) AS revenue_eur,
       round(100 * max(order_eur) / sum(order_eur), 2) AS biggest_share_pct
FROM orders
GROUP BY customer_id
HAVING count(*) >= 5
ORDER BY biggest_share_pct DESC, customer_id
LIMIT 10;"""),
    (7, "H", """Top 10 % of parts by pieces sold in 2025 (revenue lines). Compute PERCENT_RANK() over the pieces sold, lowest first, for all parts sold in 2025, and keep the parts with a percent rank of 0.9 or more.
Return `part_id`, `part_name`, `pieces`, `pct_rank` (3 decimals), most pieces first; on a tie, by `part_id`.""",
     """WITH sold AS (
    SELECT f.part_id, sum(f.quantity) AS pieces
    FROM dwh.fact_sales AS f
    WHERE f.is_revenue AND f.order_date_key >= 20250101
    GROUP BY f.part_id
), ranked AS (
    SELECT part_id, pieces, percent_rank() OVER (ORDER BY pieces) AS pct_rank
    FROM sold
)
SELECT r.part_id, p.part_name, r.pieces, round(r.pct_rank::numeric, 3) AS pct_rank
FROM ranked AS r
JOIN dwh.dim_part AS p ON p.part_id = r.part_id
WHERE r.pct_rank >= 0.9
ORDER BY r.pieces DESC, r.part_id;"""),

    # ------------------------------------------------------------ day 8
    (8, "L", """Monthly revenue of 2025 next to the month before, with LAG(). January 2025 must show December 2024 as the previous month.
Return `year_month`, `revenue_eur`, `previous_month_eur`, in time order.""",
     """WITH monthly AS (
    SELECT d.year_month, sum(f.net_amount_eur) AS revenue
    FROM dwh.fact_sales AS f
    JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
    WHERE f.is_revenue
    GROUP BY d.year_month
), with_previous AS (
    SELECT year_month, revenue, lag(revenue) OVER (ORDER BY year_month) AS previous
    FROM monthly
)
SELECT year_month, round(revenue, 2) AS revenue_eur, round(previous, 2) AS previous_month_eur
FROM with_previous
WHERE year_month LIKE '2025-%'
ORDER BY year_month;"""),
    (8, "L", """In which months of 2025 did revenue fall compared to the month before?
Return `year_month`, `revenue_eur`, `previous_month_eur`, `change_pct`, in time order.""",
     """WITH monthly AS (
    SELECT d.year_month, sum(f.net_amount_eur) AS revenue
    FROM dwh.fact_sales AS f
    JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
    WHERE f.is_revenue
    GROUP BY d.year_month
), with_previous AS (
    SELECT year_month, revenue, lag(revenue) OVER (ORDER BY year_month) AS previous
    FROM monthly
)
SELECT year_month, round(revenue, 2) AS revenue_eur, round(previous, 2) AS previous_month_eur,
       round(100 * (revenue - previous) / previous, 2) AS change_pct
FROM with_previous
WHERE year_month LIKE '2025-%' AND revenue < previous
ORDER BY year_month;"""),
    (8, "M", """Year on year: each month of 2025 against the same month of 2024.
Return `month` (1 to 12), `revenue_2024`, `revenue_2025`, `yoy_pct`, sorted by `month`.""",
     """WITH monthly AS (
    SELECT d.month,
           sum(f.net_amount_eur) FILTER (WHERE d.year = 2024) AS r2024,
           sum(f.net_amount_eur) FILTER (WHERE d.year = 2025) AS r2025
    FROM dwh.fact_sales AS f
    JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
    WHERE f.is_revenue
    GROUP BY d.month
)
SELECT month, round(r2024, 2) AS revenue_2024, round(r2025, 2) AS revenue_2025,
       round(100 * (r2025 - r2024) / r2024, 2) AS yoy_pct
FROM monthly
ORDER BY month;"""),
    (8, "M", """7-day moving average of the number of orders (any status) per day, for December 2025. Days without orders count as 0, and the first days of December also look back into November.
Return `full_date`, `orders`, `avg_7_days` (this day and the 6 days before), sorted by `full_date`.""",
     """WITH daily AS (
    SELECT d.full_date, count(DISTINCT f.order_id) AS orders
    FROM dwh.dim_date AS d
    LEFT JOIN dwh.fact_sales AS f ON f.order_date_key = d.date_key
    WHERE d.full_date BETWEEN '2025-11-25' AND '2025-12-31'
    GROUP BY d.full_date
), averaged AS (
    SELECT full_date, orders,
           avg(orders) OVER (ORDER BY full_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS avg_7
    FROM daily
)
SELECT full_date, orders, round(avg_7, 2) AS avg_7_days
FROM averaged
WHERE full_date >= '2025-12-01'
ORDER BY full_date;"""),
    (8, "M", """How many days pass between two orders of the same customer? Use LAG() over each customer's orders (any status), measure the gap in days (with fractions), and average all gaps of all customers of a type together (not first per customer).
Return `customer_type`, `gaps` (number of gaps measured), `avg_gap_days`, sorted by `customer_type`.""",
     """WITH orders AS (
    SELECT DISTINCT f.customer_id, f.order_id, f.ordered_at, c.customer_type
    FROM dwh.fact_sales   AS f
    JOIN dwh.dim_customer AS c ON c.customer_id = f.customer_id
), gaps AS (
    SELECT customer_type,
           extract(epoch FROM ordered_at - lag(ordered_at) OVER (PARTITION BY customer_id ORDER BY ordered_at, order_id))
           / 86400 AS gap_days
    FROM orders
)
SELECT customer_type, count(gap_days) AS gaps, round(avg(gap_days), 2) AS avg_gap_days
FROM gaps
GROUP BY customer_type
ORDER BY customer_type;"""),
    (8, "M", """Quick second orders: of the customers who ordered at least twice (any status), how many placed their second order within 30 days of their first (second `ordered_at` - first `ordered_at` <= 30 days)?
Return one row: `customers_with_2_orders`, `second_within_30_days`, `pct`.""",
     """WITH numbered AS (
    SELECT customer_id, ordered_at,
           row_number() OVER (PARTITION BY customer_id ORDER BY ordered_at, order_id) AS n
    FROM (SELECT DISTINCT customer_id, order_id, ordered_at FROM dwh.fact_sales) AS o
), first_two AS (
    SELECT customer_id,
           max(ordered_at) FILTER (WHERE n = 2) - max(ordered_at) FILTER (WHERE n = 1) AS gap
    FROM numbered
    WHERE n <= 2
    GROUP BY customer_id
    HAVING count(*) = 2
)
SELECT count(*) AS customers_with_2_orders,
       count(*) FILTER (WHERE gap <= interval '30 days') AS second_within_30_days,
       round(100.0 * count(*) FILTER (WHERE gap <= interval '30 days') / count(*), 2) AS pct
FROM first_two;"""),
    (8, "H", """Gaps and islands: find the 3 longest streaks of days in a row with at least one order (any status).
Return `streak_start`, `streak_end`, `days`, longest first; on a tie, earlier start first.""",
     """WITH order_days AS (
    SELECT DISTINCT d.full_date
    FROM dwh.fact_sales AS f
    JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
), islands AS (
    SELECT full_date,
           full_date - (row_number() OVER (ORDER BY full_date))::integer AS island
    FROM order_days
)
SELECT min(full_date) AS streak_start, max(full_date) AS streak_end, count(*) AS days
FROM islands
GROUP BY island
ORDER BY days DESC, streak_start
LIMIT 3;"""),
    (8, "H", """Quarter on quarter: revenue per category group in Q3 and Q4 of 2025, and the change.
Return `category_group`, `q3_eur`, `q4_eur`, `change_pct`, highest change first.""",
     """WITH q AS (
    SELECT p.category_group,
           sum(f.net_amount_eur) FILTER (WHERE d.quarter = 3) AS q3,
           sum(f.net_amount_eur) FILTER (WHERE d.quarter = 4) AS q4
    FROM dwh.fact_sales AS f
    JOIN dwh.dim_part   AS p ON p.part_id = f.part_id
    JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
    WHERE f.is_revenue AND d.year = 2025
    GROUP BY p.category_group
)
SELECT category_group, round(q3, 2) AS q3_eur, round(q4, 2) AS q4_eur,
       round(100 * (q4 - q3) / q3, 2) AS change_pct
FROM q
ORDER BY change_pct DESC, category_group;"""),
    (8, "H", """On which day of 2025 did the running revenue of 2025 pass the revenue of the whole year 2024?
Return one row: `passed_on` (the first day where the 2025 running total is greater than or equal to the 2024 total), `revenue_2024_eur`, `running_2025_eur` (the running total on that day).""",
     """WITH daily AS (
    SELECT d.full_date, sum(f.net_amount_eur) AS revenue
    FROM dwh.fact_sales AS f
    JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
    WHERE f.is_revenue AND d.year = 2025
    GROUP BY d.full_date
), running AS (
    SELECT full_date, sum(revenue) OVER (ORDER BY full_date) AS running_total
    FROM daily
), total_2024 AS (
    SELECT sum(net_amount_eur) AS revenue
    FROM dwh.fact_sales
    WHERE is_revenue AND order_date_key BETWEEN 20240101 AND 20241231
)
SELECT r.full_date AS passed_on, round(t.revenue, 2) AS revenue_2024_eur, round(r.running_total, 2) AS running_2025_eur
FROM running AS r, total_2024 AS t
WHERE r.running_total >= t.revenue
ORDER BY r.full_date
LIMIT 1;"""),
    (8, "H", """Comebacks: with LEAD(), find orders after which the same customer did not order again for more than 180 days, but did order later. How many such comebacks are there, and from how many customers? Use all orders, any status.
Return one row: `comebacks`, `customers`.""",
     """WITH orders AS (
    SELECT DISTINCT customer_id, order_id, ordered_at FROM dwh.fact_sales
), with_next AS (
    SELECT customer_id, ordered_at,
           lead(ordered_at) OVER (PARTITION BY customer_id ORDER BY ordered_at, order_id) AS next_at
    FROM orders
)
SELECT count(*) AS comebacks, count(DISTINCT customer_id) AS customers
FROM with_next
WHERE next_at - ordered_at > interval '180 days';"""),

    # ------------------------------------------------------------ day 9
    (9, "L", """When did the customers open their accounts? Count customers per year of `customer_since`.
Return `year`, `customers`, sorted by `year`.""",
     """SELECT extract(year FROM customer_since)::integer AS year, count(*) AS customers
FROM dwh.dim_customer
GROUP BY 1
ORDER BY 1;"""),
    (9, "L", """Active customers: how many different customers ordered (any status) in each quarter?
Return `year`, `quarter`, `active_customers`, in time order.""",
     """SELECT d.year, d.quarter, count(DISTINCT f.customer_id) AS active_customers
FROM dwh.fact_sales AS f
JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
GROUP BY d.year, d.quarter
ORDER BY d.year, d.quarter;"""),
    (9, "M", """Cohorts: new customers (`customer_since` on or after 2024-01-01) per month of their first order.
Return `first_order_month` (YYYY-MM) and `new_customers`, in time order.""",
     """SELECT to_char(first_order_date, 'YYYY-MM') AS first_order_month, count(*) AS new_customers
FROM dwh.dim_customer
WHERE customer_since >= '2024-01-01'
GROUP BY 1
ORDER BY 1;"""),
    (9, "H", """Retention: group the new customers (`customer_since` on or after 2024-01-01) by the quarter of their first order. For each group, which share ordered again (any status) 1, 2, 3 and 4 quarters later? A quarter after 2025 Q4 has no data: show it as empty (NULL).
Return `cohort` (like 2024-Q1), `customers`, `q1_pct`, `q2_pct`, `q3_pct`, `q4_pct`, in time order.""",
     """WITH quarters AS (  -- each quarter as a number: 2024 Q1 = 0, 2024 Q2 = 1, ...
    SELECT DISTINCT f.customer_id, (d.year - 2024) * 4 + d.quarter - 1 AS q
    FROM dwh.fact_sales AS f
    JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
), cohort AS (
    SELECT customer_id,
           (extract(year FROM first_order_date)::integer - 2024) * 4 + extract(quarter FROM first_order_date)::integer - 1 AS q0
    FROM dwh.dim_customer
    WHERE customer_since >= '2024-01-01'
)
SELECT (2024 + c.q0 / 4) || '-Q' || (c.q0 % 4 + 1) AS cohort,
       count(DISTINCT c.customer_id) AS customers,
       CASE WHEN c.q0 + 1 <= 7 THEN round(100.0 * count(DISTINCT q.customer_id) FILTER (WHERE q.q = c.q0 + 1) / count(DISTINCT c.customer_id), 2) END AS q1_pct,
       CASE WHEN c.q0 + 2 <= 7 THEN round(100.0 * count(DISTINCT q.customer_id) FILTER (WHERE q.q = c.q0 + 2) / count(DISTINCT c.customer_id), 2) END AS q2_pct,
       CASE WHEN c.q0 + 3 <= 7 THEN round(100.0 * count(DISTINCT q.customer_id) FILTER (WHERE q.q = c.q0 + 3) / count(DISTINCT c.customer_id), 2) END AS q3_pct,
       CASE WHEN c.q0 + 4 <= 7 THEN round(100.0 * count(DISTINCT q.customer_id) FILTER (WHERE q.q = c.q0 + 4) / count(DISTINCT c.customer_id), 2) END AS q4_pct
FROM cohort AS c
LEFT JOIN quarters AS q ON q.customer_id = c.customer_id
GROUP BY c.q0
ORDER BY c.q0;"""),
    (9, "M", """Lost customers: customers whose last order (any status) was before 2025-07-01. How many are they, and how much revenue did they bring in 2024?
Return one row: `lost_customers`, `their_revenue_2024_eur`.""",
     """SELECT count(DISTINCT c.customer_id) AS lost_customers,
       round(sum(f.net_amount_eur) FILTER (WHERE f.is_revenue AND f.order_date_key BETWEEN 20240101 AND 20241231), 2)
           AS their_revenue_2024_eur
FROM dwh.dim_customer AS c
LEFT JOIN dwh.fact_sales AS f ON f.customer_id = c.customer_id
WHERE c.last_order_date < '2025-07-01';"""),
    (9, "H", """RFM segments on 2025-12-31, for customers with at least one revenue order. Use revenue orders only. R = date of the last order, F = number of orders, M = revenue. Score R and F from 1 to 5 with NTILE(5): R ordered by last order date ascending (5 = most recent), F ordered by number of orders ascending (5 = most orders); on ties order by `customer_id`. Segments: `champions` (R >= 4 and F >= 4), `at_risk` (R <= 2 and F >= 4), `new_or_promising` (R >= 4 and F <= 2), `others` (everyone else).
Return `segment`, `customers`, `revenue_eur`, sorted by `revenue_eur`, highest first.""",
     """WITH rfm AS (
    SELECT customer_id,
           max(order_date_key)      AS last_order,
           count(DISTINCT order_id) AS orders,
           sum(net_amount_eur)      AS revenue
    FROM dwh.fact_sales
    WHERE is_revenue
    GROUP BY customer_id
), scored AS (
    SELECT *,
           ntile(5) OVER (ORDER BY last_order, customer_id) AS r,
           ntile(5) OVER (ORDER BY orders, customer_id)     AS f
    FROM rfm
)
SELECT CASE WHEN r >= 4 AND f >= 4 THEN 'champions'
            WHEN r <= 2 AND f >= 4 THEN 'at_risk'
            WHEN r >= 4 AND f <= 2 THEN 'new_or_promising'
            ELSE 'others' END AS segment,
       count(*) AS customers,
       round(sum(revenue), 2) AS revenue_eur
FROM scored
GROUP BY 1
ORDER BY revenue_eur DESC;"""),
    (9, "M", """Price history of one part: the oil filter `FLT-OIL-0098`. Prices are in the customer's currency and change over time. Look at all its order lines.
Return `year`, `currency_code`, `lines`, `avg_unit_price`, `min_unit_price`, `max_unit_price`, sorted by `year`, then `currency_code`.""",
     """SELECT extract(year FROM f.ordered_at)::integer AS year, f.currency_code,
       count(*)                     AS lines,
       round(avg(f.unit_price), 2)  AS avg_unit_price,
       min(f.unit_price)            AS min_unit_price,
       max(f.unit_price)            AS max_unit_price
FROM dwh.fact_sales AS f
JOIN dwh.dim_part   AS p ON p.part_id = f.part_id
WHERE p.sku = 'FLT-OIL-0098'
GROUP BY 1, 2
ORDER BY 1, 2;"""),
    (9, "H", """Exchange rates move every month, and `fact_sales` keeps the rate of each order's month. For each currency other than EUR, find the month with the lowest and the month with the highest rate to the euro in 2024 and 2025. If a rate appears in two months, take the earlier month.
Return `currency_code`, `lowest_month` (YYYY-MM), `lowest_rate`, `highest_month`, `highest_rate`, `range_pct` ((highest - lowest) / lowest x 100), sorted by `currency_code`.""",
     """WITH monthly AS (
    SELECT DISTINCT f.currency_code, d.year_month, f.exchange_rate_to_eur AS rate
    FROM dwh.fact_sales AS f
    JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
    WHERE f.currency_code <> 'EUR'
), extremes AS (
    SELECT DISTINCT currency_code,
           first_value(year_month) OVER (PARTITION BY currency_code ORDER BY rate, year_month)      AS lowest_month,
           min(rate)               OVER (PARTITION BY currency_code)                               AS lowest_rate,
           first_value(year_month) OVER (PARTITION BY currency_code ORDER BY rate DESC, year_month) AS highest_month,
           max(rate)               OVER (PARTITION BY currency_code)                               AS highest_rate
    FROM monthly
)
SELECT currency_code, lowest_month, lowest_rate, highest_month, highest_rate,
       round(100 * (highest_rate - lowest_rate) / lowest_rate, 2) AS range_pct
FROM extremes
ORDER BY currency_code;"""),
    (9, "H", """Constant currency: how much of the 2025 revenue in euros comes from exchange rates? Convert each 2025 revenue line once with its own rate (that is `net_amount_eur`, summed) and once with the rate of its currency in January 2024 (`net_amount` x that rate, rounded to 2 decimals per line, like `net_amount_eur`, then summed).
Return one row: `revenue_2025_eur`, `at_jan_2024_rates_eur`, `fx_effect_eur` (the first minus the second).""",
     """WITH jan_2024 AS (
    SELECT DISTINCT currency_code, exchange_rate_to_eur AS rate
    FROM dwh.fact_sales
    WHERE order_date_key BETWEEN 20240101 AND 20240131
), revenue_2025 AS (
    SELECT round(sum(f.net_amount_eur), 2)         AS actual,
           sum(round(f.net_amount * j.rate, 2))     AS at_jan_2024
    FROM dwh.fact_sales AS f
    JOIN jan_2024       AS j ON j.currency_code = f.currency_code
    WHERE f.is_revenue AND f.order_date_key >= 20250101
)
SELECT actual AS revenue_2025_eur, at_jan_2024 AS at_jan_2024_rates_eur, actual - at_jan_2024 AS fx_effect_eur
FROM revenue_2025;"""),
    (9, "M", """Out of stock now: which parts have 0 pieces in the latest stock snapshot, and how many pieces per month did they sell on average in 2025 (revenue lines, 2025 total / 12)?
Return `part_id`, `part_name`, `avg_monthly_pieces_2025`, highest first; on a tie, by `part_id`.""",
     """WITH latest AS (
    SELECT part_id, quantity_on_hand
    FROM dwh.fact_stock_daily
    WHERE snapshot_date_key = (SELECT max(snapshot_date_key) FROM dwh.fact_stock_daily)
), sold_2025 AS (
    SELECT part_id, sum(quantity) AS pieces
    FROM dwh.fact_sales
    WHERE is_revenue AND order_date_key >= 20250101
    GROUP BY part_id
)
SELECT p.part_id, p.part_name, round(coalesce(s.pieces, 0) / 12.0, 2) AS avg_monthly_pieces_2025
FROM latest AS l
JOIN dwh.dim_part AS p ON p.part_id = l.part_id
LEFT JOIN sold_2025 AS s ON s.part_id = l.part_id
WHERE l.quantity_on_hand = 0
ORDER BY avg_monthly_pieces_2025 DESC, p.part_id;"""),

    # ------------------------------------------------------------ day 10
    (10, "M", """The 2025 dashboard in one row.
Return `revenue_eur` (revenue lines), `orders` (revenue orders), `customers` (with a revenue order), `avg_order_eur` (revenue / orders), `return_rate_pct` (returned orders / all orders of 2025 x 100), `online_share_pct` (online orders / all orders of 2025 x 100).""",
     """WITH y AS (SELECT * FROM dwh.fact_sales WHERE order_date_key BETWEEN 20250101 AND 20251231)
SELECT round(sum(net_amount_eur) FILTER (WHERE is_revenue), 2)          AS revenue_eur,
       count(DISTINCT order_id) FILTER (WHERE is_revenue)                AS orders,
       count(DISTINCT customer_id) FILTER (WHERE is_revenue)             AS customers,
       round(sum(net_amount_eur) FILTER (WHERE is_revenue)
             / count(DISTINCT order_id) FILTER (WHERE is_revenue), 2)    AS avg_order_eur,
       round(100.0 * count(DISTINCT order_id) FILTER (WHERE order_status = 'returned')
             / count(DISTINCT order_id), 2)                              AS return_rate_pct,
       round(100.0 * count(DISTINCT order_id) FILTER (WHERE channel = 'online')
             / count(DISTINCT order_id), 2)                              AS online_share_pct
FROM y;"""),
    (10, "H", """Reorder now: compare the latest stock snapshot with the demand of Q4 2025 (revenue lines from 2025-10-01 to 2025-12-31, 92 days). Days of cover = pieces in stock / average pieces sold per day. Show the parts that sold in Q4 and whose days of cover is below the supplier's lead time.
Return `part_id`, `part_name`, `quantity_on_hand`, `avg_daily_pieces` (3 decimals), `days_of_cover` (1 decimal), `supplier_lead_time_days`, lowest cover first; on a tie, by `part_id`.""",
     """WITH latest AS (
    SELECT part_id, quantity_on_hand
    FROM dwh.fact_stock_daily
    WHERE snapshot_date_key = (SELECT max(snapshot_date_key) FROM dwh.fact_stock_daily)
), demand AS (
    SELECT part_id, sum(quantity) / 92.0 AS per_day
    FROM dwh.fact_sales
    WHERE is_revenue AND order_date_key BETWEEN 20251001 AND 20251231
    GROUP BY part_id
)
SELECT p.part_id, p.part_name, l.quantity_on_hand,
       round(d.per_day, 3)                      AS avg_daily_pieces,
       round(l.quantity_on_hand / d.per_day, 1) AS days_of_cover,
       p.supplier_lead_time_days
FROM latest AS l
JOIN demand       AS d ON d.part_id = l.part_id
JOIN dwh.dim_part AS p ON p.part_id = l.part_id
WHERE l.quantity_on_hand / d.per_day < p.supplier_lead_time_days
ORDER BY days_of_cover, p.part_id;"""),
    (10, "H", """Market basket: which two parts are most often bought in the same order (revenue orders)?
Return `part_a`, `part_b` (the two `part_id`s, smaller first), `orders_together`, top 10, most first; on a tie, by `part_a`, `part_b`.""",
     """SELECT a.part_id AS part_a, b.part_id AS part_b, count(*) AS orders_together
FROM dwh.fact_sales AS a
JOIN dwh.fact_sales AS b ON b.order_id = a.order_id AND b.part_id > a.part_id
WHERE a.is_revenue
GROUP BY a.part_id, b.part_id
ORDER BY orders_together DESC, part_a, part_b
LIMIT 10;"""),
    (10, "H", """Launches: for parts added to the catalog in 2024 or 2025, the revenue of their first 90 days (order day from `added_to_catalog` up to and including `added_to_catalog` + 89 days). Parts added late in 2025 have fewer days of data, which is fine.
Return `part_id`, `part_name`, `added_to_catalog`, `revenue_first_90_days_eur`, top 10, highest first; on a tie, by `part_id`.""",
     """SELECT p.part_id, p.part_name, p.added_to_catalog,
       round(sum(f.net_amount_eur), 2) AS revenue_first_90_days_eur
FROM dwh.dim_part   AS p
JOIN dwh.fact_sales AS f ON f.part_id = p.part_id
JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
WHERE p.added_to_catalog >= '2024-01-01'
  AND f.is_revenue
  AND d.full_date BETWEEN p.added_to_catalog AND p.added_to_catalog + 89
GROUP BY p.part_id, p.part_name, p.added_to_catalog
ORDER BY revenue_first_90_days_eur DESC, p.part_id
LIMIT 10;"""),
    (10, "H", """Concentration: in each customer country, what share of the revenue comes from its 5 biggest customers?
Return `country_code`, `customers` (customers with revenue), `top5_revenue_eur`, `country_revenue_eur`, `top5_share_pct`, highest share first. On a tie between customers, the lower `customer_id` counts as bigger.""",
     """WITH per_customer AS (
    SELECT c.country_code, c.customer_id, sum(f.net_amount_eur) AS revenue,
           row_number() OVER (PARTITION BY c.country_code ORDER BY sum(f.net_amount_eur) DESC, c.customer_id) AS position
    FROM dwh.fact_sales   AS f
    JOIN dwh.dim_customer AS c ON c.customer_id = f.customer_id
    WHERE f.is_revenue
    GROUP BY c.country_code, c.customer_id
)
SELECT country_code,
       count(*) AS customers,
       round(sum(revenue) FILTER (WHERE position <= 5), 2) AS top5_revenue_eur,
       round(sum(revenue), 2) AS country_revenue_eur,
       round(100 * sum(revenue) FILTER (WHERE position <= 5) / sum(revenue), 2) AS top5_share_pct
FROM per_customer
GROUP BY country_code
ORDER BY top5_share_pct DESC;"""),
    (10, "H", """Seasonality index: for each category group, add up the revenue per calendar month (both years together). The index of a month = its revenue / the average of the 12 months. Which month has the highest index in each group?
Return `category_group`, `peak_month` (1 to 12), `peak_index` (2 decimals), sorted by the rounded `peak_index`, highest first; on a tie, by `category_group`. If two months of a group have the same index, take the earlier month.""",
     """WITH monthly AS (
    SELECT p.category_group, d.month, sum(f.net_amount_eur) AS revenue
    FROM dwh.fact_sales AS f
    JOIN dwh.dim_part   AS p ON p.part_id = f.part_id
    JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
    WHERE f.is_revenue
    GROUP BY p.category_group, d.month
), indexed AS (
    SELECT category_group, month,
           revenue / avg(revenue) OVER (PARTITION BY category_group) AS idx
    FROM monthly
)
SELECT category_group, peak_month, peak_index
FROM (SELECT DISTINCT ON (category_group) category_group, month AS peak_month, round(idx, 2) AS peak_index
      FROM indexed
      ORDER BY category_group, idx DESC, month) AS peaks
ORDER BY peak_index DESC, category_group;""",
     ),
    (10, "H", """Do the online promotions work? There is an extra discount on online orders in March and September. Compare promotion months (March and September) with the other months: the share of online orders (any status), and the average online order value in euros (revenue orders).
Return `period` (`promotion` or `other`), `online_share_pct`, `avg_online_order_eur`, sorted by `period`.""",
     """WITH orders AS (
    SELECT f.order_id, f.channel, bool_or(f.is_revenue) AS is_revenue, sum(f.net_amount_eur) AS order_eur,
           CASE WHEN d.month IN (3, 9) THEN 'promotion' ELSE 'other' END AS period
    FROM dwh.fact_sales AS f
    JOIN dwh.dim_date   AS d ON d.date_key = f.order_date_key
    GROUP BY f.order_id, f.channel, d.month
)
SELECT period,
       round(100.0 * count(*) FILTER (WHERE channel = 'online') / count(*), 2) AS online_share_pct,
       round(avg(order_eur) FILTER (WHERE channel = 'online' AND is_revenue), 2) AS avg_online_order_eur
FROM orders
GROUP BY period
ORDER BY period;"""),
    (10, "H", """Customers who send a lot back: customers with at least 20 orders (any status) and a return rate above 8 % of their orders.
Return `customer_id`, `customer_name`, `orders`, `returned_orders`, `return_rate_pct`, highest rate first; on a tie, by `customer_id`.""",
     """SELECT c.customer_id, c.customer_name,
       count(DISTINCT f.order_id) AS orders,
       count(DISTINCT f.order_id) FILTER (WHERE f.order_status = 'returned') AS returned_orders,
       round(100.0 * count(DISTINCT f.order_id) FILTER (WHERE f.order_status = 'returned')
             / count(DISTINCT f.order_id), 2) AS return_rate_pct
FROM dwh.fact_sales   AS f
JOIN dwh.dim_customer AS c ON c.customer_id = f.customer_id
GROUP BY c.customer_id, c.customer_name
HAVING count(DISTINCT f.order_id) >= 20
   AND 100.0 * count(DISTINCT f.order_id) FILTER (WHERE f.order_status = 'returned') / count(DISTINCT f.order_id) > 8
ORDER BY return_rate_pct DESC, c.customer_id;"""),
    (10, "H", """Where did the growth come from? Split the revenue change from 2024 to 2025 by customer country.
Return `country_code`, `revenue_2024`, `revenue_2025`, `change_eur`, `share_of_growth_pct` (this country's change / the total change x 100), highest `change_eur` first.""",
     """WITH y AS (
    SELECT c.country_code,
           sum(f.net_amount_eur) FILTER (WHERE f.order_date_key <  20250101) AS r2024,
           sum(f.net_amount_eur) FILTER (WHERE f.order_date_key >= 20250101) AS r2025
    FROM dwh.fact_sales   AS f
    JOIN dwh.dim_customer AS c ON c.customer_id = f.customer_id
    WHERE f.is_revenue
    GROUP BY c.country_code
)
SELECT country_code,
       round(r2024, 2) AS revenue_2024,
       round(r2025, 2) AS revenue_2025,
       round(r2025 - r2024, 2) AS change_eur,
       round(100 * (r2025 - r2024) / sum(r2025 - r2024) OVER (), 2) AS share_of_growth_pct
FROM y
ORDER BY change_eur DESC;"""),
    (10, "H", """Typical and large orders per customer type: the median and the 90th percentile of the order value (revenue orders, in euros). Use PERCENTILE_CONT.
Return `customer_type`, `orders`, `median_order_eur`, `p90_order_eur`, sorted by `customer_type`.""",
     """WITH orders AS (
    SELECT f.order_id, c.customer_type, sum(f.net_amount_eur) AS order_eur
    FROM dwh.fact_sales   AS f
    JOIN dwh.dim_customer AS c ON c.customer_id = f.customer_id
    WHERE f.is_revenue
    GROUP BY f.order_id, c.customer_type
)
SELECT customer_type,
       count(*) AS orders,
       round((percentile_cont(0.5) WITHIN GROUP (ORDER BY order_eur))::numeric, 2) AS median_order_eur,
       round((percentile_cont(0.9) WITHIN GROUP (ORDER BY order_eur))::numeric, 2) AS p90_order_eur
FROM orders
GROUP BY customer_type
ORDER BY customer_type;"""),
]

NOTES = {
    "3.8": "The vendors add up to far more than the total revenue: one part fits cars of several brands, "
           "so its revenue is counted once for each brand. With a many-to-many bridge, totals across the "
           "bridge are never additive.",
}

RULES = """## Rules of the game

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
"""


def cell(value) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, datetime.datetime):
        return value.astimezone(datetime.UTC).strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(value, float):
        return f"{value:.4f}".rstrip("0").rstrip(".")
    return str(value).replace("|", "\\|")


def table(columns, rows) -> list[str]:
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    return lines + ["| " + " | ".join(cell(v) for v in row) + " |" for row in rows]


def main(out: Path, json_path: Path | None) -> None:
    connection = psycopg2.connect()
    connection.set_session(readonly=True, autocommit=True)
    with connection.cursor() as cursor:
        cursor.execute("SET TIME ZONE 'UTC'")

    numbered = []
    count_per_day: dict[int, int] = {}
    # Within a day: low, then medium, then high.
    for day, level, question, sql in sorted(EXERCISES, key=lambda e: (e[0], "LMH".index(e[1]))):
        count_per_day[day] = count_per_day.get(day, 0) + 1
        numbered.append((f"{day}.{count_per_day[day]}", day, level, question, sql))
    assert len(numbered) == 100 and all(n == 10 for n in count_per_day.values()), count_per_day

    results = {}
    with connection.cursor() as cursor:
        for number, _, _, _, sql in numbered:
            cursor.execute(sql)
            results[number] = ([d[0] for d in cursor.description], cursor.fetchall())
    connection.close()

    challenge = [
        "# SQL challenge for data analysts",
        "",
        "Ten days, ten exercises a day, on the star schema `dwh`. Each day has a theme and goes from",
        "**low** to **high** difficulty. Day 1 starts with `SELECT *`; day 10 asks questions a manager would ask.",
        "",
        RULES,
    ]
    answers = [
        "# SQL challenge: expected results",
        "",
        "Compare the result of your query with the table of the exercise: the same number of rows (in the",
        "heading), the same order, and exactly the same values, rounded as the exercise says. Times are UTC.",
        "[The exercises](da-challenge.md) · [Reference queries](da-challenge-queries.md)",
        "",
    ]
    queries = [
        "# SQL challenge: reference queries",
        "",
        "One possible query per exercise. Yours may look different and still be right: what counts is",
        "the result. [The exercises](da-challenge.md) · [Expected results](da-challenge-answers.md)",
        "",
    ]
    for day_number, (title, topics) in enumerate(DAYS, start=1):
        heading = f"## Day {day_number}: {title}"
        challenge += [heading, "", f"*Practise: {topics}.*", ""]
        answers += [heading, ""]
        queries += [heading, ""]
        for number, day, level, question, sql in numbered:
            if day != day_number:
                continue
            first, *rest = question.split("\n")
            challenge += [f"### {number} ({LEVEL[level]})", "", first, ""] + [*rest, ""]
            columns, rows = results[number]
            answers += [f"### {number} · {len(rows)} row{'s' if len(rows) != 1 else ''}", ""] + table(columns, rows) + [""]
            if number in NOTES:
                answers += [f"*{NOTES[number]}*", ""]
            queries += [f"### {number}", "", first, "", "```sql", sql, "```", ""]

    (out / "da-challenge.md").write_text("\n".join(challenge), encoding="utf-8")
    (out / "da-challenge-answers.md").write_text("\n".join(answers), encoding="utf-8")
    (out / "da-challenge-queries.md").write_text("\n".join(queries), encoding="utf-8")
    print(f"Wrote the challenge, answers and queries to {out} (100 exercises).")

    if json_path:  # full results, for checking them against another solution
        def plain(value):
            if isinstance(value, (datetime.date, datetime.datetime)):
                return cell(value)
            if isinstance(value, decimal.Decimal):
                return str(value)
            return value
        json_path.write_text(json.dumps(
            {n: {"columns": c, "rows": [[plain(v) for v in r] for r in rows]} for n, (c, rows) in results.items()},
            indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "."), Path(sys.argv[2]) if len(sys.argv) > 2 else None)
