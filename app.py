"""Unit converter API - ESOF401 Final Assignment."""
import json
import logging
import os
import random
import sys
import time
import math

from flask import Flask, jsonify, request, g
from prometheus_client import (CONTENT_TYPE_LATEST, Counter, Histogram,
                               generate_latest)

STUDENT_ID = os.getenv("STUDENT_ID", "CHANGE_ME")  # shown in every log line


# ---------- structured JSON logging ----------
class JsonFormatter(logging.Formatter):
    def format(self, record):
        entry = {
            "time": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
            "level": record.levelname,
            "message": record.getMessage(),
            "student_id": STUDENT_ID,
        }
        entry.update(getattr(record, "extra_fields", {}))
        return json.dumps(entry)


handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter())
logger = logging.getLogger("converter")
logger.setLevel(logging.INFO)
logger.addHandler(handler)
logger.propagate = False


def log(level, msg, **fields):
    logger.log(level, msg, extra={"extra_fields": fields})


# ---------- Prometheus metrics ----------
REQUESTS = Counter("http_requests_total", "Total HTTP requests",
                   ["method", "endpoint", "status"])
LATENCY = Histogram("http_request_duration_seconds",
                    "Request latency in seconds", ["endpoint"])

# ---------- app ----------
app = Flask(__name__)

# every unit expressed in a base unit (metres, grams)
LENGTH = {"m": 1.0, "km": 1000.0, "mi": 1609.344, "ft": 0.3048}
MASS = {"g": 1.0, "kg": 1000.0, "lb": 453.592, "oz": 28.3495}


@app.before_request
def start_timer():
    g.start = time.time()


@app.after_request
def record_metrics(response):
    endpoint = request.url_rule.rule if request.url_rule else "unknown"
    if endpoint != "/metrics":
        REQUESTS.labels(request.method, endpoint, response.status_code).inc()
        LATENCY.labels(endpoint).observe(time.time() - g.start)
    return response


@app.get("/health")
def health():
    return jsonify(
        status="ok",
        students=[
            {
                "name": "MOHAMMED ATRAOUI",
                "student_id": "20222022563"
            },
            {
                "name": "SALAHEDDINE CAMEL",
                "student_id": "20232022025"
            },
            {
                "name": "KHALIL KORAICHI",
                "student_id": "20232022092"
            }
        ]
    )


@app.get("/units")
def units():
    return jsonify(length=list(LENGTH), mass=list(MASS))


@app.get("/convert")
def convert():
    src = request.args.get("from")
    dst = request.args.get("to")
    raw_value = request.args.get("value")

    # Check that all required parameters are provided.
    if not src or not dst or raw_value is None or raw_value == "":
        log(logging.WARNING, "missing conversion parameters")
        return jsonify(error="value, from, and to parameters are required"), 400

    # Check that the value is a valid number.
    try:
        value = float(raw_value)
    except ValueError:
        log(logging.WARNING, "invalid value received", value=raw_value)
        return jsonify(error="value must be a number"), 400

    # Reject NaN and positive/negative infinity.
    if not math.isfinite(value):
        log(logging.WARNING, "non-finite value received", value=raw_value)
        return jsonify(error="value must be a finite number"), 400

    # Perform conversion when both units belong to the same category.
    for table in (LENGTH, MASS):
        if src in table and dst in table:
            result = value * table[src] / table[dst]

            log(
                logging.INFO,
                "conversion done",
                src=src,
                dst=dst,
                value=value
            )

            return jsonify(result=round(result, 4), unit=dst)

    log(logging.WARNING, "unsupported unit pair", src=src, dst=dst)
    return jsonify(error="unsupported or mismatched units"), 400


@app.get("/report")
def report():
    """Simulates a heavy job: slow, and fails ~30% of the time (demo traffic)."""
    time.sleep(random.uniform(0.3, 2.0))
    if random.random() < 0.3:
        log(logging.ERROR, "report generation failed", reason="simulated failure")
        return jsonify(error="report failed"), 500
    log(logging.INFO, "report generated")
    return jsonify(status="report ready")


@app.get("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


if __name__ == "__main__":
    log(logging.INFO, "application starting")
    app.run(host="0.0.0.0", port=5000)
