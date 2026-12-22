"""The ready-made pipeline: API -> ods -> tdm -> dwh.

Run it with "make etl". It is safe to run again and again:
- ods keeps every load of the catalog and the latest copy of the orders,
- tdm and dwh are emptied and filled again from ods, in one transaction each,
  so a failed run leaves the old data in place.
Tables, views and other objects you create yourself are not touched.
"""

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

import psycopg2
from psycopg2.extras import Json, execute_values

PROVIDER_URL = os.environ.get("PROVIDER_URL", "http://data-provider:8000")
SQL = Path(__file__).parent / "sql"
PAGE_SIZE = 50  # the most the API allows


def fetch_all(path: str) -> list[dict]:
    """Ask for page 1, 2, 3 ... until has_next is false."""
    items, page = [], 1
    while True:
        query = urllib.parse.urlencode({"page": page, "page_size": PAGE_SIZE})
        with urllib.request.urlopen(f"{PROVIDER_URL}{path}?{query}", timeout=60) as response:
            answer = json.load(response)
        items += answer["items"]
        if not answer["has_next"]:
            print(f"  {path}: {len(items)} records in {page} pages")
            return items
        page += 1


def run_sql(connection, name: str) -> None:
    with connection, connection.cursor() as cursor:  # one transaction: all or nothing
        cursor.execute((SQL / name).read_text(encoding="utf-8"))


def count_rows(connection, schema: str) -> None:
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT c.relname FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname = %s AND c.relkind = 'r' ORDER BY c.relname
            """,
            (schema,),
        )
        for (table,) in cursor.fetchall():
            cursor.execute(f'SELECT count(*) FROM "{schema}"."{table}"')
            print(f"  {schema}.{table:<22} {cursor.fetchone()[0]:>7} rows")


def main() -> None:
    started = time.monotonic()
    connection = psycopg2.connect()  # address and login come from the PG... variables

    print("1. Extract: fetching everything from the data provider")
    parts = fetch_all("/api/v1/parts")
    orders = fetch_all("/api/v1/orders")

    print("2. Load the raw data into ods")
    run_sql(connection, "1_ods.sql")
    with connection, connection.cursor() as cursor:
        cursor.execute("INSERT INTO ods.etl_load DEFAULT VALUES RETURNING load_id")
        load_id = cursor.fetchone()[0]
        execute_values(
            cursor,
            "INSERT INTO ods.api_parts (load_id, part_id, payload) VALUES %s",
            [(load_id, part["part_id"], Json(part)) for part in parts],
        )
        execute_values(
            cursor,
            """
            INSERT INTO ods.api_orders (order_id, payload, load_id) VALUES %s
            ON CONFLICT (order_id) DO UPDATE SET payload = EXCLUDED.payload, load_id = EXCLUDED.load_id
            """,
            [(order["order_id"], Json(order), load_id) for order in orders],
            page_size=1000,
        )
        cursor.execute(
            "UPDATE ods.etl_load SET finished_at = now(), parts_loaded = %s, orders_loaded = %s WHERE load_id = %s",
            (len(parts), len(orders), load_id),
        )
    count_rows(connection, "ods")

    print("3. Transform: clean, split tables in tdm")
    run_sql(connection, "2_tdm.sql")
    count_rows(connection, "tdm")

    print("4. Transform: star schema for reports in dwh")
    run_sql(connection, "3_dwh.sql")
    count_rows(connection, "dwh")

    connection.close()
    print(f"Done in {time.monotonic() - started:.0f} seconds. Load number {load_id}.")


if __name__ == "__main__":
    main()
