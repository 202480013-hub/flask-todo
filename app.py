from flask import Flask, render_template, request, redirect, url_for, abort, flash, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Security secret key required for flash messages
app.config['SECRET_KEY'] = 'your_super_secret_session_key'
# /// = relative path, //// = absolute path
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.sqlite'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    complete = db.Column(db.Boolean, default=False)

    def to_dict(self):
        """Helper method to serialize database objects to JSON."""
        return {
            "id": self.id,
            "title": self.title,
            "complete": self.complete
        }


@app.route("/")
def home():
    try:
        todo_list = db.session.execute(db.select(Todo)).scalars().all()
        return render_template("base.html", todo_list=todo_list)
    except Exception as e:
        return "Database connection error.", 500


@app.route("/add", methods=["POST"])
def add():
    title = request.form.get("title")
    if not title or not title.strip():
        flash("Title cannot be empty!", "error")
        return redirect(url_for("home"))
        
    try:
        new_todo = Todo(title=title.strip(), complete=False)
        db.session.add(new_todo)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return "Failed to save the task.", 500
        
    return redirect(url_for("home"))


@app.route("/update/<int:todo_id>", methods=["POST", "GET"])
def update(todo_id):
    todo = db.session.get(Todo, todo_id) or abort(404)
    try:
        todo.complete = not todo.complete
        db.session.commit()
    except Exception:
        db.session.rollback()
        return "Failed to update the task status.", 500
    return redirect(url_for("home"))


@app.route("/delete/<int:todo_id>", methods=["POST", "GET"])
def delete(todo_id):
    todo = db.session.get(Todo, todo_id) or abort(404)
    try:
        db.session.delete(todo)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return "Failed to delete the task.", 500
    return redirect(url_for("home"))


# =====================================================================
# REST API ENDPOINTS (CRUD Functionality)
# =====================================================================

# 1. READ ALL Tasks
@app.route("/api/todos", methods=["GET"])
def api_get_todos():
    try:
        todos = db.session.execute(db.select(Todo)).scalars().all()
        return jsonify([todo.to_dict() for todo in todos]), 200
    except Exception:
        return jsonify({"error": "Database retrieval failed"}), 500

# 2. CREATE a Task
@app.route("/api/todos", methods=["POST"])
def api_create_todo():
    data = request.get_json() or {}
    title = data.get("title")
    
    if not title or not str(title).strip():
        return jsonify({"error": "Payload missing required field: title"}), 400
        
    try:
        new_todo = Todo(title=str(title).strip(), complete=data.get("complete", False))
        db.session.add(new_todo)
        db.session.commit()
        return jsonify(new_todo.to_dict()), 201
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to create task"}), 500

# 3. READ a Single Task
@app.route("/api/todos/<int:todo_id>", methods=["GET"])
def api_get_todo(todo_id):
    todo = db.session.get(Todo, todo_id)
    if not todo:
        return jsonify({"error": f"Task with ID {todo_id} not found"}), 404
    return jsonify(todo.to_dict()), 200

# 4. UPDATE a Task Entirely / Partially
@app.route("/api/todos/<int:todo_id>", methods=["PUT"])
def api_update_todo(todo_id):
    todo = db.session.get(Todo, todo_id)
    if not todo:
        return jsonify({"error": f"Task with ID {todo_id} not found"}), 404
        
    data = request.get_json() or {}
    
    if "title" in data:
        title_val = str(data["title"])
        if not title_val.strip():
            return jsonify({"error": "Title cannot be empty"}), 400
        todo.title = title_val.strip()
        
    if "complete" in data:
        if not isinstance(data["complete"], bool):
            return jsonify({"error": "Complete status must be a boolean value"}), 400
        todo.complete = data["complete"]
        
    try:
        db.session.commit()
        return jsonify(todo.to_dict()), 200
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to update task"}), 500

# 5. DELETE a Task
@app.route("/api/todos/<int:todo_id>", methods=["DELETE"])
def api_delete_todo(todo_id):
    todo = db.session.get(Todo, todo_id)
    if not todo:
        return jsonify({"error": f"Task with ID {todo_id} not found"}), 404
        
    try:
        db.session.delete(todo)
        db.session.commit()
        return jsonify({"message": f"Task {todo_id} deleted successfully"}), 200
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to delete task"}), 500


# Custom Error Handler Pages
@app.errorhandler(404)
def page_not_found(e):
    return "404 Task or Page Not Found", 404

@app.errorhandler(500)
def internal_server_error(e):
    return "500 Internal Server Error", 500


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)