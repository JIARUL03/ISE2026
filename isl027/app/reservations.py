from datetime import datetime
from flask import abort, redirect, request, url_for
from flask_login import current_user
from . import allow, db, web
from .booking import Reservation, check_slot, lock_booking, lock_item
from .users import Notification, User


@web.post("/equipment/<int:item_id>/reserve")
def reserve(item_id):
    allow("Student", "Teacher", "Lab Staff")
    try:
        start = datetime.strptime(request.form["start"], "%Y-%m-%dT%H:%M")
        end = datetime.strptime(request.form["end"], "%Y-%m-%dT%H:%M")
    except ValueError:
        abort(400, description="Enter a valid start and end time.")
    item = lock_item(item_id)
    if not datetime.now() < start < end:
        abort(400, description="Choose a future interval with the end after the start.")
    check_slot(item, start, end)
    booking = Reservation(equipment_id=item.id, borrower_id=current_user.id, start_time=start,
                          end_time=end, staff_request=current_user.role == "Lab Staff")
    db.session.add(booking)
    for admin in User.query.filter_by(role="Admin", is_active=True):
        db.session.add(Notification(recipient_id=admin.id, message=f"New request for {item.name}."))
    db.session.commit()
    return redirect(url_for("web.home"))


@web.post("/reservations/<int:booking_id>/cancel")
def cancel(booking_id):
    allow("Student", "Teacher", "Lab Staff")
    _, booking = lock_booking(booking_id)
    if booking.borrower_id != current_user.id or booking.status not in ("Pending", "Approved"):
        abort(403)
    booking.status = "Cancelled"
    db.session.commit()
    return redirect(url_for("web.home"))
