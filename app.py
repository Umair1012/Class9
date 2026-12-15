import os

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template
import mysql.connector
from mysql.connector import Error


load_dotenv()

app = Flask(__name__)


def database_connection():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.environ["MYSQL_USER"],
        password=os.environ["MYSQL_PASSWORD"],
        database=os.environ["MYSQL_DATABASE"],
        connection_timeout=5,
    )


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/db-check")
def db_check():
    try:
        connection = database_connection()
        if not connection.is_connected():
            return jsonify(status="error", message="MySQL connection failed"), 503

        cursor = connection.cursor()
        cursor.execute("SELECT 1")
        cursor.fetchone()
        return jsonify(status="ok", message="Connected to MySQL")
    except (Error, KeyError, ValueError) as error:
        app.logger.error("MySQL connection check failed: %s", error)
        return jsonify(status="error", message="Unable to connect to MySQL"), 503
    finally:
        if "cursor" in locals():
            cursor.close()
        if "connection" in locals() and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
