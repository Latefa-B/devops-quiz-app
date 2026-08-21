from flask import Blueprint, jsonify, request
from app.models import User, Attempt, CategoryScore

users_bp = Blueprint('users', __name__)

@users_bp.route('/<username>/progress')
def get_progress(username):
    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({'error': 'User not found'}), 404
    scores   = CategoryScore.query.filter_by(user_id=user.id).all()
    attempts = Attempt.query.filter_by(user_id=user.id)\
                            .order_by(Attempt.completed_at.desc()).limit(20).all()
    return jsonify({
        'user':     user.to_dict(),
        'scores':   [s.to_dict() for s in scores],
        'history': [a.to_dict() for a in attempts],
    })

@users_bp.route('/login', methods=['POST'])
def login_or_create():
    """Simple username-based login. Creates user if not exists."""
    data     = request.get_json()
    username = data.get('username', '').strip().lower()
    if not username or len(username) < 3:
        return jsonify({'error': 'Username must be at least 3 characters'}), 400
    user = User.query.filter_by(username=username).first()
    if not user:
        display_name = data.get('name', username.replace('_', ' ').title())
        from app import db
        user = User(username=username, name=display_name)
        db.session.add(user)
        db.session.commit()
    return jsonify({'user': user.to_dict(), 'created': False})
