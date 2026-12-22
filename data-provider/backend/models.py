"""The shape of the data: what a car part looks like and which values are allowed.

FastAPI uses these classes to check incoming data and to write the OpenAPI page at /docs.
"""

from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, computed_field


class StrictModel(BaseModel):
    """Trims spaces around text and rejects unknown fields, so a typo gives a clear error."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


# ---------- Nested objects ----------


class Category(StrictModel):
    code: str = Field(min_length=1, max_length=20, description="Short category code.", examples=["BRK-PAD"])
    name: str = Field(min_length=1, max_length=100, description="Category name.", examples=["Brake Pads"])
    parent_name: str = Field(
        min_length=1, max_length=100, description="Name of the broader category above it.", examples=["Brakes"]
    )


class Manufacturer(StrictModel):
    name: str = Field(min_length=1, max_length=100, description="Company that makes the part.", examples=["Freno Veloce"])
    country_code: str = Field(
        pattern="^[A-Z]{2}$", description="Home country of the company, 2 capital letters.", examples=["IT"]
    )
    website: str = Field(
        pattern=r"^https?://\S+$", max_length=200, description="Company website.", examples=["https://freno-veloce.example.com"]
    )


class Country(StrictModel):
    code: str = Field(pattern="^[A-Z]{2}$", description="Country code, 2 capital letters.", examples=["PL"])
    name: str = Field(min_length=1, max_length=100, description="Country name.", examples=["Poland"])
    region: str = Field(min_length=1, max_length=100, description="Part of the world.", examples=["Europe"])


class Currency(StrictModel):
    code: str = Field(pattern="^[A-Z]{3}$", description="Currency code, 3 capital letters.", examples=["EUR"])
    name: str = Field(min_length=1, max_length=100, description="Currency name.", examples=["Euro"])


class Warehouse(StrictModel):
    code: str = Field(min_length=1, max_length=20, description="Warehouse code.", examples=["BER-01"])
    city: str = Field(min_length=1, max_length=100, description="City of the warehouse.", examples=["Berlin"])
    country_code: str = Field(
        pattern="^[A-Z]{2}$", description="Country of the warehouse, 2 capital letters.", examples=["DE"]
    )


class Supplier(StrictModel):
    name: str = Field(min_length=1, max_length=100, description="Company that delivers the part.", examples=["Baltic Auto Trade"])
    contact_email: str = Field(
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
        max_length=200,
        description="Contact e-mail.",
        examples=["sales@baltic-auto.example.com"],
    )
    lead_time_days: int = Field(ge=0, le=365, description="Days between order and delivery.", examples=[5])


class Dimensions(StrictModel):
    length: int = Field(gt=0, le=10_000, description="Length in millimetres.", examples=[155])
    width: int = Field(gt=0, le=10_000, description="Width in millimetres.", examples=[64])
    height: int = Field(gt=0, le=10_000, description="Height in millimetres.", examples=[19])


class Engine(StrictModel):
    code: str = Field(min_length=1, max_length=30, description="Engine code of the vehicle maker.", examples=["CRLB"])
    fuel_type: Literal["petrol", "diesel", "hybrid", "electric"] = Field(
        description="What the engine runs on.", examples=["diesel"]
    )
    displacement_l: float | None = Field(
        gt=0, le=20, allow_inf_nan=False, description="Engine size in litres. `null` for electric cars.", examples=[2.0]
    )
    power_hp: int = Field(gt=0, le=3000, description="Engine power in horsepower.", examples=[150])


class CompatibleVehicle(StrictModel):
    """One vehicle that the part fits."""

    vendor: str = Field(min_length=1, max_length=100, description="Car brand.", examples=["Audi"])
    model: str = Field(min_length=1, max_length=100, description="Car model.", examples=["A3"])
    year_of_production: int = Field(ge=1950, le=2030, description="Year the car was made.", examples=[2018])
    body_type: str = Field(min_length=1, max_length=50, description="Body style of the car.", examples=["hatchback"])
    engine: Engine = Field(description="Engine of the car.")


# ---------- Fields of a part ----------
# Each rule is written once here and used twice below: in Part (what clients receive)
# and in PartUpdate (what can be changed).


def max_two_decimals(value: float) -> float:
    if round(value, 2) != value:
        raise ValueError("Price can have at most 2 decimals")
    return value


Sku = Annotated[str, Field(min_length=1, max_length=50, description="Stock keeping unit: the seller's own code.", examples=["BRK-PAD-0001"])]
OemNumber = Annotated[str, Field(min_length=1, max_length=50, description="Part number used by the car maker.", examples=["5Q0 698 151 A"])]
Name = Annotated[str, Field(min_length=1, max_length=200, description="Name of the part.", examples=["Front Brake Pad Set"])]
Description = Annotated[str | None, Field(max_length=1000, description="Free text. Can be `null`.", examples=["Set of four pads for one axle."])]
CategoryField = Annotated[Category, Field(description="What kind of part it is.")]
ManufacturerField = Annotated[Manufacturer, Field(description="Who makes the part.")]
CountryField = Annotated[Country, Field(description="Where the part is made.")]
Price = Annotated[
    float,
    Field(ge=0, le=1_000_000, allow_inf_nan=False, description="Price of one piece, at most 2 decimals.", examples=[49.99]),
    AfterValidator(max_two_decimals),
]
CurrencyField = Annotated[Currency, Field(description="Currency of the price. Not every part uses the same one.")]
Quantity = Annotated[int, Field(ge=0, le=1_000_000, description="Pieces in stock right now.", examples=[42])]
WarehouseField = Annotated[Warehouse, Field(description="Where the stock is kept.")]
SupplierField = Annotated[Supplier, Field(description="Who delivers the part.")]
Material = Annotated[str | None, Field(max_length=100, description="Main material. Can be `null`.", examples=["ceramic"])]
WeightKg = Annotated[float, Field(gt=0, le=10_000, allow_inf_nan=False, description="Weight in kilograms.", examples=[1.9])]
DimensionsField = Annotated[Dimensions, Field(description="Size of the part in millimetres.")]
Condition = Annotated[Literal["new", "remanufactured", "used"], Field(description="State of the part.", examples=["new"])]
WarrantyMonths = Annotated[int, Field(ge=0, le=240, description="Warranty in months.", examples=[24])]
Tag = Annotated[str, Field(min_length=1, max_length=50)]
Tags = Annotated[list[Tag], Field(max_length=20, description="Free labels, a simple list of texts.", examples=[["brakes", "wear-part"]])]
Compatibility = Annotated[
    list[CompatibleVehicle], Field(min_length=1, max_length=6, description="The vehicles this part fits, 1 to 6 entries.")
]


class Part(StrictModel):
    """One car part with everything we know about it, in a single nested record."""

    part_id: int = Field(description="Unique number of the part. Never changes.", examples=[1])
    sku: Sku
    oem_number: OemNumber
    name: Name
    description: Description
    category: CategoryField
    manufacturer: ManufacturerField
    country_of_production: CountryField
    price: Price
    currency: CurrencyField
    quantity_on_hand: Quantity
    warehouse: WarehouseField
    supplier: SupplierField
    material: Material
    weight_kg: WeightKg
    dimensions_mm: DimensionsField
    condition: Condition
    warranty_months: WarrantyMonths
    tags: Tags
    compatibility: Compatibility
    created_at: datetime = Field(description="When the record was created (UTC).", examples=["2024-03-01T08:30:00Z"])
    updated_at: datetime = Field(description="When the record was last changed (UTC).", examples=["2024-06-12T14:05:00Z"])

    @computed_field(
        description="`true` when quantity_on_hand is above 0. Calculated by the server.", examples=[True]
    )
    @property
    def is_available(self) -> bool:
        return self.quantity_on_hand > 0


class PartUpdate(StrictModel):
    """Send only the fields you want to change. A nested object or a list replaces the old one completely."""

    # "= None" only means "this field may be left out". Sending null is an error,
    # except for description and material.
    sku: Sku = None
    oem_number: OemNumber = None
    name: Name = None
    description: Description = None
    category: CategoryField = None
    manufacturer: ManufacturerField = None
    country_of_production: CountryField = None
    price: Price = None
    currency: CurrencyField = None
    quantity_on_hand: Quantity = None
    warehouse: WarehouseField = None
    supplier: SupplierField = None
    material: Material = None
    weight_kg: WeightKg = None
    dimensions_mm: DimensionsField = None
    condition: Condition = None
    warranty_months: WarrantyMonths = None
    tags: Tags = None
    compatibility: Compatibility = None


# ---------- Answers of the API ----------


class PartsPage(BaseModel):
    """One page of the catalog."""

    page: int = Field(description="Number of this page. The first page is 1.", examples=[1])
    page_size: int = Field(description="How many parts a full page holds.", examples=[10])
    total_items: int = Field(description="How many parts the whole catalog holds.", examples=[100])
    total_pages: int = Field(description="How many pages there are with this page_size.", examples=[10])
    has_next: bool = Field(description="`true` when there is another page after this one.", examples=[True])
    items: list[Part] = Field(description="The parts on this page, ordered by part_id. Empty when the page is past the end.")


class OrderCustomer(BaseModel):
    """The customer, as the shop system knew them when the order was made."""

    customer_id: int = Field(description="Unique number of the customer. Never changes.", examples=[138])
    name: str = Field(description="Company name of the customer.", examples=["Smith Garage"])
    customer_type: Literal["workshop", "retail", "fleet"] = Field(
        description="`workshop`: a car repair shop. `retail`: a shop that sells parts on. `fleet`: a company with many vehicles.",
        examples=["workshop"],
    )
    city: str = Field(description="City of the customer.", examples=["Leeds"])
    country_code: str = Field(description="Country of the customer, 2 capital letters.", examples=["GB"])
    customer_since: date = Field(description="Day the customer opened their account.", examples=["2022-05-17"])


class OrderLine(BaseModel):
    """One part in an order."""

    line_number: int = Field(description="Position in the order, starting at 1.", examples=[1])
    part_id: int = Field(description="The `part_id` of the part in the catalog.", examples=[17])
    sku: str = Field(description="The `sku` of the part.", examples=["AC-CMP-0017"])
    warehouse_code: str = Field(description="Warehouse the part was sent from.", examples=["RTM-01"])
    quantity: int = Field(description="Pieces ordered.", examples=[2])
    unit_price: float = Field(description="Price of one piece before discount, in the currency of the order.", examples=[49.9])
    discount_pct: float = Field(description="Discount in percent, for example 8.0 for 8 %.", examples=[8.0])
    line_amount: float = Field(
        description="What the line costs: quantity x unit_price, minus the discount, rounded to 2 decimals.", examples=[91.82]
    )


class Order(BaseModel):
    """One order with its customer and lines, in a single nested record."""

    order_id: int = Field(description="Unique number of the order. Orders are numbered by time.", examples=[1])
    order_number: str = Field(description="Order number as printed on the invoice.", examples=["SO-2024-000001"])
    ordered_at: datetime = Field(description="When the order was placed (UTC).", examples=["2024-01-02T09:15:00Z"])
    status: Literal["completed", "cancelled", "returned"] = Field(
        description="`completed`: delivered and paid. `cancelled`: stopped before delivery. `returned`: sent back, the money was refunded.",
        examples=["completed"],
    )
    channel: Literal["online", "phone", "counter"] = Field(description="How the customer ordered.", examples=["online"])
    currency_code: str = Field(description="Currency of all amounts in this order: the customer's local currency.", examples=["GBP"])
    exchange_rate_to_eur: float = Field(
        description="Value of 1 unit of the currency in euros, in the month of the order. Multiply an amount by it to get euros.",
        examples=[1.1712],
    )
    customer: OrderCustomer = Field(description="Who ordered.")
    lines: list[OrderLine] = Field(description="The parts ordered, 1 to 8 lines.")
    order_amount: float = Field(description="Sum of `line_amount` of all lines.", examples=[245.3])


class OrdersPage(BaseModel):
    """One page of the orders."""

    page: int = Field(description="Number of this page. The first page is 1.", examples=[1])
    page_size: int = Field(description="How many orders a full page holds.", examples=[10])
    total_items: int = Field(description="How many orders there are in total.", examples=[14663])
    total_pages: int = Field(description="How many pages there are with this page_size.", examples=[1467])
    has_next: bool = Field(description="`true` when there is another page after this one.", examples=[True])
    items: list[Order] = Field(description="The orders on this page, ordered by order_id. Empty when the page is past the end.")


class ResetResult(BaseModel):
    message: str = Field(description="What happened.", examples=["Catalog restored to its default state"])
    total_items: int = Field(description="How many parts the catalog holds now.", examples=[100])


class NotFoundError(BaseModel):
    detail: str = Field(description="What went wrong.", examples=["Part 999 does not exist"])


class ValidationProblem(BaseModel):
    type: str = Field(description="Machine-readable kind of problem.", examples=["less_than_equal"])
    loc: list[str | int] = Field(description="Where the problem is.", examples=[["query", "page_size"]])
    msg: str = Field(description="The problem in words.", examples=["Input should be less than or equal to 50"])


class ValidationErrorResponse(BaseModel):
    detail: list[ValidationProblem] = Field(description="All problems found in the request.")
