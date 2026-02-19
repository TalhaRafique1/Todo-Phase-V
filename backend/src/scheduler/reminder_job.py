"""APScheduler configuration for reminder jobs."""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
import logging

from sqlmodel import Session
from src.database import engine
from src.services.reminder_service import create_reminder_service
from src.services.event_service import create_event_service

logger = logging.getLogger(__name__)

# Global scheduler instance
reminder_scheduler = BackgroundScheduler()


def process_reminders():
    """Background job to process due reminders and send notifications."""
    logger.info("Processing reminders...")
    
    try:
        with Session(engine) as db:
            reminder_service = create_reminder_service(db)
            
            # Get due reminders
            due_reminders = reminder_service.get_due_reminders()
            
            for reminder in due_reminders:
                try:
                    # Send notification based on delivery method
                    if reminder.delivery_method == "in_app":
                        send_in_app_notification(reminder)
                    elif reminder.delivery_method == "email":
                        send_email_notification(reminder)
                    
                    # Mark as sent
                    reminder_service.mark_as_sent(reminder.id)
                    
                    logger.info(f"Sent reminder {reminder.id} to user {reminder.user_id}")
                    
                except Exception as e:
                    logger.error(
                        f"Failed to send reminder {reminder.id}: {e}",
                        exc_info=True
                    )
        
        logger.info(f"Processed {len(due_reminders)} reminders")
        
    except Exception as e:
        logger.error(f"Error processing reminders: {e}", exc_info=True)


def send_in_app_notification(reminder):
    """Send in-app notification for a reminder.
    
    Args:
        reminder: Reminder instance
    """
    # In a real implementation, this would:
    # 1. Create a notification record in the database
    # 2. Broadcast via WebSocket to connected clients
    # For now, we just log it
    logger.info(
        f"In-app notification: {reminder.message or 'Task reminder'} "
        f"for task {reminder.task_id}"
    )


def send_email_notification(reminder):
    """Send email notification for a reminder.
    
    Args:
        reminder: Reminder instance
    """
    # In a real implementation, this would:
    # 1. Get user's email from database
    # 2. Send email via SMTP or transactional email service
    # For now, we just log it
    logger.info(
        f"Email notification: {reminder.message or 'Task reminder'} "
        f"for task {reminder.task_id}"
    )


def start_reminder_scheduler():
    """Start the reminder scheduler."""
    # Check for due reminders every minute
    reminder_scheduler.add_job(
        process_reminders,
        trigger=IntervalTrigger(minutes=1),
        id="process_reminders",
        name="Process reminders",
        replace_existing=True
    )
    
    reminder_scheduler.start()
    logger.info("Reminder scheduler started")


def stop_reminder_scheduler():
    """Stop the reminder scheduler."""
    reminder_scheduler.shutdown()
    logger.info("Reminder scheduler stopped")
