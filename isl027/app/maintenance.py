from datetime import datetime
from flask import redirect, render_template, url_for
from flask_login import current_user, login_required
from . import allow, db, field, web
from .booking import lock_item
from .inventory import Maintenance


@web.get("/maintenance")
def issues():
    allow("Lab Staff", "Admin")
    return render_template("issues.html", issues=Maintenance.query.order_by(Maintenance.id.desc()).all())


@web.post("/equipment/<int:item_id>/report")
@login_required
def report(item_id):
    item = lock_item(item_id)
    issue = Maintenance(equipment_id=item.id, reporter_id=current_user.id, description=field("description", 240))
    db.session.add(issue)
    item.status = "Maintenance"
    db.session.commit()
    return redirect(url_for("web.catalog"))


@web.post("/maintenance/<int:issue_id>/resolve")
def resolve(issue_id):
    allow("Lab Staff", "Admin")
    item_id = db.session.query(Maintenance.equipment_id).filter_by(id=issue_id).first_or_404()[0]
    item = lock_item(item_id)
    issue = Maintenance.query.filter_by(id=issue_id, status="Open").first_or_404()
    issue.status = "Resolved"
    issue.resolved_at = datetime.now()
    # Other open reports keep the same equipment unavailable.
    if not Maintenance.query.filter_by(equipment_id=item.id, status="Open").first():
        item.status = "Available"
    db.session.commit()
    return redirect(url_for("web.issues"))
