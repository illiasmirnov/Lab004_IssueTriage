from typing import Annotated

from fastapi import APIRouter, Depends, Path, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import schemas as s
from . import services as svc
from .database import User

router = APIRouter()


def session(request: Request):
    with request.app.state.sessions() as db:
        with db.begin():
            yield db


DB = Annotated[Session, Depends(session, scope="function")]
Id = Annotated[int, Path(gt=0, le=2**63 - 1)]


@router.get("/users", response_model=list[s.UserView])
def users(db: DB):
    return db.scalars(select(User).order_by(User.id)).all()


@router.post("/issues", status_code=201, response_model=s.IssueView)
def create(body: s.Create, db: DB):
    return svc.create(db, body)


@router.get("/issues", response_model=list[s.IssueView])
def listing(db: DB, status: s.Status | None = None, priority: s.Priority | None = None):
    return svc.listing(db, status, priority)


@router.get("/issues/{id}", response_model=s.IssueView)
def read(id: Id, db: DB):
    return svc.find(db, id)


@router.patch("/issues/{id}", response_model=s.IssueView)
def edit(id: Id, body: s.Edit, db: DB):
    return svc.edit(db, id, body)


@router.patch("/issues/{id}/status", response_model=s.IssueView)
def transition(id: Id, body: s.Change, db: DB):
    return svc.transition(db, id, body.status)


@router.post("/issues/{id}/comments", response_model=s.CommentView, status_code=201)
def add_comment(id: Id, body: s.AddComment, db: DB):
    return svc.comment(db, id, body)


@router.get("/issues/{id}/comments", response_model=list[s.CommentView])
def comments(id: Id, db: DB):
    return svc.comments(db, id)


@router.post("/issues/{id}/triage")
def triage(id: Id, db: DB, request: Request):
    from .triage import advise

    issue = svc.find(db, id)
    state = request.app.state
    provider = state.provider_factory()
    trace = {}
    response = advise(issue.title, issue.description, provider, state.algorithm, trace)
    if state.observer:
        state.observer(trace)
    return {"issue_id": id, **response}
