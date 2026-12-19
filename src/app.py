"""LakeWatch web server: receives readings over HTTP and serves the dashboard."""

import hmac
import os
from pathlib import Path

from flask import Flask, jsonify, request

import db
from classify import classify, validate

DEFAULT_DB = Path(__file__).resolve().parent.parent / "lakewatch.db"


def parse_reading(payload):
    """Validate a JSON payload and return a reading ready to store."""
    if not isinstance(payload, dict):
        raise ValueError("body must be a JSON object")
    reading = {name: validate(name, payload.get(name)) for name in ("ph", "turbidity", "temperature")}
    device_id = payload.get("device_id", "unknown")
    if not isinstance(device_id, str) or not 1 <= len(device_id) <= 40:
        raise ValueError("device_id must be 1-40 characters")
    source = payload.get("source", "sensor")
    if source not in ("sensor", "simulated"):
        raise ValueError("source must be 'sensor' or 'simulated'")
    level, reasons = classify(**reading)
    return dict(reading, device_id=device_id, source=source, level=level, reasons=reasons)


def create_app(db_path=DEFAULT_DB, api_key=None):
    """Build the Flask app. If api_key is set, posting requires the X-API-Key header."""
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 4 * 1024
    db.init_db(db_path)

    @app.get("/")
    def dashboard():
        return app.send_static_file("index.html")

    @app.post("/api/readings")
    def add_reading():
        sent = request.headers.get("X-API-Key", "")
        if api_key and not hmac.compare_digest(sent.encode(), api_key.encode()):
            return jsonify(error="invalid API key"), 401
        try:
            reading = parse_reading(request.get_json(silent=True))
        except ValueError as error:
            return jsonify(error=str(error)), 400
        return jsonify(db.insert_reading(db_path, reading)), 201

    @app.get("/api/readings")
    def list_readings():
        limit = request.args.get("limit", 50, type=int)
        return jsonify(db.recent_readings(db_path, max(1, min(limit, 500))))

    return app


if __name__ == "__main__":
    create_app(api_key=os.environ.get("LAKEWATCH_API_KEY")).run(
        host=os.environ.get("LAKEWATCH_HOST", "127.0.0.1"),
        port=int(os.environ.get("LAKEWATCH_PORT", "8000")),
    )
