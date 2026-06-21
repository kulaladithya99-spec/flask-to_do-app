from flask import Blueprint, render_template, redirect, request, url_for, flash, session
from app import db
from app.models import Task, ListTask, User
from functools import wraps

task_bp = Blueprint('tasks', __name__)

def login_required(f):
    """Decorator to check if user is logged in"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    """Get current logged-in user"""
    if 'user_id' in session:
        return User.query.get(session['user_id'])
    return None

# ============= TASK LIST ROUTES =============

@task_bp.route('/view_list')
@login_required
def view_list():
    """View all task lists for current user"""
    user = get_current_user()
    task_lists = ListTask.query.filter_by(user_id=user.id).order_by(ListTask.created_at.desc()).all()
    return render_template('task_list.html', task_lists=task_lists)

@task_bp.route('/create_list', methods=["POST"])
@login_required
def create_list():
    """Create a new task list"""
    user = get_current_user()
    list_title = request.form.get('list_title', '').strip()
    
    if not list_title:
        flash('Please provide a list title', 'danger')
        return redirect(url_for('tasks.view_list'))
    
    if len(list_title) > 100:
        flash('List title is too long (max 100 characters)', 'danger')
        return redirect(url_for('tasks.view_list'))
    
    try:
        new_list = ListTask(list_title=list_title, user_id=user.id)
        db.session.add(new_list)
        db.session.commit()
        flash(f'Task list "{list_title}" created successfully', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error creating task list', 'danger')
    
    return redirect(url_for('tasks.view_list'))

@task_bp.route('/list/<int:list_id>')
@login_required
def view_list_tasks(list_id):
    """View all tasks in a specific list"""
    user = get_current_user()
    task_list = ListTask.query.get(list_id)
    
    if not task_list:
        flash('Task list not found', 'danger')
        return redirect(url_for('tasks.view_list'))
    
    if task_list.user_id != user.id:
        flash('You do not have permission to view this list', 'danger')
        return redirect(url_for('tasks.view_list'))
    
    return render_template('task_detail.html', task_list=task_list)

@task_bp.route('/list/<int:list_id>/add', methods=["POST"])
@login_required
def add_task_to_list(list_id):
    """Add a new task to a specific list"""
    user = get_current_user()
    task_list = ListTask.query.get(list_id)
    
    if not task_list:
        flash('Task list not found', 'danger')
        return redirect(url_for('tasks.view_list'))
    
    if task_list.user_id != user.id:
        flash('You do not have permission to add tasks to this list', 'danger')
        return redirect(url_for('tasks.view_list'))
    
    title = request.form.get('title', '').strip()
    if not title:
        flash('Please provide a task title', 'danger')
        return redirect(url_for('tasks.view_list_tasks', list_id=list_id))
    
    if len(title) > 100:
        flash('Task title is too long (max 100 characters)', 'danger')
        return redirect(url_for('tasks.view_list_tasks', list_id=list_id))
    
    try:
        new_task = Task(title=title, status='Pending', list_task_id=list_id)
        db.session.add(new_task)
        db.session.commit()
        flash('Task added successfully', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error adding task', 'danger')
    
    return redirect(url_for('tasks.view_list_tasks', list_id=list_id))

@task_bp.route('/task/<int:task_id>/toggle', methods=["POST"])
@login_required
def toggle_task(task_id):
    """Toggle task status (Pending → working → Done → Pending)"""
    user = get_current_user()
    task = Task.query.get(task_id)
    
    if not task:
        flash('Task not found', 'danger')
        return redirect(url_for('tasks.view_list'))
    
    # Check if task has a valid list and user has permission
    if not task.task_list:
        flash('Task list not found', 'danger')
        return redirect(url_for('tasks.view_list'))
    
    if task.task_list.user_id != user.id:
        flash('You do not have permission to modify this task', 'danger')
        return redirect(url_for('tasks.view_list'))
    
    # Store list_id before try block
    list_id = task.list_task_id
    
    try:
        if task.status == 'Pending':
            task.status = 'working'
        elif task.status == 'working':
            task.status = 'Done'
        else:
            task.status = 'Pending'
        db.session.commit()
        flash(f'Task status updated to {task.status}', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error updating task', 'danger')
    
    return redirect(url_for('tasks.view_list_tasks', list_id=list_id))

@task_bp.route('/task/<int:task_id>/delete', methods=["POST"])
@login_required
def delete_task(task_id):
    """Delete a specific task"""
    user = get_current_user()
    task = Task.query.get(task_id)
    
    if not task:
        flash('Task not found', 'danger')
        return redirect(url_for('tasks.view_list'))
    
    # Check if task has a valid list and user has permission
    if not task.task_list:
        flash('Task list not found', 'danger')
        return redirect(url_for('tasks.view_list'))
    
    if task.task_list.user_id != user.id:
        flash('You do not have permission to delete this task', 'danger')
        return redirect(url_for('tasks.view_list'))
    
    # Store list_id before try block
    list_id = task.list_task_id
    
    try:
        db.session.delete(task)
        db.session.commit()
        flash('Task deleted successfully', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error deleting task', 'danger')
    
    return redirect(url_for('tasks.view_list_tasks', list_id=list_id))

@task_bp.route('/list/<int:list_id>/delete', methods=["POST"])
@login_required
def delete_list(list_id):
    """Delete an entire task list and all its tasks"""
    user = get_current_user()
    task_list = ListTask.query.get(list_id)
    
    if not task_list:
        flash('Task list not found', 'danger')
        return redirect(url_for('tasks.view_list'))
    
    if task_list.user_id != user.id:
        flash('You do not have permission to delete this list', 'danger')
        return redirect(url_for('tasks.view_list'))
    
    try:
        db.session.delete(task_list)
        db.session.commit()
        flash('Task list deleted successfully', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error deleting task list', 'danger')
    
    return redirect(url_for('tasks.view_list'))
