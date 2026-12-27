import pytest

from incidentdesk.postmortems import get_postmortem
from incidentdesk.seed import seed

pytestmark = pytest.mark.db


def test_demo_data_loads(db):
    counts = seed(reset=True)
    assert counts["services"] == 12 and counts["incidents"] > 200


def test_published_postmortems_only_by_default(client):
    seed(reset=True)
    published = client.get("/postmortems").json()
    everything = client.get("/postmortems", params={"include_drafts": True}).json()
    assert len(everything) > len(published)
    assert all(pm["published_at"] for pm in published)


def test_postmortem_by_key(client):
    seed(reset=True)
    key = client.get("/postmortems").json()[0]["key"]
    pm = client.get(f"/postmortems/{key}").json()
    assert pm["key"] == key and pm["incident"].startswith("INC-")
    assert client.get("/postmortems/PM-1").status_code == 404


def test_export_postmortem_as_markdown(client):
    seed(reset=True)
    pm = client.get("/postmortems/PM-101").json()

    response = client.get("/postmortems/PM-101/export.md")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/markdown")
    assert response.text == (
        f"# {pm['title']}\n\n"
        f"Incident: {pm['incident']}\n\n"
        f"## Summary\n\n{pm['summary']}\n\n"
        f"## Impact\n\n{pm['impact']}\n\n"
        f"## Root cause\n\n{pm['root_cause']}\n\n"
        f"## Actions\n\n" + "".join(f"- [ ] {action}\n" for action in pm["actions"])
    )


def test_export_missing_postmortem(client):
    assert client.get("/postmortems/PM-1/export.md").status_code == 404


@pytest.mark.parametrize("root_cause", [None, "", "   "])
def test_export_rejects_missing_root_cause(client, db, root_cause):
    seed(reset=True)
    pm = get_postmortem(db, "PM-108")
    pm.root_cause = root_cause
    db.commit()

    response = client.get("/postmortems/PM-108/export.md")

    assert response.status_code == 409
    assert "root cause" in response.json()["detail"].lower()


def test_export_complete_draft(client, db):
    seed(reset=True)
    pm = get_postmortem(db, "PM-108")
    pm.root_cause = "A completed investigation."
    db.commit()

    response = client.get("/postmortems/PM-108/export.md")

    assert response.status_code == 200
    assert "A completed investigation." in response.text
