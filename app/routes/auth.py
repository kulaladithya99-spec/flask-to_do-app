from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app import db
from app.models import User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=["GET", "POST"])
def login():
    """User login"""
    if 'user_id' in session:
        return redirect(url_for('tasks.view_list'))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash('Please provide username and password', 'danger')
            return redirect(url_for('auth.login'))

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            session['user_id'] = user.id
            session['username'] = user.username
            flash(f'Welcome back, {username}!', 'success')
            return redirect(url_for('tasks.view_list'))
        else:
            flash('Invalid username or password', 'danger')

    return render_template("login.html")

@auth_bp.route('/signup', methods=["GET", "POST"])
def signup():
    """User registration"""
    if 'user_id' in session:
        return redirect(url_for('tasks.view_list'))
    
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # Validation
        if not username or not password:
            flash('Please provide username and password', 'danger')
            return redirect(url_for('auth.signup'))
        
        if len(username) < 3:
            flash('Username must be at least 3 characters', 'danger')
            return redirect(url_for('auth.signup'))
        
        if len(password) < 6:
            flash('Password must be at least 6 characters', 'danger')
            return redirect(url_for('auth.signup'))
        
        if password != confirm_password:
            flash('Passwords do not match', 'danger')
            return redirect(url_for('auth.signup'))

        # Check if user already exists
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('Username already exists', 'danger')
            return redirect(url_for('auth.signup'))

        # Create new user
        try:
            new_user = User(username=username)
            new_user.set_password(password)
            db.session.add(new_user)
            db.session.commit()
            flash('Signup successful! Please login', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred during signup', 'danger')
            return redirect(url_for('auth.signup'))
    
    return render_template("signup.html")

@auth_bp.route("/logout")
def logout():
    """User logout"""
    username = session.get('username', 'User')
    session.clear()
    flash(f'See you soon, {username}!', 'info')
    return redirect(url_for('auth.login'))
