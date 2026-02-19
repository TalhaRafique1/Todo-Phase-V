"""Tags API endpoints for tag management."""

from typing import List
from fastapi import APIRouter, HTTPException, status, Depends
from sqlmodel import Session

from src.database import get_db
from src.middleware.auth import get_current_user, verify_user_access
from src.models.user import UserResponse
from src.models.tag import TagCreate, TagUpdate, TagResponse
from src.services.tag_service import create_tag_service

router = APIRouter(prefix="/api/{user_id}/tags", tags=["tags"])


@router.post("", response_model=TagResponse, status_code=status.HTTP_201_CREATED)
async def create_tag(
    user_id: str,
    tag_data: TagCreate,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new tag."""
    await verify_user_access(user_id, None)
    
    service = create_tag_service(db)
    tag = service.create(user_id, tag_data)
    
    return TagResponse(
        id=tag.id,
        user_id=tag.user_id,
        name=tag.name,
        color=tag.color,
        task_count=0,
        created_at=tag.created_at
    )


@router.get("", response_model=List[TagResponse])
async def get_tags(
    user_id: str,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all tags for the authenticated user."""
    await verify_user_access(user_id, None)
    
    service = create_tag_service(db)
    tags = service.get_with_task_counts(user_id)
    
    return [TagResponse(**tag) for tag in tags]


@router.get("/{tag_id}", response_model=TagResponse)
async def get_tag(
    user_id: str,
    tag_id: str,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific tag by ID."""
    await verify_user_access(user_id, None)
    
    service = create_tag_service(db)
    tag = service.get_by_id(tag_id, user_id)
    
    if not tag:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tag not found"
        )
    
    return TagResponse(
        id=tag.id,
        user_id=tag.user_id,
        name=tag.name,
        color=tag.color,
        task_count=0,
        created_at=tag.created_at
    )


@router.put("/{tag_id}", response_model=TagResponse)
async def update_tag(
    user_id: str,
    tag_id: str,
    tag_data: TagUpdate,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a tag."""
    await verify_user_access(user_id, None)
    
    service = create_tag_service(db)
    tag = service.update(tag_id, user_id, tag_data)
    
    if not tag:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tag not found"
        )
    
    return TagResponse(
        id=tag.id,
        user_id=tag.user_id,
        name=tag.name,
        color=tag.color,
        task_count=0,
        created_at=tag.created_at
    )


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tag(
    user_id: str,
    tag_id: str,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a tag."""
    await verify_user_access(user_id, None)
    
    service = create_tag_service(db)
    success = service.delete(tag_id, user_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tag not found"
        )
    
    return None
