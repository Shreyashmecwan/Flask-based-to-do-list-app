from flask import Flask, render_template,url_for,request,redirect
from flask_sqlalchemy import SQLAlchemy



app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todo.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Task(db.Model):
    id = db.Column(db.Integer , primary_key=True)
    task_name = db.Column(db.String(100),nullable=False)
    status = db.Column(db.String(100),nullable=False)

with app.app_context():
    db.create_all()




@app.route("/", methods=["GET","POST"])
def home():
    tasks = Task.query.all()
    return render_template('index.html' , tasks=tasks)

@app.route("/add",methods=['GET','POST'])
def add():
    task = request.form.get('task_name')
    if task:
        new_task = Task(task_name=task,status='pending')
        db.session.add(new_task)
        db.session.commit()

    return redirect(url_for('home'))


@app.route("/delete/<int:id>")
def delete(id):
    task = Task.query.get(id)
    if task:
        db.session.delete(task)
        db.session.commit()

    return redirect(url_for('home'))


@app.route("/complete/<int:id>")
def complete(id):
    task = Task.query.get(id)
    if task:
        task.status = 'completed'
        db.session.commit()

    return redirect(url_for('home'))


if __name__ == "__main__":
    app.run(debug=True)
