from flask import redirect, render_template, url_for
from flask_login import current_user, login_required, logout_user
from . import db, web
from .booking import Reservation
from .users import Notification, User


def database_error(error):
    db.session.rollback()
    return render_template("error.html", message="Database operation failed. Check for duplicate details or retry."), 503


@web.get("/")
@login_required
def home():
    bookings = Reservation.query.order_by(Reservation.start_time.desc())
    if current_user.role not in ("Lab Staff", "Admin"):
        bookings = bookings.filter_by(borrower_id=current_user.id)
    elif current_user.role == "Lab Staff":
        # Staff can see their own requests, but cannot review other staff requests.
        restricted = Reservation.staff_request | Reservation.borrower.has(User.role == "Lab Staff")
        bookings = bookings.filter((Reservation.status != "Pending") | (Reservation.borrower_id == current_user.id) | ~restricted)
    notes = Notification.query.filter_by(recipient_id=current_user.id).order_by(Notification.id.desc())
    return render_template("home.html", bookings=bookings.all(), notes=notes.all())


@web.post("/messages/<int:note_id>/read")
@login_required
def read(note_id):
    note = Notification.query.filter_by(id=note_id, recipient_id=current_user.id).first_or_404()
    note.is_read = True
    db.session.commit()
    return redirect(url_for("web.home"))


@web.post("/logout")
@login_required
def signout():
    logout_user()
    return redirect(url_for("web.signin"))
