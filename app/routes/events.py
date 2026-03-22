from flask import Blueprint, render_template, redirect, url_for, flash, request, session, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.event import Event
from app.models.venue import Venue
from app.models.waitlist import Waitlist
from datetime import datetime
import json

events = Blueprint('events', __name__)

MOOD_MAP = {
    'hype':     ['Music', 'Sports'],
    'chill':    ['Art', 'General'],
    'learn':    ['Tech'],
    'foodie':   ['Food'],
    'social':   ['General', 'Tech'],
    'creative': ['Art', 'Music'],
}

@events.route('/')
def index():
    query    = request.args.get('q', '')
    category = request.args.get('category', '')
    mood     = request.args.get('mood', '')

    all_events = Event.query.filter(Event.date > datetime.utcnow())

    if query:
        all_events = all_events.filter(Event.title.ilike(f'%{query}%'))
    if mood and mood in MOOD_MAP:
        all_events = all_events.filter(Event.category.in_(MOOD_MAP[mood]))
    elif category:
        all_events = all_events.filter_by(category=category)

    all_events = all_events.order_by(Event.date.asc()).all()
    categories = db.session.query(Event.category).distinct().all()

    viewed_ids = session.get('recently_viewed', [])
    recently_viewed = []
    if viewed_ids:
        recently_viewed = Event.query.filter(
            Event.id.in_(viewed_ids),
            Event.date > datetime.utcnow()
        ).all()
        recently_viewed.sort(key=lambda e: viewed_ids.index(e.id))

    return render_template('events/index.html',
                           events=all_events,
                           categories=categories,
                           query=query,
                           mood=mood,
                           recently_viewed=recently_viewed)

@events.route('/events/<int:event_id>')
def detail(event_id):
    event = Event.query.get_or_404(event_id)

    viewed = session.get('recently_viewed', [])
    if event_id in viewed:
        viewed.remove(event_id)
    viewed.insert(0, event_id)
    session['recently_viewed'] = viewed[:5]

    waitlist_entry = None
    waitlist_count = Waitlist.query.filter_by(event_id=event_id).count()
    if current_user.is_authenticated:
        waitlist_entry = Waitlist.query.filter_by(
            user_id=current_user.id, event_id=event_id).first()

    return render_template('events/detail.html',
                           event=event,
                           waitlist_entry=waitlist_entry,
                           waitlist_count=waitlist_count)

@events.route('/events/create', methods=['GET', 'POST'])
@login_required
def create():
    if not current_user.is_organizer():
        flash('Only organizers can create events.', 'danger')
        return redirect(url_for('events.index'))

    venues = Venue.query.all()
    if request.method == 'POST':
        event = Event(
            title=request.form.get('title'),
            description=request.form.get('description'),
            category=request.form.get('category').strip().split(' ')[-1],
            date=datetime.strptime(request.form.get('date'), '%Y-%m-%dT%H:%M'),
            price=float(request.form.get('price', 0)),
            available_seats=int(request.form.get('available_seats')),
            venue_id=int(request.form.get('venue_id')),
            organizer_id=current_user.id
        )
        db.session.add(event)
        db.session.commit()
        flash('Event created successfully!', 'success')
        return redirect(url_for('events.index'))

    return render_template('events/create.html', venues=venues)

@events.route('/events/ai-description', methods=['POST'])
@login_required
def ai_description():
    title    = request.json.get('title', '')
    category = request.json.get('category', '')
    if not title:
        return jsonify({'error': 'No title provided'}), 400

    prompt = f"""Write a compelling, exciting event description for an event called "{title}" in the "{category}" category.
Keep it 2-3 sentences, enthusiastic and inviting. No bullet points. Just the description text."""

    try:
        import urllib.request, json as jsonlib
        payload = jsonlib.dumps({
            "model": "claude-haiku-4-5-20251001",
            "max_tokens": 200,
            "messages": [{"role": "user", "content": prompt}]
        }).encode()
        req = urllib.request.Request(
            "https://api.anthropic.com/v1/messages",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "anthropic-version": "2023-06-01"
            }
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = jsonlib.loads(resp.read())
            description = data['content'][0]['text'].strip()
            return jsonify({'description': description})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@events.route('/events/<int:event_id>/delete', methods=['POST'])
@login_required
def delete(event_id):
    event = Event.query.get_or_404(event_id)
    if event.organizer_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('events.index'))
    db.session.delete(event)
    db.session.commit()
    flash('Event deleted.', 'success')
    return redirect(url_for('dashboard.index'))