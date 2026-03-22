from flask import Blueprint, redirect, url_for, flash, request, render_template
from flask_login import login_required, current_user
from sqlalchemy import select
from app import db
from app.models.event import Event
from app.models.booking import Booking
from app.models.waitlist import Waitlist
from app.utils import send_booking_confirmation, send_waitlist_promotion
import qrcode
import io
import base64

bookings = Blueprint('bookings', __name__)

def generate_qr_base64(data):
    qr = qrcode.QRCode(version=1, box_size=6, border=2)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#FF4D6D", back_color="#1E1E2E")
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    return base64.b64encode(buf.read()).decode('utf-8')

@bookings.route('/book/<int:event_id>', methods=['POST'])
@login_required
def book(event_id):
    seats_requested = int(request.form.get('seats', 1))

    event = db.session.execute(
        select(Event).where(Event.id == event_id).with_for_update()
    ).scalar_one_or_none()

    if not event:
        flash('Event not found.', 'danger')
        return redirect(url_for('events.index'))

    if event.available_seats < seats_requested:
        flash(f'Only {event.available_seats} seat(s) left!', 'warning')
        return redirect(url_for('events.detail', event_id=event_id))

    event.available_seats -= seats_requested
    booking = Booking(
        user_id=current_user.id,
        event_id=event_id,
        seats_booked=seats_requested
    )
    db.session.add(booking)
    db.session.commit()
    send_booking_confirmation(booking)

    flash(f'Successfully booked {seats_requested} seat(s) for {event.title}!', 'success')
    return redirect(url_for('bookings.confirmation', booking_id=booking.id))

@bookings.route('/bookings/<int:booking_id>')
@login_required
def confirmation(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    qr_data = f"EventBook | Booking #{booking.id} | {booking.event.title} | {booking.seats_booked} seat(s)"
    qr_b64  = generate_qr_base64(qr_data)
    return render_template('bookings/confirmation.html', booking=booking, qr_b64=qr_b64)

@bookings.route('/bookings/<int:booking_id>/cancel', methods=['POST'])
@login_required
def cancel(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('dashboard.index'))

    seats_freed = booking.seats_booked
    booking.event.available_seats += seats_freed
    booking.status = 'cancelled'
    db.session.commit()

    promoted = 0
    waitlist_entries = Waitlist.query.filter_by(event_id=booking.event_id)\
                                     .order_by(Waitlist.position.asc()).all()
    for entry in waitlist_entries:
        if seats_freed <= 0:
            break
        if entry.seats_requested <= seats_freed:
            new_booking = Booking(
                user_id=entry.user_id,
                event_id=entry.event_id,
                seats_booked=entry.seats_requested
            )
            booking.event.available_seats -= entry.seats_requested
            seats_freed -= entry.seats_requested
            db.session.add(new_booking)
            send_waitlist_promotion(new_booking)
            db.session.delete(entry)
            promoted += 1

    remaining = Waitlist.query.filter_by(event_id=booking.event_id)\
                               .order_by(Waitlist.position).all()
    for i, w in enumerate(remaining, 1):
        w.position = i

    db.session.commit()

    msg = 'Booking cancelled.'
    if promoted:
        msg += f' {promoted} waitlisted attendee(s) were automatically promoted!'
    flash(msg, 'info')
    return redirect(url_for('dashboard.index'))

@bookings.route('/waitlist/<int:event_id>', methods=['POST'])
@login_required
def join_waitlist(event_id):
    event = Event.query.get_or_404(event_id)
    seats = int(request.form.get('seats', 1))

    existing = Waitlist.query.filter_by(user_id=current_user.id, event_id=event_id).first()
    if existing:
        flash('You are already on the waitlist for this event.', 'warning')
        return redirect(url_for('events.detail', event_id=event_id))

    last = Waitlist.query.filter_by(event_id=event_id)\
                         .order_by(Waitlist.position.desc()).first()
    position = (last.position + 1) if last else 1

    entry = Waitlist(
        user_id=current_user.id,
        event_id=event_id,
        position=position,
        seats_requested=seats
    )
    db.session.add(entry)
    db.session.commit()
    flash(f"You're #{position} on the waitlist!", 'success')
    return redirect(url_for('events.detail', event_id=event_id))

@bookings.route('/waitlist/<int:event_id>/leave', methods=['POST'])
@login_required
def leave_waitlist(event_id):
    entry = Waitlist.query.filter_by(
        user_id=current_user.id, event_id=event_id).first()
    if entry:
        db.session.delete(entry)
        db.session.commit()
        flash('Removed from waitlist.', 'info')
    return redirect(url_for('events.detail', event_id=event_id))