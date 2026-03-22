from flask import Blueprint, render_template
from flask_login import login_required, current_user
from sqlalchemy import func
from app import db
from app.models.booking import Booking
from app.models.event import Event
from app.models.waitlist import Waitlist
from datetime import datetime, timedelta

dashboard = Blueprint('dashboard', __name__)

@dashboard.route('/dashboard')
@login_required
def index():
    if current_user.is_organizer():
        stats = db.session.query(
            Event.title,
            func.count(Booking.id).label('total_bookings'),
            func.sum(Booking.seats_booked).label('seats_sold')
        ).join(Booking, isouter=True)\
         .filter(Event.organizer_id == current_user.id)\
         .group_by(Event.id).all()

        my_events = Event.query.filter_by(organizer_id=current_user.id).all()

        chart_labels = []
        chart_data = []
        for i in range(6, -1, -1):
            day = datetime.utcnow().date() - timedelta(days=i)
            count = Booking.query.join(Event)\
                .filter(Event.organizer_id == current_user.id)\
                .filter(func.date(Booking.booked_at) == day).count()
            chart_labels.append(day.strftime('%d %b'))
            chart_data.append(count)

        return render_template('dashboard/organizer.html',
                               stats=stats,
                               events=my_events,
                               chart_labels=chart_labels,
                               chart_data=chart_data)
    else:
        my_bookings = Booking.query.filter_by(user_id=current_user.id)\
                                   .order_by(Booking.booked_at.desc()).all()
        my_waitlist = Waitlist.query.filter_by(user_id=current_user.id)\
                                    .order_by(Waitlist.position.asc()).all()
        return render_template('dashboard/attendee.html',
                               bookings=my_bookings,
                               my_waitlist=my_waitlist)