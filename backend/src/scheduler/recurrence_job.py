"""APScheduler configuration for recurring task jobs."""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger
import logging

from sqlmodel import Session
from src.database import engine
from src.services.recurrence_service import create_recurrence_service
from src.services.event_service import create_event_service

logger = logging.getLogger(__name__)

# Global scheduler instance
scheduler = BackgroundScheduler()


def process_recurring_tasks():
    """Background job to process recurring tasks and generate next instances."""
    logger.info("Processing recurring tasks...")
    
    try:
        with Session(engine) as db:
            recurrence_service = create_recurrence_service(db)
            event_service = create_event_service(db)
            
            # Get tasks due for recurrence
            due_tasks = recurrence_service.get_due_recurring_tasks()
            
            for task in due_tasks:
                # Generate next instance
                new_task = recurrence_service.generate_next_instance(task)
                
                if new_task:
                    logger.info(
                        f"Generated recurring task {new_task.id} "
                        f"from parent {task.id}"
                    )
                    
                    # Publish TASK_RECURRED event
                    event_service.publish_and_persist_event(
                        event_type="TASK_RECURRED",
                        task_id=task.id,
                        user_id=task.user_id,
                        before_state={
                            "id": task.id,
                            "title": task.title,
                            "completed": True
                        },
                        after_state={
                            "id": new_task.id,
                            "title": new_task.title,
                            "due_date": new_task.due_date.isoformat(),
                            "completed": False
                        },
                        metadata={
                            "recurrence": {
                                "new_task_id": new_task.id,
                                "new_due_date": new_task.due_date.isoformat()
                            }
                        }
                    )
        
        logger.info(f"Processed {len(due_tasks)} recurring tasks")
        
    except Exception as e:
        logger.error(f"Error processing recurring tasks: {e}", exc_info=True)


def start_scheduler():
    """Start the background scheduler."""
    # Add job to run every hour
    scheduler.add_job(
        process_recurring_tasks,
        trigger=IntervalTrigger(hours=1),
        id="process_recurring_tasks",
        name="Process recurring tasks",
        replace_existing=True
    )
    
    # Also run at midnight every day
    scheduler.add_job(
        process_recurring_tasks,
        trigger=CronTrigger(hour=0, minute=0),
        id="process_recurring_tasks_daily",
        name="Process recurring tasks daily",
        replace_existing=True
    )
    
    scheduler.start()
    logger.info("Background scheduler started")


def stop_scheduler():
    """Stop the background scheduler."""
    scheduler.shutdown()
    logger.info("Background scheduler stopped")
