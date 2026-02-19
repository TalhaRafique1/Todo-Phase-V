"""Priority enum and utilities."""

from enum import IntEnum


class Priority(IntEnum):
    """Task priority levels."""
    LOW = 0
    MEDIUM = 1
    HIGH = 2
    URGENT = 3
    
    @classmethod
    def from_int(cls, value: int) -> "Priority":
        """Convert integer to Priority enum with validation."""
        if value < 0 or value > 3:
            raise ValueError(f"Invalid priority value: {value}. Must be 0-3.")
        return cls(value)
    
    @classmethod
    def get_label(cls, priority: int) -> str:
        """Get human-readable label for priority."""
        labels = {
            cls.LOW: "Low",
            cls.MEDIUM: "Medium",
            cls.HIGH: "High",
            cls.URGENT: "Urgent"
        }
        return labels.get(cls.from_int(priority), "Medium")
    
    @classmethod
    def get_color(cls, priority: int) -> str:
        """Get color code for priority."""
        colors = {
            cls.LOW: "#6B7280",      # Gray
            cls.MEDIUM: "#3B82F6",   # Blue
            cls.HIGH: "#F97316",     # Orange
            cls.URGENT: "#EF4444"    # Red
        }
        return colors.get(cls.from_int(priority), "#3B82F6")


PRIORITY_LABELS = {
    0: "Low",
    1: "Medium",
    2: "High",
    3: "Urgent"
}

PRIORITY_COLORS = {
    0: "#6B7280",
    1: "#3B82F6",
    2: "#F97316",
    3: "#EF4444"
}
