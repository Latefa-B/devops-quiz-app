from app import db
from datetime import datetime, timezone

class Attempt(db.Model):
    __tablename__ = 'attempts'

    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    category     = db.Column(db.String(50), nullable=False)
    score        = db.Column(db.Integer, nullable=False)   # questions correct
    total        = db.Column(db.Integer, nullable=False)   # total questions
    time_taken   = db.Column(db.Integer)                    # seconds
    completed_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            'id': self.id,
            'category': self.category,
            'score': self.score,
            'total': self.total,
            'percentage': round((self.score / self.total) * 100),
            'time_taken': self.time_taken,
            'completed_at': self.completed_at.isoformat(),
        }
