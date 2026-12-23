from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory
from pathlib import Path
from werkzeug.utils import secure_filename
import sqlite3
import os

BASE_DIR = Path(__file__).resolve().parent
PAPER_DIR = BASE_DIR / "papers"
DB_PATH = BASE_DIR / "exammate.db"
ALLOWED_EXTENSIONS = {"pdf"}

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-before-deployment")
PAPER_DIR.mkdir(exist_ok=True)

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS papers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                subject TEXT NOT NULL,
                semester TEXT NOT NULL,
                year TEXT NOT NULL,
                filename TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS quiz_scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student TEXT NOT NULL,
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/")
def home():
    with get_db() as conn:
        papers = conn.execute("SELECT * FROM papers ORDER BY id DESC LIMIT 5").fetchall()
        paper_count = conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
    return render_template("index.html", papers=papers, paper_count=paper_count)

@app.route("/papers")
def papers():
    subject = request.args.get("subject", "").strip()
    year = request.args.get("year", "").strip()
    query = "SELECT * FROM papers WHERE 1=1"
    params = []
    if subject:
        query += " AND subject LIKE ?"
        params.append(f"%{subject}%")
    if year:
        query += " AND year LIKE ?"
        params.append(f"%{year}%")
    query += " ORDER BY subject, year DESC"
    with get_db() as conn:
        results = conn.execute(query, params).fetchall()
    return render_template("papers.html", papers=results, subject=subject, year=year)

@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        subject = request.form.get("subject", "").strip()
        semester = request.form.get("semester", "").strip()
        year = request.form.get("year", "").strip()
        file = request.files.get("paper")

        if not all([title, subject, semester, year]) or not file or not file.filename:
            flash("Please complete every field and choose a PDF.")
            return redirect(url_for("upload"))
        if not allowed_file(file.filename):
            flash("Only PDF files are allowed.")
            return redirect(url_for("upload"))

        filename = secure_filename(file.filename)
        # Avoid overwriting a previously uploaded paper.
        stem, suffix = os.path.splitext(filename)
        counter = 1
        while (PAPER_DIR / filename).exists():
            filename = f"{stem}_{counter}{suffix}"
            counter += 1
        file.save(PAPER_DIR / filename)

        with get_db() as conn:
            conn.execute(
                "INSERT INTO papers (title, subject, semester, year, filename) VALUES (?, ?, ?, ?, ?)",
                (title, subject, semester, year, filename)
            )
        flash("Question paper uploaded successfully.")
        return redirect(url_for("papers"))
    return render_template("upload.html")

@app.route("/download/<int:paper_id>")
def download(paper_id):
    with get_db() as conn:
        paper = conn.execute("SELECT filename FROM papers WHERE id = ?", (paper_id,)).fetchone()
    if not paper:
        flash("Paper not found.")
        return redirect(url_for("papers"))
    return send_from_directory(PAPER_DIR, paper["filename"], as_attachment=True)

QUIZ = [
    {
        "question": "Which data structure follows the LIFO principle?",
        "options": ["Queue", "Stack", "Tree", "Graph"],
        "answer": "Stack",
        "explanation": "A stack follows Last In, First Out (LIFO)."
    },
    {
        "question": "Which language is commonly used for data science?",
        "options": ["HTML", "CSS", "Python", "XML"],
        "answer": "Python",
        "explanation": "Python has many data science libraries, including pandas and NumPy."
    },
    {
        "question": "What does SQL stand for?",
        "options": ["Structured Query Language", "Simple Question List", "System Queue Logic", "Standard Quick Language"],
        "answer": "Structured Query Language",
        "explanation": "SQL is used to manage and query relational databases."
    },
    {
        "question": "Which algorithm explores a graph level by level?",
        "options": ["DFS", "BFS", "Quick sort", "Binary search"],
        "answer": "BFS",
        "explanation": "Breadth-First Search explores neighbouring vertices before moving to the next level."
    }
]

@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    if request.method == "POST":
        score = 0
        answers = request.form
        review = []
        for i, item in enumerate(QUIZ):
            chosen = answers.get(f"q{i}", "")
            correct = chosen == item["answer"]
            score += int(correct)
            review.append({"question": item["question"], "chosen": chosen or "Not answered",
                           "answer": item["answer"], "correct": correct,
                           "explanation": item["explanation"]})
        student = request.form.get("student", "").strip() or "Student"
        with get_db() as conn:
            conn.execute("INSERT INTO quiz_scores (student, score, total) VALUES (?, ?, ?)",
                         (student, score, len(QUIZ)))
        return render_template("result.html", score=score, total=len(QUIZ), review=review)
    return render_template("quiz.html", questions=QUIZ)

@app.route("/assistant", methods=["GET", "POST"])
def assistant():
    answer = None
    question = ""
    if request.method == "POST":
        question = request.form.get("question", "").strip()
        if question:
            answer = (
                "Study tip: break this topic into a definition, key points, an example, "
                "and a short practice question. This starter version does not connect to a live AI model yet. "
                "You can add an AI API integration later using an environment variable for the API key."
            )
    return render_template("assistant.html", answer=answer, question=question)

@app.route("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
