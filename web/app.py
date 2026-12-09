import os
import requests
from flask import Flask, render_template_string, jsonify

app = Flask(__name__)

QUOTES_URL = os.environ.get("QUOTES_URL")

@app.get("/")
def home():
    if not QUOTES_URL:
        return "QUOTES_URL environment variable is not configured.", 503

    try:
        response = requests.get(QUOTES_URL, timeout=5)
        response.raise_for_status()
        quote = response.json()

        return render_template_string("""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>InfraGuard - Daily Inspiration</title>
            <style>
                body {
                    font-family: Arial, sans-serif;
                    background: #101827;
                    color: white;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    min-height: 100vh;
                    margin: 0;
                }
                .card {
                    background: #1e293b;
                    padding: 40px;
                    border-radius: 16px;
                    max-width: 600px;
                    text-align: center;
                    margin: 20px;
                }
                h1 { color: #38bdf8; }
                .quote {
                    font-size: 22px;
                    line-height: 1.6;
                }
                .author { color: #94a3b8; }
            </style>
        </head>
        <body>
            <div class="card">
                <h1>InfraGuard</h1>
                <p>Microservices Inspiration</p>
                <p class="quote">"{{ quote.quote }}"</p>
                <p class="author">— {{ quote.author }}</p>
                <p>Powered by quotes-api</p>
                <a href="/" style="color:#38bdf8">Get another quote</a>
            </div>
        </body>
        </html>
        """, quote=quote)

    except requests.RequestException:
        return "The quotes API is currently unavailable.", 503
    except (ValueError, KeyError, TypeError):
        return "The quotes API returned an invalid response.", 502

@app.get("/health")
def health():
    return jsonify({
        "status": "healthy",
        "service": "web"
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
