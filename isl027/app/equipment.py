from flask import redirect, render_template, request, url_for
from flask_login import login_required
from . import allow, db, field, web
from .booking import lock_item
from .inventory import Equipment, Laboratory


@web.get("/equipment")
@login_required
def catalog():
    search = request.args.get("q", "").strip()
    items = Equipment.query.filter(Equipment.name.contains(search, autoescape=True))
    return render_template("catalog.html", items=items.order_by(Equipment.name).all(), search=search)


@web.route("/equipment/add", defaults={"item_id": None}, methods=["GET", "POST"])
@web.route("/equipment/<int:item_id>/edit", methods=["GET", "POST"])
def edit_item(item_id):
    allow("Lab Staff", "Admin")
    item = lock_item(item_id) if item_id else Equipment()
    if request.method == "POST":
        lab = db.get_or_404(Laboratory, request.form.get("lab_id", type=int))
        item.lab_id = lab.id
        item.name = field("name", 80)
        item.category = field("category", 60)
        item.description = field("description", 240)
        db.session.add(item)
        db.session.commit()
        return redirect(url_for("web.catalog"))
    return render_template("edit.html", item=item, labs=Laboratory.query.order_by(Laboratory.name).all())
