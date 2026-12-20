"""Boshlay AI - prototype v0.1
A simple goal-planning assistant that runs in the console.

It takes a goal and a deadline, splits the goal into phases and tasks,
saves the plan to a file and tracks progress.

Note: this first version uses simple rules (no AI model yet).
An AI model (LLM) that personalises and adapts the plan is the next step.
"""
import json
import os

DATA_FILE = "plan.json"

# Phases of every plan: (name, share of the time, tasks)
PHASES = [
    ("Research", 0.15, ["Define exactly what success looks like",
                        "Collect resources, courses or examples"]),
    ("Plan",     0.15, ["Break the goal into weekly targets",
                        "Choose tools and set a daily time slot"]),
    ("Action",   0.55, ["Complete the first weekly target",
                        "Complete the middle weekly targets",
                        "Complete the final weekly target"]),
    ("Review",   0.15, ["Check results against the goal",
                        "Write down lessons and next steps"]),
]


def create_plan(goal, days):
    """Build a plan: every task gets a due day inside the deadline."""
    tasks = []
    start = 1
    for name, share, items in PHASES:
        length = max(1, round(days * share))
        step = max(1, length // len(items))
        for i, text in enumerate(items):
            due = min(days, start + step * (i + 1) - 1)
            tasks.append({"phase": name, "task": text, "due_day": due, "done": False})
        start += length
    return {"goal": goal, "days": days, "tasks": tasks}


def save(plan):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(plan, f, indent=2, ensure_ascii=False)


def load():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, encoding="utf-8") as f:
            return json.load(f)
    return None


def progress(plan):
    done = sum(1 for t in plan["tasks"] if t["done"])
    total = len(plan["tasks"])
    percent = int(100 * done / total) if total else 0
    bar = "#" * (percent // 5) + "-" * (20 - percent // 5)
    return f"[{bar}] {percent}%  ({done}/{total} tasks)"


def show(plan):
    print(f"\nGoal: {plan['goal']}  (deadline: {plan['days']} days)")
    for n, t in enumerate(plan["tasks"], 1):
        mark = "x" if t["done"] else " "
        print(f" {n:2}. [{mark}] day {t['due_day']:3} | {t['phase']:8} | {t['task']}")
    print("\nProgress:", progress(plan))


def ask_int(text, low, high):
    while True:
        value = input(text).strip()
        if value.isdigit() and low <= int(value) <= high:
            return int(value)
        print(f"Please enter a number from {low} to {high}.")


def new_plan():
    goal = input("What is your goal? ").strip() or "My goal"
    days = ask_int("In how many days do you want to reach it? (7-365): ", 7, 365)
    plan = create_plan(goal, days)
    save(plan)
    print("Plan created and saved!")
    return plan


def main():
    print("=== Boshlay AI (prototype v0.1) ===")
    plan = load()
    if plan:
        print("Saved plan found:", plan["goal"])
    else:
        plan = new_plan()

    while True:
        print("\n1) Show plan   2) Mark task done   3) Add own task")
        print("4) New plan    5) Exit")
        choice = input("Choose: ").strip()
        if choice == "1":
            show(plan)
        elif choice == "2":
            show(plan)
            n = ask_int("Task number: ", 1, len(plan["tasks"]))
            plan["tasks"][n - 1]["done"] = True
            save(plan)
            print("Done! Progress:", progress(plan))
        elif choice == "3":
            text = input("Task description: ").strip()
            if text:
                day = ask_int("Due day: ", 1, plan["days"])
                plan["tasks"].append({"phase": "Own", "task": text,
                                      "due_day": day, "done": False})
                plan["tasks"].sort(key=lambda t: t["due_day"])
                save(plan)
                print("Task added.")
        elif choice == "4":
            plan = new_plan()
        elif choice == "5":
            print("Good luck with your goal!")
            break
        else:
            print("Unknown choice.")


if __name__ == "__main__":
    main()
