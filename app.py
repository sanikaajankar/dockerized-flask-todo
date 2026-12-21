import os
import time
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import OperationalError, SQLAlchemyError

app = Flask(__name__)

database_url = os.getenv('DATABASE_URL', 'postgresql+psycopg2://todouser:todopass@db:5432/tododb')
if database_url.startswith('postgres://'):
    database_url = database_url.replace('postgres://', 'postgresql+psycopg2://', 1)

app.config['SQLALCHEMY_DATABASE_URI'] = database_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Task(db.Model):
    """PostgreSQL database model representing a to-do task."""
    __tablename__ = 'tasks'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    completed = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return {"id": self.id, "title": self.title, "completed": self.completed}

def init_db(retries=5, delay=2):
    """Create database tables with retry logic while PostgreSQL initializes."""
    for attempt in range(retries):
        try:
            with app.app_context():
                db.create_all()
            return
        except OperationalError:
            if attempt == retries - 1:
                raise
            time.sleep(delay)

init_db()

@app.route('/', methods=['GET'])
def health():
    """Health-check endpoint verifying Flask and PostgreSQL connectivity."""
    return jsonify({"status": "running", "database": "postgresql"}), 200

@app.route('/api/tasks', methods=['GET', 'POST'])
def handle_tasks():
    """List all tasks or create a new task in PostgreSQL."""
    if request.method == 'POST':
        data = request.get_json() or {}
        title = str(data.get('title', '')).strip()
        if not title or len(title) > 200:
            return jsonify({"error": "Valid 'title' (1-200 chars) is required"}), 400
        try:
            task = Task(title=title, completed=bool(data.get('completed', False)))
            db.session.add(task)
            db.session.commit()
            return jsonify({"task": task.to_dict()}), 201
        except SQLAlchemyError:
            db.session.rollback()
            return jsonify({"error": "Database error while saving task"}), 500

    tasks = Task.query.order_by(Task.id.asc()).all()
    return jsonify({"tasks": [t.to_dict() for t in tasks]}), 200

@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Delete a task by ID from PostgreSQL."""
    task = db.session.get(Task, task_id)
    if not task:
        return jsonify({"error": "Task not found"}), 404
    try:
        db.session.delete(task)
        db.session.commit()
        return jsonify({"message": "Task deleted"}), 200
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database error while deleting task"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=os.getenv('FLASK_DEBUG', '0') == '1')
