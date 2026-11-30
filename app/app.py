import os
import mysql.connector
from flask import Flask, request, jsonify

app = Flask(__name__)

def get_db():
    return mysql.connector.connect(
        host=os.environ["DB_HOST"],
        database=os.environ["MYSQL_DATABASE"],
        user=os.environ["MYSQL_USER"],
        password=os.environ["MYSQL_PASSWORD"]
    )

@app.route("/")
def home():
    return jsonify({"message": "2-Tier Flask + MySQL Stack is Live!"})

@app.route("/incidents", methods=["GET", "POST"])
def incidents():
    conn = get_db()
    cur = conn.cursor()
    if request.method == "POST":
        data = request.get_json()
        cur.execute(
            "INSERT INTO incidents (service_name, status) VALUES (%s, %s);",
            (data["service"], data["status"])
        )
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({"message": "Incident saved to MySQL"}), 201

    cur.execute("SELECT id, service_name, status, created_at FROM incidents ORDER BY id DESC;")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify([{"id": r[0], "service": r[1], "status": r[2], "time": str(r[3])} for r in rows])

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
