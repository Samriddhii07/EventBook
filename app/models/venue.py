from app import db

class Venue(db.Model):
    __tablename__ = 'venues'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    address = db.Column(db.String(250), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    total_capacity = db.Column(db.Integer, nullable=False)

    events = db.relationship('Event', backref='venue', lazy=True)

    def __repr__(self):
        return f'<Venue {self.name}>'
