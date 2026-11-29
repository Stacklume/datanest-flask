from flask import Flask, render_template, redirect, request

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)


app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
db = SQLAlchemy(app)


class MyTask(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(200), nullable=False)
    complete = db.Column(db.Integer, default=0)
    created = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"Task {self.id}"


@app.route('/', methods=["POST", "GET"])
def index():
    

    if request.method == "POST":
        current_task = request.form["content"]
        print("RECEIVED TASK:", current_task)
        new_task = MyTask(content=current_task)

        try:
            db.session.add(new_task)
            db.session.commit()
            print("TASK SAVED!")
            print("NEW TASK ID:", new_task.id)
            return redirect("/")

        except Exception as e:
            db.session.rollback()
            print(f"ERROR: {e}")
            return f"ERROR: {e}"

    tasks = MyTask.query.order_by(MyTask.created).all()
    print("FETCHED TASKS:", tasks)
    print("TASK CONTENTS:", [task.content for task in tasks])

    return render_template("index.html", tasks=tasks)

@app.route("/delete/<int:id>")
def delete(id:int):
    delete_task=MyTask.query.get_or_404(id)
    try:
        db.session.delete(delete_task)
        db.session.commit()
        return redirect("/")
    except Exception as e:
        return f"ERROR: {e}"

@app.route("/update/<int:id>", methods=["POST", "GET"])
def update(id:int):
    task=MyTask.query.get_or_404(id)
    if request.method=="POST":
        task.content=request.form["content"]
        try:
            db.session.commit()
            return redirect("/")
        except Exception as e:
            return f"ERROR: {e}"
    else:
        return render_template("update.html", task=task)


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)
