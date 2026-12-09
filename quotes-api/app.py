from flask import Flask, jsonify
import random

app = Flask(__name__)

quotes = [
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

@app.get("/quote")
def get_quote():
    return jsonify(random.choice(quotes))

@app.get("/health")
def health():
    return jsonify({
        "status": "healthy",
        "service": "quotes-api"
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
