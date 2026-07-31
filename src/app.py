"""Restaurant Ordering System - CS4092 Final Project."""

import os
from decimal import Decimal, InvalidOperation

import mysql.connector
from mysql.connector import Error


DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "cs4092_restaurant"),
}


def get_connection():
    """Create and return a MySQL connection."""
    return mysql.connector.connect(**DB_CONFIG)


def view_menu():
    """Display all available menu items."""
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            SELECT item_id, item_name, category, price
            FROM menu_item
            WHERE available = TRUE
            ORDER BY category, item_name
            """
        )
        rows = cursor.fetchall()

        print("\nAvailable Menu")
        print("-" * 60)
        for item_id, name, category, price in rows:
            print(f"{item_id:<4} {name:<25} {category:<12} ${price:.2f}")
    finally:
        cursor.close()
        connection.close()


def add_menu_item():
    """Insert a new menu item."""
    name = input("Item name: ").strip()
    category = input("Category: ").strip()

    if not name or not category:
        print("Name and category are required.")
        return

    try:
        price = Decimal(input("Price: ").strip())
        if price < 0:
            raise ValueError
    except (InvalidOperation, ValueError):
        print("Enter a valid price.")
        return

    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO menu_item (item_name, category, price, available)
            VALUES (%s, %s, %s, TRUE)
            """,
            (name, category, price),
        )
        connection.commit()
        print("Menu item added.")
    except Error:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def place_order():
    """Create an order with one or more menu items."""
    try:
        customer_id = int(input("Customer ID: ").strip())
    except ValueError:
        print("Enter a valid customer ID.")
        return

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT customer_id FROM customer WHERE customer_id = %s",
            (customer_id,),
        )
        if cursor.fetchone() is None:
            print("Customer was not found.")
            return

        selected_items = []
        print("Enter item IDs. Press Enter when finished.")

        while True:
            item_text = input("Item ID: ").strip()
            if item_text == "":
                break

            try:
                item_id = int(item_text)
                quantity = int(input("Quantity: ").strip())
                if quantity <= 0:
                    raise ValueError
            except ValueError:
                print("Enter valid positive numbers.")
                continue

            cursor.execute(
                """
                SELECT item_id, item_name, price
                FROM menu_item
                WHERE item_id = %s AND available = TRUE
                """,
                (item_id,),
            )
            item = cursor.fetchone()

            if item is None:
                print("That item is not available.")
                continue

            # If the same item is entered twice, combine the quantities.
            existing = next(
                (entry for entry in selected_items if entry["item_id"] == item_id),
                None,
            )
            if existing:
                existing["quantity"] += quantity
            else:
                selected_items.append(
                    {
                        "item_id": item["item_id"],
                        "item_name": item["item_name"],
                        "price": item["price"],
                        "quantity": quantity,
                    }
                )

        if not selected_items:
            print("No items were selected.")
            return

        total = sum(
            item["price"] * item["quantity"] for item in selected_items
        )

        cursor.execute(
            """
            INSERT INTO customer_order (customer_id, total_amount)
            VALUES (%s, %s)
            """,
            (customer_id, total),
        )
        order_id = cursor.lastrowid

        for item in selected_items:
            cursor.execute(
                """
                INSERT INTO order_item
                    (order_id, item_id, quantity, price_at_order)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    order_id,
                    item["item_id"],
                    item["quantity"],
                    item["price"],
                ),
            )

        connection.commit()
        print(f"Order {order_id} was placed. Total: ${total:.2f}")

    except Error:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def view_order_history():
    """Display a customer's orders and ordered items."""
    try:
        customer_id = int(input("Customer ID: ").strip())
    except ValueError:
        print("Enter a valid customer ID.")
        return

    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            SELECT
                co.order_id,
                co.order_date,
                mi.item_name,
                oi.quantity,
                oi.price_at_order,
                co.total_amount
            FROM customer_order co
            JOIN order_item oi ON co.order_id = oi.order_id
            JOIN menu_item mi ON oi.item_id = mi.item_id
            WHERE co.customer_id = %s
            ORDER BY co.order_date DESC, co.order_id, mi.item_name
            """,
            (customer_id,),
        )
        rows = cursor.fetchall()

        if not rows:
            print("No orders were found for this customer.")
            return

        print("\nOrder History")
        print("-" * 85)
        for order_id, order_date, name, quantity, price, total in rows:
            print(
                f"Order {order_id} | {order_date} | {name} | "
                f"Qty: {quantity} | Item price: ${price:.2f} | "
                f"Order total: ${total:.2f}"
            )
    finally:
        cursor.close()
        connection.close()


def main():
    """Display the main program menu."""
    while True:
        print("\nRestaurant Ordering System")
        print("1. View menu")
        print("2. Add menu item")
        print("3. Place order")
        print("4. View customer order history")
        print("5. Exit")

        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                view_menu()
            elif choice == "2":
                add_menu_item()
            elif choice == "3":
                place_order()
            elif choice == "4":
                view_order_history()
            elif choice == "5":
                print("Goodbye.")
                break
            else:
                print("Choose a number from 1 to 5.")
        except Error as error:
            print(f"Database error: {error}")


if __name__ == "__main__":
    main()
