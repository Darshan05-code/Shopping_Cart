"""
Shopping Cart System
=====================
- Product Catalog  -> implemented as an ARRAY (Python list) of Product objects
- Shopping Cart     -> implemented as a LINKED LIST of CartNode objects
- Features: add/update/remove cart items, totals, discounts, tax,
            display cart, save/load cart (JSON persistence)
"""

import json
import os
from dataclasses import dataclass, asdict


# ---------------------------------------------------------------------------
# 1. PRODUCT CATALOG (ARRAY-BASED)
# ---------------------------------------------------------------------------

@dataclass
class Product:
    product_id: int
    name: str
    price: float
    category: str = "General"


class ProductCatalog:
    """Array (list) based catalog of available products."""

    def __init__(self):
        self.products = []  # <-- the array

    def add_product(self, product_id, name, price, category="General"):
        if self.find_product(product_id):
            print(f"Product ID {product_id} already exists.")
            return
        self.products.append(Product(product_id, name, price, category))

    def find_product(self, product_id):
        for p in self.products:                # linear search over the array
            if p.product_id == product_id:
                return p
        return None

    def display_catalog(self):
        print("\n--- PRODUCT CATALOG ---")
        print(f"{'ID':<5}{'Name':<20}{'Price':<10}{'Category':<15}")
        print("-" * 50)
        for p in self.products:
            print(f"{p.product_id:<5}{p.name:<20}{p.price:<10.2f}{p.category:<15}")
        print()


# ---------------------------------------------------------------------------
# 2. SHOPPING CART (LINKED LIST BASED)
# ---------------------------------------------------------------------------

class CartNode:
    """A single node in the cart's linked list."""

    def __init__(self, product_id, name, price, quantity):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.quantity = quantity
        self.next = None


class ShoppingCart:
    """Singly linked list used to store items currently in the cart."""

    TAX_RATE = 0.08          # 8% tax
    DISCOUNT_THRESHOLD = 100  # spend over this amount to get a discount
    DISCOUNT_RATE = 0.10      # 10% discount

    def __init__(self, catalog: ProductCatalog):
        self.head = None      # head of the linked list
        self.catalog = catalog

    # ---------- Core linked-list operations ----------

    def add_item(self, product_id, quantity=1):
        product = self.catalog.find_product(product_id)
        if not product:
            print(f"Product ID {product_id} not found in catalog.")
            return

        # If item already exists in cart, just update quantity
        node = self._find_node(product_id)
        if node:
            node.quantity += quantity
            print(f"Updated quantity for '{product.name}' -> {node.quantity}")
            return

        new_node = CartNode(product.product_id, product.name, product.price, quantity)

        if self.head is None:
            self.head = new_node
        else:
            current = self.head
            while current.next:
                current = current.next
            current.next = new_node

        print(f"Added '{product.name}' (x{quantity}) to cart.")

    def update_item(self, product_id, quantity):
        node = self._find_node(product_id)
        if not node:
            print(f"Product ID {product_id} not in cart.")
            return
        if quantity <= 0:
            self.remove_item(product_id)
            return
        node.quantity = quantity
        print(f"Set '{node.name}' quantity to {quantity}.")

    def remove_item(self, product_id):
        prev = None
        current = self.head

        while current:
            if current.product_id == product_id:
                if prev is None:
                    self.head = current.next
                else:
                    prev.next = current.next
                print(f"Removed '{current.name}' from cart.")
                return
            prev = current
            current = current.next

        print(f"Product ID {product_id} not in cart.")

    def _find_node(self, product_id):
        current = self.head
        while current:
            if current.product_id == product_id:
                return current
            current = current.next
        return None

    # ---------- Totals / discount / tax ----------

    def subtotal(self):
        total = 0.0
        current = self.head
        while current:
            total += current.price * current.quantity
            current = current.next
        return total

    def discount(self):
        sub = self.subtotal()
        return sub * self.DISCOUNT_RATE if sub >= self.DISCOUNT_THRESHOLD else 0.0

    def tax(self):
        taxable_amount = self.subtotal() - self.discount()
        return taxable_amount * self.TAX_RATE

    def grand_total(self):
        return self.subtotal() - self.discount() + self.tax()

    # ---------- Display ----------

    def display_cart(self):
        print("\n--- SHOPPING CART ---")
        if not self.head:
            print("Cart is empty.\n")
            return

        print(f"{'ID':<5}{'Name':<20}{'Price':<10}{'Qty':<6}{'Line Total':<12}")
        print("-" * 55)
        current = self.head
        while current:
            line_total = current.price * current.quantity
            print(f"{current.product_id:<5}{current.name:<20}"
                  f"{current.price:<10.2f}{current.quantity:<6}{line_total:<12.2f}")
            current = current.next

        print("-" * 55)
        print(f"{'Subtotal:':<41}{self.subtotal():.2f}")
        print(f"{'Discount:':<41}-{self.discount():.2f}")
        print(f"{'Tax (8%):':<41}{self.tax():.2f}")
        print(f"{'GRAND TOTAL:':<41}{self.grand_total():.2f}\n")

    # ---------- Save / Load ----------

    def save_cart(self, filepath="cart.json"):
        items = []
        current = self.head
        while current:
            items.append({
                "product_id": current.product_id,
                "name": current.name,
                "price": current.price,
                "quantity": current.quantity
            })
            current = current.next

        with open(filepath, "w") as f:
            json.dump(items, f, indent=4)
        print(f"Cart saved to '{filepath}'.")

    def load_cart(self, filepath="cart.json"):
        if not os.path.exists(filepath):
            print(f"No saved cart found at '{filepath}'.")
            return

        with open(filepath, "r") as f:
            items = json.load(f)

        self.head = None  # reset current cart
        for item in items:
            new_node = CartNode(item["product_id"], item["name"],
                                 item["price"], item["quantity"])
            if self.head is None:
                self.head = new_node
            else:
                current = self.head
                while current.next:
                    current = current.next
                current.next = new_node

        print(f"Cart loaded from '{filepath}'.")


# ---------------------------------------------------------------------------
# 3. DEMO / SAMPLE USAGE
# ---------------------------------------------------------------------------

def demo():
    # Build catalog (array)
    catalog = ProductCatalog()
    catalog.add_product(1, "Laptop", 799.99, "Electronics")
    catalog.add_product(2, "Wireless Mouse", 19.99, "Electronics")
    catalog.add_product(3, "Notebook", 2.50, "Stationery")
    catalog.add_product(4, "Desk Lamp", 24.99, "Home")
    catalog.display_catalog()

    # Build cart (linked list)
    cart = ShoppingCart(catalog)
    cart.add_item(1, 1)     # 1 Laptop
    cart.add_item(2, 2)     # 2 Mice
    cart.add_item(3, 5)     # 5 Notebooks
    cart.display_cart()

    # Update / remove
    cart.update_item(3, 10)   # buy more notebooks
    cart.remove_item(2)       # remove mouse
    cart.add_item(4, 1)       # add lamp
    cart.display_cart()

    # Save and reload
    cart.save_cart("cart.json")
    new_cart = ShoppingCart(catalog)
    new_cart.load_cart("cart.json")
    new_cart.display_cart()


if __name__ == "__main__":
    demo()
