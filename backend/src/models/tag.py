"""Tag model for SQLModel - User-defined categorization labels."""

from datetime import datetime
from typing import Optional, List
from uuid import uuid4
from sqlmodel import SQLModel, Field, Relationship


class Tag(SQLModel, table=True):
    """Tag entity for categorizing tasks."""

    __tablename__ = "tag"

    id: Optional[str] = Field(
        default_factory=lambda: str(uuid4()),
        primary_key=True,
        max_length=36
    )
    user_id: str = Field(max_length=36, foreign_key="user.id", index=True)
    name: str = Field(max_length=50, index=True)
    color: Optional[str] = Field(default="#6B7280", max_length=7)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: "User" = Relationship(back_populates="tags")
    tasks: List["Task"] = Relationship(back_populates="tags", link_model="TaskTag")

    class Config:
        json_schema_extra = {
            "example": {
                "name": "work",
                "color": "#3B82F6"
            }
        }


class TagCreate(SQLModel):
    """Schema for creating a new tag."""

    name: str = Field(min_length=1, max_length=50)
    color: Optional[str] = Field(default="#6B7280", max_length=7)


class TagResponse(SQLModel):
    """Schema for tag response."""

    id: str
    user_id: str
    name: str
    color: str
    task_count: Optional[int] = None
    created_at: datetime


class TagUpdate(SQLModel):
    """Schema for updating a tag."""

    name: Optional[str] = Field(None, min_length=1, max_length=50)
    color: Optional[str] = Field(None, max_length=7)
