-- dwh: a star schema for reports, built from tdm (and ods for the stock history).
-- Two fact tables (sales, daily stock) and the dimensions around them.
-- Every run empties these tables and fills them again, in one transaction.
-- Views or tables you create on top of them are kept.

SET TIME ZONE 'UTC';  -- days are UTC days, whatever the server is set to

-- ---------------------------------------------------------------- tables

CREATE TABLE IF NOT EXISTS dwh.dim_date (
    date_key      integer PRIMARY KEY,
    full_date     date    NOT NULL UNIQUE,
    year          integer NOT NULL,
    quarter       integer NOT NULL,
    month         integer NOT NULL,
    month_name    text    NOT NULL,
    year_month    text    NOT NULL,
    iso_week      integer NOT NULL,
    day_of_month  integer NOT NULL,
    day_of_week   integer NOT NULL,
    day_name      text    NOT NULL,
    is_weekend    boolean NOT NULL
);
CREATE TABLE IF NOT EXISTS dwh.dim_currency (
    currency_code text PRIMARY KEY,
    currency_name text NOT NULL
);
CREATE TABLE IF NOT EXISTS dwh.dim_warehouse (
    warehouse_code text PRIMARY KEY,
    city           text,
    country_code   text,
    country_name   text
);
CREATE TABLE IF NOT EXISTS dwh.dim_customer (
    customer_id      integer PRIMARY KEY,
    customer_name    text NOT NULL,
    customer_type    text NOT NULL,
    city             text NOT NULL,
    country_code     text NOT NULL,
    country_name     text,
    customer_since   date NOT NULL,
    first_order_date date NOT NULL,
    last_order_date  date NOT NULL
);
CREATE TABLE IF NOT EXISTS dwh.dim_part (
    part_id                   integer PRIMARY KEY,
    sku                       text          NOT NULL,
    oem_number                text          NOT NULL,
    part_name                 text          NOT NULL,
    description               text,
    category_code             text          NOT NULL,
    category_name             text          NOT NULL,
    category_group            text          NOT NULL,
    manufacturer_name         text          NOT NULL,
    manufacturer_country_code text          NOT NULL,
    supplier_name             text          NOT NULL,
    supplier_lead_time_days   integer       NOT NULL,
    production_country_code   text          NOT NULL,
    production_country_name   text          NOT NULL,
    material                  text,
    condition                 text          NOT NULL,
    warranty_months           integer       NOT NULL,
    weight_kg                 numeric(10,3) NOT NULL,
    list_price                numeric(12,2) NOT NULL,
    list_currency_code        text          NOT NULL REFERENCES dwh.dim_currency,
    tags                      text          NOT NULL,
    fits_vehicle_count        integer       NOT NULL,
    added_to_catalog          date          NOT NULL
);
CREATE TABLE IF NOT EXISTS dwh.dim_vehicle (
    vehicle_id         integer PRIMARY KEY,
    vendor             text    NOT NULL,
    model              text    NOT NULL,
    year_of_production integer NOT NULL,
    body_type          text    NOT NULL,
    engine_code        text    NOT NULL,
    fuel_type          text    NOT NULL,
    displacement_l     numeric(4,1),
    power_hp           integer NOT NULL
);
CREATE TABLE IF NOT EXISTS dwh.bridge_part_vehicle (
    part_id    integer NOT NULL REFERENCES dwh.dim_part,
    vehicle_id integer NOT NULL REFERENCES dwh.dim_vehicle,
    PRIMARY KEY (part_id, vehicle_id)
);
CREATE TABLE IF NOT EXISTS dwh.fact_sales (
    order_id             integer       NOT NULL,
    line_number          integer       NOT NULL,
    order_number         text          NOT NULL,
    order_date_key       integer       NOT NULL REFERENCES dwh.dim_date,
    ordered_at           timestamptz   NOT NULL,
    customer_id          integer       NOT NULL REFERENCES dwh.dim_customer,
    part_id              integer       NOT NULL REFERENCES dwh.dim_part,
    warehouse_code       text          NOT NULL REFERENCES dwh.dim_warehouse,
    currency_code        text          NOT NULL REFERENCES dwh.dim_currency,
    channel              text          NOT NULL,
    order_status         text          NOT NULL,
    is_revenue           boolean       NOT NULL,
    quantity             integer       NOT NULL,
    unit_price           numeric(12,2) NOT NULL,
    discount_pct         numeric(5,2)  NOT NULL,
    net_amount           numeric(14,2) NOT NULL,
    exchange_rate_to_eur numeric(12,6) NOT NULL,
    net_amount_eur       numeric(14,2) NOT NULL,
    PRIMARY KEY (order_id, line_number)
);
CREATE TABLE IF NOT EXISTS dwh.fact_stock_daily (
    snapshot_date_key integer       NOT NULL REFERENCES dwh.dim_date,
    part_id           integer       NOT NULL REFERENCES dwh.dim_part,
    warehouse_code    text          NOT NULL REFERENCES dwh.dim_warehouse,
    currency_code     text          NOT NULL REFERENCES dwh.dim_currency,
    quantity_on_hand  integer       NOT NULL,
    unit_price        numeric(12,2) NOT NULL,
    stock_value       numeric(14,2) NOT NULL,
    PRIMARY KEY (snapshot_date_key, part_id)
);

-- ---------------------------------------------------------------- fill

TRUNCATE dwh.fact_sales, dwh.fact_stock_daily, dwh.bridge_part_vehicle,
         dwh.dim_part, dwh.dim_vehicle, dwh.dim_customer, dwh.dim_warehouse,
         dwh.dim_currency, dwh.dim_date;

-- Country names for the countries of customers and warehouses, which the
-- catalog does not always name.
CREATE OR REPLACE TEMP VIEW country_name AS
SELECT country_code, name FROM tdm.country
UNION ALL
SELECT * FROM (VALUES ('GB', 'United Kingdom'), ('NL', 'Netherlands'), ('DE', 'Germany'),
                      ('PL', 'Poland'), ('US', 'United States')) AS extra (country_code, name)
WHERE country_code NOT IN (SELECT country_code FROM tdm.country);

-- The catalog of each day: the last load of that day.
CREATE OR REPLACE TEMP VIEW stock_snapshot AS
SELECT DISTINCT ON (l.started_at::date, a.part_id)
       l.started_at::date AS snapshot_date, a.part_id, a.payload AS p
FROM ods.api_parts AS a
JOIN ods.etl_load  AS l ON l.load_id = a.load_id
ORDER BY l.started_at::date, a.part_id, a.load_id DESC;

-- Whole years, from the first order to the end of the year of the latest date.
INSERT INTO dwh.dim_date
SELECT to_char(d, 'YYYYMMDD')::integer, d::date, extract(year FROM d), extract(quarter FROM d),
       extract(month FROM d), trim(to_char(d, 'Month')), to_char(d, 'YYYY-MM'), extract(week FROM d),
       extract(day FROM d), extract(isodow FROM d), trim(to_char(d, 'Day')), extract(isodow FROM d) >= 6
FROM generate_series(
    (SELECT date_trunc('year', min(ordered_at)) FROM tdm.sales_order),
    date_trunc('year', greatest(current_date, (SELECT max(ordered_at) FROM tdm.sales_order))) + interval '1 year - 1 day',
    interval '1 day'
) AS d;

INSERT INTO dwh.dim_currency (currency_code, currency_name)
SELECT currency_code, name FROM tdm.currency;
INSERT INTO dwh.dim_currency (currency_code, currency_name)
SELECT DISTINCT p->'currency'->>'code', p->'currency'->>'name' FROM stock_snapshot
ON CONFLICT (currency_code) DO NOTHING;

INSERT INTO dwh.dim_warehouse (warehouse_code, city, country_code, country_name)
SELECT w.warehouse_code, w.city, w.country_code, c.name
FROM tdm.warehouse AS w LEFT JOIN country_name AS c ON c.country_code = w.country_code;
INSERT INTO dwh.dim_warehouse (warehouse_code, city, country_code)
SELECT DISTINCT p->'warehouse'->>'code', p->'warehouse'->>'city', p->'warehouse'->>'country_code' FROM stock_snapshot
ON CONFLICT (warehouse_code) DO NOTHING;

INSERT INTO dwh.dim_customer
SELECT cu.customer_id, cu.name, cu.customer_type, cu.city, cu.country_code, c.name, cu.customer_since,
       o.first_order, o.last_order
FROM tdm.customer AS cu
LEFT JOIN country_name AS c ON c.country_code = cu.country_code
JOIN (SELECT customer_id, min(ordered_at)::date AS first_order, max(ordered_at)::date AS last_order
      FROM tdm.sales_order GROUP BY customer_id) AS o ON o.customer_id = cu.customer_id;

INSERT INTO dwh.dim_part
SELECT p.part_id, p.sku, p.oem_number, p.name, p.description, p.category_code, cat.name, g.name,
       m.name, m.country_code, s.name, s.lead_time_days, p.country_code, co.name, mat.name, p.condition,
       p.warranty_months, p.weight_kg, p.price, p.currency_code,
       coalesce((SELECT string_agg(t.name, ', ' ORDER BY t.name)
                 FROM tdm.part_tag AS pt JOIN tdm.tag AS t ON t.tag_id = pt.tag_id WHERE pt.part_id = p.part_id), ''),
       (SELECT count(*) FROM tdm.part_vehicle AS pv WHERE pv.part_id = p.part_id),
       p.created_at::date
FROM tdm.part AS p
JOIN tdm.category       AS cat ON cat.category_code = p.category_code
JOIN tdm.category_group AS g   ON g.category_group_id = cat.category_group_id
JOIN tdm.manufacturer   AS m   ON m.manufacturer_id = p.manufacturer_id
JOIN tdm.supplier       AS s   ON s.supplier_id = p.supplier_id
JOIN tdm.country        AS co  ON co.country_code = p.country_code
LEFT JOIN tdm.material  AS mat ON mat.material_id = p.material_id;

INSERT INTO dwh.dim_vehicle
SELECT v.vehicle_id, ve.name, m.name, v.year_of_production, v.body_type, v.engine_code,
       e.fuel_type, e.displacement_l, e.power_hp
FROM tdm.vehicle AS v
JOIN tdm.vehicle_model AS m  ON m.vehicle_model_id = v.vehicle_model_id
JOIN tdm.vendor        AS ve ON ve.vendor_id = m.vendor_id
JOIN tdm.engine        AS e  ON e.engine_code = v.engine_code;

INSERT INTO dwh.bridge_part_vehicle SELECT part_id, vehicle_id FROM tdm.part_vehicle;

INSERT INTO dwh.fact_sales
SELECT l.order_id, l.line_number, o.order_number, to_char(o.ordered_at, 'YYYYMMDD')::integer, o.ordered_at,
       o.customer_id, l.part_id, l.warehouse_code, o.currency_code, o.channel, o.status, o.status = 'completed',
       l.quantity, l.unit_price, l.discount_pct, l.line_amount, o.exchange_rate_to_eur,
       round(l.line_amount * o.exchange_rate_to_eur, 2)
FROM tdm.sales_order_line AS l
JOIN tdm.sales_order      AS o ON o.order_id = l.order_id;

INSERT INTO dwh.fact_stock_daily
SELECT to_char(snapshot_date, 'YYYYMMDD')::integer, part_id, p->'warehouse'->>'code', p->'currency'->>'code',
       (p->>'quantity_on_hand')::integer, (p->>'price')::numeric,
       round((p->>'quantity_on_hand')::integer * (p->>'price')::numeric, 2)
FROM stock_snapshot;

-- ---------------------------------------------------------------- descriptions
-- Shown in docs/dwh-erd.md (make erd) and in most SQL tools.

COMMENT ON TABLE dwh.dim_date IS 'One row per calendar day, whole years from the first order to the end of the current year. Mark it as the date table in Power BI.';
COMMENT ON COLUMN dwh.dim_date.date_key IS 'The day as a number, YYYYMMDD, for example 20250317.';
COMMENT ON COLUMN dwh.dim_date.full_date IS 'The day as a date.';
COMMENT ON COLUMN dwh.dim_date.year IS 'Year, for example 2025.';
COMMENT ON COLUMN dwh.dim_date.quarter IS 'Quarter of the year, 1 to 4.';
COMMENT ON COLUMN dwh.dim_date.month IS 'Month, 1 to 12.';
COMMENT ON COLUMN dwh.dim_date.month_name IS 'Month in words, for example March.';
COMMENT ON COLUMN dwh.dim_date.year_month IS 'Year and month as text, YYYY-MM, sorts correctly.';
COMMENT ON COLUMN dwh.dim_date.iso_week IS 'Week number by ISO 8601 (weeks start on Monday).';
COMMENT ON COLUMN dwh.dim_date.day_of_month IS 'Day of the month, 1 to 31.';
COMMENT ON COLUMN dwh.dim_date.day_of_week IS 'Day of the week, 1 = Monday to 7 = Sunday.';
COMMENT ON COLUMN dwh.dim_date.day_name IS 'Day of the week in words, for example Monday.';
COMMENT ON COLUMN dwh.dim_date.is_weekend IS 'True on Saturday and Sunday.';

COMMENT ON TABLE dwh.dim_currency IS 'One row per currency.';
COMMENT ON COLUMN dwh.dim_currency.currency_code IS 'Currency code, for example EUR.';
COMMENT ON COLUMN dwh.dim_currency.currency_name IS 'Currency name, for example Euro.';

COMMENT ON TABLE dwh.dim_warehouse IS 'One row per warehouse that ships parts.';
COMMENT ON COLUMN dwh.dim_warehouse.warehouse_code IS 'Warehouse code, for example BER-01.';
COMMENT ON COLUMN dwh.dim_warehouse.city IS 'City of the warehouse.';
COMMENT ON COLUMN dwh.dim_warehouse.country_code IS 'Country of the warehouse, 2 letters.';
COMMENT ON COLUMN dwh.dim_warehouse.country_name IS 'Country of the warehouse in words.';

COMMENT ON TABLE dwh.dim_customer IS 'One row per customer who ordered at least once.';
COMMENT ON COLUMN dwh.dim_customer.customer_id IS 'Unique number of the customer.';
COMMENT ON COLUMN dwh.dim_customer.customer_name IS 'Company name.';
COMMENT ON COLUMN dwh.dim_customer.customer_type IS 'workshop (repair shop), retail (sells parts on) or fleet (company with many vehicles).';
COMMENT ON COLUMN dwh.dim_customer.city IS 'City of the customer.';
COMMENT ON COLUMN dwh.dim_customer.country_code IS 'Country of the customer, 2 letters.';
COMMENT ON COLUMN dwh.dim_customer.country_name IS 'Country of the customer in words.';
COMMENT ON COLUMN dwh.dim_customer.customer_since IS 'Day the customer opened their account. Can be before the first order.';
COMMENT ON COLUMN dwh.dim_customer.first_order_date IS 'Day of the first order. Use it for cohorts.';
COMMENT ON COLUMN dwh.dim_customer.last_order_date IS 'Day of the latest order. Long ago means the customer may be lost.';

COMMENT ON TABLE dwh.dim_part IS 'One row per part in the catalog, as it is today, with category, manufacturer and supplier written out.';
COMMENT ON COLUMN dwh.dim_part.part_id IS 'Unique number of the part.';
COMMENT ON COLUMN dwh.dim_part.sku IS 'Stock keeping unit: the seller''s own code.';
COMMENT ON COLUMN dwh.dim_part.oem_number IS 'Part number used by the car maker.';
COMMENT ON COLUMN dwh.dim_part.part_name IS 'Name of the part.';
COMMENT ON COLUMN dwh.dim_part.description IS 'Free text. Can be empty.';
COMMENT ON COLUMN dwh.dim_part.category_code IS 'Short category code, for example BRK-PAD.';
COMMENT ON COLUMN dwh.dim_part.category_name IS 'Category, for example Brake Pads.';
COMMENT ON COLUMN dwh.dim_part.category_group IS 'Broader category, for example Brakes.';
COMMENT ON COLUMN dwh.dim_part.manufacturer_name IS 'Company that makes the part.';
COMMENT ON COLUMN dwh.dim_part.manufacturer_country_code IS 'Home country of the manufacturer, 2 letters.';
COMMENT ON COLUMN dwh.dim_part.supplier_name IS 'Company that delivers the part.';
COMMENT ON COLUMN dwh.dim_part.supplier_lead_time_days IS 'Days between ordering from the supplier and delivery.';
COMMENT ON COLUMN dwh.dim_part.production_country_code IS 'Country where the part is made, 2 letters.';
COMMENT ON COLUMN dwh.dim_part.production_country_name IS 'Country where the part is made, in words.';
COMMENT ON COLUMN dwh.dim_part.material IS 'Main material. Can be empty.';
COMMENT ON COLUMN dwh.dim_part.condition IS 'new, remanufactured or used.';
COMMENT ON COLUMN dwh.dim_part.warranty_months IS 'Warranty in months.';
COMMENT ON COLUMN dwh.dim_part.weight_kg IS 'Weight in kilograms.';
COMMENT ON COLUMN dwh.dim_part.list_price IS 'Price of one piece in the catalog today, in list_currency_code. Sales use their own prices.';
COMMENT ON COLUMN dwh.dim_part.list_currency_code IS 'Currency of list_price.';
COMMENT ON COLUMN dwh.dim_part.tags IS 'Free labels, separated by commas.';
COMMENT ON COLUMN dwh.dim_part.fits_vehicle_count IS 'How many vehicles in dim_vehicle the part fits.';
COMMENT ON COLUMN dwh.dim_part.added_to_catalog IS 'Day the part was added to the catalog. It cannot sell before.';

COMMENT ON TABLE dwh.dim_vehicle IS 'One row per vehicle (brand, model, year, body and engine) that at least one part fits.';
COMMENT ON COLUMN dwh.dim_vehicle.vehicle_id IS 'Unique number of the vehicle.';
COMMENT ON COLUMN dwh.dim_vehicle.vendor IS 'Car brand, for example Volkswagen.';
COMMENT ON COLUMN dwh.dim_vehicle.model IS 'Car model, for example Golf.';
COMMENT ON COLUMN dwh.dim_vehicle.year_of_production IS 'Year the car was made.';
COMMENT ON COLUMN dwh.dim_vehicle.body_type IS 'Body style, for example hatchback.';
COMMENT ON COLUMN dwh.dim_vehicle.engine_code IS 'Engine code of the car maker.';
COMMENT ON COLUMN dwh.dim_vehicle.fuel_type IS 'petrol, diesel, hybrid or electric.';
COMMENT ON COLUMN dwh.dim_vehicle.displacement_l IS 'Engine size in litres. Empty for electric cars.';
COMMENT ON COLUMN dwh.dim_vehicle.power_hp IS 'Engine power in horsepower.';

COMMENT ON TABLE dwh.bridge_part_vehicle IS 'Which part fits which vehicle: one row per pair. Many to many: one part fits many vehicles and one vehicle takes many parts.';
COMMENT ON COLUMN dwh.bridge_part_vehicle.part_id IS 'The part.';
COMMENT ON COLUMN dwh.bridge_part_vehicle.vehicle_id IS 'A vehicle the part fits.';

COMMENT ON TABLE dwh.fact_sales IS 'One row per order line: one part in one order. Orders of 2024 and 2025. Use is_revenue = true for revenue.';
COMMENT ON COLUMN dwh.fact_sales.order_id IS 'The order. Orders are numbered by time.';
COMMENT ON COLUMN dwh.fact_sales.line_number IS 'Position of the line in the order, starting at 1.';
COMMENT ON COLUMN dwh.fact_sales.order_number IS 'Order number as printed on the invoice, for example SO-2024-000001.';
COMMENT ON COLUMN dwh.fact_sales.order_date_key IS 'Day of the order (UTC), YYYYMMDD. Points to dim_date.';
COMMENT ON COLUMN dwh.fact_sales.ordered_at IS 'Exact time of the order (UTC).';
COMMENT ON COLUMN dwh.fact_sales.customer_id IS 'Who ordered. Points to dim_customer.';
COMMENT ON COLUMN dwh.fact_sales.part_id IS 'What was ordered. Points to dim_part.';
COMMENT ON COLUMN dwh.fact_sales.warehouse_code IS 'Warehouse the part was sent from. Points to dim_warehouse.';
COMMENT ON COLUMN dwh.fact_sales.currency_code IS 'Currency of unit_price and net_amount: the customer''s local currency.';
COMMENT ON COLUMN dwh.fact_sales.channel IS 'How the customer ordered: online, phone or counter.';
COMMENT ON COLUMN dwh.fact_sales.order_status IS 'completed, cancelled (stopped before delivery) or returned (sent back and refunded).';
COMMENT ON COLUMN dwh.fact_sales.is_revenue IS 'True for completed orders: the ones that count as revenue.';
COMMENT ON COLUMN dwh.fact_sales.quantity IS 'Pieces ordered.';
COMMENT ON COLUMN dwh.fact_sales.unit_price IS 'Price of one piece before discount, in currency_code.';
COMMENT ON COLUMN dwh.fact_sales.discount_pct IS 'Discount in percent, for example 8.00.';
COMMENT ON COLUMN dwh.fact_sales.net_amount IS 'What the line costs after discount, in currency_code.';
COMMENT ON COLUMN dwh.fact_sales.exchange_rate_to_eur IS 'Value of 1 unit of currency_code in euros, in the month of the order.';
COMMENT ON COLUMN dwh.fact_sales.net_amount_eur IS 'net_amount in euros. Use this to add up sales of different countries.';

COMMENT ON TABLE dwh.fact_stock_daily IS 'One row per part per day on which make etl ran: the stock at that moment. Grows by one day each day you run it.';
COMMENT ON COLUMN dwh.fact_stock_daily.snapshot_date_key IS 'Day of the snapshot, YYYYMMDD. Points to dim_date.';
COMMENT ON COLUMN dwh.fact_stock_daily.part_id IS 'The part. Points to dim_part.';
COMMENT ON COLUMN dwh.fact_stock_daily.warehouse_code IS 'Warehouse that holds the stock. Points to dim_warehouse.';
COMMENT ON COLUMN dwh.fact_stock_daily.currency_code IS 'Currency of unit_price and stock_value.';
COMMENT ON COLUMN dwh.fact_stock_daily.quantity_on_hand IS 'Pieces in stock.';
COMMENT ON COLUMN dwh.fact_stock_daily.unit_price IS 'Catalog price of one piece on that day.';
COMMENT ON COLUMN dwh.fact_stock_daily.stock_value IS 'quantity_on_hand x unit_price, in currency_code.';
