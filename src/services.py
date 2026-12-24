from src.database import get_db
from src.maps_service import MapsServiceUnavailable


class ServiceError(Exception):
    def __init__(self, message, status_code):
        super().__init__(message)
        self.status_code = status_code


TRANSITIONS = {
    ("Submitted", "acceptReport"): "Accepted",
    ("Submitted", "rejectReport"): "Rejected",
    ("Accepted", "startResolution"): "InProgress",
    ("InProgress", "completeResolution"): "Resolved",
}


def next_status(current_status, event, role):
    if role != "CityServiceWorker":
        raise ServiceError("Access denied", 403)

    target = TRANSITIONS.get((current_status, event))

    if target is None:
        raise ServiceError("Invalid status transition", 409)

    return target


def get_user(user_id):
    user = get_db().execute(
        "SELECT * FROM users WHERE id = ?",
        (user_id,)
    ).fetchone()

    if user is None:
        raise ServiceError("User not found", 401)

    return user


def get_report(report_id):
    report = get_db().execute(
        "SELECT * FROM reports WHERE id = ?",
        (report_id,)
    ).fetchone()

    if report is None:
        raise ServiceError("Report not found", 404)

    return report


def submit_report(user_id, data, maps_service):
    db = get_db()
    user = get_user(user_id)

    if user["role"] != "Resident":
        raise ServiceError(
            "Only residents can submit reports", 403
        )

    if not isinstance(data, dict):
        raise ServiceError("Invalid request data", 400)

    description = data.get("description")
    category_id = data.get("category_id")
    location = data.get("location")
    file_path = data.get("file_path")

    if (
        not isinstance(description, str)
        or not description.strip()
        or type(category_id) is not int
        or not isinstance(location, dict)
    ):
        raise ServiceError("Required data is missing or invalid", 400)

    address = location.get("address")
    latitude = location.get("latitude")
    longitude = location.get("longitude")

    if any(value is None for value in (
        address, latitude, longitude
    )):
        raise ServiceError("Location data is missing", 400)

    if file_path is not None and (
        not isinstance(file_path, str)
        or not file_path.strip()
    ):
        raise ServiceError("Invalid attachment", 400)

    category = db.execute(
        "SELECT id FROM categories WHERE id = ?",
        (category_id,)
    ).fetchone()

    if category is None:
        raise ServiceError("Invalid category", 400)

    try:
        valid_location = maps_service.validate_location(
            address, latitude, longitude
        )
    except MapsServiceUnavailable as error:
        raise ServiceError(str(error), 503) from error

    if not valid_location:
        raise ServiceError("Invalid location", 400)

    with db:
        cursor = db.execute(
            """
            INSERT INTO reports
                (user_id, category_id, description, status)
            VALUES (?, ?, ?, 'Submitted')
            """,
            (user_id, category_id, description.strip())
        )

        report_id = cursor.lastrowid

        db.execute(
            """
            INSERT INTO locations
                (report_id, address, latitude, longitude)
            VALUES (?, ?, ?, ?)
            """,
            (report_id, address.strip(), latitude, longitude)
        )

        if file_path is not None:
            db.execute(
                """
                INSERT INTO attachments
                    (report_id, file_path)
                VALUES (?, ?)
                """,
                (report_id, file_path.strip())
            )

    return {
        "id": report_id,
        "status": "Submitted"
    }


def view_report(user_id, report_id):
    db = get_db()
    user = get_user(user_id)
    report = get_report(report_id)

    if (
        user["role"] == "Resident"
        and report["user_id"] != user_id
    ):
        raise ServiceError("Access denied", 403)

    result = dict(report)

    location = db.execute(
        "SELECT * FROM locations WHERE report_id = ?",
        (report_id,)
    ).fetchone()

    result["location"] = dict(location) if location else None

    attachments = db.execute(
        "SELECT * FROM attachments WHERE report_id = ?",
        (report_id,)
    ).fetchall()

    result["attachments"] = [
        dict(attachment) for attachment in attachments
    ]

    history = db.execute(
        """
        SELECT * FROM status_history
        WHERE report_id = ?
        ORDER BY id
        """,
        (report_id,)
    ).fetchall()

    result["status_history"] = [
        dict(entry) for entry in history
    ]

    return result


def change_report_status(user_id, report_id, event):
    db = get_db()
    user = get_user(user_id)

    with db:
        db.execute("BEGIN IMMEDIATE")

        report = get_report(report_id)

        current_status = report["status"]

        target_status = next_status(
            current_status,
            event,
            user["role"]
        )

        db.execute(
            "UPDATE reports SET status = ? WHERE id = ?",
            (target_status, report_id)
        )

        db.execute(
            """
            INSERT INTO status_history
                (report_id, user_id, previous_status, new_status)
            VALUES (?, ?, ?, ?)
            """,
            (
                report_id,
                user_id,
                current_status,
                target_status
            )
        )

    return {
        "id": report_id,
        "previous_status": current_status,
        "status": target_status
    }