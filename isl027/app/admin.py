from flask import abort, redirect, render_template, request, url_for
from . import allow, db, web
from .auth import password_input
from .users import ROLES, User


@web.get("/users")
def accounts():
    allow("Admin")
    return render_template("users.html", users=User.query.order_by(User.name).all(), roles=ROLES)


@web.post("/users/<int:user_id>")
def manage_user(user_id):
    allow("Admin")
    # Protect administrator accounts from accidental lockout.
    user = User.query.filter_by(id=user_id).with_for_update().first_or_404()
    action = request.form.get("action")
    if action == "password":
        user.set_password(password_input())
    elif action == "access" and user.role != "Admin":
        role = request.form.get("role")
        if role not in ROLES:
            abort(400)
        user.role = role
        user.is_active = "active" in request.form
    else:
        abort(403)
    db.session.commit()
    return redirect(url_for("web.accounts"))
