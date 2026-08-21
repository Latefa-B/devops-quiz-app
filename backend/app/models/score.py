from app import db
from datetime import datetime, timezone

class CategoryScore(db.Model):
    __tablename__ = 'category_scores'

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    category   = db.Column(db.String(50), nullable=False)
    best_score = db.Column(db.Integer, default=0)  # best percentage 0-100
    attempts   = db.Column(db.Integer, default=0)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc))

    __table_args__ = (db.UniqueConstraint('user_id', 'category'),)

    def to_dict(self):
        return {
            'category': self.category,
            'best_score': self.best_score,
            'attempts': self.attempts,
        }
