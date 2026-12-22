"""Two years of made-up sales: customers, orders and order lines.

The orders are generated when the server starts, from the default catalog and a
fixed random seed, so they are the same on every computer and after every
restart. Editing the catalog on the web page does not change them: they are
history.

The numbers have patterns worth finding: growth from 2024 to 2025, busy
weekdays and quiet weekends, a dip in August and at Christmas, batteries and
wipers in winter, air conditioning in summer, a move from phone to online
orders, customers who join later and some who stop ordering, more returns of
electrical parts, and parts that can only sell after they were added to the
catalog.
"""

import math
import random
from datetime import UTC, date, datetime, time, timedelta

FIRST_DAY = date(2024, 1, 1)
LAST_DAY = date(2025, 12, 31)
SEED = 20240101

# Value of one unit in euros, at the start of 2024. They drift a little each month.
START_RATE_TO_EUR = {"EUR": 1.0, "GBP": 1.16, "PLN": 0.230, "USD": 0.92}

# country: (share of customers, currency, cities)
COUNTRIES = {
    "GB": (0.25, "GBP", ["London", "Birmingham", "Manchester", "Leeds", "Bristol", "Glasgow"]),
    "DE": (0.20, "EUR", ["Berlin", "Hamburg", "Munich", "Cologne", "Frankfurt", "Leipzig"]),
    "PL": (0.22, "PLN", ["Warsaw", "Kraków", "Wrocław", "Gdańsk", "Poznań", "Łódź"]),
    "NL": (0.13, "EUR", ["Rotterdam", "Amsterdam", "Utrecht", "Eindhoven", "The Hague"]),
    "US": (0.20, "USD", ["Chicago", "Detroit", "Milwaukee", "Indianapolis", "Columbus", "St. Louis"]),
}
SURNAMES = {
    "GB": ["Smith", "Taylor", "Brown", "Wilson", "Evans", "Walker", "Hughes", "Wright", "Hall", "Clarke"],
    "DE": ["Müller", "Schmidt", "Schneider", "Fischer", "Weber", "Becker", "Wagner", "Hoffmann", "Koch", "Richter"],
    "PL": ["Nowak", "Kowalski", "Wiśniewski", "Wójcik", "Kamiński", "Lewandowski", "Zieliński", "Szymański", "Dąbrowski", "Mazur"],
    "NL": ["de Jong", "Jansen", "de Vries", "van Dijk", "Bakker", "Visser", "Smit", "Meijer", "de Boer", "Mulder"],
    "US": ["Johnson", "Miller", "Davis", "Garcia", "Martinez", "Anderson", "Thomas", "Moore", "Jackson", "White"],
}
NAME_PATTERNS = {
    "workshop": ["{surname} Garage", "{city} Auto Repair", "{surname} & Sons Service", "{city} Car Clinic", "{surname} Motor Works"],
    "retail": ["{surname} Car Parts", "{city} Auto Store", "{surname} Spares", "Parts Corner {city}"],
    "fleet": ["{city} Taxi Fleet", "{surname} Logistics", "{city} Van Rental", "{surname} Transport"],
}
# type: (share of customers, how much they buy compared to a workshop, discount in %)
CUSTOMER_TYPES = {"workshop": (0.55, 1.0, 8.0), "retail": (0.30, 0.6, 0.0), "fleet": (0.15, 2.0, 12.0)}

WEEKDAY = [1.15, 1.10, 1.05, 1.00, 0.95, 0.45, 0.10]  # Monday first
MONTH = [1.05, 1.00, 1.05, 1.00, 0.98, 0.95, 0.90, 0.80, 1.00, 1.05, 1.10, 0.85]  # January first
HOLIDAYS = {(12, 24), (12, 25), (12, 26), (12, 31), (1, 1)}
ORDERS_PER_DAY = 22  # on an average weekday at the start of 2024
GROWTH_PER_YEAR = 0.15

# category code: months (1-12) when it sells more, and how much more
SEASONS = {
    "ELE-BAT": ({12, 1, 2}, 1.8),
    "BDY-WIP": ({10, 11, 12, 1}, 1.6),
    "ELE-STR": ({12, 1, 2}, 1.3),
    "LGT-HDL": ({11, 12, 1}, 1.3),
    "AC-CMP": ({6, 7, 8}, 1.9),
    "COL-PMP": ({6, 7, 8}, 1.5),
    "COL-RAD": ({6, 7, 8}, 1.5),
    "FLT-CAB": ({4, 5}, 1.5),
}
# category code: usual pieces per order line
PIECES = {"IGN-PLG": 4, "FLT-OIL": 2, "FLT-AIR": 2, "FLT-FUE": 2, "FLT-CAB": 2, "BRK-PAD": 2, "BRK-DSC": 2, "BDY-WIP": 2, "IGN-COI": 2}
# Prices were lower in the past. The catalog shows today's prices.
PRICE_LEVEL = {2024: 0.92, 2025: 0.96}


def _poisson(rng: random.Random, mean: float) -> int:
    limit, k, p = math.exp(-mean), 0, 1.0
    while True:
        p *= rng.random()
        if p <= limit:
            return k
        k += 1


def _months() -> list[tuple[int, int]]:
    return [(year, month) for year in (2024, 2025) for month in range(1, 13)]


def _exchange_rates(rng: random.Random) -> dict[tuple[int, int], dict[str, float]]:
    rates, current = {}, dict(START_RATE_TO_EUR)
    for month in _months():
        for code in ("GBP", "PLN", "USD"):
            current[code] *= 1 + rng.gauss(0, 0.012)
        rates[month] = {code: round(value, 4) for code, value in current.items()}
    return rates


def _customers(rng: random.Random) -> list[dict]:
    customers, used_names = [], set()
    countries = list(COUNTRIES)
    types = list(CUSTOMER_TYPES)
    for customer_id in range(1, 421):
        country = rng.choices(countries, [COUNTRIES[c][0] for c in countries])[0]
        kind = rng.choices(types, [CUSTOMER_TYPES[t][0] for t in types])[0]
        city = rng.choice(COUNTRIES[country][2])
        name = rng.choice(NAME_PATTERNS[kind]).format(surname=rng.choice(SURNAMES[country]), city=city)
        number = 2
        base = name
        while name in used_names:
            name, number = f"{base} {number}", number + 1
        used_names.add(name)
        # 70 % were customers before 2024, the others join during the two years.
        if rng.random() < 0.7:
            since = date(2021, 3, 1) + timedelta(days=rng.randrange((date(2023, 12, 31) - date(2021, 3, 1)).days))
        else:
            since = FIRST_DAY + timedelta(days=rng.randrange((date(2025, 10, 31) - FIRST_DAY).days))
        # About 12 % stop ordering at some point.
        until = None
        if rng.random() < 0.12:
            start = max(since, FIRST_DAY) + timedelta(days=90)
            if start < LAST_DAY:
                until = start + timedelta(days=rng.randrange((LAST_DAY - start).days + 1))
        customers.append({
            "customer_id": customer_id,
            "name": name,
            "customer_type": kind,
            "city": city,
            "country_code": country,
            "customer_since": since,
            "_until": until,
            "_weight": rng.lognormvariate(0, 0.8) * CUSTOMER_TYPES[kind][1],
        })
    return customers


def _channel(rng: random.Random, kind: str, day: date) -> str:
    # Online grows by about 10 percentage points over the two years, mostly from phone.
    shift = 0.10 * (day - FIRST_DAY).days / (LAST_DAY - FIRST_DAY).days
    shares = {
        "workshop": {"online": 0.45 + shift, "phone": 0.50 - shift, "counter": 0.05},
        "retail": {"online": 0.38 + shift, "phone": 0.07, "counter": 0.55 - shift},
        "fleet": {"online": 0.75 + shift, "phone": 0.25 - shift, "counter": 0.0},
    }[kind]
    return rng.choices(list(shares), list(shares.values()))[0]


def _order_time(rng: random.Random, channel: str, day: date) -> datetime:
    if channel == "online":
        hour = rng.choices(range(24), [1, 1, 1, 1, 1, 2, 4, 6, 8, 9, 9, 8, 8, 8, 8, 8, 7, 7, 7, 8, 8, 6, 4, 2])[0]
    else:
        hour = rng.choice(range(7, 18))
    return datetime.combine(day, time(hour, rng.randrange(60), rng.randrange(60)), tzinfo=UTC)


def generate(parts: list) -> list[dict]:
    """Make the orders. `parts` is the default catalog, a list of Part objects."""
    rng = random.Random(SEED)
    rates = _exchange_rates(rng)
    customers = _customers(rng)

    sellable = sorted(parts, key=lambda part: part.part_id)
    orders = []
    day = FIRST_DAY
    while day <= LAST_DAY:
        years = (day - FIRST_DAY).days / 365
        mean = ORDERS_PER_DAY * (1 + GROWTH_PER_YEAR * years) * WEEKDAY[day.weekday()] * MONTH[day.month - 1]
        if (day.month, day.day) in HOLIDAYS:
            mean *= 0.1

        active = [c for c in customers if c["customer_since"] <= day and (c["_until"] is None or day <= c["_until"])]
        cutoff = datetime.combine(day, time(23, 59, 59), tzinfo=UTC)
        available = [part for part in sellable if part.created_at <= cutoff]
        part_weights = []
        for part in available:
            in_eur = part.price * START_RATE_TO_EUR[part.currency.code]
            weight = 1 / in_eur**0.6
            months, factor = SEASONS.get(part.category.code, (set(), 1.0))
            if day.month in months:
                weight *= factor
            if part.condition != "new":
                weight *= 0.6
            part_weights.append(weight)

        month_rates = rates[(day.year, day.month)]
        for _ in range(_poisson(rng, mean)):
            customer = rng.choices(active, [c["_weight"] for c in active])[0]
            kind = customer["customer_type"]
            channel = _channel(rng, kind, day)
            currency = COUNTRIES[customer["country_code"]][1]

            line_count = {"retail": 1, "workshop": 2, "fleet": 3}[kind] + min(_poisson(rng, 0.9), 5)
            chosen = []
            while len(chosen) < min(line_count, len(available)):
                part = rng.choices(available, part_weights)[0]
                if part not in chosen:
                    chosen.append(part)

            discount = CUSTOMER_TYPES[kind][2]
            if channel == "online" and day.month in (3, 9):
                discount += 5.0  # spring and autumn online promotions
            lines = []
            for number, part in enumerate(chosen, start=1):
                in_eur = part.price * START_RATE_TO_EUR[part.currency.code] * PRICE_LEVEL[day.year]
                unit_price = round(in_eur / month_rates[currency], 2)
                base_pieces = PIECES.get(part.category.code, 1)
                quantity = max(1, base_pieces + rng.choice([-1, 0, 0, 0, 1])) if base_pieces > 1 else 1
                if kind == "fleet":
                    quantity *= rng.choice([1, 2, 2, 3])
                amount = round(quantity * unit_price * (1 - discount / 100), 2)
                lines.append({
                    "line_number": number,
                    "part_id": part.part_id,
                    "sku": part.sku,
                    "warehouse_code": part.warehouse.code,
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "discount_pct": discount,
                    "line_amount": amount,
                })

            returned_chance = 0.06 if any(p.category.code.startswith("ELE") for p in chosen) else 0.025
            roll = rng.random()
            status = "cancelled" if roll < 0.02 else "returned" if roll < 0.02 + returned_chance else "completed"

            orders.append({
                "ordered_at": _order_time(rng, channel, day),
                "status": status,
                "channel": channel,
                "currency_code": currency,
                "exchange_rate_to_eur": month_rates[currency],
                "customer": {k: v for k, v in customer.items() if not k.startswith("_")},
                "lines": lines,
                "order_amount": round(sum(line["line_amount"] for line in lines), 2),
            })
        day += timedelta(days=1)

    # Number the orders by time, as a shop system would.
    orders.sort(key=lambda order: order["ordered_at"])  # stable, so equal times keep their order
    numbers_per_year = {}
    for order_id, order in enumerate(orders, start=1):
        year = order["ordered_at"].year
        numbers_per_year[year] = numbers_per_year.get(year, 0) + 1
        order["order_id"] = order_id
        order["order_number"] = f"SO-{year}-{numbers_per_year[year]:06d}"
    return orders
