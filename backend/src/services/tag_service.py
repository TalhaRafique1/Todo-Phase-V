"""Tag service for tag CRUD operations."""

from typing import List, Optional
from sqlmodel import Session, select
from fastapi import HTTPException, status

from src.models.tag import Tag, TagCreate, TagUpdate, TagResponse


class TagService:
    """Service for managing tags."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, user_id: str, tag_data: TagCreate) -> Tag:
        """Create a new tag.
        
        Args:
            user_id: User ID
            tag_data: Tag creation data
            
        Returns:
            Created Tag instance
            
        Raises:
            HTTPException: If tag name already exists (case-insensitive)
        """
        # Check for existing tag with same name (case-insensitive)
        existing = self.db.exec(
            select(Tag).where(
                Tag.user_id == user_id,
                Tag.name.ilike(tag_data.name)
            )
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Tag with this name already exists"
            )
        
        tag = Tag(user_id=user_id, **tag_data.dict())
        self.db.add(tag)
        self.db.commit()
        self.db.refresh(tag)
        return tag
    
    def get_all(self, user_id: str) -> List[Tag]:
        """Get all tags for a user.
        
        Args:
            user_id: User ID
            
        Returns:
            List of Tag instances
        """
        tags = self.db.exec(
            select(Tag).where(Tag.user_id == user_id).order_by(Tag.name)
        ).all()
        return tags
    
    def get_by_id(self, tag_id: str, user_id: str) -> Optional[Tag]:
        """Get a tag by ID.
        
        Args:
            tag_id: Tag ID
            user_id: User ID for authorization
            
        Returns:
            Tag instance or None
        """
        tag = self.db.exec(
            select(Tag).where(
                Tag.id == tag_id,
                Tag.user_id == user_id
            )
        ).first()
        return tag
    
    def update(self, tag_id: str, user_id: str, tag_data: TagUpdate) -> Optional[Tag]:
        """Update a tag.
        
        Args:
            tag_id: Tag ID
            user_id: User ID
            tag_data: Tag update data
            
        Returns:
            Updated Tag instance or None
        """
        tag = self.get_by_id(tag_id, user_id)
        if not tag:
            return None
        
        # Check for name conflicts if name is being updated
        if tag_data.name and tag_data.name.lower() != tag.name.lower():
            existing = self.db.exec(
                select(Tag).where(
                    Tag.user_id == user_id,
                    Tag.name.ilike(tag_data.name),
                    Tag.id != tag_id
                )
            ).first()
            
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Tag with this name already exists"
                )
        
        update_data = tag_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(tag, field, value)
        
        self.db.add(tag)
        self.db.commit()
        self.db.refresh(tag)
        return tag
    
    def delete(self, tag_id: str, user_id: str) -> bool:
        """Delete a tag.
        
        Args:
            tag_id: Tag ID
            user_id: User ID
            
        Returns:
            True if deleted, False if not found
        """
        tag = self.get_by_id(tag_id, user_id)
        if not tag:
            return False
        
        self.db.delete(tag)
        self.db.commit()
        return True
    
    def get_with_task_counts(self, user_id: str) -> List[dict]:
        """Get all tags with task counts.
        
        Args:
            user_id: User ID
            
        Returns:
            List of dicts with tag info and task count
        """
        tags = self.get_all(user_id)
        result = []
        
        for tag in tags:
            # Count tasks associated with this tag
            from src.models.task_tag import TaskTag
            count = self.db.exec(
                select(TaskTag).where(TaskTag.tag_id == tag.id)
            ).all()
            
            result.append({
                "id": tag.id,
                "user_id": tag.user_id,
                "name": tag.name,
                "color": tag.color,
                "task_count": len(count),
                "created_at": tag.created_at
            })
        
        return result


def create_tag_service(db: Session) -> TagService:
    """Factory function to create TagService instance."""
    return TagService(db)
