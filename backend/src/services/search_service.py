"""Search service for full-text task search."""

from typing import List, Optional
from sqlmodel import Session, select, col
from sqlalchemy import func, text

from src.models.todo import Task


class SearchService:
    """Service for full-text search and filtering of tasks."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def search(
        self,
        user_id: str,
        query: str,
        priority: Optional[int] = None,
        tag_id: Optional[str] = None,
        completed: Optional[bool] = None,
        due_date_from: Optional[str] = None,
        due_date_to: Optional[str] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        page: int = 1,
        page_size: int = 20
    ) -> List[Task]:
        """Search tasks with full-text search and filters.
        
        Args:
            user_id: User ID for filtering
            query: Search query string
            priority: Optional priority filter
            tag_id: Optional tag filter
            completed: Optional completion status filter
            due_date_from: Optional due date start filter
            due_date_to: Optional due date end filter
            sort_by: Field to sort by
            sort_order: Sort order (asc or desc)
            page: Page number for pagination
            page_size: Items per page
            
        Returns:
            List of matching Task instances
        """
        # Build base query
        statement = select(Task).where(Task.user_id == user_id)
        
        # Full-text search
        if query:
            # Use PostgreSQL full-text search
            search_query = func.to_tsquery("english", func.plainto_tsquery(query))
            search_vector = func.to_tsvector("english", func.coalesce(Task.title, "") + " " + func.coalesce(Task.description, ""))
            statement = statement.where(search_vector.op("@@")(search_query))
        
        # Apply filters
        if priority is not None:
            statement = statement.where(Task.priority == priority)
        
        if tag_id:
            from src.models.task_tag import TaskTag
            statement = statement.join(TaskTag).where(TaskTag.tag_id == tag_id)
        
        if completed is not None:
            statement = statement.where(Task.completed == completed)
        
        if due_date_from:
            statement = statement.where(Task.due_date >= due_date_from)
        
        if due_date_to:
            statement = statement.where(Task.due_date <= due_date_to)
        
        # Apply sorting
        order_column = getattr(Task, sort_by, Task.created_at)
        if sort_order.lower() == "desc":
            statement = statement.order_by(col(order_column).desc())
        else:
            statement = statement.order_by(col(order_column).asc())
        
        # Apply pagination
        offset = (page - 1) * page_size
        statement = statement.offset(offset).limit(page_size)
        
        tasks = self.db.exec(statement).all()
        return tasks
    
    def search_count(
        self,
        user_id: str,
        query: str,
        **filters
    ) -> int:
        """Get count of matching tasks for pagination.
        
        Args:
            user_id: User ID
            query: Search query
            **filters: Additional filters
            
        Returns:
            Count of matching tasks
        """
        # Similar to search but returns count
        statement = select(func.count(Task.id)).where(Task.user_id == user_id)
        
        if query:
            search_vector = func.to_tsvector("english", func.coalesce(Task.title, "") + " " + func.coalesce(Task.description, ""))
            search_query = func.to_tsquery("english", func.plainto_tsquery(query))
            statement = statement.where(search_vector.op("@@")(search_query))
        
        count = self.db.exec(statement).one()
        return count


def create_search_service(db: Session) -> SearchService:
    """Factory function to create SearchService instance."""
    return SearchService(db)
