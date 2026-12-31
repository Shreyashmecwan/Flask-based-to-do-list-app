
import os
import shutil
from pathlib import Path

from flask import Flask, render_template, url_for, request, redirect
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

# Permanent Windows application data directory
DATA_DIR = (
    Path(os.getenv("LOCALAPPDATA", Path.home()))
    / "MyTodoApp"
)
DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DATA_DIR / "todo.db"

# Preserve the existing Flask-SQLAlchemy database if present
OLD_DB_PATH = Path(app.instance_path) / "todo.db"

if OLD_DB_PATH.exists() and not DB_PATH.exists():
    shutil.copy2(OLD_DB_PATH, DB_PATH)

# Database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"sqlite:///{DB_PATH.as_posix()}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False



db = SQLAlchemy(app)
migrate = Migrate(app, db)

# Database Model
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task_name = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(100), nullable=False)
    date = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    time_of_day = db.Column(db.String(50), nullable=False, default="Morning",server_default="Morning")  


class TaskHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task_name = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(100), nullable=False)
    date = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    time_of_day = db.Column(db.String(50), nullable=False, default="Morning", server_default="Morning")

# Initialize database
with app.app_context():
    db.create_all()


# Home
@app.route("/", methods=["GET", "POST"])
def home():
    tasks = Task.query.order_by(Task.date.desc()).all()
    task_history = TaskHistory.query.order_by(
    TaskHistory.date.desc()
).all()
    time_groups = {
        "Morning": [],
        "Afternoon": [],
        "Evening": []
    }

    for task in tasks:
        if task.time_of_day in time_groups:
            time_groups[task.time_of_day].append(task)
    return render_template("index.html", task_history=task_history, time_groups=time_groups)


# Add task
@app.route("/add", methods=["GET", "POST"])
def add():
    task = request.form.get("task_name")

    if task:
        new_task = Task(
            task_name=task,
            status="pending",
            date=datetime.now(),
            time_of_day=request.form.get("time_of_day", "Morning")
        )
        db.session.add(new_task)
        db.session.commit()

    return redirect(url_for("home"))


# Delete task
@app.route("/delete/<int:id>")
def delete(id):
    task = Task.query.get(id)

    if task:
        db.session.delete(task)
        db.session.commit()

    return redirect(url_for("home"))


# Complete task
@app.route("/complete/<int:id>")
def complete(id):
    task = Task.query.get(id)

    if task: 
        completed = TaskHistory(
            task_name=task.task_name,
            status="completed",
            date=datetime.now(),
            time_of_day=task.time_of_day
        )
        db.session.add(completed)
        db.session.delete(task)

        db.session.commit()

    return redirect(url_for("home"))




@app.route("/clear_history", methods=["POST"])
def clear_history():
    TaskHistory.query.delete()
    db.session.commit()
    return redirect(url_for("home"))