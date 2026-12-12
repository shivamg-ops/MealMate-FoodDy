"""Menu-driven CLI Application for MealMate Food Delivery Management System."""

import sqlite3
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app.customer import add_customer, delete_customer, list_customers, update_customer  # noqa: E402
from app.database import init_db, setup_logging  # noqa: E402
from app.delivery_partner import add_delivery_partner, list_delivery_partners  # noqa: E402
from app.orders import list_orders, place_order, update_order_status  # noqa: E402
from app.payout import calculate_and_store_payouts  # noqa: E402
from app.restaurant import (  # noqa: E402
    add_restaurant,
    delete_restaurant,
    list_restaurants,
    update_restaurant,
)

logger = setup_logging()


def print_menu() -> None:
    """Display the MealMate CLI menu."""
    print("\n" + "=" * 52)
    print("   MealMate Food Delivery Management System (Kolkata)")
    print("=" * 52)
    print("1.  Add Restaurant")
    print("2.  View Restaurants")
    print("3.  Update Restaurant")
    print("4.  Delete Restaurant")
    print("5.  Add Customer")
    print("6.  View Customers")
    print("7.  Update Customer")
    print("8.  Delete Customer")
    print("9.  Place Order")
    print("10. View Recent Orders")
    print("11. Update Order Status")
    print("12. Add Delivery Partner")
    print("13. View Delivery Partners")
    print("14. Calculate Delivery Partner Payouts (OOP)")
    print("0.  Exit")
    print("=" * 52)


def run_cli() -> None:
    """Run the interactive MealMate CLI loop."""
    init_db()
    while True:
        print_menu()
        choice = input("Enter your choice (0-14): ").strip()
        try:
            if choice == "1":
                name = input("Restaurant Name: ")
                address = input("Address: ")
                cuisine = input("Cuisine Type: ")
                phone = input("Phone: ")
                rating = float(input("Rating (0-5): "))
                rid = add_restaurant(name, address, cuisine, phone, rating)
                print(f"Restaurant added with ID: {rid}")
            elif choice == "2":
                rows = list_restaurants()
                for r in rows[:15]:
                    print(f"[{r['restaurant_id']}] {r['name']} | {r['cuisine_type']} | {r['rating']}*")
                print(f"Total restaurants: {len(rows)}")
            elif choice == "3":
                rid = int(input("Restaurant ID to update: "))
                addr = input("New Address (leave blank to skip): ").strip() or None
                rat_in = input("New Rating (leave blank to skip): ").strip()
                rat = float(rat_in) if rat_in else None
                print("Updated!" if update_restaurant(rid, addr, rat) else "Restaurant not found.")
            elif choice == "4":
                rid = int(input("Restaurant ID to delete: "))
                print("Deleted!" if delete_restaurant(rid) else "Restaurant not found.")
            elif choice == "5":
                name = input("Customer Name: ")
                phone = input("Phone: ")
                email = input("Email (optional): ").strip() or None
                address = input("Address: ")
                cid = add_customer(name, phone, email, address)
                print(f"Customer added with ID: {cid}")
            elif choice == "6":
                rows = list_customers()
                for c in rows[:15]:
                    print(f"[{c['customer_id']}] {c['name']} | {c['phone']} | {c['address']}")
                print(f"Total customers: {len(rows)}")
            elif choice == "7":
                cid = int(input("Customer ID to update: "))
                addr = input("New Address (leave blank to skip): ").strip() or None
                phone = input("New Phone (leave blank to skip): ").strip() or None
                print("Updated!" if update_customer(cid, addr, phone) else "Customer not found.")
            elif choice == "8":
                cid = int(input("Customer ID to delete: "))
                print("Deleted!" if delete_customer(cid) else "Customer not found.")
            elif choice == "9":
                cid = int(input("Customer ID: "))
                rid = int(input("Restaurant ID: "))
                item_name = input("Item Name: ")
                qty = int(input("Quantity: "))
                price = float(input("Unit Price: "))
                oid = place_order(cid, rid, [(item_name, qty, price)])
                print(f"Order placed with ID: {oid}")
            elif choice == "10":
                for o in list_orders(10):
                    print(
                        f"[{o['order_id']}] {o['customer_name']} -> {o['restaurant_name']} | "
                        f"INR {o['total_amount']} | {o['status']}"
                    )
            elif choice == "11":
                oid = int(input("Order ID: "))
                status = input("New Status (Pending/Preparing/Out for Delivery/Delivered/Cancelled): ")
                print("Updated!" if update_order_status(oid, status) else "Order not found.")
            elif choice == "12":
                name = input("Partner Name: ")
                phone = input("Phone: ")
                ptype = input("Type (full_time / part_time): ").strip()
                vehicle = input("Vehicle Number: ")
                salary = float(input("Base Salary (0 for part_time): "))
                pid = add_delivery_partner(name, phone, ptype, vehicle, salary)
                print(f"Delivery Partner added with ID: {pid}")
            elif choice == "13":
                for p in list_delivery_partners():
                    print(
                        f"[{p['partner_id']}] {p['name']} | {p['partner_type']} | "
                        f"Base: INR {p['base_salary']}"
                    )
            elif choice == "14":
                month = input("Payout Month (YYYY-MM, default 2026-11): ").strip() or "2026-11"
                payouts = calculate_and_store_payouts(month)
                for p in payouts:
                    print(
                        f"{p['name']} ({p['partner_type']}): Deliveries={p['total_deliveries']}, "
                        f"On-Time={p['on_time_percentage']}%, Base=INR {p['base_pay']}, "
                        f"Bonus=INR {p['bonus_amount']}, Total=INR {p['total_payout']}"
                    )
            elif choice == "0":
                print("Goodbye! Thank you for using MealMate.")
                break
            else:
                print("Invalid choice. Please enter a number between 0 and 14.")
        except (ValueError, sqlite3.Error) as exc:
            logger.error("CLI Error: %s", exc)
            print(f"Error: {exc}")


if __name__ == "__main__":
    run_cli()
