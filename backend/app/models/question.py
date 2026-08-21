from app import db
import json

class Question(db.Model):
    __tablename__ = 'questions'

    id           = db.Column(db.Integer, primary_key=True)
    category     = db.Column(db.String(50), nullable=False)
    # categories: kubernetes, aws, terraform, docker, cicd
    difficulty   = db.Column(db.String(20), default='medium')
    # difficulty: easy, medium, hard
    question     = db.Column(db.Text, nullable=False)
    options      = db.Column(db.Text, nullable=False)  # JSON array of 4 strings
    answer_index = db.Column(db.Integer, nullable=False)  # 0-3
    explanation  = db.Column(db.Text)  # shown after answering
    active       = db.Column(db.Boolean, default=True)

    def to_dict(self, include_answer=False):
        d = {
            'id': self.id,
            'category': self.category,
            'difficulty': self.difficulty,
            'question': self.question,
            'options': json.loads(self.options),
        }
        if include_answer:
            d['answer_index'] = self.answer_index
            d['explanation'] = self.explanation
        return d
