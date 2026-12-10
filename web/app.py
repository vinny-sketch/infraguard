import os

import requests
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

QUOTES_API_BASE_URL = os.environ.get("QUOTES_API_BASE_URL")


@app.get("/")
def home():
    # The homepage must remain available even when the Quotes API is down.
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
                width: calc(100% - 80px);
                text-align: center;
                margin: 20px;
            }
            h1 { color: #38bdf8; }
            .quote {
                font-size: 22px;
                line-height: 1.6;
            }
            .author { color: #94a3b8; }
            form { margin-top: 30px; }
            input {
                box-sizing: border-box;
                width: 100%;
                padding: 12px;
                margin: 8px 0;
                border: 1px solid #475569;
                border-radius: 8px;
                background: #0f172a;
                color: white;
            }
            button {
                background: #0284c7;
                color: white;
                border: none;
                padding: 12px 24px;
                border-radius: 8px;
                cursor: pointer;
                margin-top: 10px;
            }
            button:hover { background: #0369a1; }
            .message { margin-top: 15px; }
            .success { color: #4ade80; }
            .error { color: #f87171; }
            a { color: #38bdf8; }
        </style>
    </head>
    <body>
        <div class="card">
            <h1>InfraGuard</h1>
            <p>Microservices Inspiration</p>

            <p class="quote" id="quote" aria-live="polite">
                Loading today's quote...
            </p>
            <p class="author" id="author"></p>
            <p class="message error" id="quote-status" role="status"></p>

            <button type="button" id="refresh-quote">
                Get another quote
            </button>

            <p>Powered by quotes-api</p>

            <hr style="border-color:#475569; margin:30px 0;">

            <h2>Share an inspiring quote</h2>

            <form method="POST" action="/submit">
                <input
                    type="text"
                    name="quote"
                    placeholder="Enter your quote"
                    maxlength="2000"
                    required
                >
                <input
                    type="text"
                    name="author"
                    placeholder="Author's name"
                    maxlength="150"
                    required
                >
                <button type="submit">Submit Quote</button>
            </form>
        </div>

        <script>
            async function loadQuote() {
                const quoteElement = document.getElementById("quote");
                const authorElement = document.getElementById("author");
                const statusElement = document.getElementById("quote-status");

                const controller = new AbortController();
                const timeoutId = window.setTimeout(
                    () => controller.abort(),
                    4000
                );

                quoteElement.textContent = "Loading today's quote...";
                authorElement.textContent = "";
                statusElement.textContent = "";

                try {
                    const response = await fetch("/api/quote", {
                        method: "GET",
                        headers: { "Accept": "application/json" },
                        signal: controller.signal
                    });

                    const data = await response.json().catch(() => ({}));

                    if (!response.ok) {
                        throw new Error("Quotes API request failed");
                    }

                    if (
                        !data ||
                        typeof data.quote !== "string" ||
                        typeof data.author !== "string"
                    ) {
                        throw new Error("Invalid quote response");
                    }

                    quoteElement.textContent = '"' + data.quote + '"';
                    authorElement.textContent = "— " + data.author;

                } catch (error) {
                    quoteElement.textContent =
                        "Quotes are unavailable right now.";
                    authorElement.textContent = "";
                    statusElement.textContent =
                        "Please try again shortly.";
                } finally {
                    window.clearTimeout(timeoutId);
                }
            }

            document
                .getElementById("refresh-quote")
                .addEventListener("click", loadQuote);

            loadQuote();
        </script>
    </body>
    </html>
    """)


@app.post("/submit")
def submit_quote():
    if not QUOTES_API_BASE_URL:
        return "Quotes are unavailable right now.", 503

    quote = request.form.get("quote", "").strip()
    author = request.form.get("author", "").strip()

    if not quote or not author:
        return "Both quote and author are required.", 400

    try:
        response = requests.post(
            f"{QUOTES_API_BASE_URL.rstrip('/')}/quote",
            json={"quote": quote, "author": author},
            timeout=5
        )
        response.raise_for_status()

    except requests.HTTPError:
        if response.status_code == 400:
            return (
                "The quote could not be saved. Please check your input.",
                400
            )

        app.logger.exception("Quotes API returned an HTTP error")
        return "Quotes are unavailable right now. Please try again shortly.", 503

    except requests.RequestException:
        app.logger.exception("Quotes API is unavailable during submission")
        return "Quotes are unavailable right now. Please try again shortly.", 503

    return """
    <html>
    <body style="background:#101827;color:white;font-family:Arial;text-align:center;padding:60px">
        <h2 style="color:#4ade80">Quote submitted successfully!</h2>
        <p>Your quote has been saved.</p>
        <a href="/" style="color:#38bdf8">Return to InfraGuard</a>
    </body>
    </html>
    """, 201


@app.get("/health")
def health():
    return jsonify({
        "status": "healthy",
        "service": "web"
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
