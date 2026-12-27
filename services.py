from sqlalchemy import select

from .database import Comment, Issue, User


class Problem(Exception):
    def __init__(self, code, message):
        self.code = code
        self.message = message


def ensure_user(db, uid):
    if uid is not None and db.get(User, uid) is None:
        raise Problem(422, "Unknown user")


def find(db, id):
    issue = db.get(Issue, id)
    if issue is None:
        raise Problem(404, "Issue not found")
    return issue


def create(db, body):
    ensure_user(db, body.assignee_id)
    issue = Issue(**body.model_dump())
    db.add(issue)
    db.flush()
    return issue


def listing(db, status, priority):
    rows = db.scalars(select(Issue).order_by(Issue.created_at, Issue.id))
    return [
        x
        for x in rows
        if matches_status(vars(x), status) and matches_priority(vars(x), priority)
    ]


ALLOWED = {
    "OPEN": {"IN_PROGRESS", "CLOSED"},
    "IN_PROGRESS": {"CLOSED"},
    "CLOSED": set(),
}


def transition(db, id, target):
    issue = find(db, id)
    if issue.status == target:
        return issue
    if target not in ALLOWED[issue.status]:
        raise Problem(409, "Invalid transition")
    issue.status = target
    return issue


def edit(db, id, body):
    issue = find(db, id)
    if issue.status == "CLOSED":
        raise Problem(409, "Closed issue")
    changes = body.model_dump(exclude_unset=True)
    ensure_user(db, changes.get("assignee_id"))
    for key, value in changes.items():
        setattr(issue, key, value)
    return issue


def comment(db, id, body):
    find(db, id)
    ensure_user(db, body.author_id)
    entry = Comment(issue_id=id, **body.model_dump())
    db.add(entry)
    db.flush()
    return entry


def comments(db, id):
    find(db, id)
    return db.scalars(
        select(Comment)
        .where(Comment.issue_id == id)
        .order_by(Comment.created_at, Comment.id)
    ).all()


def matches_priority(issue, value):
    return value is None or issue["priority"] == value


def matches_status(issue, value):
    return value is None or issue["status"] == value
