"""Six-week GenAI lab prototypes. Python 3.10+, standard library only."""
import argparse, json, os, re, sqlite3, sys, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = ROOT / "student_tasks.sqlite3"
DOCS = {
    "attendance.txt": "Students must maintain at least 75 percent attendance to be eligible for examinations. Students should contact the academic office for attendance corrections.",
    "library.txt": "Students may borrow up to three library books for fourteen days. Return or renew books before the due date.",
    "placement.txt": "The placement cell conducts interview preparation workshops and shares job opportunities with registered students.",
}
def model(prompt):
    if os.getenv("GENAI_USE_OLLAMA") != "1":
        return None
    url = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
    data = json.dumps({"model": os.getenv("OLLAMA_MODEL", "llama3.2"), "prompt": prompt, "stream": False}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers={"Content-Type":"application/json"}), timeout=90) as response:
            return json.load(response)["response"]
    except (urllib.error.URLError, TimeoutError, KeyError, json.JSONDecodeError) as exc:
        raise RuntimeError("Ollama request failed. Check server, model and OLLAMA_URL: " + str(exc)) from exc

def resume(text):
    prompt = ("You are an interview coach. Use only the student's supplied facts. "
              "Identify missing evidence, suggest improvements, and ask three interview questions. "
              "Do not invent qualifications. Student facts: " + text)
    result = model(prompt)
    return result or ("Demo feedback: Give a concrete example and measurable outcome for: " + text +
        "\nQuestions: 1. What was your contribution? 2. What challenge did you solve? 3. What would you improve?")

def connect():
    db = sqlite3.connect(DB)
    db.execute("CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY, title TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0)")
    return db

def task(action, title=None, task_id=None):
    with connect() as db:
        if action == "add":
            if not title or not title.strip(): raise ValueError("A task title is required.")
            db.execute("INSERT INTO tasks(title) VALUES (?)", (title.strip(),))
            return "Task added."
        if action == "done":
            cur = db.execute("UPDATE tasks SET done=1 WHERE id=?", (task_id,))
            return "Task completed." if cur.rowcount else "Task not found."
        rows = db.execute("SELECT id,title,done FROM tasks ORDER BY id").fetchall()
        return "\n".join(f"{i}: [{'x' if done else ' '}] {title}" for i,title,done in rows) or "No tasks."

def helpdesk(message, approve=False):
    low = message.lower()
    category = next((c for c, words in {
        "attendance": ("attendance", "absent"),
        "library": ("library", "book"),
        "placement": ("placement", "interview", "job")
    }.items() if any(w in low for w in words)), "general")
    draft = f"Your {category} request has been recorded for staff review."
    return {"category": category, "draft": draft, "status": "approved locally" if approve else "awaiting human approval",
            "action": "No message sent; approval is a classroom simulation."}

STOP = set("a an and are as at be by can could do does for from how i in is it may me of on or our please should student students the their to what when where who why with".split())
def terms(text):
    return set(re.findall(r"[a-z0-9]+", text.lower())) - STOP

def retrieve(question, top_k=2):
    query = terms(question)
    ranked = sorted(((len(query & terms(body)), name, body) for name, body in DOCS.items()), reverse=True)
    return [(name, body) for score,name,body in ranked[:top_k] if score > 0]

def knowledge(question):
    hits = retrieve(question)
    if not hits: return "Insufficient evidence in the sample documents."
    # Extractive output keeps each displayed claim tied to its source.
    return "\n".join(f"[{name}] {body}" for name,body in hits)

def agents(goal):
    # Deterministic role handoffs make the workflow reproducible without a model.
    return [
        {"role":"Business analyst", "output":f"User goal: {goal}. Define users, constraints and acceptance criteria."},
        {"role":"Architect", "output":"Propose UI -> API -> knowledge retrieval; keep secrets server-side and require approval for actions."},
        {"role":"Developer", "output":"Implement the smallest testable vertical slice using the task and knowledge labs."},
        {"role":"QA", "output":"Test valid input, empty input, unsupported questions and failed tool calls."},
        {"role":"Reviewer", "output":"Review source citations, privacy, tests and human approval before demonstration."},
    ]

def capstone(question):
    return {"question":question, "evidence":knowledge(question),
            "workflow":helpdesk(question), "design_review":agents(question)}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="lab", required=True)
    p = sub.add_parser("resume"); p.add_argument("facts")
    p = sub.add_parser("tasks"); p.add_argument("action", choices=["add","list","done"]); p.add_argument("value", nargs="?")
    p = sub.add_parser("helpdesk"); p.add_argument("message"); p.add_argument("--approve", action="store_true")
    p = sub.add_parser("rag"); p.add_argument("question")
    p = sub.add_parser("agents"); p.add_argument("goal")
    p = sub.add_parser("capstone"); p.add_argument("question")
    args = parser.parse_args()
    try:
        if args.lab == "resume": result = resume(args.facts)
        elif args.lab == "tasks":
            if args.action == "done" and (not args.value or not args.value.isdigit()):
                parser.error("tasks done requires a numeric task ID")
            result = task(args.action, title=args.value, task_id=int(args.value) if args.action == "done" else None)
        elif args.lab == "helpdesk": result = helpdesk(args.message, args.approve)
        elif args.lab == "rag": result = knowledge(args.question)
        elif args.lab == "agents": result = agents(args.goal)
        else: result = capstone(args.question)
        print(json.dumps(result, indent=2) if isinstance(result, (dict,list)) else result)
    except (ValueError, RuntimeError) as exc:
        print("Error:", exc, file=sys.stderr); return 1
    return 0

if __name__ == "__main__": sys.exit(main())
