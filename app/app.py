from flask import Flask, jsonify

app = Flask(__name__)


def add(a, b):
    return a + b


@app.get("/")
def index():
    return jsonify(message="Hello from Jenkins lab")


@app.get("/health")
def health():
    return jsonify(status="ok")
