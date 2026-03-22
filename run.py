from app import create_app, db
from app.models import User, Venue, Event, Booking, Waitlist
from datetime import datetime, timedelta

app = create_app()
app.secret_key = 'dev-secret-key-change-in-production'

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'Venue': Venue, 'Event': Event, 'Booking': Booking, 'Waitlist': Waitlist}

def seed_data():
    with app.app_context():
        db.create_all()
        if Venue.query.first():
            print("DB already seeded.")
            return
        v1 = Venue(name='City Convention Center', address='12 MG Road', city='Indore', total_capacity=500)
        v2 = Venue(name='Tech Park Hall', address='45 AB Road', city='Indore', total_capacity=200)
        v3 = Venue(name='Royal Banquet Hall', address='78 Vijay Nagar', city='Indore', total_capacity=300)
        v4 = Venue(name='Open Air Amphitheatre', address='Nehru Park, Scheme 54', city='Indore', total_capacity=1000)
        v5 = Venue(name='Brilliant Convention Centre', address='Scheme 78, Vijay Nagar', city='Indore', total_capacity=2000)
        v6 = Venue(name='Treehouse Rooftop', address='10 Palasia Square', city='Indore', total_capacity=150)
        v7 = Venue(name='Sports Complex Arena', address='Madhav Nagar', city='Indore', total_capacity=800)
        v8 = Venue(name='The Grand Ballroom', address='22 Race Course Road', city='Indore', total_capacity=400)
        db.session.add_all([v1, v2, v3, v4, v5, v6, v7, v8])
        db.session.flush()

        organizer = User(name='Rahul Sharma', email='organizer@gmail.com', role='organizer')
        organizer.set_password('password123')
        attendee = User(name='Priya Singh', email='attendee@gmail.com', role='attendee')
        attendee.set_password('password123')
        db.session.add_all([organizer, attendee])
        db.session.flush()

        e1 = Event(title='Python & Flask Workshop', description='Hands-on workshop covering Flask, SQLAlchemy, and REST APIs. Beginner friendly!',
                   category='Tech', date=datetime.utcnow() + timedelta(days=10), price=499, available_seats=50, venue_id=v2.id, organizer_id=organizer.id)
        e2 = Event(title='Indore Music Night', description='An evening of live classical and fusion music performances.',
                   category='Music', date=datetime.utcnow() + timedelta(days=5), price=299, available_seats=150, venue_id=v1.id, organizer_id=organizer.id)
        e3 = Event(title='Startup Mixer Indore', description='Network with local founders and investors. Free entry!',
                   category='General', date=datetime.utcnow() + timedelta(days=3), price=0, available_seats=80, venue_id=v3.id, organizer_id=organizer.id)
        e4 = Event(title='Indore Food Festival', description='Explore street food, regional cuisines and live cooking demos!',
                   category='Food', date=datetime.utcnow() + timedelta(days=7), price=199, available_seats=400, venue_id=v4.id, organizer_id=organizer.id)
        e5 = Event(title='Stand-Up Comedy Night', description='A night of laughs featuring top local comedians.',
                   category='Art', date=datetime.utcnow() + timedelta(days=12), price=349, available_seats=120, venue_id=v6.id, organizer_id=organizer.id)
        db.session.add_all([e1, e2, e3, e4, e5])
        db.session.commit()

        print("✅ Sample data seeded!")
        print("   Organizer: organizer@demo.com / password123")
        print("   Attendee:  attendee@demo.com  / password123")

if __name__ == '__main__':
    seed_data()
    app.run(debug=True)