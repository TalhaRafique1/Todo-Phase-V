"""TaskTag junction model - Many-to-many relationship between tasks and tags."""

from datetime import datetime
from sqlmodel import SQLModel, Field, Relationship


class TaskTag(SQLModel, table=True):
    """Junction table for many-to-many relationship between tasks and tags."""

    __tablename__ = "task_tag"

    task_id: str = Field(
        max_length=36, 
        foreign_key="task.id", 
        ondelete="CASCADE", 
        primary_key=True,
        index=True
    )
    tag_id: str = Field(
        max_length=36, 
        foreign_key="tag.id", 
        ondelete="CASCADE", 
        primary_key=True,
        index=True
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    task: "Task" = Relationship(back_populates="tags")
    tag: "Tag" = Relationship(back_populates="tasks")
