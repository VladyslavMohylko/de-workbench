# de-workbench

A small practice workshop for **data engineering** and **data analysis**, on your own computer. You need almost no experience to start.

You will take data from one place, store it, clean it, and answer questions with it. That is what data engineers and analysts do at work, only with bigger data. There are two ways through it:

- **Build the pipeline yourself** (data engineering): your database starts empty. Start with [section 9](#9-your-project-build-the-pipeline).
- **Skip to the analysis** (data analysis): `make etl` fills the database with a ready-made pipeline, and a [100-exercise SQL challenge](docs/da-challenge.md) waits for you. Start with [section 8](#8-short-on-time-the-data-analyst-track). It works well with Power BI.

**See it first:** [watch the video tour](video/de-workbench-tour.mp4) (under 3 minutes, with sound). On GitHub, the link opens a page where you can play or download it. The small pipeline in the video is only a demonstration, made before `make etl` existed.

**In a hurry?** Install [Docker Desktop, git and make](#2-what-you-need-to-install), then go to the [quick start](#3-quick-start).

## Contents

1. [What is this?](#1-what-is-this)
2. [What you need to install](#2-what-you-need-to-install)
3. [Quick start](#3-quick-start)
4. [Addresses and logins](#4-addresses-and-logins)
5. [Your first 15 minutes](#5-your-first-15-minutes)
6. [A tour of Zeppelin](#6-a-tour-of-zeppelin)
7. [The data provider: web page and API](#7-the-data-provider-web-page-and-api)
8. [Short on time? The data analyst track](#8-short-on-time-the-data-analyst-track)
9. [Your project: build the pipeline](#9-your-project-build-the-pipeline)
10. [All commands](#10-all-commands)
11. [What is kept, and what is lost](#11-what-is-kept-and-what-is-lost)
12. [Change ports or the password](#12-change-ports-or-the-password)
13. [When something goes wrong](#13-when-something-goes-wrong)
14. [Project structure](#14-project-structure)
15. [For the maintainer](#15-for-the-maintainer)

---

## 1. What is this?

Three programs run on your computer and talk to each other:

| Program | What it does |
|---|---|
| **Data provider** | Plays the role of another company. It offers a catalog of 100 car parts, as a web page for people and as an API for programs, and two years of orders of these parts through the same API. |
| **Apache Zeppelin** | Your workplace. You write Python and SQL in the browser and see the results right below your code. |
| **Postgres** | The database, where your data is stored in tables. |

```mermaid
flowchart LR
    API["Data provider<br/>100 car parts"]
    subgraph PG["Postgres database"]
        direction LR
        ODS["ods<br/>raw data"] --> TDM["tdm<br/>clean tables"] --> DWH["dwh<br/>tables for reports"]
    end
    YOU["You, in Zeppelin<br/>Python and SQL"]
    API -- "1. fetch, page by page" --> YOU
    YOU -- "2. save and transform" --> PG
    PG -- "3. ask questions" --> YOU
```

Some words you will meet everywhere:

- **API**: a web address made for programs. You open a web page and get a picture; a program opens an API address and gets data.
- **JSON**: the text format in which the API sends its data. It looks like `{"name": "Water Pump", "price": 72.9}`.
- **SQL**: the language for talking to a database.
- **Schema**: a folder for tables inside a database. Yours has three, and they start empty: `ods`, `tdm` and `dwh`. `make etl` can fill them for you.
- **ETL**: Extract, Transform, Load. Fetch data, change its shape, store it. Also called a **pipeline**.
- **Docker**: a tool that runs programs in closed boxes, so you do not have to install each program yourself.
- **Image** and **container**: an image is the packed program, a container is that program running.
- **Volume**: a storage box that belongs to Docker. It keeps your data when a container stops or is replaced.

On the data engineering track, nothing is finished for you: the tables and the pipeline are your job, and this page shows you the way. On the data analyst track, `make etl` builds them, and the questions are your job.

---

## 2. What you need to install

**Your computer**

- About 10 GB of free disk space. The workbench itself needs about 5 GB while it is being built, the rest is for Docker Desktop.
- 8 GB of memory or more. The workbench used about 1 GB in our test.
- Internet for the first start, which downloads about 1.2 GB.

You type commands in a **terminal**, a window for text commands. Type or paste one line, press Enter, and wait until it is done.

### macOS

1. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/). Choose "Apple Silicon" for a Mac with an M1 or newer chip, or "Intel chip" for an older one. The Apple menu > **About This Mac** tells you which one you have.
2. Open Docker Desktop and wait until it says that it is running.
3. Open the **Terminal** app and install `git` and `make`:

   ```bash
   xcode-select --install
   ```

   A window opens. Click **Install** and wait. If it says the tools are already installed, that is fine.

Continue with [Check your tools](#check-your-tools).

### Windows (WSL2)

**WSL2** gives you a real Linux inside Windows. You will type all commands there, not in PowerShell.

1. Open **PowerShell as administrator** (right-click it in the Start menu) and run:

   ```powershell
   wsl --install
   ```

   Restart the computer when it asks. Then open **Ubuntu** from the Start menu and choose a user name and password. You do not see the password while you type it. That is normal.

2. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/) and keep the option "Use WSL 2" switched on.
3. Open Docker Desktop, go to **Settings > Resources > WSL integration**, switch on **Ubuntu**, and click **Apply**.
4. In the **Ubuntu** window, install `git` and `make`:

   ```bash
   sudo apt update
   sudo apt install -y git make
   ```

> **Important:** keep the project inside Linux, in your home folder `~`. Do not put it under `/mnt/c/...` (your Windows disk). It is much slower there and can cause strange errors.

### Check your tools

```bash
git --version
make --version
docker ps
```

The first two print a version number. `docker ps` prints a line that starts with `CONTAINER ID`. If you get an error instead, see [When something goes wrong](#13-when-something-goes-wrong).

---

## 3. Quick start

Copy these lines into your terminal (on Windows: the **Ubuntu** window):

```bash
cd ~
git clone https://github.com/oleksbdev/de-workbench.git
cd de-workbench
make start
```

The first time, Docker downloads and builds everything. Expect **5 to 15 minutes**, or longer on slow internet. Later starts take about half a minute.

When it is ready, you see this:

```text
Everything is running. Open these in your browser:

  Zeppelin           http://localhost:8080   (no login needed)
  Car parts page     http://localhost:8000
  API documentation  http://localhost:8000/docs
  Postgres           host localhost, port 5433, database workbench
                     user engineer, password engineer
                     (inside Zeppelin: host postgres, port 5432)

Begin with the notebook "Start Here" in Zeppelin. To stop: make stop
```

Finished for today? Your work is kept:

```bash
make stop
```

Next time, open Docker Desktop, then:

```bash
cd ~/de-workbench
make start
```

---

## 4. Addresses and logins

| What | Open in your browser | Login |
|---|---|---|
| Zeppelin | <http://localhost:8080> | none |
| Car parts page | <http://localhost:8000> | none |
| API documentation | <http://localhost:8000/docs> | none |

### The same thing has two addresses

This confuses almost everybody once. `localhost` means "this computer". Each container is like a small computer of its own. So inside Zeppelin, `localhost` means the Zeppelin container, and the API is not there.

| What | From your computer (browser, terminal) | From inside Zeppelin (your notebooks) |
|---|---|---|
| API | `http://localhost:8000` | `http://data-provider:8000` |
| Postgres | host `localhost`, port `5433` | host `postgres`, port `5432` |

The database name is `workbench`, the user is `engineer`, and the password is `engineer`. They are the same in both places.

In Zeppelin you rarely type these values, because they are already set up:

- `os.environ["PROVIDER_URL"]` holds the address of the API.
- `psycopg2.connect()` with empty brackets connects to the database.
- `%postgres` paragraphs are connected from the start.

Everything is reachable from your own computer only, not from your network.

---

## 5. Your first 15 minutes

1. Run `make start` and open <http://localhost:8080>.
2. Click **Start Here** in the list on the home page.
3. Read the first box. Then click into the box **Hello, Python** and press **Shift + Enter**. Its status changes to `FINISHED`, and the result appears below the code.
4. Continue from top to bottom, one box at a time. You will:
   - install three Python libraries (this takes about half a minute, or more on slow internet),
   - fetch the first page of car parts from the API,
   - connect to the database,
   - list the three empty schemas.
5. Look at the same data as a web page: <http://localhost:8000>.

If every box says `FINISHED`, your workbench works. Now make your own notebook (see below) and start with [your project](#9-your-project-build-the-pipeline).

---

## 6. A tour of Zeppelin

A **notebook** (Zeppelin also says *note*) is a page made of boxes called **paragraphs**. Each paragraph holds some code and shows its result below.

**Create a notebook:** click **Create new Note** on the home page, type a name such as `My pipeline`, leave the default interpreter on `python`, and click **Create**.

**Run a paragraph:** press **Shift + Enter**, or click the small triangle at its top right. Your changes are saved automatically.

### The first line chooses the language

| First line | What you write below it | Example |
|---|---|---|
| `%python` | Python code | `print("hello")` |
| `%postgres` | SQL for your database | `SELECT 1;` |
| `%sh` | terminal commands, inside the Zeppelin container | `ls` |
| `%md` | text with simple formatting, for your notes | `**bold**` |

Use one language per paragraph.

### Good to know

- **The first run is slower.** After a start, the first paragraph of each kind needs a few extra seconds.
- **Variables are shared.** What you create in one `%python` paragraph can be used in the next. After a restart the variables are gone, so run the paragraphs again from the top.
- **Your results from SQL** are shown as a table. `%postgres` shows at most 1000 rows.
- **Python is version 3.14**, in its plain form. Tips from the internet that start with `!` or `%`, such as `!pip install` or `%matplotlib inline`, are for a different tool (Jupyter) and give an error here. Use a `%sh` paragraph instead.

### Install a Python library

A **library** is extra code written by others. Install one in a `%sh` paragraph. You need to do it only once:

```text
%sh
pip install requests pandas psycopg2-binary
```

### Draw a chart

For a table made with `%postgres`, or with `z.show(...)` from Python, click the small chart icons above the result.

To draw with Python, first install `matplotlib` in a `%sh` paragraph (`pip install matplotlib`). Then end your paragraph with these two last lines:

```text
%python
import matplotlib.pyplot as plt

plt.bar(["in stock", "out of stock"], [3, 1])
z.show(plt)
plt.close()
```

Use `z.show(plt)`, not `plt.show()`, which may show nothing. Without `plt.close()` you see the chart twice.

### Where are my files?

| What | Where |
|---|---|
| Your notebooks | In the project folder, in `zeppelin/notebooks/`. Each notebook is one `.zpln` file, named `<notebook name>_<note id>.zpln`. A folder in Zeppelin is a folder there too. |
| Files your code creates, for example `open("parts.json", "w")` | Inside the Zeppelin container, in `/data/files` |

Zeppelin saves a notebook to its file as you work, including the outputs of the paragraphs you ran.

**Share a notebook** through git, like any other file of the project:

```bash
git add zeppelin/notebooks
git commit -m "Add my notebook"
git push
```

**Get notebooks from others** with `git pull`, then `make restart-zeppelin`. Zeppelin reads the folder when it starts.

Notebooks deleted in Zeppelin go to `zeppelin/notebooks/~Trash/`, which git ignores.

To copy your files out of the container, run in the project folder:

```bash
mkdir -p ~/workbench-backup
docker compose cp zeppelin:/data/files ~/workbench-backup/
```

---

## 7. The data provider: web page and API

### The web page

<http://localhost:8000> shows the catalog as a table. Click a value to change it. **Enter** saves, **Esc** cancels. The button in the **Fits** column shows the cars a part fits, and more details.

A change is visible in the API at once. That lets you practise what happens when the source data changes.

> **WARNING: opening or refreshing this page throws away all edits.**
> The catalog goes back to its 100 default parts each time the page loads, also in a second tab. The button **Reset to defaults** does the same.
>
> So to test a change: edit a value, **leave the page open without refreshing it**, go to Zeppelin, and fetch the data again.

Everyone who uses this provider sees the same data. If the page is refreshed while your code is still fetching, some pages can hold edited parts and others the defaults. Just fetch again.

The provider has no database. Its data is only in memory. Your own tables in Postgres are not affected by a reset.

### What one part looks like

Each part is one big record with smaller records and lists inside. This is part 1, shortened:

```json
{
  "part_id": 1,
  "sku": "FLT-AIR-0001",
  "name": "Engine Air Filter",
  "category": {"code": "FLT-AIR", "name": "Air Filters", "parent_name": "Filters"},
  "manufacturer": {"name": "Kaminari Electric", "country_code": "JP", "website": "https://kaminari.example.com"},
  "country_of_production": {"code": "MX", "name": "Mexico", "region": "North America"},
  "price": 26.5,
  "currency": {"code": "GBP", "name": "British Pound"},
  "quantity_on_hand": 240,
  "is_available": true,
  "warehouse": {"code": "BHX-01", "city": "Birmingham", "country_code": "GB"},
  "tags": ["filter", "service"],
  "compatibility": [
    {
      "vendor": "Mazda",
      "model": "CX-5",
      "year_of_production": 2019,
      "body_type": "suv",
      "engine": {"code": "PE-VPS", "fuel_type": "petrol", "displacement_l": 2.0, "power_hp": 165}
    }
  ],
  "updated_at": "2023-09-13T08:56:00Z"
}
```

The full record also has `oem_number`, `description`, `supplier`, `material`, `weight_kg`, `dimensions_mm`, `condition`, `warranty_months` and `created_at`.

`compatibility` lists the cars a part fits, from 1 to 6. `is_available` is calculated: it is `true` when `quantity_on_hand` is above 0.

### Pages

The API does not give you all 100 parts at once. It gives you **pages**, like a book. This is called **pagination**, and most real APIs do it.

```text
http://localhost:8000/api/v1/parts?page=1&page_size=10
```

- `page`: which page you want. The first is 1.
- `page_size`: how many parts per page. The default is **10**, the maximum is **50**. So you can never get everything with one call, and you need a loop.

So with the default size, 100 parts make 10 pages. The answer looks like this:

```json
{"page": 1, "page_size": 10, "total_items": 100, "total_pages": 10, "has_next": true, "items": []}
```

(In the real answer, `items` holds the 10 parts.)

To get everything, start at page 1, keep the `items`, and add 1 to `page` until `has_next` is `false`. A page after the last one is not an error: `items` is just empty. A wrong value such as `page_size=51` gives an error with the number **422**, and a text that says what is wrong.

### Orders

The API also has **two years of sales**: every order of 2024 and 2025, with its customer and its lines. The paging works exactly as for the parts:

```text
http://localhost:8000/api/v1/orders?page=1&page_size=50
```

There are 14,663 orders, so with the maximum page size that is 294 pages. One order, shortened:

```json
{
  "order_id": 1,
  "order_number": "SO-2024-000001",
  "ordered_at": "2024-01-01T07:06:20Z",
  "status": "completed",
  "channel": "counter",
  "currency_code": "EUR",
  "exchange_rate_to_eur": 1.0,
  "customer": {"customer_id": 138, "name": "Parts Corner Leipzig 2", "customer_type": "retail",
               "city": "Leipzig", "country_code": "DE", "customer_since": "2021-06-28"},
  "lines": [
    {"line_number": 1, "part_id": 17, "sku": "AC-CMP-0017", "warehouse_code": "RTM-01",
     "quantity": 1, "unit_price": 557.06, "discount_pct": 0.0, "line_amount": 557.06}
  ],
  "order_amount": 557.06
}
```

- Amounts are in the customer's own currency. `exchange_rate_to_eur` converts them to euros: multiply.
- `status` is `completed`, `cancelled` (stopped before delivery) or `returned` (sent back and refunded).
- The orders are made up by the data provider when it starts, always the same ones. Editing the catalog does not change them: they are history.

### The OpenAPI page

<http://localhost:8000/docs> describes every address of the API. **OpenAPI** is the standard format for such descriptions. You can also try the API there, without writing code:

1. Click the line **GET /api/v1/parts** (or **GET /api/v1/orders**).
2. Click **Try it out**.
3. Change `page` or `page_size` if you like, then click **Execute**.
4. Scroll down a little. You see the address that was called, the code `200` (it worked), and the data.

Opening this page does not reset the catalog.

---

## 8. Short on time? The data analyst track

Here you **skip the pipeline** and go straight to the analysis. One command fills all three schemas for you:

```bash
make etl
```

It starts the database and the data provider if needed, runs for less than a minute, and then stops. It:

1. fetches the catalog and two years of orders from the API, page by page,
2. stores them as raw JSON in `ods`,
3. splits them into 20 clean tables in `tdm` (the design from [section 9](#9-your-project-build-the-pipeline), plus customers and orders),
4. builds a **star schema** for reports in `dwh`.

You can run it again at any time. It fetches everything again and rebuilds `tdm` and `dwh`. Tables and views you create yourself are not touched; keep them in a schema of your own, for example `CREATE SCHEMA sandbox;`.

### What is in `dwh`

| Table | One row is | Rows |
|---|---|---|
| `fact_sales` | one order line: one part in one order, 2024 and 2025 | 43,293 |
| `fact_stock_daily` | one part on one day on which you ran `make etl` | 100 per day |
| `dim_date` | one calendar day | whole years |
| `dim_customer` | one customer | 416 |
| `dim_part` | one part, with category, manufacturer and supplier written out | 100 |
| `dim_vehicle` | one car: brand, model, year, body, engine | 52 |
| `bridge_part_vehicle` | one part that fits one car | 245 |
| `dim_warehouse` | one warehouse | 5 |
| `dim_currency` | one currency | 4 |

**The diagram** with every column, key and description: [docs/dwh-erd.md](docs/dwh-erd.md). Every table and column also has a description in the database, which most SQL tools show.

Two things to know before you add up money:

- **Revenue** is `net_amount_eur` of the rows with `is_revenue = true` (completed orders). Cancelled and returned orders are in the table too.
- Orders are in the customer's own currency. `net_amount` is in that currency; `net_amount_eur` is converted with the rate of that month. Add up `net_amount_eur`, never `net_amount` of different currencies.

### Connect Power BI

Power BI Desktop runs on Windows. If the workbench runs in WSL on the same computer:

1. In Power BI: **Home > Get data > More... > PostgreSQL database > Connect**.
2. **Server**: `localhost:5433`. **Database**: `workbench`. **Data Connectivity mode**: Import. Click **OK**.
3. Choose **Database** on the left, enter user `engineer` and password `engineer`, and click **Connect**.
4. If Power BI says it cannot connect with encryption, click **OK** to connect without it. The database only accepts connections from your own computer.
5. In the **Navigator**, tick the `dwh` tables and click **Load**.

Then open the **Model view** and compare it with [the diagram](docs/dwh-erd.md):

- Each `customer_id`, `part_id`, `warehouse_code` and `currency_code` of a fact table points to the dimension with the same column. `order_date_key` and `snapshot_date_key` point to `dim_date.date_key`. Power BI usually finds these from the foreign keys; drag a line yourself where one is missing.
- Mark `dim_date` as the date table (**Table tools > Mark as date table**, column `full_date`), so time intelligence such as year-to-date works.
- `bridge_part_vehicle` links parts and cars, many to many. To filter sales by car brand, set the relationship between `dim_part` and `bridge_part_vehicle` to filter in **both** directions. Totals per brand then add up to more than the total, because one part fits several brands.

Other tools (DBeaver, DataGrip, Excel) use the same values: host `localhost`, port `5433`, database `workbench`, user and password `engineer`. Power BI in a Windows virtual machine on a Mac cannot reach `localhost` of the Mac: see `POSTGRES_BIND` in [section 12](#12-change-ports-or-the-password).

### Questions to start with

The data has patterns worth finding. Some questions a manager would ask:

1. How did revenue develop month by month, and how much did 2025 grow over 2024?
2. Which category groups and parts bring the most revenue, and which grow fastest?
3. Which countries, customer types and channels buy what? Is online taking over from phone?
4. When do customers order: which weekdays, hours and seasons? Which parts sell in winter, which in summer?
5. How many new customers come each month, and how many of them keep ordering? Who stopped?
6. Which parts are returned most often?
7. What do discounts cost, and do the online promotions in March and September work?
8. How much of the growth in euros is only exchange rates?
9. Which parts will run out before the supplier can deliver new ones?
10. Which car brands does the business depend on?

### The SQL challenge

[docs/da-challenge.md](docs/da-challenge.md) has **100 exercises in 10 days**, from `SELECT *` to window functions, cohorts and market baskets. Each exercise says exactly which columns to return, so you can check your result against [the expected results](docs/da-challenge-answers.md). If you are stuck, [the reference queries](docs/da-challenge-queries.md) show one way to do each one.

The expected results assume the default catalog: open the catalog page once (that resets it), then run `make etl`.

### Good to know

- **The orders are made up**, by the data provider, from a fixed starting value. So everyone gets the same 14,663 orders from 2024-01-01 to 2025-12-31, and the same answers. They never change, also when you edit the catalog.
- **Edits on the catalog page** reach `dim_part` and the stock after the next `make etl`.
- **Stock history** grows by one day each day you run `make etl`.
- **After `make clean`** the database is empty again. Run `make etl` to fill it.
- **Want to build the pipeline yourself later?** [Section 9](#9-your-project-build-the-pipeline) uses the same table names, so start from an empty database: `make clean` (this deletes all database tables, see [section 11](#11-what-is-kept-and-what-is-lost)).

---

## 9. Your project: build the pipeline

You move the data through three schemas. Each one has one job:

| Step | Schema | Its job |
|---|---|---|
| 1 | `ods` | Keep the raw data **exactly as it arrived**. If you make a mistake later, you can start again from here. |
| 2 | `tdm` | **Clean and split** the data into small tables. Each fact is stored only once. |
| 3 | `dwh` | **Reshape** the data so that questions are easy to answer. |

The examples below give you a start, not the whole solution. Paste them into your own notebook. They need the libraries from the **Start Here** notebook.

> This is the data engineering track. `make etl` (the [analyst track](#8-short-on-time-the-data-analyst-track)) builds tables with the same names. If you ran it, start from an empty database first: `make clean`.

Start with the catalog, as below. Once that works, add the second source, the orders (see [Orders](#orders)): customers, orders and order lines are three more tables in `tdm`, and sales are the most important fact table in `dwh`.

The notebook **extract** shows one way to do the first part of Step 1: it fetches every page and saves each part as raw JSON in the table `ods.raw_parts`. Run its paragraphs from top to bottom. Each run of the insert paragraph adds all 100 parts again, so empty the table first (`TRUNCATE ods.raw_parts;`) if you run it a second time.

### Step 1: raw data into `ods`

One simple table is enough: one row per part, with the whole record in a `jsonb` column (a column type that stores JSON).

```sql
%postgres
CREATE TABLE IF NOT EXISTS ods.parts_raw (
    part_id   integer     PRIMARY KEY,
    payload   jsonb       NOT NULL,
    loaded_at timestamptz NOT NULL DEFAULT now()
);
```

A **primary key** is the column that identifies a row. Two rows can never have the same value there.

This saves the **first page only**:

```python
%python
import os
import psycopg2
import requests
from psycopg2.extras import Json

url = os.environ["PROVIDER_URL"] + "/api/v1/parts"
response = requests.get(url, params={"page": 1}, timeout=30)
response.raise_for_status()  # stop here if the API reported an error
page = response.json()

connection = psycopg2.connect()
with connection, connection.cursor() as cursor:  # saves everything at the end, or nothing if there is an error
    for part in page["items"]:
        cursor.execute(
            """
            INSERT INTO ods.parts_raw (part_id, payload)
            VALUES (%s, %s)
            ON CONFLICT (part_id)
            DO UPDATE SET payload = EXCLUDED.payload, loaded_at = now()
            """,
            (part["part_id"], Json(part)),
        )
connection.close()

print("Saved", len(page["items"]), "parts. Is there another page?", page["has_next"])
```

You should see `Saved 10 parts. Is there another page? True`.

**Your turn:** add a loop that fetches all pages. Then `SELECT count(*) FROM ods.parts_raw;` should give 100.

### Step 2: clean tables in `tdm`

Look into the JSON with SQL. `->` goes into a nested record, and `->>` takes a value out as text:

```sql
%postgres
SELECT part_id,
       payload->>'name'                 AS part_name,
       payload->'manufacturer'->>'name' AS manufacturer,
       (payload->>'price')::numeric     AS price
FROM ods.parts_raw
ORDER BY part_id
LIMIT 5;
```

The same manufacturer appears on many parts. In `tdm` you store it **once**, and each part only points to it. This is called **normalising**. If a website changes, you fix one row instead of many.

Here is one complete small table as an example:

```sql
%postgres
CREATE TABLE IF NOT EXISTS tdm.manufacturer (
    manufacturer_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name            text    NOT NULL UNIQUE,
    country_code    char(2) NOT NULL,
    website         text
);

INSERT INTO tdm.manufacturer (name, country_code, website)
SELECT DISTINCT
       payload->'manufacturer'->>'name',
       payload->'manufacturer'->>'country_code',
       payload->'manufacturer'->>'website'
FROM ods.parts_raw
ON CONFLICT (name)
DO UPDATE SET country_code = EXCLUDED.country_code, website = EXCLUDED.website;

SELECT * FROM tdm.manufacturer ORDER BY name;
```

`GENERATED ALWAYS AS IDENTITY` means that Postgres gives each row its own number. The numbers may have gaps. That is normal.

`compatibility` is a list. This turns each entry of the list into its own row:

```sql
%postgres
SELECT r.part_id,
       v->>'vendor'                    AS vendor,
       v->>'model'                     AS model,
       (v->>'year_of_production')::int AS year_of_production,
       v->'engine'->>'code'            AS engine_code
FROM ods.parts_raw AS r
CROSS JOIN LATERAL jsonb_array_elements(r.payload->'compatibility') AS v
ORDER BY r.part_id, vendor, model
LIMIT 10;
```

For `tags`, a list of plain texts, use `jsonb_array_elements_text` instead.

#### The tables to build

This is one good design with 17 tables. Yours may look different. **Create and fill them in this order**, because a table must exist before another one can point to it.

**PK** is the primary key. **FK** is a **foreign key**: a column that points to a row in another table. The last column shows how many rows you should get from the default catalog, so you can check your work.

| # | Table | Columns | Points to | Rows |
|---|---|---|---|---|
| 1 | `tdm.country` | `country_code` PK, `name`, `region` | | 12 |
| 2 | `tdm.currency` | `currency_code` PK, `name` | | 4 |
| 3 | `tdm.category_group` | `category_group_id` PK, `name` (from `parent_name`) | | 12 |
| 4 | `tdm.manufacturer` | `manufacturer_id` PK, `name`, `country_code`, `website` | | 10 |
| 5 | `tdm.supplier` | `supplier_id` PK, `name`, `contact_email`, `lead_time_days` | | 7 |
| 6 | `tdm.warehouse` | `warehouse_code` PK, `city`, `country_code` | | 5 |
| 7 | `tdm.material` | `material_id` PK, `name` | | 28 |
| 8 | `tdm.tag` | `tag_id` PK, `name` | | 26 |
| 9 | `tdm.vendor` | `vendor_id` PK, `name` (the car brand) | | 21 |
| 10 | `tdm.engine` | `engine_code` PK, `fuel_type`, `displacement_l`, `power_hp` | | 19 |
| 11 | `tdm.category` | `category_code` PK, `name`, `category_group_id` FK | `category_group` | 25 |
| 12 | `tdm.vehicle_model` | `vehicle_model_id` PK, `vendor_id` FK, `name` | `vendor` | 48 |
| 13 | `tdm.vehicle` | `vehicle_id` PK, `vehicle_model_id` FK, `year_of_production`, `body_type`, `engine_code` FK | `vehicle_model`, `engine` | 52 |
| 14 | `tdm.part` | `part_id` PK, `sku`, `oem_number`, `name`, `description`, `category_code` FK, `manufacturer_id` FK, `supplier_id` FK, `country_code` FK, `material_id` FK, `price`, `currency_code` FK, `weight_kg`, `length_mm`, `width_mm`, `height_mm`, `condition`, `warranty_months`, `created_at`, `updated_at` | `category`, `manufacturer`, `supplier`, `country`, `material`, `currency` | 100 |
| 15 | `tdm.stock` | `part_id` PK and FK, `warehouse_code` FK, `quantity_on_hand` | `part`, `warehouse` | 100 |
| 16 | `tdm.part_tag` | `part_id` FK, `tag_id` FK (together the PK) | `part`, `tag` | 215 |
| 17 | `tdm.part_vehicle` | `part_id` FK, `vehicle_id` FK (together the PK) | `part`, `vehicle` | 245 |

Tables 16 and 17 are **link tables**. One part fits many cars, and one car takes many parts, so each row stores one pair.

The same design as a picture. A line means "points to", and the end that looks like a fork is the "many" side:

```mermaid
erDiagram
    category_group ||--o{ category : contains
    category ||--o{ part : classifies
    manufacturer ||--o{ part : makes
    supplier ||--o{ part : delivers
    country ||--o{ part : "is origin of"
    currency ||--o{ part : "prices"
    material |o--o{ part : "is used in"
    part ||--|| stock : has
    warehouse ||--o{ stock : stores
    part ||--o{ part_tag : has
    tag ||--o{ part_tag : labels
    part ||--o{ part_vehicle : fits
    vehicle ||--o{ part_vehicle : accepts
    vendor ||--o{ vehicle_model : builds
    vehicle_model ||--o{ vehicle : "comes as"
    engine ||--o{ vehicle : powers

    part {
        int part_id PK
        text name
        numeric price
        text category_code FK
        int manufacturer_id FK
        int supplier_id FK
        text country_code FK
        int material_id FK
        text currency_code FK
    }
    stock {
        int part_id PK
        text warehouse_code FK
        int quantity_on_hand
    }
    vehicle {
        int vehicle_id PK
        int vehicle_model_id FK
        int year_of_production
        text body_type
        text engine_code FK
    }
    part_vehicle {
        int part_id PK
        int vehicle_id PK
    }
    part_tag {
        int part_id PK
        int tag_id PK
    }
```

#### Traps in the data

Real data is never perfect. Neither is this:

- **Empty values.** 12 parts have no `description` and 7 have no `material`. Electric cars have no `displacement_l`. In a database an empty value is called `NULL`. Use a `LEFT JOIN` to `tdm.material`, or you lose those 7 parts.
- **Missing countries.** `country_of_production` never contains `GB` or `NL`, but warehouses use them. A foreign key from `tdm.warehouse` to `tdm.country` would fail, so the design above keeps that `country_code` as plain text.
- **Two versions of one supplier.** If you edit "Delivery, days" on the web page, only that one part changes. Now the same supplier has two different values. Decide which one wins, for example the one from the part with the newest `updated_at`.

#### Make it safe to run twice

You will run your code again and again. A good pipeline gives the same result every time and never makes duplicates. The word for this is **idempotent**.

- Create tables with `CREATE TABLE IF NOT EXISTS`.
- Insert with `ON CONFLICT ... DO UPDATE`, as in the examples. New rows are added, and existing rows are updated. This is called an **upsert**.
- An upsert never removes anything. If a tag disappears from a part, the old row stays in `tdm.part_tag`. For the two link tables, delete the old rows first, then insert the new ones.

**Test it:** run everything twice. All row counts must stay the same.

### Step 3: tables for reports in `dwh`

Here you build fewer, wider tables. Two words to know:

- A **fact** table holds numbers you can count or add up, such as the stock of each part on each day.
- A **dimension** table describes things, such as a part with its category and manufacturer already written in the same row.

| Suggested table | One row is | Useful columns |
|---|---|---|
| `dwh.dim_part` | one part | name, SKU, category, category group, manufacturer, supplier, condition |
| `dwh.dim_warehouse` | one warehouse | city, country |
| `dwh.dim_vehicle` | one car | vendor, model, year, body type, engine, fuel type |
| `dwh.bridge_part_vehicle` | one part that fits one car | `part_id`, `vehicle_id` |
| `dwh.fact_stock_daily` | one part on one day | quantity, price, currency |

A start for the fact table. It needs your tables `tdm.part` and `tdm.stock`:

```sql
%postgres
CREATE TABLE IF NOT EXISTS dwh.fact_stock_daily (
    snapshot_date    date          NOT NULL,
    part_id          integer       NOT NULL,
    warehouse_code   text          NOT NULL,
    currency_code    char(3)       NOT NULL,
    quantity_on_hand integer       NOT NULL,
    unit_price       numeric(10,2) NOT NULL,
    PRIMARY KEY (snapshot_date, part_id)
);

INSERT INTO dwh.fact_stock_daily
SELECT current_date, p.part_id, s.warehouse_code, p.currency_code, s.quantity_on_hand, p.price
FROM tdm.part  AS p
JOIN tdm.stock AS s ON s.part_id = p.part_id
ON CONFLICT (snapshot_date, part_id)
DO UPDATE SET warehouse_code   = EXCLUDED.warehouse_code,
              currency_code    = EXCLUDED.currency_code,
              quantity_on_hand = EXCLUDED.quantity_on_hand,
              unit_price       = EXCLUDED.unit_price;
```

Run it on different days, and you can see how the stock changes over time.

### Step 4: answer business questions

An example: how much is the stock worth in each warehouse?

```sql
%postgres
SELECT warehouse_code,
       currency_code,
       sum(quantity_on_hand)              AS pieces,
       sum(quantity_on_hand * unit_price) AS stock_value
FROM dwh.fact_stock_daily
WHERE snapshot_date = current_date
GROUP BY warehouse_code, currency_code
ORDER BY warehouse_code, currency_code;
```

With the default catalog, the first row is `BER-01`, `EUR`, 1002 pieces, worth 109225.55.

> Prices are in four currencies. Never add euros to dollars: always group by currency, or convert first.

Now it is your turn. Start at the top, they get harder:

1. How many parts are out of stock? (Default catalog: 22.)
2. Which categories have the most parts out of stock?
3. Which manufacturer offers the most parts?
4. What is the average price per category and currency?
5. Which parts fit a Volkswagen? (Default catalog: 18 parts.)
6. How many parts fit at least one electric car? (Default catalog: 11.)
7. Which suppliers need the longest to deliver, and how many of their parts are out of stock?
8. Which parts fit the most different cars?
9. Which cars have at least one part that is out of stock?
10. How many parts are made in a different country from the home country of their manufacturer?
11. Change a price on the web page and run your pipeline again. Which parts changed, and by how much? (Think about what you must keep to answer this.)

---

## 10. All commands

Run these in your terminal, inside the project folder. `make` alone prints a short help.

| Command | What it does |
|---|---|
| `make start` | Builds what is needed, starts everything, waits until it is ready, and prints the addresses |
| `make stop` | Stops everything. Nothing is deleted |
| `make restart` | Stops and starts again. Use it after you change `.env` |
| `make status` | Shows what is running. `healthy` means ready |
| `make logs` | Shows the messages of all programs. Leave with **Ctrl + C** |
| `make init` | Builds the images and creates the three schemas if they are missing. Safe to repeat |
| `make psql` | Opens a SQL prompt in the terminal. Leave with `\q` |
| `make etl` | Runs the ready-made pipeline: fills `ods`, `tdm` and `dwh` from the API. Safe to repeat |
| `make docs` | For maintainers: writes the `dwh` diagram and the SQL challenge with its answers into `docs/` |
| `make clean` | **Deletes** the database, your files in `/data/files` and your libraries. Notebooks in `zeppelin/notebooks/` are kept. You must type `yes` first |

For one program only, add its name at the end:

| | Data provider | Zeppelin | Postgres |
|---|---|---|---|
| Start | `make start-provider` | `make start-zeppelin` | `make start-postgres` |
| Stop | `make stop-provider` | `make stop-zeppelin` | `make stop-postgres` |
| Restart | `make restart-provider` | `make restart-zeppelin` | `make restart-postgres` |
| Status | `make status-provider` | `make status-zeppelin` | `make status-postgres` |
| Messages | `make logs-provider` | `make logs-zeppelin` | `make logs-postgres` |
| Prepare | `make init-provider` (builds the image) | `make init-zeppelin` (builds the image) | `make init-postgres` (creates missing schemas) |

`make start-zeppelin` also starts the other two, because Zeppelin needs them.

---

## 11. What is kept, and what is lost

| | `make stop`, then `make start` | `make restart` | `make clean` |
|---|---|---|---|
| Your notebooks (files in `zeppelin/notebooks/`) | kept | kept | kept |
| Files in `/data/files` | kept | kept | **deleted** |
| Installed Python libraries | kept | kept | **deleted** |
| Database tables and data | kept | kept | **deleted** (run `make etl` to fill them again) |
| Options changed on Zeppelin's **Interpreter** page | kept | kept, unless you changed `.env` or updated the project | lost |
| Python variables in a notebook | lost | lost | lost |
| Edits on the car parts page | lost | lost | lost |
| Your settings in `.env` | kept | kept | kept |

After you restart the computer, the workbench starts again together with Docker Desktop, unless you had stopped it with `make stop`. Notebooks, files and tables are kept.

Your notebooks are files in the project folder, so `make clean` does not touch them. Before `make clean`, copy out the files in `/data/files` you want to keep (see [Where are my files?](#where-are-my-files)).

**Updating from an older version.** Older versions kept notebooks inside Docker. On the first start after `git pull`, Zeppelin moves them into `zeppelin/notebooks/`, once. A notebook that differs from the project's copy with the same name or note id, such as your edited Start Here, arrives as "Start Here (mine)". The old folder stays in the container as a backup, in `/data/notebooks-before-move`.

---

## 12. Change ports or the password

Your settings are in the file `.env`. The first `make start` creates it. Open it in the terminal:

```bash
nano .env
```

Change a value, then press **Ctrl + O** and **Enter** to save, and **Ctrl + X** to leave.

**Ports.** A port is the number at the end of an address, such as `8080`. If another program already uses one, choose a different number, for example `ZEPPELIN_PORT=8081`. Then run:

```bash
make restart
```

`make` prints the new addresses. Inside Zeppelin nothing changes: it is still `http://data-provider:8000` and `postgres:5432`.

**Database password.** Be careful: the password is stored **inside the database** the first time it starts. If you only change `.env` later, the database keeps the old password, and Zeppelin can no longer connect. Change it in both places, in this order:

1. Run `make psql` and type this, with your own password. Use letters and digits only:

   ```sql
   ALTER USER engineer PASSWORD 'mynewpassword';
   ```

2. Leave with `\q`.
3. Put the same password into `.env`, at `POSTGRES_PASSWORD=`.
4. Run `make restart`.

**Connect from another computer.** The database accepts connections from your own computer only. To reach it from another computer or a virtual machine (for example Power BI in a Windows virtual machine on a Mac), first give it a strong password (above), then set `POSTGRES_BIND=0.0.0.0` in `.env` and run `make restart`. Connect to the IP address of the computer that runs the workbench, port `5433`.

**Database name and user.** Choose `POSTGRES_DB` and `POSTGRES_USER` before your first `make start`. To change them later, you need `make clean`, which deletes your database, files and libraries.

---

## 13. When something goes wrong

Start with these two. They solve or explain most problems:

```bash
make status
make logs
```

### Starting

| What you see | What to do |
|---|---|
| `Docker is installed, but it does not answer` | Open Docker Desktop and wait until it is running. Try again. |
| `Docker is not installed` on Windows, but it is | Docker Desktop > **Settings > Resources > WSL integration**: switch on Ubuntu. Open a new Ubuntu window. |
| `make: command not found` | Install it: see [What you need to install](#2-what-you-need-to-install). |
| `No rule to make target` | You are in the wrong folder, or there is a typing mistake. Run `cd ~/de-workbench` first. |
| `Port 8080 is already used by another program` | Close that program, or [change the port](#12-change-ports-or-the-password). |
| The build stops with a download error | Check your internet and run `make start` again. |
| `no space left on device` | Docker's own disk is full, even if your computer has space left. See [Docker is full](#docker-is-full). |
| The browser cannot open the page | Run `make status`. Wait until it says `healthy`. Use `http://`, not `https://`. |

### Working in Zeppelin

| What you see | What to do |
|---|---|
| `ModuleNotFoundError: No module named 'requests'` | Install the library: see [Install a Python library](#install-a-python-library). |
| `Connection refused` when you call the API | You used `localhost` inside Zeppelin. Use `http://data-provider:8000`. |
| `NameError: name 'url' is not defined` | Variables are lost after a restart. Run the earlier paragraphs again. |
| `relation "..." does not exist` | The table is not there yet, or the schema name is missing. Write `tdm.part`, not `part`. |
| `current transaction is aborted` | An earlier SQL command in Python failed. Run `connection.rollback()`, fix that command, and try again. |
| `ON CONFLICT DO UPDATE command cannot affect row a second time` | Your `SELECT` gives the same key twice. See [Traps in the data](#traps-in-the-data). |
| `SyntaxError: invalid syntax` at a line with `!` | `!pip` does not work here. Use `%sh` and `pip install ...` in its own paragraph. |
| `Unterminated dollar quote` | `%postgres` cannot run functions written between `$$` and `$$`. Use `make psql` for those. |
| A SQL paragraph runs forever | Often a Python connection is still open and blocks the table. Run `connection.close()` in a `%python` paragraph. |
| `password authentication failed` | The password in `.env` and in the database are different. See [Change ports or the password](#12-change-ports-or-the-password). |
| My edit in the catalog is gone | The page was opened or refreshed, and that resets it. See [The web page](#the-web-page). |
| Python hangs, or behaves strangely | Click **anonymous** (top right) > **Interpreter**, and then **Restart** next to `python`. Your notebooks stay, your variables are lost. |

### The ready-made pipeline and Power BI

| What you see | What to do |
|---|---|
| `make etl` says `The pipeline failed` | Read the message above it. Your data from the last good run is still there. Run `make start`, then `make etl` again. |
| `make etl`: `relation ... already exists` or `column ... does not exist` | You built tables with the same names yourself (data engineering track). Run `make clean` (deletes the database), then `make etl`. |
| Power BI says it cannot connect with encryption | Click **OK** to connect without it. The database has no certificate, and it only accepts connections from your own computer. |
| Power BI cannot connect at all | Run `make status`: Postgres must be `healthy`. Use `localhost:5433` as server, not `localhost`. Power BI in a virtual machine: see [Connect from another computer](#12-change-ports-or-the-password). |
| Your result differs from the challenge answers | Open the catalog page once (it resets the catalog), run `make etl`, and run your query again. |

Read the **last line** of an error message first. It usually says what is wrong.

### Docker is full

Docker has its own disk with a size limit. All your Docker projects share it. See what uses the space:

```bash
docker system df
```

Two safe ways to get space back:

- Delete old build leftovers. No project loses data, but the next build of each project takes longer:

  ```bash
  docker builder prune
  ```

- Give Docker a bigger disk: Docker Desktop > **Settings > Resources**.

> **WARNING:** do not run `docker volume prune` or `docker system prune --volumes`. Volumes hold your files, libraries and database, and the data of your other Docker projects.

### Start from zero

This deletes your database, your files in `/data/files` and your installed libraries. Your notebooks in `zeppelin/notebooks/` are kept.

```bash
make clean
make start
```

---

## 14. Project structure

You do not need to open these files to do the exercises. They are short and have comments, so have a look when you are curious.

```text
de-workbench/
├── README.md                   this page
├── Makefile                    the "make ..." commands
├── docker-compose.yml          describes the programs and how they connect
├── .env.example                the default settings (ports, database login)
├── .env                        your own settings, created by the first "make start"
├── data-provider/              the car parts page and its API
│   ├── Dockerfile              how the image is built
│   ├── backend/
│   │   ├── main.py             the API
│   │   ├── models.py           what a car part and an order look like, and which values are allowed
│   │   ├── orders.py           makes up two years of orders, always the same ones
│   │   ├── data/parts.json     the 100 default parts
│   │   └── tests/              automatic tests of the API
│   └── frontend/
│       └── src/                the web page (React)
├── zeppelin/                   your workplace
│   ├── Dockerfile              Zeppelin 0.12.1 with Python 3.14
│   ├── entrypoint.sh           runs each time Zeppelin starts
│   ├── configure_interpreters.py   connects %python, %sh and %postgres
│   ├── move_notebooks.py       moves notebooks of older versions out of Docker, once
│   └── notebooks/              all notebooks: Zeppelin reads and saves them here
├── postgres/
│   └── init.sql                creates the schemas ods, tdm and dwh
├── etl/                        the ready-made pipeline ("make etl")
│   ├── etl.py                  fetches all pages and runs the SQL files below
│   ├── sql/1_ods.sql           raw JSON tables
│   ├── sql/2_tdm.sql           20 clean tables
│   ├── sql/3_dwh.sql           the star schema, with a description of every column
│   ├── erd.py                  draws docs/dwh-erd.md from the database ("make docs")
│   └── challenge.py            the 100 SQL exercises and their queries ("make docs")
├── docs/
│   ├── dwh-erd.md              diagram and description of every dwh table
│   ├── da-challenge.md         the SQL challenge: 10 days x 10 exercises
│   ├── da-challenge-answers.md expected result of each exercise
│   └── da-challenge-queries.md one possible query for each exercise
└── video/
    └── de-workbench-tour.mp4   the video tour
```

Your notebooks are in this folder, in `zeppelin/notebooks/`. Everything else you make lives in three Docker volumes:

| Volume | What is inside |
|---|---|
| `de-workbench_zeppelin-data` | your files |
| `de-workbench_zeppelin-python` | the Python libraries you installed |
| `de-workbench_postgres-data` | the database |

---

## 15. For the maintainer

You do not need this part to do the exercises. It explains a few decisions, for whoever changes this project.

- **Own Zeppelin image.** The official `apache/zeppelin` image takes about 10 GB and has Python 3.7. `zeppelin/Dockerfile` builds one of about 0.9 GB from the official Zeppelin 0.12.1 download, with only the `python`, `sh`, `md`, `postgres` and `angular` interpreters.
- **Plain Python, no IPython.** Zeppelin's IPython mode does not start on Python 3.14, so it is switched off.
- **Libraries are not preinstalled.** Installing them is part of the exercise. They live in the volume `zeppelin-python`. A newer Python version in the image needs a new volume, so install the libraries again after such an update.
- **Pinned images.** The Python, Java and Node images are pinned with `@sha256:...`, so an update does not trigger the big download again. It also means security updates arrive only when you change these values.
- **No logins.** Zeppelin has no password and can run any command. That is why all ports are open to this computer only (`127.0.0.1`). Keep it that way. Only Postgres can be opened up, with `POSTGRES_BIND`, because it has a password.
- **Notebooks are a folder of the project.** `docker-compose.yml` mounts `zeppelin/notebooks/` at `/notebooks`, and Zeppelin stores notes there with `VFSNotebookRepo`, plain files. The default `GitNotebookRepo` would create a `.git` folder inside the project. Zeppelin runs as user id 1000; on a Mac and with WSL's first user this just works, on a Linux user with another id it cannot save. Every note needs its own id (the part after the last `_` in the file name); Zeppelin cannot load two notes with the same id. Zeppelin reads the folder only at start, so after `git pull` run `make restart-zeppelin`.
- **One data reset for all.** The catalog page calls `POST /api/v1/parts/reset` each time it loads.
- **Made-up orders.** `data-provider/backend/orders.py` makes the orders when the server starts (under a second), from the default catalog and a fixed seed, so every computer gets the same 14,663 orders and the challenge answers stay true. Changing that file, the seed or `parts.json` changes the data: then run `make etl` and `make docs` and commit the new `docs/`.
- **The ready-made pipeline** is a separate service (`etl`, in the compose profile `tools`), so `make start` never runs it. `ods.api_parts` keeps every load (that is where the stock history comes from); `tdm` and `dwh` are emptied and filled again in one transaction each, so views on top of them survive and a failed run changes nothing. Its `tdm` follows the 17-table design of section 9.
- **`make docs`** writes `docs/dwh-erd.md` from the database (keys, types and the `COMMENT`s of `etl/sql/3_dwh.sql`) and runs all 100 queries of `etl/challenge.py` to write the expected results. Never edit those files by hand.

Run the API tests from the project folder:

```bash
docker run --rm -v "$PWD/data-provider/backend:/src:ro" python:3.14-slim-bookworm \
  sh -c "cp -r /src /app && cd /app && pip install -q -r requirements-dev.txt && python -m pytest -q -p no:cacheprovider"
```

### What was tested

| | Status |
|---|---|
| macOS on Apple Silicon | The whole workbench, from `make start` to `make clean`, `make etl` and `make docs` |
| The challenge answers | All 100 checked against a second, independent solution written from the questions only, on the `tdm` tables |
| Power BI | **Not tested**: the connection steps follow Microsoft's PostgreSQL connector |
| Intel/AMD images | The API and Zeppelin, on a Mac that imitates such a processor |
| Windows with WSL2 | **Not tested yet** on a real computer |
| Intel Mac | **Not tested yet** on a real computer |
| Time, download and disk space of the first start | **Estimates**, not measured |
