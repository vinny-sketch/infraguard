import os
import random
import time

import psycopg
from flask import Flask, jsonify, request
from psycopg.rows import dict_row

app = Flask(__name__)

DATABASE_URL = os.environ.get("DATABASE_URL")

DEFAULT_QUOTES = [
    {
        "quote": "Great things are done by a series of small things brought together.",
        "author": "Vincent van Gogh"
    },
    {
        "quote": "The secret of getting ahead is getting started.",
        "author": "Mark Twain"
    },
    {
        "quote": "It always seems impossible until it is done.",
        "author": "Nelson Mandela"
    },
    {
        "quote": "Success is the sum of small efforts repeated day in and day out.",
        "author": "Robert Collier"
    },
    {
        "quote": "Learning never exhausts the mind.",
        "author": "Leonardo da Vinci"
    }
]


def get_connection():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not configured")

    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def initialize_database():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not configured")

    for attempt in range(10):
        try:
            with get_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute("""
                        CREATE TABLE IF NOT EXISTS quotes (
                            id SERIAL PRIMARY KEY,
                            quote TEXT NOT NULL,
                            author VARCHAR(150) NOT NULL,
                            created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
                        )
                    """)

                    cursor.execute("SELECT COUNT(*) AS total FROM quotes")
                    result = cursor.fetchone()

                    if result["total"] == 0:
                        cursor.executemany(
                            "INSERT INTO quotes (quote, author) VALUES (%s, %s)",
                            [
                                (item["quote"], item["author"])
                                for item in DEFAULT_QUOTES
                            ]
                        )

            print("Database initialized successfully.")
            return

        except psycopg.OperationalError:
            if attempt == 9:
                raise
            print(f"Database not ready. Retry {attempt + 1}/10...")
            time.sleep(3)


@app.get("/quote")
def get_quote():
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT id, quote, author
                    FROM quotes
                    ORDER BY RANDOM()
                    LIMIT 1
                """)
                quote = cursor.fetchone()

        if quote is None:
            return jsonify({"error": "No quotes available"}), 404

        return jsonify(quote)

    except psycopg.Error:
        app.logger.exception("Failed to retrieve quote")
        return jsonify({"error": "Database operation failed"}), 503


@app.post("/quote")
def add_quote():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "A JSON object is required"}), 400

    quote = data.get("quote")
    author = data.get("author")

    if not isinstance(quote, str) or not quote.strip():
        return jsonify({"error": "Quote must be a non-empty string"}), 400

    if not isinstance(author, str) or not author.strip():
        return jsonify({"error": "Author must be a non-empty string"}), 400

    if len(quote.strip()) > 2000 or len(author.strip()) > 150:
        return jsonify({"error": "Quote or author exceeds the allowed length"}), 400

    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO quotes (quote, author)
                    VALUES (%s, %s)
                    RETURNING id, quote, author
                    """,
                    (quote.strip(), author.strip())
                )
                saved_quote = cursor.fetchone()

        return jsonify(saved_quote), 201

    except psycopg.Error:
        app.logger.exception("Failed to save quote")
        return jsonify({"error": "Database operation failed"}), 503


@app.get("/health")
def health():
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")

        return jsonify({
            "status": "healthy",
            "service": "quotes-api",
            "database": "connected"
        })

    except (psycopg.Error, RuntimeError):
        return jsonify({
            "status": "unhealthy",
            "service": "quotes-api",
            "database": "disconnected"
        }), 503


if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=5000)
