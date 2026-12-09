from datetime import datetime
from flask import abort, redirect, request, url_for
from . import allow, db, web
from .booking import Reservation, lock_booking


@web.post("/reservations/<int:booking_id>/circulation")
def circulate(booking_id):
    allow("Lab Staff", "Admin")
    item, booking = lock_booking(booking_id)
    now = datetime.now()
    action = request.form.get("action")
    if action == "checkout" and booking.status == "Approved":
        if not booking.start_time <= now < booking.end_time or item.status == "Maintenance":
            abort(409, description="Checkout requires an active time slot and working equipment.")
        if Reservation.query.filter_by(equipment_id=item.id, status="Out").first():
            abort(409, description="The previous borrower must return this item first.")
        booking.status = "Out"
        booking.checkout_time = now
    elif action == "return" and booking.status == "Out":
        booking.status = "Returned"
        booking.return_time = now
    else:
        abort(409)
    db.session.commit()
    return redirect(url_for("web.home"))
