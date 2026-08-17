import os
import time
import mysql.connector
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for

load_dotenv()

app = Flask(__name__)


# -----------------------------
# MySQL Configuration
# -----------------------------

MYSQL_HOST = os.getenv("MYSQL_HOST", "mysql")
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "rootpassword")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "messages_db")


# -----------------------------
# Database Connection
# -----------------------------

def get_db_connection():
    for attempt in range(10):
        try:
            connection = mysql.connector.connect(
                host=MYSQL_HOST,
                user=MYSQL_USER,
                password=MYSQL_PASSWORD,
                database=MYSQL_DATABASE
            )

            return connection

        except mysql.connector.Error as error:
            print(f"MySQL connection failed: {error}")
            print("Retrying in 3 seconds...")

            time.sleep(3)

    raise Exception("Could not connect to MySQL")


# -----------------------------
# Home Page
# -----------------------------

@app.route("/")
def index():

    connection = get_db_connection()

    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT id, name, message, created_at "
        "FROM messages "
        "ORDER BY id DESC"
    )

    messages = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "index.html",
        messages=messages
    )


# -----------------------------
# Add Message
# -----------------------------

@app.route("/add", methods=["POST"])
def add_message():

    name = request.form.get("name")
    message = request.form.get("message")

    if not name or not message:
        return redirect(url_for("index"))

    connection = get_db_connection()

    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO messages (name, message) VALUES (%s, %s)",
        (name, message)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("index"))


# -----------------------------
# Delete Message
# -----------------------------

@app.route("/delete/<int:message_id>", methods=["POST"])
def delete_message(message_id):

    connection = get_db_connection()

    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM messages WHERE id = %s",
        (message_id,)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("index"))


# -----------------------------
# Health Check
# -----------------------------

@app.route("/health")
def health():

    try:

        connection = get_db_connection()

        cursor = connection.cursor()

        cursor.execute("SELECT 1")

        cursor.fetchone()

        cursor.close()
        connection.close()

        return {
            "status": "healthy",
            "database": "connected"
        }

    except Exception as error:

        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(error)
        }, 500


# -----------------------------
# Run Flask
# -----------------------------

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
