from app import db
from datetime import datetime

class Event(db.Model):
    __tablename__ = 'events'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False, default='General')
    date = db.Column(db.DateTime, nullable=False)
    price = db.Column(db.Float, nullable=False, default=0.0)
    available_seats = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    venue_id = db.Column(db.Integer, db.ForeignKey('venues.id'), nullable=False)
    organizer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    bookings = db.relationship('Booking', backref='event', lazy=True)

    def is_upcoming(self):
        return self.date > datetime.utcnow()

    def total_booked(self):
        return sum(b.seats_booked for b in self.bookings if b.status == 'confirmed')

    def __repr__(self):
        return f'<Event {self.title}>'
