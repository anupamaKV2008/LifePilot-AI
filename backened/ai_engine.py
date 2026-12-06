
from datetime import date


# ========================================
# AI TASK PRIORITIZATION
# ========================================

def analyze_task(title, description, due_date):
    """
    Analyze tasks using keywords and deadlines.
    Assign HIGH, MEDIUM or LOW priority.
    """

    title = title or ""
    description = description or ""

    text = (title + " " + description).lower()

    high_keywords = [
        "urgent",
        "important",
        "exam",
        "deadline",
        "hackathon",
        "project",
        "emergency"
    ]

    medium_keywords = [
        "assignment",
        "meeting",
        "study",
        "practice",
        "prepare",
        "revision"
    ]

    priority = "Low"
    reason = "This task can be completed later."

    # Check task keywords
    if any(word in text for word in high_keywords):
        priority = "High"
        reason = "This task contains important or urgent keywords."

    elif any(word in text for word in medium_keywords):
        priority = "Medium"
        reason = "This task requires planned attention."

    # Check due date
    if due_date:
        try:
            deadline = date.fromisoformat(due_date)
            today = date.today()
            days_left = (deadline - today).days

            if days_left < 0:
                priority = "High"
                reason = "This task is overdue. Complete it immediately."

            elif days_left <= 2:
                priority = "High"
                reason = "The deadline is very close."

            elif days_left <= 7 and priority == "Low":
                priority = "Medium"
                reason = "The deadline is approaching."

        except (ValueError, TypeError):
            pass

    return {
        "task": title,
        "priority": priority,
        "due_date": due_date,
        "reason": reason,
        "suggestion": get_suggestion(priority)
    }


# ========================================
# PRODUCTIVITY SUGGESTIONS
# ========================================

def get_suggestion(priority):

    suggestions = {
        "High": "Complete this task first. Give it your full attention.",
        "Medium": "Schedule time for this task and complete it soon.",
        "Low": "Complete this task when your important work is finished."
    }

    return suggestions.get(
        priority,
        "Plan your task carefully."
    )


# ========================================
# AUTOMATIC TASK BREAKDOWN
# ========================================

def generate_task_steps(title):

    return [
        f"Understand the requirements of {title}",
        "Create a step-by-step plan",
        "Start working on the task",
        "Review your progress",
        "Complete and verify the task"
    ]
