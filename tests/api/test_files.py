from src.infrastructure.database import FileRecord


def test_files_endpoint_returns_latest_20(client, db_session):
    for i in range(25):
        db_session.add(FileRecord(path=f"file_{i}.txt", status="OK"))
    db_session.commit()

    response = client.get("/files")
    data = response.json()

    assert response.status_code == 200
    assert len(data) == 20

    ids = [item["id"] for item in data]
    assert ids == sorted(ids, reverse=True)
