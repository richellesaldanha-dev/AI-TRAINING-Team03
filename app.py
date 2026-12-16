import os

from flask import Flask, render_template, jsonify, request
from plotly.offline import get_plotlyjs

from src.frontend.dashboard_service import get_dashboard_data
from src.frontend.chart_service import build_dashboard_charts
from src.frontend.chat_service import process_chat

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 128 * 1024


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/assets/plotly.js")
def plotly_script():
    return app.response_class(
        get_plotlyjs(),
        mimetype="application/javascript"
    )


@app.route("/api/health")
def health():
    return jsonify({
        "status": "running",
        "application": "DeliveryIQ"
    })


@app.route("/api/dashboard")
def dashboard():
    try:
        data = get_dashboard_data()
        charts = build_dashboard_charts(data)

        return jsonify({
            "success": True,
            "data": data,
            "charts": charts
        })

    except Exception:
        app.logger.exception("Dashboard request failed")

        return jsonify({
            "success": False,
            "error": "Unable to load dashboard data."
        }), 500


@app.route("/api/chat", methods=["POST"])
def chat():
    try:
        payload = request.get_json(silent=True)

        if not isinstance(payload, dict):
            raise ValueError("Invalid request.")

        question = payload.get("question", "")
        history = payload.get("history", [])

        if not isinstance(history, list):
            raise ValueError("Invalid conversation history.")

        for message in history:
            if (
                not isinstance(message, dict)
                or message.get("role") not in ("user", "assistant")
                or not isinstance(message.get("content"), str)
                or len(message["content"]) > 20000
            ):
                raise ValueError("Invalid conversation message.")

        result = process_chat(question, history)

        return jsonify({
            "success": True,
            **result
        })

    except ValueError as exc:
        return jsonify({
            "success": False,
            "error": str(exc)
        }), 400

    except Exception:
        app.logger.exception("Chat request failed")

        return jsonify({
            "success": False,
            "error": "Unable to process your question. Please try again."
        }), 500


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=int(os.getenv("PORT", "5000")),
        debug=False
    )
