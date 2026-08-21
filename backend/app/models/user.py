from app import db
from datetime import datetime, timezone

class User(db.Model):
    __tablename__ = 'users'

    id         = db.Column(db.Integer, primary_key=True)
    username   = db.Column(db.String(50), unique=True, nullable=False)
    name       = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    attempts = db.relationship('Attempt', backref='user', lazy=True)
    scores   = db.relationship('CategoryScore', backref='user', lazy=True)

    def to_dict(self):
        return {'id': self.id, 'username': self.username, 'name': self.name}
