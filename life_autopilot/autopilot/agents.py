from datetime import datetime, timedelta

def task_breakdown_agent(goal):
    goal = goal.lower()

    if "interview" in goal:
        return ["Resume Preparation", "DSA Practice", "Mock Interview"]
    elif "exam" in goal:
        return ["Concept Revision", "Practice Questions", "Final Revision"]
    else:
        return ["Planning", "Execution", "Review"]

def scheduler_agent(tasks):
    schedule = []
    start_time = datetime.now() + timedelta(days=1)

    for task in tasks:
        schedule.append({
            "title": f"AI Task: {task}",
            "start": start_time,
            "end": start_time + timedelta(hours=2)
        })
        start_time += timedelta(days=1)

    return schedule
