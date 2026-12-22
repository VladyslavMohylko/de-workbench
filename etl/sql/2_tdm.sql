-- tdm: the raw JSON cleaned and split into small tables, each fact stored once.
-- The design is the one suggested in the README (17 tables for the catalog),
-- plus customer, sales_order and sales_order_line for the orders.
--
-- Every run empties these tables and fills them again from ods, in one
-- transaction. Ids are given in alphabetical order, so they stay the same
-- from run to run as long as the data does not change.

SET TIME ZONE 'UTC';

-- The latest load of the catalog, and the orders.
CREATE OR REPLACE TEMP VIEW latest_part AS
SELECT a.part_id, a.payload AS p, (a.payload->>'updated_at')::timestamptz AS updated_at
FROM ods.api_parts AS a
WHERE a.load_id = (SELECT max(load_id) FROM ods.api_parts);

CREATE OR REPLACE TEMP VIEW api_order AS
SELECT order_id, payload AS o FROM ods.api_orders;

-- ---------------------------------------------------------------- tables

CREATE TABLE IF NOT EXISTS tdm.country (
    country_code text PRIMARY KEY,
    name         text NOT NULL,
    region       text NOT NULL
);
CREATE TABLE IF NOT EXISTS tdm.currency (
    currency_code text PRIMARY KEY,
    name          text NOT NULL
);
CREATE TABLE IF NOT EXISTS tdm.category_group (
    category_group_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name              text NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS tdm.manufacturer (
    manufacturer_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name            text NOT NULL UNIQUE,
    country_code    text NOT NULL,
    website         text NOT NULL
);
CREATE TABLE IF NOT EXISTS tdm.supplier (
    supplier_id    integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name           text    NOT NULL UNIQUE,
    contact_email  text    NOT NULL,
    lead_time_days integer NOT NULL
);
-- city and country are empty for a warehouse that only appears in old orders.
CREATE TABLE IF NOT EXISTS tdm.warehouse (
    warehouse_code text PRIMARY KEY,
    city           text,
    country_code   text
);
CREATE TABLE IF NOT EXISTS tdm.material (
    material_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name        text NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS tdm.tag (
    tag_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name   text NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS tdm.vendor (
    vendor_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name      text NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS tdm.engine (
    engine_code    text PRIMARY KEY,
    fuel_type      text    NOT NULL,
    displacement_l numeric(4,1),
    power_hp       integer NOT NULL
);
CREATE TABLE IF NOT EXISTS tdm.category (
    category_code     text PRIMARY KEY,
    name              text    NOT NULL,
    category_group_id integer NOT NULL REFERENCES tdm.category_group
);
CREATE TABLE IF NOT EXISTS tdm.vehicle_model (
    vehicle_model_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    vendor_id        integer NOT NULL REFERENCES tdm.vendor,
    name             text    NOT NULL,
    UNIQUE (vendor_id, name)
);
CREATE TABLE IF NOT EXISTS tdm.vehicle (
    vehicle_id         integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    vehicle_model_id   integer NOT NULL REFERENCES tdm.vehicle_model,
    year_of_production integer NOT NULL,
    body_type          text    NOT NULL,
    engine_code        text    NOT NULL REFERENCES tdm.engine,
    UNIQUE (vehicle_model_id, year_of_production, body_type, engine_code)
);
CREATE TABLE IF NOT EXISTS tdm.part (
    part_id         integer PRIMARY KEY,
    sku             text          NOT NULL,
    oem_number      text          NOT NULL,
    name            text          NOT NULL,
    description     text,
    category_code   text          NOT NULL REFERENCES tdm.category,
    manufacturer_id integer       NOT NULL REFERENCES tdm.manufacturer,
    supplier_id     integer       NOT NULL REFERENCES tdm.supplier,
    country_code    text          NOT NULL REFERENCES tdm.country,
    material_id     integer       REFERENCES tdm.material,
    price           numeric(12,2) NOT NULL,
    currency_code   text          NOT NULL REFERENCES tdm.currency,
    weight_kg       numeric(10,3) NOT NULL,
    length_mm       integer       NOT NULL,
    width_mm        integer       NOT NULL,
    height_mm       integer       NOT NULL,
    condition       text          NOT NULL,
    warranty_months integer       NOT NULL,
    created_at      timestamptz   NOT NULL,
    updated_at      timestamptz   NOT NULL
);
CREATE TABLE IF NOT EXISTS tdm.stock (
    part_id          integer PRIMARY KEY REFERENCES tdm.part,
    warehouse_code   text    NOT NULL REFERENCES tdm.warehouse,
    quantity_on_hand integer NOT NULL
);
CREATE TABLE IF NOT EXISTS tdm.part_tag (
    part_id integer NOT NULL REFERENCES tdm.part,
    tag_id  integer NOT NULL REFERENCES tdm.tag,
    PRIMARY KEY (part_id, tag_id)
);
CREATE TABLE IF NOT EXISTS tdm.part_vehicle (
    part_id    integer NOT NULL REFERENCES tdm.part,
    vehicle_id integer NOT NULL REFERENCES tdm.vehicle,
    PRIMARY KEY (part_id, vehicle_id)
);
CREATE TABLE IF NOT EXISTS tdm.customer (
    customer_id    integer PRIMARY KEY,
    name           text NOT NULL,
    customer_type  text NOT NULL,
    city           text NOT NULL,
    country_code   text NOT NULL,
    customer_since date NOT NULL
);
CREATE TABLE IF NOT EXISTS tdm.sales_order (
    order_id             integer PRIMARY KEY,
    order_number         text          NOT NULL UNIQUE,
    ordered_at           timestamptz   NOT NULL,
    customer_id          integer       NOT NULL REFERENCES tdm.customer,
    status               text          NOT NULL,
    channel              text          NOT NULL,
    currency_code        text          NOT NULL REFERENCES tdm.currency,
    exchange_rate_to_eur numeric(12,6) NOT NULL,
    order_amount         numeric(14,2) NOT NULL
);
CREATE TABLE IF NOT EXISTS tdm.sales_order_line (
    order_id       integer       NOT NULL REFERENCES tdm.sales_order,
    line_number    integer       NOT NULL,
    part_id        integer       NOT NULL REFERENCES tdm.part,
    warehouse_code text          NOT NULL REFERENCES tdm.warehouse,
    quantity       integer       NOT NULL,
    unit_price     numeric(12,2) NOT NULL,
    discount_pct   numeric(5,2)  NOT NULL,
    line_amount    numeric(14,2) NOT NULL,
    PRIMARY KEY (order_id, line_number)
);

-- ---------------------------------------------------------------- fill

TRUNCATE tdm.sales_order_line, tdm.sales_order, tdm.customer,
         tdm.part_vehicle, tdm.part_tag, tdm.stock, tdm.part,
         tdm.vehicle, tdm.vehicle_model, tdm.category, tdm.engine, tdm.vendor,
         tdm.tag, tdm.material, tdm.warehouse, tdm.supplier, tdm.manufacturer,
         tdm.category_group, tdm.currency, tdm.country
         RESTART IDENTITY;

-- When parts disagree (after an edit on the web page), the most recently updated part wins.

INSERT INTO tdm.country (country_code, name, region)
SELECT DISTINCT ON (p->'country_of_production'->>'code')
       p->'country_of_production'->>'code', p->'country_of_production'->>'name', p->'country_of_production'->>'region'
FROM latest_part
ORDER BY p->'country_of_production'->>'code', updated_at DESC;

INSERT INTO tdm.currency (currency_code, name)
SELECT DISTINCT ON (p->'currency'->>'code') p->'currency'->>'code', p->'currency'->>'name'
FROM latest_part
ORDER BY p->'currency'->>'code', updated_at DESC;
-- A currency used only in orders gets its code as name.
INSERT INTO tdm.currency (currency_code, name)
SELECT DISTINCT o->>'currency_code', o->>'currency_code' FROM api_order
ON CONFLICT (currency_code) DO NOTHING;

INSERT INTO tdm.category_group (name)
SELECT DISTINCT p->'category'->>'parent_name' FROM latest_part ORDER BY 1;

INSERT INTO tdm.manufacturer (name, country_code, website)
SELECT name, country_code, website FROM (
    SELECT DISTINCT ON (p->'manufacturer'->>'name')
           p->'manufacturer'->>'name' AS name, p->'manufacturer'->>'country_code' AS country_code,
           p->'manufacturer'->>'website' AS website
    FROM latest_part ORDER BY p->'manufacturer'->>'name', updated_at DESC
) AS m ORDER BY name;

INSERT INTO tdm.supplier (name, contact_email, lead_time_days)
SELECT name, contact_email, lead_time_days FROM (
    SELECT DISTINCT ON (p->'supplier'->>'name')
           p->'supplier'->>'name' AS name, p->'supplier'->>'contact_email' AS contact_email,
           (p->'supplier'->>'lead_time_days')::integer AS lead_time_days
    FROM latest_part ORDER BY p->'supplier'->>'name', updated_at DESC
) AS s ORDER BY name;

INSERT INTO tdm.warehouse (warehouse_code, city, country_code)
SELECT DISTINCT ON (p->'warehouse'->>'code')
       p->'warehouse'->>'code', p->'warehouse'->>'city', p->'warehouse'->>'country_code'
FROM latest_part
ORDER BY p->'warehouse'->>'code', updated_at DESC;
INSERT INTO tdm.warehouse (warehouse_code)
SELECT DISTINCT l->>'warehouse_code' FROM api_order, jsonb_array_elements(o->'lines') AS l
ON CONFLICT (warehouse_code) DO NOTHING;

INSERT INTO tdm.material (name)
SELECT DISTINCT p->>'material' FROM latest_part WHERE p->>'material' IS NOT NULL ORDER BY 1;

INSERT INTO tdm.tag (name)
SELECT DISTINCT t FROM latest_part, jsonb_array_elements_text(p->'tags') AS t ORDER BY 1;

INSERT INTO tdm.vendor (name)
SELECT DISTINCT v->>'vendor' FROM latest_part, jsonb_array_elements(p->'compatibility') AS v ORDER BY 1;

INSERT INTO tdm.engine (engine_code, fuel_type, displacement_l, power_hp)
SELECT DISTINCT ON (v->'engine'->>'code')
       v->'engine'->>'code', v->'engine'->>'fuel_type',
       (v->'engine'->>'displacement_l')::numeric, (v->'engine'->>'power_hp')::integer
FROM latest_part, jsonb_array_elements(p->'compatibility') AS v
ORDER BY v->'engine'->>'code', updated_at DESC;

INSERT INTO tdm.category (category_code, name, category_group_id)
SELECT DISTINCT ON (p->'category'->>'code') p->'category'->>'code', p->'category'->>'name', g.category_group_id
FROM latest_part
JOIN tdm.category_group AS g ON g.name = p->'category'->>'parent_name'
ORDER BY p->'category'->>'code', updated_at DESC;

INSERT INTO tdm.vehicle_model (vendor_id, name)
SELECT DISTINCT ve.vendor_id, v->>'model'
FROM latest_part, jsonb_array_elements(p->'compatibility') AS v
JOIN tdm.vendor AS ve ON ve.name = v->>'vendor'
ORDER BY 1, 2;

INSERT INTO tdm.vehicle (vehicle_model_id, year_of_production, body_type, engine_code)
SELECT DISTINCT m.vehicle_model_id, (v->>'year_of_production')::integer, v->>'body_type', v->'engine'->>'code'
FROM latest_part, jsonb_array_elements(p->'compatibility') AS v
JOIN tdm.vendor AS ve ON ve.name = v->>'vendor'
JOIN tdm.vehicle_model AS m ON m.vendor_id = ve.vendor_id AND m.name = v->>'model'
ORDER BY 1, 2, 3, 4;

INSERT INTO tdm.part
SELECT lp.part_id, p->>'sku', p->>'oem_number', p->>'name', p->>'description',
       p->'category'->>'code', m.manufacturer_id, s.supplier_id, p->'country_of_production'->>'code',
       mat.material_id, (p->>'price')::numeric, p->'currency'->>'code', (p->>'weight_kg')::numeric,
       (p->'dimensions_mm'->>'length')::integer, (p->'dimensions_mm'->>'width')::integer,
       (p->'dimensions_mm'->>'height')::integer, p->>'condition', (p->>'warranty_months')::integer,
       (p->>'created_at')::timestamptz, lp.updated_at
FROM latest_part AS lp
JOIN tdm.manufacturer  AS m   ON m.name = p->'manufacturer'->>'name'
JOIN tdm.supplier      AS s   ON s.name = p->'supplier'->>'name'
LEFT JOIN tdm.material AS mat ON mat.name = p->>'material'
ORDER BY lp.part_id;

INSERT INTO tdm.stock (part_id, warehouse_code, quantity_on_hand)
SELECT part_id, p->'warehouse'->>'code', (p->>'quantity_on_hand')::integer FROM latest_part ORDER BY part_id;

INSERT INTO tdm.part_tag (part_id, tag_id)
SELECT DISTINCT lp.part_id, t.tag_id
FROM latest_part AS lp, jsonb_array_elements_text(lp.p->'tags') AS tag_name
JOIN tdm.tag AS t ON t.name = tag_name
ORDER BY 1, 2;

INSERT INTO tdm.part_vehicle (part_id, vehicle_id)
SELECT DISTINCT lp.part_id, veh.vehicle_id
FROM latest_part AS lp, jsonb_array_elements(lp.p->'compatibility') AS v
JOIN tdm.vendor        AS ve  ON ve.name = v->>'vendor'
JOIN tdm.vehicle_model AS m   ON m.vendor_id = ve.vendor_id AND m.name = v->>'model'
JOIN tdm.vehicle       AS veh ON veh.vehicle_model_id = m.vehicle_model_id
                             AND veh.year_of_production = (v->>'year_of_production')::integer
                             AND veh.body_type = v->>'body_type'
                             AND veh.engine_code = v->'engine'->>'code'
ORDER BY 1, 2;

-- The customer as written on their newest order.
INSERT INTO tdm.customer (customer_id, name, customer_type, city, country_code, customer_since)
SELECT DISTINCT ON ((o->'customer'->>'customer_id')::integer)
       (o->'customer'->>'customer_id')::integer, o->'customer'->>'name', o->'customer'->>'customer_type',
       o->'customer'->>'city', o->'customer'->>'country_code', (o->'customer'->>'customer_since')::date
FROM api_order
ORDER BY (o->'customer'->>'customer_id')::integer, order_id DESC;

INSERT INTO tdm.sales_order
SELECT order_id, o->>'order_number', (o->>'ordered_at')::timestamptz, (o->'customer'->>'customer_id')::integer,
       o->>'status', o->>'channel', o->>'currency_code', (o->>'exchange_rate_to_eur')::numeric,
       (o->>'order_amount')::numeric
FROM api_order
ORDER BY order_id;

INSERT INTO tdm.sales_order_line
SELECT order_id, (l->>'line_number')::integer, (l->>'part_id')::integer, l->>'warehouse_code',
       (l->>'quantity')::integer, (l->>'unit_price')::numeric, (l->>'discount_pct')::numeric,
       (l->>'line_amount')::numeric
FROM api_order, jsonb_array_elements(o->'lines') AS l
ORDER BY 1, 2;
