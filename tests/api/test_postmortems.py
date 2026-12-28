import pytest
from sqlalchemy import select

from incidentdesk.models import Postmortem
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


@pytest.mark.parametrize(
    ("key", "expected"),
    [
        ("PM-101", """# PM-101: Billing service is down

> Incident: INC-4708 | Severity: P1 | Published: 2026-08-17

## Summary
Billing Service is down for 81 minutes.

## Impact
About 12% of requests to billing-service failed.

## Root cause
A dependency released a breaking change that our version range allowed.

## Actions
- [ ] Automate certificate rotation checks
- [ ] Move reports to the read replica
"""),
        ("PM-102", """# PM-102: Status page: database connections exhausted

> Incident: INC-4734 | Severity: P1 | Published: 2026-08-23

## Summary
status page: database connections exhausted for 21 minutes.

## Impact
About 25% of requests to status-page failed.

## Root cause
A slow query locked the incidents table during a report run.

## Actions
- [ ] Add an alert on connection pool saturation
- [ ] Load test the new configuration before rollout
"""),
    ],
)
def test_export_published_postmortem(client, key, expected):
    seed(reset=True)
    response = client.get(f"/postmortems/{key}/export.md")
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/markdown; charset=utf-8"
    assert response.text == expected


def test_export_rejects_drafts_and_missing_root_cause(client, db):
    seed(reset=True)
    assert client.get("/postmortems/PM-108/export.md").status_code == 409

    pm = db.scalar(select(Postmortem).where(Postmortem.key == "PM-101"))
    published_at = pm.published_at
    pm.published_at = None
    db.commit()
    assert client.get("/postmortems/PM-101/export.md").status_code == 409

    pm.published_at = published_at
    for root_cause in (None, "", "   "):
        pm.root_cause = root_cause
        db.commit()
        assert client.get("/postmortems/PM-101/export.md").status_code == 409


def test_export_unknown_postmortem(client):
    seed(reset=True)
    assert client.get("/postmortems/PM-1/export.md").status_code == 404
