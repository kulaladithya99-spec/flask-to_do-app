from app import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    """User model for authentication"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship to ListTask
    task_lists = db.relationship('ListTask', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'

class ListTask(db.Model):
    """Represents a collection/list of tasks created at a specific time"""
    id = db.Column(db.Integer, primary_key=True)
    list_title = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Relationship to Task
    tasks = db.relationship('Task', backref='task_list', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<ListTask {self.list_title}>'
    
    def get_stats(self):
        """Get task statistics"""
        total = len(self.tasks)
        done = len([t for t in self.tasks if t.status == 'Done'])
        working = len([t for t in self.tasks if t.status == 'working'])
        pending = len([t for t in self.tasks if t.status == 'Pending'])
        
        return {
            'total': total,
            'done': done,
            'working': working,
            'pending': pending,
            'progress': int((done / total * 100) if total > 0 else 0)
        }

class Task(db.Model):
    """Represents an individual task within a ListTask"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), default="Pending")  # Pending, working, Done
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Foreign key to ListTask
    list_task_id = db.Column(db.Integer, db.ForeignKey('list_task.id'), nullable=False)
    
    def __repr__(self):
        return f'<Task {self.title}>'


