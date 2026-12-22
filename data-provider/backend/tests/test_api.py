import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parent.parent))
from main import app  # noqa: E402

PARTS = "/api/v1/parts"
client = TestClient(app)


@pytest.fixture(autouse=True)
def fresh_catalog():
    client.post(f"{PARTS}/reset")


def fetch_all(page_size=10):
    """The same loop a data client writes."""
    page, parts = 1, []
    while True:
        answer = client.get(PARTS, params={"page": page, "page_size": page_size}).json()
        parts += answer["items"]
        if not answer["has_next"]:
            return parts, page
        page += 1


# ---------- Pagination ----------


def test_default_page():
    answer = client.get(PARTS).json()
    assert {k: v for k, v in answer.items() if k != "items"} == {
        "page": 1, "page_size": 10, "total_items": 100, "total_pages": 10, "has_next": True,
    }
    assert [part["part_id"] for part in answer["items"]] == list(range(1, 11))


@pytest.mark.parametrize("page_size, expected_pages", [(10, 10), (30, 4), (50, 2)])
def test_looping_returns_every_part_once_in_order(page_size, expected_pages):
    parts, pages = fetch_all(page_size)
    assert pages == expected_pages
    assert [part["part_id"] for part in parts] == list(range(1, 101))


def test_page_past_the_end_is_empty():
    response = client.get(PARTS, params={"page": 11})
    assert response.status_code == 200
    assert response.json()["items"] == []
    assert response.json()["has_next"] is False


@pytest.mark.parametrize("params", [{"page": 0}, {"page": "x"}, {"page_size": 0}, {"page_size": 51}])
def test_bad_page_params(params):
    assert client.get(PARTS, params=params).status_code == 422


# ---------- OpenAPI page ----------


def resolve(schema, root):
    return root["components"]["schemas"][schema["$ref"].split("/")[-1]] if "$ref" in schema else schema


def test_openapi_documents_the_list_call():
    root = client.get("/openapi.json").json()
    assert next(iter(root["paths"])) == PARTS
    operation = root["paths"][PARTS]["get"]
    assert "has_next" in operation["description"]

    params = {p["name"]: p for p in operation["parameters"]}
    assert params["page"]["schema"]["default"] == 1
    assert params["page_size"]["schema"]["default"] == 10
    assert params["page_size"]["schema"]["maximum"] == 50
    assert all(p["description"] for p in params.values())

    ok = operation["responses"]["200"]["content"]["application/json"]
    page_schema = resolve(ok["schema"], root)
    assert set(page_schema["properties"]) == {"page", "page_size", "total_items", "total_pages", "has_next", "items"}
    example = ok["examples"]["two_parts"]["value"]
    assert example == client.get(PARTS, params={"page_size": 2}).json()
    assert "422" in operation["responses"]


def test_every_field_is_described():
    schemas = client.get("/openapi.json").json()["components"]["schemas"]
    missing = [
        f"{name}.{field}"
        for name, schema in schemas.items()
        for field, spec in schema.get("properties", {}).items()
        if "description" not in spec or not ("examples" in spec or "$ref" in str(spec))
    ]
    assert missing == []


def test_docs_page_uses_only_local_files():
    html = client.get("/docs").text
    assert "/swagger-ui/swagger-ui-bundle.js" in html
    assert "https://" not in html


# ---------- Changing a part ----------


def test_patch_is_visible_in_get():
    before = client.get(f"{PARTS}/1").json()
    changed = client.patch(f"{PARTS}/1", json={"price": 12.5, "quantity_on_hand": 0})
    assert changed.status_code == 200
    after = client.get(PARTS).json()["items"][0]
    assert after == changed.json()
    assert (after["price"], after["quantity_on_hand"], after["is_available"]) == (12.5, 0, False)
    assert after["updated_at"] > before["updated_at"]
    untouched = set(before) - {"price", "quantity_on_hand", "is_available", "updated_at"}
    assert all(after[field] == before[field] for field in untouched)


def test_patch_compatibility_and_null_description():
    vehicles = client.get(f"{PARTS}/2").json()["compatibility"]
    part = client.patch(f"{PARTS}/1", json={"compatibility": vehicles, "description": None}).json()
    assert part["compatibility"] == vehicles
    assert part["description"] is None


@pytest.mark.parametrize(
    "changes",
    [
        {"price": -1},
        {"price": 1.999},
        {"price": None},
        {"price": "cheap"},
        {"quantity_on_hand": -5},
        {"quantity_on_hand": 1.5},
        {"name": "   "},
        {"condition": "broken"},
        {"compatibility": []},
        {"is_available": True},
        {"part_id": 7},
        {"unknown_field": 1},
        {"currency": {"code": "euro", "name": "Euro"}},
    ],
)
def test_patch_rejects_bad_values(changes):
    before = client.get(f"{PARTS}/1").json()
    assert client.patch(f"{PARTS}/1", json=changes).status_code == 422
    assert client.get(f"{PARTS}/1").json() == before


def test_unknown_part():
    assert client.get(f"{PARTS}/999").status_code == 404
    assert client.patch(f"{PARTS}/999", json={"price": 1}).status_code == 404


def test_reset_restores_defaults():
    before, _ = fetch_all()
    client.patch(f"{PARTS}/1", json={"name": "Changed"})
    client.patch(f"{PARTS}/100", json={"tags": []})
    assert fetch_all()[0] != before
    assert client.post(f"{PARTS}/reset").json()["total_items"] == 100
    assert fetch_all()[0] == before


# ---------- Default data ----------


def test_seed_is_consistent():
    """The same thing must look the same in every part, so the data splits cleanly into tables."""
    parts, _ = fetch_all()
    vehicles = [vehicle for part in parts for vehicle in part["compatibility"]]

    def assert_same(records, *key):
        seen = {}
        for record in records:
            assert seen.setdefault(tuple(record[k] for k in key), record) == record

    for field, key in [
        ("category", "code"), ("manufacturer", "name"), ("country_of_production", "code"),
        ("currency", "code"), ("warehouse", "code"), ("supplier", "name"),
    ]:
        assert_same([part[field] for part in parts], key)
    assert_same(vehicles, "vendor", "model", "year_of_production")
    assert_same([vehicle["engine"] for vehicle in vehicles], "code")

    assert len({part["sku"] for part in parts}) == 100
    assert any(part["description"] is None for part in parts)
    assert any(not part["is_available"] for part in parts)
    assert all(part["created_at"] <= part["updated_at"] for part in parts)
    for part in parts:
        fits = [(v["vendor"], v["model"], v["year_of_production"]) for v in part["compatibility"]]
        assert len(fits) == len(set(fits))


# ---------- Orders ----------

ORDERS = "/api/v1/orders"


def fetch_all_orders(page_size=50):
    page, found = 1, []
    while True:
        answer = client.get(ORDERS, params={"page": page, "page_size": page_size}).json()
        found += answer["items"]
        if not answer["has_next"]:
            return found, answer
        page += 1


def test_orders_default_page():
    answer = client.get(ORDERS).json()
    assert answer["page"] == 1 and answer["page_size"] == 10 and answer["has_next"] is True
    assert [order["order_id"] for order in answer["items"]] == list(range(1, 11))


def test_orders_all_pages_are_complete_and_ordered_in_time():
    found, last = fetch_all_orders()
    assert len(found) == last["total_items"] > 10_000
    assert [order["order_id"] for order in found] == list(range(1, len(found) + 1))
    times = [order["ordered_at"] for order in found]
    assert times == sorted(times)
    assert times[0].startswith("2024-01") and times[-1].startswith("2025-12")
    assert len({order["order_number"] for order in found}) == len(found)


def test_orders_point_to_real_parts_and_add_up():
    found, _ = fetch_all_orders()
    catalog = {part["part_id"]: part for part in fetch_all()[0]}
    for order in found:
        assert 1 <= len(order["lines"]) <= 8
        assert order["order_amount"] == round(sum(line["line_amount"] for line in order["lines"]), 2)
        assert order["customer"]["customer_since"] <= order["ordered_at"][:10]
        for line in order["lines"]:
            part = catalog[line["part_id"]]
            assert line["sku"] == part["sku"]
            assert line["warehouse_code"] == part["warehouse"]["code"]
            assert part["created_at"][:10] <= order["ordered_at"][:10]  # nothing sells before it exists
            expected = round(line["quantity"] * line["unit_price"] * (1 - line["discount_pct"] / 100), 2)
            assert line["line_amount"] == expected


def test_orders_do_not_change_when_the_catalog_changes():
    before = client.get(ORDERS, params={"page": 7, "page_size": 50}).json()
    client.patch(f"{PARTS}/{before['items'][0]['lines'][0]['part_id']}", json={"price": 1.23})
    assert client.get(ORDERS, params={"page": 7, "page_size": 50}).json() == before


def test_orders_page_size_limits():
    assert client.get(ORDERS, params={"page_size": 51}).status_code == 422
    assert client.get(ORDERS, params={"page": 0}).status_code == 422
    assert client.get(ORDERS, params={"page": 100_000}).json()["items"] == []


def test_orders_are_documented():
    spec = client.get("/openapi.json").json()
    assert "/api/v1/orders" in spec["paths"]
    for name in ("Order", "OrderLine", "OrderCustomer", "OrdersPage"):
        for field, schema in spec["components"]["schemas"][name]["properties"].items():
            assert schema.get("description"), f"{name}.{field} has no description"
