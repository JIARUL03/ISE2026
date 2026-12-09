import re
from flask import abort, flash, redirect, render_template, request, session, url_for
from flask_login import login_user
from . import db, field, web
from .users import User


def password_input():
    password = request.form.get("password", "")
    if not 8 <= len(password) <= 128:
        abort(400, description="Use a password of 8 to 128 characters.")
    return password


@web.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = field("email", 160).lower()
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            abort(400, description="Enter a valid email address.")
        user = User(name=field("name", 80), university_id=field("university_id", 40), email=email, role="Student")
        user.set_password(password_input())
        db.session.add(user)
        db.session.commit()
        return redirect(url_for("web.signin"))
    return render_template("auth.html", register=True)


@web.route("/login", methods=["GET", "POST"])
def signin():
    if request.method == "POST":
        user = User.query.filter_by(email=field("email", 160).lower()).first()
        if user and user.is_active and user.check_password(password_input()):
            session.clear()
            login_user(user)
            return redirect(url_for("web.home"))
        flash("Check your email and password or contact your administrator.")
    return render_template("auth.html")
