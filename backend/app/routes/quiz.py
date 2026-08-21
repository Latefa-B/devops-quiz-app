from flask import Blueprint, jsonify, request
from app import db
from app.models import Question, Attempt, CategoryScore, User
import random

quiz_bp = Blueprint('quiz', __name__)

CATEGORIES = ['kubernetes', 'aws', 'terraform', 'docker', 'cicd']

@quiz_bp.route('/categories')
def get_categories():
    return jsonify({
        'categories': [
            {'id': 'kubernetes', 'name': 'Kubernetes',  'icon': '⚙',  'color': '#326CE5'},
            {'id': 'aws',        'name': 'AWS',         'icon': '☁',  'color': '#FF9900'},
            {'id': 'terraform',  'name': 'Terraform',   'icon': '◈',  'color': '#7B42BC'},
            {'id': 'docker',     'name': 'Docker',      'icon': '🐳', 'color': '#2496ED'},
            {'id': 'cicd',       'name': 'CI/CD',       'icon': '⚡', 'color': '#F05032'},
        ]
    })

@quiz_bp.route('/questions/<category>')
def get_questions(category):
    if category not in CATEGORIES:
        return jsonify({'error': 'Invalid category'}), 400
    count  = request.args.get('count', 5, type=int)
    all_qs = Question.query.filter_by(category=category, active=True).all()
    selected = random.sample(all_qs, min(count, len(all_qs)))
    return jsonify({'questions': [q.to_dict() for q in selected]})

@quiz_bp.route('/submit', methods=['POST'])
def submit_attempt():
    data     = request.get_json()
    username = data.get('username')
    category = data.get('category')
    answers  = data.get('answers', [])  # list of {question_id, selected_index}
    time_taken = data.get('time_taken')

    if not all([username, category, answers]):
        return jsonify({'error': 'Missing required fields'}), 400

    # Get or create user
    user = User.query.filter_by(username=username).first()
    if not user:
        user = User(username=username, name=username.replace('_', ' ').title())
        db.session.add(user)
        db.session.flush()

    # Grade answers
    results = []
    correct_count = 0
    for ans in answers:
        q = Question.query.get(ans['question_id'])
        if not q: continue
        is_correct = q.answer_index == ans['selected_index']
        if is_correct: correct_count += 1
        results.append({
            'question_id':   q.id,
            'correct':       is_correct,
            'answer_index':  q.answer_index,
            'explanation':   q.explanation,
        })

    total      = len(answers)
    percentage = round((correct_count / total) * 100) if total > 0 else 0

    # Save attempt
    attempt = Attempt(user_id=user.id, category=category,
                      score=correct_count, total=total, time_taken=time_taken)
    db.session.add(attempt)

    # Update best score
    cs = CategoryScore.query.filter_by(user_id=user.id, category=category).first()
    if cs:
        cs.attempts  += 1
        cs.best_score = max(cs.best_score, percentage)
    else:
        cs = CategoryScore(user_id=user.id, category=category,
                           best_score=percentage, attempts=1)
        db.session.add(cs)

    db.session.commit()
    return jsonify({
        'correct':    correct_count,
        'total':      total,
        'percentage': percentage,
        'results':    results,
    })
