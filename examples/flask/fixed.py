# examples/flask/fixed.py
from flask import Flask, jsonify, request

app = Flask(__name__)

ORDERS = [
    {"id": 1, "user_id": 111, "tenant_id": "acme", "item": "Laptop", "total": 1500},
    {"id": 2, "user_id": 222, "tenant_id": "beta", "item": "Camera", "total": 900},
    {"id": 3, "user_id": 111, "tenant_id": "acme", "item": "Keyboard", "total": 120},
]

@app.before_request
def fake_auth():
    request.user = {"id": 111, "role": "user", "tenant_id": "acme"}

@app.get("/orders/<int:order_id>")
def get_order(order_id):
    """
    FIX: Verify both owner and tenant match; return 404 if not authorized.
    """
    for o in ORDERS:
        if o["id"] == order_id:
            if o["user_id"] == request.user["id"] and o["tenant_id"] == request.user["tenant_id"]:
                return jsonify(o)
            return jsonify({"error": "Not found"}), 404
    return jsonify({"error": "Not found"}), 404

if __name__ == "__main__":
    app.run(port=5001)
