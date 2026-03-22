from app import db
from datetime import datetime

class Waitlist(db.Model):
    __tablename__ = 'waitlist'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)
    position = db.Column(db.Integer, nullable=False)
    seats_requested = db.Column(db.Integer, default=1)

    user = db.relationship('User', backref='waitlist_entries')
    event = db.relationship('Event', backref='waitlist')

    def __repr__(self):
        return f'<Waitlist {self.user_id} for event {self.event_id} pos {self.position}>'