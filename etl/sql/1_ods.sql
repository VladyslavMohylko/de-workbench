-- ods: the raw data, exactly as the API sent it. etl.py fills these tables.

CREATE TABLE IF NOT EXISTS ods.etl_load (
    load_id       integer     GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    started_at    timestamptz NOT NULL DEFAULT now(),
    finished_at   timestamptz,
    parts_loaded  integer,
    orders_loaded integer
);
COMMENT ON TABLE ods.etl_load IS 'One row per run of make etl.';

-- Every load of the catalog is kept, so the stock history grows with each day you run make etl.
CREATE TABLE IF NOT EXISTS ods.api_parts (
    load_id integer NOT NULL REFERENCES ods.etl_load,
    part_id integer NOT NULL,
    payload jsonb   NOT NULL,
    PRIMARY KEY (load_id, part_id)
);
COMMENT ON TABLE ods.api_parts IS 'Each part as GET /api/v1/parts returned it, for every load.';

-- Orders never change, so one copy is enough.
CREATE TABLE IF NOT EXISTS ods.api_orders (
    order_id integer PRIMARY KEY,
    payload  jsonb   NOT NULL,
    load_id  integer NOT NULL REFERENCES ods.etl_load
);
COMMENT ON TABLE ods.api_orders IS 'Each order as GET /api/v1/orders returned it, from the latest load.';
