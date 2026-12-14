from pathlib import Path
from flask import Flask, jsonify, render_template, request, send_from_directory
from config import Config
from database.models import initialize, record, counts, CATEGORIES


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config["DATABASE"] = str(Path(app.instance_path) / "database.db")
    if overrides:
        app.config.update(overrides)
    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    initialize(app.config["DATABASE"])

    @app.after_request
    def headers(response):
        response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self'; style-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/about")
    def about():
        return render_template("about.html")

    @app.get("/settings")
    def settings():
        return render_template("settings.html")

    @app.get("/blocklist")
    def blocklist():
        return send_from_directory(Path(app.root_path) / "data", "common_passwords.txt", mimetype="text/plain")

    @app.get("/history")
    def history():
        return render_template("history.html", counts=counts(app.config["DATABASE"]))

    @app.post("/history")
    def save_history():
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or set(data) != {"strength"} or data["strength"] not in CATEGORIES:
            return jsonify(error="Only a valid strength category is accepted."), 400
        record(app.config["DATABASE"], data["strength"])
        return jsonify(saved=True)

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=False)
