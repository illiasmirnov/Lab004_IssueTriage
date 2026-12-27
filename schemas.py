from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Status = Literal["OPEN", "IN_PROGRESS", "CLOSED"]
Priority = Literal["low", "medium", "high"]
Title = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=3, max_length=120)
]
Description = Annotated[str, Field(max_length=2000)]
UserId = Annotated[int, Field(gt=0, le=2**63 - 1)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Create(Input):
    title: Title
    description: Description = ""
    priority: Priority = "medium"
    assignee_id: UserId | None = None


class Edit(Input):
    title: Title = Field(default_factory=lambda: None)
    description: Description = Field(default_factory=lambda: None)
    priority: Priority = Field(default_factory=lambda: None)
    assignee_id: UserId | None = None

    @model_validator(mode="after")
    def nonempty(self):
        if not self.model_fields_set:
            raise ValueError("Empty PATCH")
        return self


class Change(Input):
    status: Status


class AddComment(Input):
    author_id: UserId
    text: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)
    ]


class Output(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int


class UserView(Output):
    name: str


class IssueView(Output):
    title: str
    description: str
    created_at: str
    status: Status
    priority: Priority
    assignee_id: int | None


class CommentView(Output):
    issue_id: int
    created_at: str
    author_id: int
    text: str
