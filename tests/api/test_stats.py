from src.infrastructure.database import FileRecord


def test_stats_endpoint(client, db_session):
    db_session.add_all(
        [
            FileRecord(path="a.txt", status="OK"),
            FileRecord(path="b.txt", status="FAILED"),
            FileRecord(path="c.txt", status="OK"),
        ]
    )
    db_session.commit()

    response = client.get("/stats")
    data = response.json()

    assert response.status_code == 200
    assert data["total"] == 3
    assert data["ok"] == 2
    assert data["failed"] == 1
    assert "queued" in data
