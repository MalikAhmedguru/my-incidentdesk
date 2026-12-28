"""/postmortems"""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session

from incidentdesk.db import get_session
from incidentdesk.models import Postmortem
from incidentdesk.postmortems import get_postmortem, list_postmortems
from incidentdesk.schemas import PostmortemOut

router = APIRouter(prefix="/postmortems", tags=["postmortems"])


def to_out(pm: Postmortem) -> PostmortemOut:
    return PostmortemOut(
        key=pm.key, incident=pm.incident.key, title=pm.title, summary=pm.summary, impact=pm.impact,
        root_cause=pm.root_cause, actions=pm.actions, author=pm.author, published_at=pm.published_at,
    )


@router.get("", response_model=list[PostmortemOut])
def postmortems(include_drafts: bool = False, session: Session = Depends(get_session)):
    return [to_out(pm) for pm in list_postmortems(session, published_only=not include_drafts)]


@router.get("/{key}", response_model=PostmortemOut)
def postmortem(key: str, session: Session = Depends(get_session)):
    pm = get_postmortem(session, key)
    if not pm:
        raise HTTPException(404, f"No postmortem {key}")
    return to_out(pm)


@router.get("/{key}/export.md", response_class=Response)
def export_postmortem(key: str, session: Session = Depends(get_session)):
    pm = get_postmortem(session, key)
    if not pm:
        raise HTTPException(404, f"No postmortem {key}")
    if not pm.published_at or not pm.root_cause or not pm.root_cause.strip():
        raise HTTPException(409, "Postmortem must be published with a root cause")

    actions = "\n".join(f"- [ ] {action}" for action in pm.actions)
    markdown = (
        f"# {pm.key}: {pm.title}\n\n"
        f"> Incident: {pm.incident.key} | Severity: {pm.incident.priority}"
        f" | Published: {pm.published_at.date().isoformat()}\n\n"
        f"## Summary\n{pm.summary}\n\n"
        f"## Impact\n{pm.impact}\n\n"
        f"## Root cause\n{pm.root_cause}\n\n"
        f"## Actions\n{actions}\n"
    )
    return Response(content=markdown, media_type="text/markdown")
