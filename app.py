import os
from flask import Flask, render_template, redirect, url_for, request, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager, login_user, login_required, logout_user, UserMixin, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io
import base64
import random

app = Flask(__name__, instance_relative_config=True)
app.secret_key = os.getenv('SECRET_KEY', 'this_should_be_a_random_secret')

# --------------------
# Database Configuration
# --------------------
database_url = os.getenv('DATABASE_URL') or os.getenv('MYSQL_URL')
if database_url:
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
else:
    os.makedirs(app.instance_path, exist_ok=True)
    sqlite_path = os.path.join(app.instance_path, 'anxiety.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{sqlite_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)

db = SQLAlchemy(app)

# --------------------
# Login Manager Setup
# --------------------
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

# --------------------
# Database Models
# --------------------
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(20), nullable=False)
    registered_at = db.Column(db.DateTime, default=datetime.utcnow)

class AnxietyLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    anxiety_level = db.Column(db.Integer, nullable=False)
    score_text = db.Column(db.String(20), nullable=False)
    notes = db.Column(db.String(250))

# --------------------
# User Loader
# --------------------
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --------------------
# Helper Functions
# --------------------
def get_anxiety_label(score):
    if score <= 8:
        return 'Low'
    if score <= 13:
        return 'Moderate'
    return 'High'

# --------------------
# Routes
# --------------------
@app.route('/')
def home():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        username = request.form['username']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])
        age = int(request.form['age'])
        gender = request.form['gender']

        if User.query.filter_by(username=username).first():
            flash('Username already exists. Please choose another.', 'warning')
            return redirect(url_for('register'))
        if User.query.filter_by(email=email).first():
            flash('Email already registered. Please login instead.', 'warning')
            return redirect(url_for('register'))

        new_user = User(
            name=name,
            username=username,
            email=email,
            password=password,
            age=age,
            gender=gender,
        )
        db.session.add(new_user)
        db.session.commit()

        flash('Welcome! Your account has been created successfully.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        identifier = request.form['username']
        password = request.form['password']
        user = User.query.filter(
            (User.username == identifier) | (User.email == identifier)
        ).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            session.permanent = True
            flash(f'Welcome back, {user.name}!', 'success')
            return redirect(url_for('dashboard'))
        flash('Invalid username/email or password.', 'danger')

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    session.clear()
    flash('You have been securely logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    logs = AnxietyLog.query.filter_by(user_id=current_user.id).order_by(AnxietyLog.date).all()
    dates = [log.date.strftime('%Y-%m-%d') for log in logs]
    levels = [log.anxiety_level for log in logs]

    suggestion = 'Keep logging your wellness progress.'
    last_assessment = None
    if logs:
        last_assessment = logs[-1]
        if last_assessment.anxiety_level >= 14:
            suggestion = 'High anxiety detected. Try a guided breathing exercise now.'
        elif last_assessment.anxiety_level >= 9:
            suggestion = 'Moderate anxiety. Practice a short relaxation routine.'
        else:
            suggestion = 'Low anxiety. Keep using your calming habits.'

    img_data = None
    if dates:
        plt.figure(figsize=(6, 3))
        plt.plot(dates, levels, marker='o', color='#5D9CEC')
        plt.fill_between(dates, levels, color='#A3C1FF', alpha=0.3)
        plt.title('Anxiety Score Over Time')
        plt.xlabel('Date')
        plt.ylabel('Score')
        plt.ylim(0, 16)
        plt.xticks(rotation=45)
        plt.tight_layout()
        buf = io.BytesIO()
        plt.savefig(buf, format='png', transparent=True)
        buf.seek(0)
        img_data = base64.b64encode(buf.getvalue()).decode()
        plt.close()

    return render_template(
        'dashboard.html',
        suggestion=suggestion,
        img_data=img_data,
        logs=reversed(logs),
        last_assessment=last_assessment,
    )

@app.route('/anxiety', methods=['GET', 'POST'])
@login_required
def log_anxiety():
    questions = [
        {
            'name': 'q1',
            'text': 'How often do you feel nervous, anxious or on edge?',
            'options': [
                {'label': 'Not at all', 'value': 1},
                {'label': 'Several days', 'value': 2},
                {'label': 'More than half the days', 'value': 3},
                {'label': 'Nearly every day', 'value': 4},
            ],
        },
        {
            'name': 'q2',
            'text': 'How often do you have trouble relaxing?',
            'options': [
                {'label': 'Not at all', 'value': 1},
                {'label': 'Several days', 'value': 2},
                {'label': 'More than half the days', 'value': 3},
                {'label': 'Nearly every day', 'value': 4},
            ],
        },
        {
            'name': 'q3',
            'text': 'How often do you feel irritable or easily annoyed?',
            'options': [
                {'label': 'Not at all', 'value': 1},
                {'label': 'Several days', 'value': 2},
                {'label': 'More than half the days', 'value': 3},
                {'label': 'Nearly every day', 'value': 4},
            ],
        },
        {
            'name': 'q4',
            'text': 'How often do you feel afraid as if something awful might happen?',
            'options': [
                {'label': 'Not at all', 'value': 1},
                {'label': 'Several days', 'value': 2},
                {'label': 'More than half the days', 'value': 3},
                {'label': 'Nearly every day', 'value': 4},
            ],
        },
        {
            'name': 'q5',
            'text': 'How often do you feel restless, irritable, or tense?',
            'options': [
                {'label': 'Not at all', 'value': 1},
                {'label': 'Several days', 'value': 2},
                {'label': 'More than half the days', 'value': 3},
                {'label': 'Nearly every day', 'value': 4},
            ],
        },
    ]

    result = None
    if request.method == 'POST':
        score = 0
        for question in questions:
            score += int(request.form.get(question['name'], 1))

        score_text = get_anxiety_label(score)
        recommendation = ''
        if score_text == 'Low':
            recommendation = 'Your anxiety is low. Keep using calming routines and self-care.'
        elif score_text == 'Moderate':
            recommendation = 'Your anxiety is moderate. Try breathing exercises and short mindfulness breaks.'
        else:
            recommendation = 'Your anxiety is high. Consider guided meditation and a soothing relaxation session.'

        notes = request.form.get('notes')
        new_log = AnxietyLog(
            user_id=current_user.id,
            anxiety_level=score,
            score_text=score_text,
            notes=notes,
        )
        db.session.add(new_log)
        db.session.commit()

        flash('Your anxiety assessment has been saved.', 'success')
        result = {
            'score': score,
            'score_text': score_text,
            'recommendation': recommendation,
        }

    return render_template('log_anxiety.html', questions=questions, result=result)

@app.route('/relaxation', methods=['GET', 'POST'])
@login_required
def relaxation():
    logs = AnxietyLog.query.filter_by(user_id=current_user.id).order_by(AnxietyLog.date).all()
    anxiety_level_status = 'Low'
    suggestion = 'Feeling good! Try a short stretch.'

    if logs:
        last_level = logs[-1].anxiety_level
        if last_level >= 14:
            anxiety_level_status = 'High'
            suggestion = 'High anxiety! Try deep breathing or guided meditation.'
        elif last_level >= 9:
            anxiety_level_status = 'Medium'
            suggestion = 'Moderate anxiety. Try a calming game or gentle movement.'

    tap_message = ''
    if anxiety_level_status == 'Low' and request.method == 'POST' and 'tap' in request.form:
        session['tap_score'] = session.get('tap_score', 0) + 1
        tap_message = f'Great! You tapped {session["tap_score"]} times.'

    memory_message = ''
    if anxiety_level_status == 'Medium':
        session.setdefault('current_number', random.randint(1, 9))
        if request.method == 'POST' and 'memory_guess' in request.form:
            guess = int(request.form['memory_guess'])
            if guess == session['current_number']:
                memory_message = '✅ Correct! Well done.'
                session['current_number'] = random.randint(1, 9)
            else:
                memory_message = '❌ Not quite. Try again.'

    breathing_message = ''
    if request.method == 'POST':
        if 'breath' in request.form:
            breathing_message = '✨ Start your breath cycle: inhale slowly, hold gently, then exhale fully.'
        elif 'done_breath' in request.form:
            breathing_message = '✅ Great job! Take a moment to notice how you feel.'

    return render_template(
        'relaxation.html',
        anxiety_level_status=anxiety_level_status,
        suggestion=suggestion,
        tap_message=tap_message,
        memory_message=memory_message,
        breathing_message=breathing_message,
        current_number=session.get('current_number', random.randint(1, 9)),
    )

# --------------------
# Run App
# --------------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=False, host='0.0.0.0', port=int(os.getenv('PORT', 5000)))
