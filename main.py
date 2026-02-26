import os
import json
import uuid
from flask import Flask, request, jsonify
from google.cloud import firestore
from google.cloud import pubsub_v1

app = Flask(__name__)
db = firestore.Client(database="YOUR_DATABASE_ID")
publisher = pubsub_v1.PublisherClient()

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "YOUR_PROJECT_ID")
TOPIC_ID = "YOUR_PUB/SUB_TOPIC_ID"

@app.route("/order", methods=["POST"])
def place_order():
    data = request.get_json()
    order_id = str(uuid.uuid4())
    
    print(f"🍔 Received order: {order_id}", flush=True)

    # 1. Save to Firestore
    db.collection("orders").document(order_id).set({
        "user": data["user"],
        "item": data["item"],
        "price": data["price"],
        "status": "Pending"
    })

    # 2. Publish to Pub/Sub
    topic_path = publisher.topic_path(PROJECT_ID, TOPIC_ID)
    payload = {"order_id": order_id, "price": data["price"]}
    publisher.publish(topic_path, json.dumps(payload).encode("utf-8"))
    
    return jsonify({"message": "Order Confirmed!", "order_id": order_id}), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)