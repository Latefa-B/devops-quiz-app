from flask import Blueprint, jsonify, request
from app import db
from app.models import User, CategoryScore
from sqlalchemy import func

leaderboard_bp = Blueprint('leaderboard', __name__)

@leaderboard_bp.route('')
def get_leaderboard():
    category = request.args.get('category')  # optional filter
    limit    = request.args.get('limit', 10, type=int)

    if category:
        rows = db.session.query(User, CategoryScore)\
                         .join(CategoryScore)\
                         .filter(CategoryScore.category == category)\
                         .order_by(CategoryScore.best_score.desc())\
                         .limit(limit).all()
        return jsonify({'leaderboard': [{
            'rank':       i + 1,
            'username':   u.username,
            'name':       u.name,
            'best_score': cs.best_score,
            'attempts':   cs.attempts,
        } for i, (u, cs) in enumerate(rows)]})

    # Overall: average best score across all categories
    rows = db.session.query(
        User.username, User.name,
        func.round(func.avg(CategoryScore.best_score)).label('avg_score'),
        func.sum(CategoryScore.attempts).label('total_attempts')
    ).join(CategoryScore).group_by(User.id, User.username, User.name)\
     .order_by(func.avg(CategoryScore.best_score).desc()).limit(limit).all()

    return jsonify({'leaderboard': [{
        'rank':            i + 1,
        'username':        r.username,
        'name':            r.name,
        'avg_score':       int(r.avg_score),
        'total_attempts': int(r.total_attempts),
    } for i, r in enumerate(rows)]})
