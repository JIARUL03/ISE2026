from datetime import datetime
from flask import abort, redirect, request, url_for
from flask_login import current_user
from . import allow, db, web
from .booking import check_slot, lock_booking
from .users import Notification


@web.post("/reservations/<int:booking_id>/review")
def review(booking_id):
    allow("Lab Staff", "Admin")
    item, booking = lock_booking(booking_id)
    staff = booking.staff_request or booking.borrower.role == "Lab Staff"
    if booking.borrower_id == current_user.id or (staff and current_user.role != "Admin"):
        abort(403)
    decision = request.form.get("decision")
    if booking.status != "Pending" or decision not in ("Approved", "Rejected"):
        abort(409)
    if decision == "Approved":
        if booking.start_time <= datetime.now():
            abort(409, description="The reservation has already started.")
        check_slot(item, booking.start_time, booking.end_time, booking.id)
    # Save the decision and its notification together.
    booking.status = decision
    booking.reviewer_id = current_user.id
    db.session.add(Notification(recipient_id=booking.borrower_id, message=f"{item.name}: {decision}."))
    db.session.commit()
    return redirect(url_for("web.home"))
