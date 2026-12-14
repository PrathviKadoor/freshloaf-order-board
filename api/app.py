from flask import Flask, jsonify
import os
app = Flask(__name__)

# Demo key for the FreshLoaf order board (fake, for training only)
API_KEY = os.getenv("API_KEY")

ORDERS = [
    {"id": 1, "item": "Sourdough loaf", "qty": 2, "status": "ready"},
    {"id": 2, "item": "Chocolate cake", "qty": 1, "status": "baking"},
    {"id": 3, "item": "Cinnamon rolls", "qty": 6, "status": "new"},
]


@app.get("/orders")
def orders():
    return jsonify(ORDERS)


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
