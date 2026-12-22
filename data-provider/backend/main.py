"""Car parts catalog: a small REST API plus the web page that shows it.

There is no database. The catalog lives in memory and starts from data/parts.json.
"""

from datetime import UTC, datetime
from math import ceil
from pathlib import Path
from typing import Annotated

from fastapi import Body, FastAPI, HTTPException, Query
from fastapi import Path as PathParam
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.staticfiles import StaticFiles
from pydantic import TypeAdapter

import orders
from models import NotFoundError, Order, OrdersPage, Part, PartsPage, PartUpdate, ResetResult, ValidationErrorResponse

HERE = Path(__file__).parent
SEED_FILE = HERE / "data" / "parts.json"
STATIC_DIR = HERE / "static"  # the built React page, added by the Dockerfile

DEFAULT_PAGE_SIZE = 10
MAX_PAGE_SIZE = 50


# ---------- The catalog (in memory) ----------


def load_seed() -> dict[int, Part]:
    """Read the default catalog. Returns {part_id: part}, ordered by part_id."""
    parts = TypeAdapter(list[Part]).validate_json(SEED_FILE.read_bytes())
    return {part.part_id: part for part in sorted(parts, key=lambda part: part.part_id)}


# One process, and every endpoint is "async" without waiting inside,
# so requests are handled one after another and no locking is needed.
catalog = load_seed()

# Two years of sales, made from the default catalog. They never change.
order_history = TypeAdapter(list[Order]).validate_python(orders.generate(list(load_seed().values())))


def find_part(part_id: int) -> Part:
    if part_id not in catalog:
        raise HTTPException(404, f"Part {part_id} does not exist")
    return catalog[part_id]


def build_page(page: int, page_size: int) -> PartsPage:
    parts = list(catalog.values())
    total_pages = ceil(len(parts) / page_size)
    start = (page - 1) * page_size
    return PartsPage(
        page=page,
        page_size=page_size,
        total_items=len(parts),
        total_pages=total_pages,
        has_next=page < total_pages,
        items=parts[start : start + page_size],
    )


def build_orders_page(page: int, page_size: int) -> OrdersPage:
    total_pages = ceil(len(order_history) / page_size)
    start = (page - 1) * page_size
    return OrdersPage(
        page=page,
        page_size=page_size,
        total_items=len(order_history),
        total_pages=total_pages,
        has_next=page < total_pages,
        items=order_history[start : start + page_size],
    )


# ---------- Texts and examples for the OpenAPI page ----------

API_DESCRIPTION = """
A catalog of car parts. It has no login and no database.

**New here?** Open **GET /api/v1/parts** below, press **Try it out**, then **Execute**.

Changes made on the [catalog page](/) are visible here immediately.
Opening or reloading that page restores the default catalog.

**GET /api/v1/orders** gives two years of sales (2024 and 2025) of these parts. The orders are the
same on every computer and never change, also when you edit the catalog.
"""

LIST_DESCRIPTION = f"""
Returns the catalog in small portions called *pages*. You get {DEFAULT_PAGE_SIZE} parts per page by default
and {MAX_PAGE_SIZE} at most, so one call can never return the whole catalog.

**How to get everything**

1. Ask for `page=1`.
2. Keep the parts you find in `items`.
3. If `has_next` is `true`, add 1 to `page` and ask again.
4. Stop when `has_next` is `false`.

Keep the same `page_size` during the whole loop. Parts are always ordered by `part_id`.
A page past the end is not an error: it returns an empty `items` list.
"""

LIST_EXAMPLES = {
    "two_parts": {
        "summary": "Answer to ?page=1&page_size=2",
        "value": build_page(page=1, page_size=2).model_dump(mode="json"),
    }
}

PAGE_SIZE_ERROR_EXAMPLES = {
    "page_size_too_big": {
        "summary": f"page_size is above {MAX_PAGE_SIZE}",
        "value": {
            "detail": [
                {
                    "type": "less_than_equal",
                    "loc": ["query", "page_size"],
                    "msg": f"Input should be less than or equal to {MAX_PAGE_SIZE}",
                    "input": "500",
                    "ctx": {"le": MAX_PAGE_SIZE},
                }
            ]
        },
    }
}

ORDERS_DESCRIPTION = f"""
Returns every order of 2024 and 2025, page by page, with its customer and its lines.
The paging works exactly as for the parts: {DEFAULT_PAGE_SIZE} orders per page by default,
{MAX_PAGE_SIZE} at most, and `has_next` says if there is another page. Orders are ordered by `order_id`,
which is also the order in time.

Amounts are in the customer's local currency (`currency_code`). Multiply them by
`exchange_rate_to_eur` to compare orders in euros.
"""

ORDERS_EXAMPLES = {
    "one_order": {
        "summary": "Answer to ?page=1&page_size=1",
        "value": build_orders_page(page=1, page_size=1).model_dump(mode="json"),
    }
}

UPDATE_EXAMPLES = {
    "price_and_stock": {"summary": "Change price and stock", "value": {"price": 24.99, "quantity_on_hand": 5}},
    "clear_description": {"summary": "Remove the description", "value": {"description": None}},
}

INVALID = {"model": ValidationErrorResponse, "description": "A value is missing or not allowed. `detail` says which one."}
NOT_FOUND = {"model": NotFoundError, "description": "There is no part with this part_id."}

READ = "Read the catalog"
CHANGE = "Change the catalog"

app = FastAPI(
    title="Car Parts Catalog API",
    version="1.0.0",
    description=API_DESCRIPTION,
    openapi_tags=[
        {"name": READ, "description": "Start here: this is what data clients use."},
        {"name": CHANGE, "description": "Used by the catalog page. Changes are kept in memory only."},
    ],
    docs_url=None,  # we serve /docs ourselves, see below
    redoc_url=None,
)

PartId = Annotated[int, PathParam(description="The `part_id` of the part.", examples=[1])]


# ---------- API ----------


@app.get(
    "/api/v1/parts",
    tags=[READ],
    summary="List car parts, page by page",
    description=LIST_DESCRIPTION,
    response_description="One page of car parts.",
    responses={
        200: {"content": {"application/json": {"examples": LIST_EXAMPLES}}},
        422: {
            "model": ValidationErrorResponse,
            "description": f"`page` is below 1, `page_size` is not between 1 and {MAX_PAGE_SIZE}, or one of them is not a whole number.",
            "content": {"application/json": {"examples": PAGE_SIZE_ERROR_EXAMPLES}},
        },
    },
)
async def list_parts(
    page: Annotated[int, Query(ge=1, description="Which page to return. The first page is 1.", examples=[1])] = 1,
    page_size: Annotated[
        int,
        Query(
            ge=1,
            le=MAX_PAGE_SIZE,
            description=f"How many parts per page. Default {DEFAULT_PAGE_SIZE}, maximum {MAX_PAGE_SIZE}.",
            examples=[DEFAULT_PAGE_SIZE],
        ),
    ] = DEFAULT_PAGE_SIZE,
) -> PartsPage:
    return build_page(page, page_size)


@app.get(
    "/api/v1/orders",
    tags=[READ],
    summary="List orders, page by page",
    description=ORDERS_DESCRIPTION,
    response_description="One page of orders.",
    responses={
        200: {"content": {"application/json": {"examples": ORDERS_EXAMPLES}}},
        422: {
            "model": ValidationErrorResponse,
            "description": f"`page` is below 1, `page_size` is not between 1 and {MAX_PAGE_SIZE}, or one of them is not a whole number.",
            "content": {"application/json": {"examples": PAGE_SIZE_ERROR_EXAMPLES}},
        },
    },
)
async def list_orders(
    page: Annotated[int, Query(ge=1, description="Which page to return. The first page is 1.", examples=[1])] = 1,
    page_size: Annotated[
        int,
        Query(
            ge=1,
            le=MAX_PAGE_SIZE,
            description=f"How many orders per page. Default {DEFAULT_PAGE_SIZE}, maximum {MAX_PAGE_SIZE}.",
            examples=[DEFAULT_PAGE_SIZE],
        ),
    ] = DEFAULT_PAGE_SIZE,
) -> OrdersPage:
    return build_orders_page(page, page_size)


@app.get("/api/v1/parts/{part_id}", tags=[READ], summary="Get one car part", responses={404: NOT_FOUND, 422: INVALID})
async def get_part(part_id: PartId) -> Part:
    return find_part(part_id)


@app.patch(
    "/api/v1/parts/{part_id}",
    tags=[CHANGE],
    summary="Change some fields of a car part",
    description=(
        "Send only the fields you want to change. A nested object or a list replaces the old one completely. "
        "`part_id`, `is_available`, `created_at` and `updated_at` are set by the server and cannot be sent."
    ),
    responses={404: NOT_FOUND, 422: INVALID},
)
async def update_part(part_id: PartId, changes: Annotated[PartUpdate, Body(openapi_examples=UPDATE_EXAMPLES)]) -> Part:
    part = find_part(part_id)
    if not changes.model_fields_set:
        return part  # empty body: nothing to change

    new_values = {field: getattr(changes, field) for field in changes.model_fields_set}
    new_values["updated_at"] = datetime.now(UTC).replace(microsecond=0)
    catalog[part_id] = part.model_copy(update=new_values)
    return catalog[part_id]


@app.post("/api/v1/parts/reset", tags=[CHANGE], summary="Restore the default catalog")
async def reset_parts() -> ResetResult:
    """Throws away every change and loads the default catalog again."""
    catalog.clear()
    catalog.update(load_seed())
    return ResetResult(message="Catalog restored to its default state", total_items=len(catalog))


@app.get("/health", include_in_schema=False)
async def health() -> dict[str, str]:
    return {"status": "ok"}


# ---------- Web pages ----------


@app.get("/docs", include_in_schema=False)
async def openapi_page():
    """Swagger UI with files from this container, so it also works without internet."""
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title="Car Parts Catalog API",
        swagger_js_url="/swagger-ui/swagger-ui-bundle.js",
        swagger_css_url="/swagger-ui/swagger-ui.css",
        swagger_favicon_url="/swagger-ui/favicon-32x32.png",
        swagger_ui_parameters={"validatorUrl": None},  # do not call an online service
    )


# The folder exists only inside the Docker image. Keep this last: "/" matches every path.
if STATIC_DIR.is_dir():
    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True))
