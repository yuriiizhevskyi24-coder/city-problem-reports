import pytest

from src.app import create_app
from src.database import get_db


RESIDENT = {"X-User-Id": "1"}
OTHER_RESIDENT = {"X-User-Id": "2"}
WORKER = {"X-User-Id": "3"}


@pytest.fixture
def app(tmp_path):
    return create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "test.db"),
        "MAPS_SERVICE_AVAILABLE": True,
    })


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def report_data():
    return {
        "description": "Large pothole on the road",
        "category_id": 1,
        "location": {
            "address": "Ivano-Frankivsk",
            "latitude": 48.9226,
            "longitude": 24.7111,
        },
        "file_path": "photos/road-damage.jpg",
    }


def create_report(client, report_data):
    response = client.post(
        "/reports",
        json=report_data,
        headers=RESIDENT,
    )

    assert response.status_code == 201

    return response.get_json()["id"]


def assert_no_reports(app):
    with app.app_context():
        db = get_db()

        for table in ("reports", "locations", "attachments"):
            count = db.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            assert count == 0


# TC1 — Successful report life cycle

def test_full_report_lifecycle(client, report_data):
    report_id = create_report(client, report_data)

    transitions = [
        ("accept", "Accepted"),
        ("start", "InProgress"),
        ("complete", "Resolved"),
    ]

    for action, expected_status in transitions:
        response = client.post(
            f"/reports/{report_id}/{action}",
            headers=WORKER,
        )

        assert response.status_code == 200
        assert response.get_json()["status"] == expected_status

    response = client.get(
        f"/reports/{report_id}",
        headers=RESIDENT,
    )

    assert response.status_code == 200

    report = response.get_json()

    assert report["status"] == "Resolved"

    history = report["status_history"]

    assert len(history) == 3

    assert [
        (entry["previous_status"], entry["new_status"])
        for entry in history
    ] == [
        ("Submitted", "Accepted"),
        ("Accepted", "InProgress"),
        ("InProgress", "Resolved"),
    ]

    assert all(entry["user_id"] == 3 for entry in history)


# TC2 — Reject a submitted report

def test_reject_report(client, report_data):
    report_id = create_report(client, report_data)

    response = client.post(
        f"/reports/{report_id}/reject",
        headers=WORKER,
    )

    assert response.status_code == 200
    assert response.get_json()["status"] == "Rejected"

    report = client.get(
        f"/reports/{report_id}",
        headers=RESIDENT,
    ).get_json()

    assert len(report["status_history"]) == 1
    assert report["status_history"][0]["new_status"] == "Rejected"


# TC3 — Skipping a state is forbidden

def test_cannot_skip_state(client, report_data):
    report_id = create_report(client, report_data)

    client.post(
        f"/reports/{report_id}/accept",
        headers=WORKER,
    )

    response = client.post(
        f"/reports/{report_id}/complete",
        headers=WORKER,
    )

    assert response.status_code == 409

    report = client.get(
        f"/reports/{report_id}",
        headers=RESIDENT,
    ).get_json()

    assert report["status"] == "Accepted"
    assert len(report["status_history"]) == 1


# TC4 — Terminal states cannot be reopened

@pytest.mark.parametrize(
    "actions, forbidden_action, final_status",
    [
        (["reject"], "accept", "Rejected"),
        (
            ["accept", "start", "complete"],
            "start",
            "Resolved",
        ),
    ],
)
def test_cannot_reopen_report(
    client,
    report_data,
    actions,
    forbidden_action,
    final_status,
):
    report_id = create_report(client, report_data)

    for action in actions:
        response = client.post(
            f"/reports/{report_id}/{action}",
            headers=WORKER,
        )

        assert response.status_code == 200

    response = client.post(
        f"/reports/{report_id}/{forbidden_action}",
        headers=WORKER,
    )

    assert response.status_code == 409

    report = client.get(
        f"/reports/{report_id}",
        headers=RESIDENT,
    ).get_json()

    assert report["status"] == final_status
    assert len(report["status_history"]) == len(actions)


# TC5 — Resident cannot change report status

def test_resident_cannot_change_status(client, report_data):
    report_id = create_report(client, report_data)

    response = client.post(
        f"/reports/{report_id}/accept",
        headers=RESIDENT,
    )

    assert response.status_code == 403

    report = client.get(
        f"/reports/{report_id}",
        headers=RESIDENT,
    ).get_json()

    assert report["status"] == "Submitted"
    assert report["status_history"] == []


# TC6 — Successful report submission

def test_submit_report(client, report_data):
    response = client.post(
        "/reports",
        json=report_data,
        headers=RESIDENT,
    )

    assert response.status_code == 201

    result = response.get_json()

    assert result["status"] == "Submitted"

    response = client.get(
        f"/reports/{result['id']}",
        headers=RESIDENT,
    )

    assert response.status_code == 200

    report = response.get_json()

    assert report["description"] == report_data["description"]
    assert report["user_id"] == 1
    assert report["category_id"] == 1
    assert report["location"]["address"] == "Ivano-Frankivsk"
    assert report["location"]["latitude"] == 48.9226
    assert report["location"]["longitude"] == 24.7111
    assert len(report["attachments"]) == 1
    assert report["attachments"][0]["file_path"] == (
        "photos/road-damage.jpg"
    )
    assert report["status_history"] == []


# TC7 — Missing required data

def test_missing_required_data(app, client, report_data):
    del report_data["description"]

    response = client.post(
        "/reports",
        json=report_data,
        headers=RESIDENT,
    )

    assert response.status_code == 400

    assert_no_reports(app)


# TC8 — Invalid location

def test_invalid_location(app, client, report_data):
    report_data["location"]["latitude"] = 100

    response = client.post(
        "/reports",
        json=report_data,
        headers=RESIDENT,
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == "Invalid location"

    assert_no_reports(app)


# TC9 — Maps Service unavailable

def test_maps_service_unavailable(app, client, report_data):
    app.config["MAPS_SERVICE_AVAILABLE"] = False

    response = client.post(
        "/reports",
        json=report_data,
        headers=RESIDENT,
    )

    assert response.status_code == 503

    assert_no_reports(app)


# Additional test — Access to another resident's report

def test_resident_cannot_view_another_report(
    client, report_data
):
    report_id = create_report(client, report_data)

    response = client.get(
        f"/reports/{report_id}",
        headers=OTHER_RESIDENT,
    )

    assert response.status_code == 403


# Additional test — Missing user identification

def test_missing_user_id(client, report_data):
    response = client.post(
        "/reports",
        json=report_data,
    )

    assert response.status_code == 401


# Additional test — Invalid category

def test_invalid_category(app, client, report_data):
    report_data["category_id"] = 999

    response = client.post(
        "/reports",
        json=report_data,
        headers=RESIDENT,
    )

    assert response.status_code == 400

    assert_no_reports(app)


# Additional test — Submission without an attachment

def test_submit_without_attachment(client, report_data):
    del report_data["file_path"]

    report_id = create_report(client, report_data)

    report = client.get(
        f"/reports/{report_id}",
        headers=RESIDENT,
    ).get_json()

    assert report["status"] == "Submitted"
    assert report["attachments"] == []