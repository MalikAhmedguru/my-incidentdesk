import re
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from starlette.routing import Match

from incidentdesk.app import create_app
from incidentdesk.db import Base, get_session
from incidentdesk.models import Incident, Postmortem, Service


@pytest.fixture
def export_client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        service = Service(slug="billing", name="Billing", team="billing", rotation="amer")
        incident = Incident(key="INC-4708", title="Billing down", service=service, severity="major", priority="P2")
        session.add_all([
            Postmortem(
                key="PM-101", incident=incident, title="Billing service is down",
                summary="Billing was unavailable.", impact="Requests failed.", root_cause="A dependency changed.",
                actions=["Pin the dependency", "Add an alert"], author="Engineer",
                published_at=datetime(2026, 8, 17, tzinfo=timezone.utc),
            ),
            Postmortem(
                key="PM-102", incident=incident, title="Draft", summary="Summary", impact="Impact",
                root_cause=None, actions=[], author="Engineer",
            ),
        ])
        session.commit()

    app = create_app()

    def override_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    with TestClient(app) as client:
        yield client
    engine.dispose()


def assert_export_route_exists(client):
    scope = {"type": "http", "path": "/postmortems/PM-101/export.md", "method": "GET"}
    assert any(route.matches(scope)[0] == Match.FULL for route in client.app.routes)


@pytest.mark.xfail(reason="Markdown export route is not implemented", strict=True)
def test_published_postmortem_exports_markdown(export_client):
    response = export_client.get("/postmortems/PM-101/export.md")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/markdown")
    body = response.text
    assert re.search(r"(?m)^#\s+Billing service is down\s*$", body)
    assert "INC-4708" in body
    sections = ["Summary", "Impact", "Root cause", "Actions"]
    headings = [re.search(rf"(?im)^#{{1,6}}\s+{section}\s*$", body) for section in sections]
    assert all(headings)
    assert [heading.start() for heading in headings] == sorted(heading.start() for heading in headings)
    assert "Billing was unavailable." in body
    assert "Requests failed." in body
    assert "A dependency changed." in body
    assert re.search(r"(?m)^[-*]\s+\[ \]\s+Pin the dependency\s*$", body)
    assert re.search(r"(?m)^[-*]\s+\[ \]\s+Add an alert\s*$", body)


@pytest.mark.xfail(reason="Markdown export route is not implemented", strict=True)
def test_draft_without_root_cause_is_not_exported(export_client):
    assert_export_route_exists(export_client)
    response = export_client.get("/postmortems/PM-102/export.md")
    assert 400 <= response.status_code < 500
    assert "Summary" not in response.text


@pytest.mark.xfail(reason="Markdown export route is not implemented", strict=True)
def test_export_unknown_postmortem_returns_404(export_client):
    assert_export_route_exists(export_client)
    assert export_client.get("/postmortems/PM-999/export.md").status_code == 404
