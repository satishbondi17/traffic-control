from flask import Flask, render_template, jsonify
import random

app = Flask(__name__)

# Dummy vehicle data (replace with your YOLO detection later)
vehicle_data = {
    "cars": 0,
    "trucks": 0,
    "buses": 0,
    "motorcycles": 0
}

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/metrics")
def metrics():
    # simulate detection
    vehicle_data["cars"] = random.randint(10,20)
    vehicle_data["trucks"] = random.randint(1,5)
    vehicle_data["buses"] = random.randint(0,3)
    vehicle_data["motorcycles"] = random.randint(0,4)

    total = sum(vehicle_data.values())

    return jsonify({
        "cars": vehicle_data["cars"],
        "trucks": vehicle_data["trucks"],
        "buses": vehicle_data["buses"],
        "motorcycles": vehicle_data["motorcycles"],
        "total": total
    })


if __name__ == "__main__":
    app.run(debug=True)