

# Stationery Shop Inventory and Sales Management 

Description:
A Python and Flask app for stationery shop owners to manage products, record sales, and update stock when deliveries arrive. Product and sales data are stored in MongoDB Atlas

## Live demo

[Open the application](https://stationery-inventory-sales.onrender.com)

- Demo username: `stationery_demo_user`
- Demo password: `REDDI4242`

The free hosting service may take about a minute to wake up after inactivity. This demo uses a separate database from the local shop data.

## Features 
- Add products with validation.
- Record sales and prevent insufficient-stock sales.
- Receive deliveries and update stock.
- View sales history, revenue summary, and low-stock alerts.
- Read inventory through JSON API endpoints.
- View a scraped practice book catalogue.
- Shop-owner login and logout with protected pages and APIs.

## Setup (Windows PowerShell)
- python installed; this project was tested with Python 3.14 
- A MongoDB Atlas cluster, database user, and their current public IP allowed in Atlas.
- A terminal opened in the project folder 


```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```


## Run the app 
Set all four environment variables in the same PowerShell terminal before starting Flask.


OWNER_USERNAME and OWNER_PASSWORD_HASH configure app login and are separate from MongoDB credentials, and all four environment variables must be set in the same terminal


```powershell 

$env:SECRET_KEY = (.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))")
$env:MONGODB_URI = (.\.venv\Scripts\python.exe -c "from getpass import getpass; print(getpass('Paste your complete MongoDB URI: '))")
$env:OWNER_USERNAME = Read-Host "Choose your shop-owner username"
$env:OWNER_PASSWORD_HASH = (.\.venv\Scripts\python.exe -c "from getpass import getpass; from werkzeug.security import generate_password_hash; password = getpass('Choose your app login password: '); password_hash = generate_password_hash(password); print(password_hash)")
.\.venv\Scripts\python.exe -m flask --app app run

```

Enter the complete Atlas URI with your database credentials. Replace password placeholders completely, including angle brackets. URL-encode special characters in credentials.
Keep credentials private. These variables last for the current terminal session.
Open http://127.0.0.1:5000/.




## Tests

Run the automated tests from the project folder:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The 12 automated tests cover sales, inventory, login, route protection, and logout. They do not connect to Atlas.


## Known limitations

- One owner account is supported. Public registration, password reset, and staff roles are not implemented.
- Stock updates and sale records are saved separately, without a database transaction.
- Concurrent users can overwrite stock changes; the app currently assumes one operator.
- Deliveries update stock, but a separate delivery history is not stored.
- Shop prices use whole currency units.
- The practice catalogue uses fictional GBP prices and depends on an external website.