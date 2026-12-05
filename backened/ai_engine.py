def analyze_task(title, description, due_date):
    """Analyze a task and suggest its priority."""

    text = (title + " " + description).lower()

    high_keywords = [
        "urgent", "important", "exam",
        "deadline", "hackathon", "project"
    ]

    medium_keywords = [
        "assignment", "meeting", "study",
        "practice", "prepare"
    ]

    if any(word in text for word in high_keywords):
        priority = "High"
    elif any(word in text for word in medium_keywords):
        priority = "Medium"
    else:
        priority = "Low"

    return {
        "task": title,
        "priority": priority,
        "due_date": due_date,
        "suggestion": get_suggestion(priority)
    }


def get_suggestion(priority):
    """Generate a productivity suggestion."""

    suggestions = {
        "High": "Complete this task first. Give it your full attention.",
        "Medium": "Schedule time for this task and complete it soon.",
        "Low": "Complete this task when your important work is finished."
    }

    return suggestions.get(priority, "Plan your task carefully.")


def generate_task_steps(title):
    """Break a task into smaller steps."""

    return [
        f"Understand the requirements of {title}",
        "Create a step-by-step plan",
        "Start working on the task",
        "Review your progress",
        "Complete and verify the task"
    ]
