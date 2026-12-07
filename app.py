import os
from datetime import date, datetime
from functools import wraps

from flask import Flask, flash, redirect, render_template, request, session, url_for

from models import Equipment, GearRequest, RequestItem, db
from seed import load_gear

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///mmg.db")
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-key-change-me")
STAFF_PASSCODE = os.environ.get("STAFF_PASSCODE", "mmgstaff")
db.init_app(app)

# Create the tables and load default gear the first time the app runs.
with app.app_context():
    db.create_all()
    if Equipment.query.count() == 0:
        load_gear()


def staff_only(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("staff"):
            flash("Please sign in as staff first.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def to_int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


@app.context_processor
def nav_counts():
    return {
        "cart_count": sum(session.get("cart", {}).values()),
        "pending_count": GearRequest.query.filter_by(status="Pending").count(),
    }


# ---------- Member side ----------

@app.route("/")
def catalog():
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "")
    query = Equipment.query
    if search:
        query = query.filter(Equipment.name.ilike(f"%{search}%")
                             | Equipment.description.ilike(f"%{search}%"))
    if category:
        query = query.filter_by(category=category)
    categories = [row[0] for row in db.session.query(Equipment.category)
                  .distinct().order_by(Equipment.category)]
    return render_template("catalog.html",
                           items=query.order_by(Equipment.category, Equipment.name).all(),
                           categories=categories, search=search, category=category)


@app.route("/item/<int:item_id>")
def item_detail(item_id):
    return render_template("item.html", item=db.get_or_404(Equipment, item_id))


@app.post("/cart/add/<int:item_id>")
def cart_add(item_id):
    item = db.get_or_404(Equipment, item_id)
    cart = session.get("cart", {})
    wanted = cart.get(str(item_id), 0) + 1
    if wanted > item.available:
        flash(f"No more units of {item.name} are available.", "danger")
    else:
        cart[str(item_id)] = wanted
        session["cart"] = cart
        flash(f"Added {item.name} to your request.", "success")
    return redirect(request.referrer or url_for("catalog"))


@app.post("/cart/remove/<int:item_id>")
def cart_remove(item_id):
    cart = session.get("cart", {})
    cart.pop(str(item_id), None)
    session["cart"] = cart
    return redirect(url_for("new_request"))


@app.route("/request", methods=["GET", "POST"])
def new_request():
    cart = session.get("cart", {})
    lines = [(db.session.get(Equipment, int(key)), qty) for key, qty in cart.items()]
    lines = [(item, qty) for item, qty in lines if item]

    if request.method == "POST":
        name = request.form.get("borrower_name", "").strip()
        project = request.form.get("project", "").strip()
        try:
            due = date.fromisoformat(request.form.get("due_date", ""))
        except ValueError:
            due = None
        short = [item.name for item, qty in lines if qty > item.available]

        if not lines:
            flash("Add at least one item before submitting.", "warning")
        elif not name or not project or not due:
            flash("Name, project and return date are all required.", "warning")
        elif due < date.today():
            flash("The return date cannot be in the past.", "warning")
        elif short:
            flash("No longer available: " + ", ".join(short), "danger")
        else:
            gear_request = GearRequest(borrower_name=name, project=project, due_date=due)
            for item, qty in lines:
                gear_request.items.append(RequestItem(equipment=item, quantity=qty))
            db.session.add(gear_request)
            db.session.commit()
            session.pop("cart", None)
            flash("Request sent. Staff will review it before you pick up the gear.", "success")
            return redirect(url_for("my_gear", name=name))

    return render_template("request.html", lines=lines, today=date.today().isoformat(),
                           form=request.form)


@app.route("/my-gear")
def my_gear():
    name = request.args.get("name", "").strip()
    results = []
    if name:
        results = (GearRequest.query
                   .filter(db.func.lower(GearRequest.borrower_name) == name.lower())
                   .order_by(GearRequest.requested_at.desc()).all())
    return render_template("my_gear.html", name=name, results=results)


# ---------- Staff side ----------

@app.route("/staff/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form.get("passcode") == STAFF_PASSCODE:
            session["staff"] = True
            return redirect(url_for("dashboard"))
        flash("Wrong passcode.", "danger")
    return render_template("login.html")


@app.post("/staff/logout")
def logout():
    session.pop("staff", None)
    return redirect(url_for("catalog"))


@app.route("/staff")
@staff_only
def dashboard():
    pending = (GearRequest.query.filter_by(status="Pending")
               .order_by(GearRequest.requested_at).all())
    out = (RequestItem.query.join(GearRequest)
           .filter(GearRequest.status == "Approved", RequestItem.returned_at.is_(None))
           .order_by(GearRequest.due_date).all())
    stats = {
        "Pending requests": len(pending),
        "Units checked out": sum(line.quantity for line in out),
        "Overdue units": sum(l.quantity for l in out if l.request.due_date < date.today()),
        "Units on shelf": sum(item.available for item in Equipment.query.all()),
    }
    return render_template("dashboard.html", pending=pending, out=out,
                           stats=stats, today=date.today())


@app.post("/staff/request/<int:request_id>/<action>")
@staff_only
def review(request_id, action):
    gear_request = db.get_or_404(GearRequest, request_id)
    if gear_request.status != "Pending":
        flash("That request was already reviewed.", "warning")
    elif action == "deny":
        gear_request.status = "Denied"
        db.session.commit()
        flash("Request denied.", "secondary")
    elif action == "approve":
        short = [l.equipment.name for l in gear_request.items
                 if l.quantity > l.equipment.available]
        if short:
            flash("Cannot approve, not enough stock: " + ", ".join(short), "danger")
        else:
            gear_request.status = "Approved"
            gear_request.approved_at = datetime.now()
            db.session.commit()
            flash(f"Checked out to {gear_request.borrower_name}.", "success")
    return redirect(url_for("dashboard"))


@app.post("/staff/return/<int:line_id>")
@staff_only
def return_item(line_id):
    line = db.get_or_404(RequestItem, line_id)
    if line.is_out:
        line.returned_at = datetime.now()
        db.session.commit()
        flash(f"Returned: {line.equipment.name}.", "success")
    return redirect(url_for("dashboard"))


@app.route("/staff/history")
@staff_only
def history():
    borrower = request.args.get("borrower", "").strip()
    query = GearRequest.query
    if borrower:
        query = query.filter(GearRequest.borrower_name.ilike(f"%{borrower}%"))
    return render_template("history.html", borrower=borrower,
                           results=query.order_by(GearRequest.requested_at.desc()).all())


@app.route("/staff/inventory", methods=["GET", "POST"])
@staff_only
def inventory():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        qty = to_int(request.form.get("total_qty"))
        if not name or not category or qty < 1:
            flash("Name, category and a quantity of at least 1 are required.", "warning")
        elif Equipment.query.filter(db.func.lower(Equipment.name) == name.lower()).first():
            flash("An item with that name already exists.", "warning")
        else:
            db.session.add(Equipment(
                name=name, category=category, total_qty=qty,
                description=request.form.get("description", "").strip()))
            db.session.commit()
            flash(f"Added {name}.", "success")
        return redirect(url_for("inventory"))
    return render_template("inventory.html",
                           items=Equipment.query.order_by(Equipment.name).all())


@app.post("/staff/inventory/<int:item_id>")
@staff_only
def update_item(item_id):
    item = db.get_or_404(Equipment, item_id)
    qty = to_int(request.form.get("total_qty"), -1)
    if qty < item.checked_out:
        flash(f"Total cannot be below the {item.checked_out} currently checked out.", "danger")
    else:
        item.total_qty = qty
        item.condition_notes = request.form.get("condition_notes", "").strip()
        db.session.commit()
        flash(f"Updated {item.name}.", "success")
    return redirect(url_for("inventory"))


if __name__ == "__main__":
    app.run(debug=True)