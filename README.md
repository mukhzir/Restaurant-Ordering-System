# Restaurant Ordering System

Place an order, change a menu price, and the original receipt still adds up. This Python and MySQL terminal app was built for CS4092. Its four tables track customers, dishes, orders, and the price paid for each dish.

## Try a checkout

With Docker and Docker Compose running, clone the repository and launch the app. The first run builds the Python client and seeds MySQL with eight menu items and three sample customers.

```sh
git clone https://github.com/mukhzir/Restaurant-Ordering-System.git
cd Restaurant-Ordering-System
docker compose run --build --rm app
```

1. Choose **1** to see the available menu. Baklava is item **6** at **$4.25** and a soft drink is item **7** at **$2.49**.
2. Choose **3** and enter customer **3**. Enter item **6**, quantity **1**, twice. Enter item **7**, quantity **1**, then press Enter at the next item prompt.
3. The total is **$10.99**. Choose **4** for customer **3** to see the receipt. It has two lines, with both pieces of baklava on the same line.
4. Choose **5** to exit. Run `docker compose down` to stop the database. The demo keeps orders in a project-specific Docker volume for your next visit.

The database runs on the Compose network with no host port published. The bundled app account and password are for this local demo.

## What a receipt preserves

Each line in `order_item` stores its quantity and its unit price at checkout. Order history reads that saved price. The order header and all its lines commit together, so a failed line rolls back the whole purchase.

The integration suite sends keystrokes to the same terminal app and checks the committed MySQL rows. It exercises a repeated item followed by a menu price change, a sold-out basket, and a failed second line after the first line has been written. Run it from the repository root. Each test removes its own fixtures.

```sh
docker compose run --build --rm -T app python -m unittest discover -s tests -v
```

## Run with an existing MySQL installation

Use a MySQL 8 server with the database name `cs4092_restaurant` available for a fresh installation. Open [the schema and seed data](sql/database.sql) in MySQL Workbench and execute it once. For an existing initialized copy, proceed directly to the app.

Install the Python dependency with `python -m pip install -r requirements.txt`. Set `DB_USER` and `DB_PASSWORD` in your environment for an account with read and write access to the database, then run `python src/app.py`. The app defaults to `localhost`, port `3306`, and database `cs4092_restaurant`. Override these with `DB_HOST`, `DB_PORT`, and `DB_NAME` as needed.

Explore the original [database diagram](docs/Diagram.pdf), [relational schema](docs/Relational%20Schema.pdf), and [reporting queries](sql/queries.sql) for sales totals and item-level order history.
