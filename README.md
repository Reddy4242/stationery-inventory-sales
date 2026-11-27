# Stationery Shop Inventory and Sales Management

A Python and Flask application for managing stationery products, sales, and stock deliveries. Product and sales records are stored in MongoDB Atlas. The project includes a browser interface, authenticated JSON endpoints, and an optional terminal interface.

## Live demo

[Open the application](https://stationery-inventory-sales.onrender.com)

- Username: `stationery_demo_user`
- Password: `REDDI4242`

The demo uses fictional sample records in a separate database. Visitors share one demo account and can change its products and stock. Free hosting may take about a minute to wake up after inactivity.

## Features

- Add products with ID, name, price, stock, and duplicate-ID validation.
- Record sales, reject invalid quantities or insufficient stock, and retain the sale price and timestamp.
- Receive deliveries and update the selected product's stock.
- View products, sales history, total revenue, average sale value, and low-stock alerts.
- Sign in and out with an owner account; protect shop pages and API endpoints with a login session.
- View a practice book catalogue scraped from Books to Scrape. Its fictional GBP prices are separate from shop prices.

The terminal interface also supports CSV product import, inventory and sales export, stock sorting, sales summaries by product, and daily revenue reports.

## Technology and structure

Python, Flask, Jinja, HTML/CSS, MongoDB Atlas, PyMongo, NumPy, pandas, Requests, BeautifulSoup, unittest, Git, and Render/Gunicorn.

| File or folder | Purpose |
| --- | --- |
| `app.py` | Web routes, authentication, form handling, and JSON responses |
| `inventory.py` | Product validation, deliveries, and CSV import |
| `sales.py` | Stock checks and sale record creation |
| `database.py` | MongoDB connection and product/sales persistence |
| `reports.py` | Stock and sales reports and CSV export |
| `catalogue.py` | Download and extract the practice book catalogue |
| `main.py`, `shop.py`, `storage.py` | Optional terminal interface and local JSON backup |
| `templates/`, `static/` | Jinja templates and shared CSS |
| `tests/` | Automated tests with isolated sample data and mocked services |

## Local setup

Requirements: Python (tested with 3.14), a MongoDB Atlas database user, and an Atlas IP access entry for the machine running the application. Open PowerShell in the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Set these variables in the same terminal session used to start Flask. The website login credentials are separate from the Atlas database credentials.

```powershell
$env:SECRET_KEY = (.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))")
$env:MONGODB_URI = (.\.venv\Scripts\python.exe -c "from getpass import getpass; print(getpass('Atlas connection URI: '))")
$env:OWNER_USERNAME = Read-Host "Website username"
$env:OWNER_PASSWORD_HASH = (.\.venv\Scripts\python.exe -c "from getpass import getpass; from werkzeug.security import generate_password_hash; print(generate_password_hash(getpass('Website password: ')))")
.\.venv\Scripts\python.exe -m flask --app app run
```

Open <http://127.0.0.1:5000/> and sign in with the website credentials you chose. In the Atlas URI, replace credential placeholders completely, including angle brackets; URL-encode special characters in credentials. Keep your own database credentials and session key private.

`MONGODB_DATABASE` is optional and defaults to `stationery_shop`. To use a separate local database, set it before starting the app:

```powershell
$env:MONGODB_DATABASE = "stationery_shop_local"
```

The Atlas user must have access to the selected database. Environment variables set this way last for the current terminal session.

## Terminal interface

With `MONGODB_URI` (and optionally `MONGODB_DATABASE`) set, run:

```powershell
.\.venv\Scripts\python.exe main.py
```

Choose **4. Quit** to save the terminal session to Atlas and create a local `shop_data.json` backup. The web interface saves successful changes immediately to Atlas. The terminal interface is a local administrative tool and does not use the website login.

CSV import expects `product_id,name,price,stock` columns. `new_products.csv` contains sample valid, invalid, and duplicate rows for trying the importer.

## API endpoints

| Method | Route | Response |
| --- | --- | --- |
| GET | `/api/products` | Inventory keyed by product ID |
| GET | `/api/products/P001` | One product, or JSON error with status 404 |

Both endpoints require the authenticated session cookie from `/login`. Logged-out requests receive a JSON error with status 401; database failures receive status 503.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Tests cover sales and stock rules, product validation, authentication, protected routes, form submissions, CSV errors, sales reports, and service failures. Database and HTTP dependencies are mocked; the tests do not change Atlas records or download the live catalogue.

## Deployment

The hosted demo uses Render's Python web service with:

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- Environment: `SECRET_KEY`, `MONGODB_URI`, `OWNER_USERNAME`, `OWNER_PASSWORD_HASH`, and `MONGODB_DATABASE=stationery_shop_demo`

The Atlas database user is restricted to the demo database, and the service's outbound IP ranges must be allowed in Atlas.

## Known limitations

- This is a portfolio demonstration, not a production retail system. The published demo account is intentionally shared; do not enter real business or personal data.
- One owner account is supported; registration, password reset, and staff roles are not implemented.
- Stock updates and sale records are saved separately, without a database transaction. Concurrent updates to the same product can overwrite stock changes.
- Dedicated CSRF tokens and login rate limiting are not implemented.
- Deliveries update stock but do not create a separate delivery history.
- Shop prices use whole currency units; the application does not calculate taxes or currency conversion.
- The practice catalogue depends on an external website and displays a service-unavailable message if downloading or parsing fails.
