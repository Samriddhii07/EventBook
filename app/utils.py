from flask_mail import Message
from app import mail

def send_booking_confirmation(booking):
    try:
        msg = Message(
            subject=f"Booking Confirmed — {booking.event.title}",
            recipients=[booking.user.email]
        )
        msg.html = f"""
        <div style="font-family:sans-serif;max-width:520px;margin:0 auto;background:#1E1E2E;color:#F0F0F5;border-radius:16px;overflow:hidden;">
          <div style="height:5px;background:linear-gradient(90deg,#FF4D6D,#FFB703);"></div>
          <div style="padding:2rem;">
            <h2 style="color:#FF4D6D;margin:0 0 0.5rem;">🎉 You're In!</h2>
            <p style="color:#8888AA;margin:0 0 1.5rem;">Booking #{booking.id} confirmed</p>
            <h3 style="margin:0 0 1rem;">{booking.event.title}</h3>
            <table style="width:100%;border-collapse:collapse;">
              <tr><td style="padding:0.5rem 0;color:#8888AA;">📅 Date</td><td>{booking.event.date.strftime('%d %b %Y, %I:%M %p')}</td></tr>
              <tr><td style="padding:0.5rem 0;color:#8888AA;">📍 Venue</td><td>{booking.event.venue.name}, {booking.event.venue.city}</td></tr>
              <tr><td style="padding:0.5rem 0;color:#8888AA;">🎟 Seats</td><td>{booking.seats_booked}</td></tr>
              <tr><td style="padding:0.5rem 0;color:#8888AA;">💰 Total</td><td>{'₹' + str(int(booking.total_price())) if booking.total_price() > 0 else 'Free'}</td></tr>
            </table>
            <p style="margin-top:1.5rem;color:#8888AA;font-size:0.85rem;">Show your booking ID at the venue entrance.</p>
          </div>
          <div style="height:4px;background:linear-gradient(90deg,#FFB703,#FF4D6D);"></div>
        </div>
        """
        mail.send(msg)
    except Exception as e:
        print(f"Email error: {e}")

def send_waitlist_promotion(booking):
    try:
        msg = Message(
            subject=f"Great news! You got a seat — {booking.event.title}",
            recipients=[booking.user.email]
        )
        msg.html = f"""
        <div style="font-family:sans-serif;max-width:520px;margin:0 auto;background:#1E1E2E;color:#F0F0F5;border-radius:16px;overflow:hidden;">
          <div style="height:5px;background:linear-gradient(90deg,#06D6A0,#FFB703);"></div>
          <div style="padding:2rem;">
            <h2 style="color:#06D6A0;margin:0 0 0.5rem;">🎊 Waitlist Promoted!</h2>
            <p style="color:#8888AA;">A seat opened up and you got it!</p>
            <h3>{booking.event.title}</h3>
            <p>📅 {booking.event.date.strftime('%d %b %Y, %I:%M %p')}</p>
            <p>📍 {booking.event.venue.name}</p>
            <p>🎟 {booking.seats_booked} seat(s) confirmed</p>
          </div>
          <div style="height:4px;background:linear-gradient(90deg,#FFB703,#06D6A0);"></div>
        </div>
        """
        mail.send(msg)
    except Exception as e:
        print(f"Waitlist email error: {e}")