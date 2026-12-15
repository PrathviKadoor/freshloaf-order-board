from flask import Flask, jsonify, request
import os
import json

app = Flask(__name__)

DATA_FILE = "/data/orders.json"

DEFAULT_ORDERS = [
    {"id": 1, "item": "Sourdough loaf", "qty": 2, "status": "ready"},
    {"id": 2, "item": "Chocolate cake", "qty": 1, "status": "baking"},
    {"id": 3, "item": "Cinnamon rolls", "qty": 6, "status": "new"}
]

def load_orders():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as file:
            return json.load(file)

    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w") as file:
        json.dump(DEFAULT_ORDERS, file, indent=2)

    return DEFAULT_ORDERS.copy()

@app.get("/orders")
def get_orders():
    return jsonify(load_orders())

@app.post("/orders")
def add_order():
    data = request.get_json()

    if not data or not data.get("item") or not data.get("qty"):
        return jsonify({"error": "item and qty are required"}), 400

    orders = load_orders()

    new_order = {
        "id": max((order["id"] for order in orders), default=0) + 1,
        "item": data["item"],
        "qty": data["qty"],
        "status": "new"
    }

    orders.append(new_order)

    with open(DATA_FILE, "w") as file:
        json.dump(orders, file, indent=2)

    return jsonify(new_order), 201

@app.get("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

print("CI test"