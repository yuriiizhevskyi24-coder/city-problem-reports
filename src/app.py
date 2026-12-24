from pathlib import Path

from flask import Flask, jsonify, request

from src.database import init_app, init_db
from src.maps_service import MapsService
from src.services import (
    ServiceError,
    submit_report,
    view_report,
    change_report_status,
)


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)

    app.config.from_mapping(
        DATABASE=str(
            Path(app.instance_path) / "cityfix.db"
        ),
        MAPS_SERVICE_AVAILABLE=True,
    )

    if test_config is not None:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(
        parents=True,
        exist_ok=True
    )

    init_app(app)

    with app.app_context():
        init_db()

    def current_user_id():
        user_id = request.headers.get(
            "X-User-Id", type=int
        )

        if user_id is None or user_id <= 0:
            raise ServiceError(
                "Valid X-User-Id header is required", 401
            )

        return user_id

    @app.errorhandler(ServiceError)
    def handle_service_error(error):
        return jsonify({
            "error": str(error)
        }), error.status_code

    @app.get("/")
    def index():
        return jsonify({
            "system": "CityFix",
            "status": "running"
        })

    @app.post("/reports")
    def create_report():
        user_id = current_user_id()
        data = request.get_json(silent=True)

        maps_service = MapsService(
            available=app.config["MAPS_SERVICE_AVAILABLE"]
        )

        result = submit_report(
            user_id, data, maps_service
        )

        return jsonify(result), 201

    @app.get("/reports/<int:report_id>")
    def report_details(report_id):
        result = view_report(
            current_user_id(), report_id
        )

        return jsonify(result), 200

    @app.post("/reports/<int:report_id>/accept")
    def accept_report(report_id):
        result = change_report_status(
            current_user_id(),
            report_id,
            "acceptReport"
        )

        return jsonify(result), 200

    @app.post("/reports/<int:report_id>/reject")
    def reject_report(report_id):
        result = change_report_status(
            current_user_id(),
            report_id,
            "rejectReport"
        )

        return jsonify(result), 200

    @app.post("/reports/<int:report_id>/start")
    def start_resolution(report_id):
        result = change_report_status(
            current_user_id(),
            report_id,
            "startResolution"
        )

        return jsonify(result), 200

    @app.post("/reports/<int:report_id>/complete")
    def complete_resolution(report_id):
        result = change_report_status(
            current_user_id(),
            report_id,
            "completeResolution"
        )

        return jsonify(result), 200

    return app


if __name__ == "__main__":
    create_app().run(port=8080)