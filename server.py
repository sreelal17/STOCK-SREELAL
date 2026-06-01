"""
╔═══════════════════════════════════════════════════╗
║   INTRADAY BOOST — Upstox API Proxy for Railway   ║
║   Deploy this to Railway → get a public URL       ║
║   HTML files open directly on your phone          ║
╚═══════════════════════════════════════════════════╝
"""
import os
import requests
from flask import Flask, request, Response, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Allow requests from any origin (your phone's file://)

UPSTOX_BASE = "https://api.upstox.com/v2"
PORT = int(os.environ.get("PORT", 8080))


@app.route("/")
def home():
    return jsonify({
        "status": "✓ Intraday Boost Proxy is running",
        "usage": "Send Upstox API calls to /api/<path>",
        "header": "x-upstox-token: YOUR_ACCESS_TOKEN",
        "example": "/api/user/profile",
        "health": "/health"
    })


@app.route("/health")
def health():
    return jsonify({"status": "ok"}), 200


@app.route("/api/<path:upstox_path>", methods=["GET", "POST", "OPTIONS"])
def proxy(upstox_path):
    # Handle CORS preflight
    if request.method == "OPTIONS":
        r = Response("", 200)
        r.headers["Access-Control-Allow-Origin"] = "*"
        r.headers["Access-Control-Allow-Headers"] = "Content-Type, x-upstox-token"
        r.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        return r

    # Get token from custom header (sent by screener HTML)
    token = request.headers.get("x-upstox-token", "")
    if not token:
        return jsonify({"error": "Missing x-upstox-token header"}), 401

    # Forward request to Upstox
    url = f"{UPSTOX_BASE}/{upstox_path}"
    if request.query_string:
        url += "?" + request.query_string.decode()

    try:
        resp = requests.request(
            method=request.method,
            url=url,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
            },
            json=request.get_json(silent=True),
            timeout=15,
        )
        result = Response(
            resp.content,
            status=resp.status_code,
            content_type=resp.headers.get("Content-Type", "application/json"),
        )
        result.headers["Access-Control-Allow-Origin"] = "*"
        return result

    except requests.exceptions.Timeout:
        return jsonify({"error": "Upstox API timed out"}), 504
    except requests.exceptions.ConnectionError:
        return jsonify({"error": "Cannot reach Upstox API"}), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print(f"\n  ⚡ Proxy running → http://localhost:{PORT}\n")
    app.run(host="0.0.0.0", port=PORT, debug=False)
