import os
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///todos.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Task(db.Model):
    """SQLite database model representing a to-do task."""
    __tablename__ = 'tasks'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    completed = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return {"id": self.id, "title": self.title, "completed": self.completed}

with app.app_context():
    db.create_all()

@app.route('/', methods=['GET'])
def health():
    """Root health-check endpoint confirming the container is running on port 5000."""
    return jsonify({"status": "running", "service": "dockerized-flask-todo"}), 200

@app.route('/api/tasks', methods=['GET', 'POST'])
def handle_tasks():
    """List all tasks or create a new task."""
    if request.method == 'POST':
        data = request.get_json() or {}
        title = str(data.get('title', '')).strip()
        if not title or len(title) > 200:
            return jsonify({"error": "Valid 'title' (1-200 chars) is required"}), 400
        task = Task(title=title, completed=bool(data.get('completed', False)))
        db.session.add(task)
        db.session.commit()
        return jsonify({"task": task.to_dict()}), 201

    tasks = Task.query.order_by(Task.id.asc()).all()
    return jsonify({"tasks": [t.to_dict() for t in tasks]}), 200

@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Delete a task by ID."""
    task = db.session.get(Task, task_id)
    if not task:
        return jsonify({"error": "Task not found"}), 404
    db.session.delete(task)
    db.session.commit()
    return jsonify({"message": "Task deleted"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=os.getenv('FLASK_DEBUG', '0') == '1')
