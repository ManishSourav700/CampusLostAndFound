
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)
import os
from sqlalchemy import or_
from models import db, User, Item, Claim
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime


# =====================================
# APPLICATION CONFIGURATION
# =====================================

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY",
    "local-development-secret-change-before-deployment"
)

database_url = os.environ.get("DATABASE_URL")

if database_url:
    if database_url.startswith("postgres://"):
        database_url = database_url.replace(
            "postgres://",
            "postgresql+psycopg2://",
            1
        )

    elif database_url.startswith("postgresql://"):
        database_url = database_url.replace(
            "postgresql://",
            "postgresql+psycopg2://",
            1
        )

app.config["SQLALCHEMY_DATABASE_URI"] = (
    database_url or "sqlite:///campus.db"
)


app.config["SQLALCHEMY_DATABASE_URI"] = (
    database_url or "sqlite:///campus.db"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()


# =====================================
# ACCESS CONTROL
# =====================================

def student_required():
    return (
        "user_id" in session
        and session.get("role") == "student"
    )


def staff_required():
    return (
        "user_id" in session
        and session.get("role") == "staff"
    )


# =====================================
# HOME PAGE
# =====================================

@app.route("/")
def home():
    return render_template("index.html")


# =====================================
# STUDENT REGISTRATION
# =====================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or len(password) < 6:
            flash(
                "Enter valid details. Password must be at least 6 characters.",
                "warning"
            )
            return redirect(url_for("register"))

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash("Email already registered.", "warning")
            return redirect(url_for("register"))

        user = User(
            name=name,
            email=email,
            password=generate_password_hash(password),
            role="student"
        )

        db.session.add(user)
        db.session.commit()

        flash("Registration successful. Please login.", "success")

        return redirect(url_for("login"))

    return render_template("register.html")


# =====================================
# STUDENT LOGIN
# =====================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if (
            user
            and user.role == "student"
            and check_password_hash(user.password, password)
        ):

            session.clear()

            session["user_id"] = user.id
            session["user_name"] = user.name
            session["role"] = "student"

            return redirect(url_for("dashboard"))

        flash("Invalid student email or password.", "danger")

    return render_template("login.html")


# =====================================
# STAFF LOGIN
# =====================================

@app.route("/staff-login", methods=["GET", "POST"])
def staff_login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if (
            user
            and user.role == "staff"
            and check_password_hash(user.password, password)
        ):

            session.clear()

            session["user_id"] = user.id
            session["user_name"] = user.name
            session["role"] = "staff"

            return redirect(url_for("staff_dashboard"))

        flash("Invalid staff email or password.", "danger")

    return render_template("staff_login.html")


# =====================================
# STUDENT DASHBOARD
# =====================================

@app.route("/dashboard")
def dashboard():

    if not student_required():
        flash("Please login as a student.", "warning")
        return redirect(url_for("login"))

    user = db.session.get(User, session.get("user_id"))

    if user is None:
        session.clear()
        flash("Please login again.", "warning")
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        user=user
    )


# =====================================
# STAFF DASHBOARD
# =====================================

@app.route("/staff-dashboard")
def staff_dashboard():

    if not staff_required():
        flash("Staff login required.", "warning")
        return redirect(url_for("staff_login"))

    stats = {
        "total_items": Item.query.count(),

        "lost_items": Item.query.filter_by(
            item_type="lost"
        ).count(),

        "found_items": Item.query.filter_by(
            item_type="found"
        ).count(),

        "unclaimed_items": Item.query.filter_by(
            status="Open"
        ).count(),

        "pending_claims": Claim.query.filter_by(
            status="Pending"
        ).count(),

        "approved_claims": Claim.query.filter_by(
            status="Approved"
        ).count(),

        "returned_items": Item.query.filter_by(
            status="Returned"
        ).count()
    }

    return render_template(
        "staff_dashboard.html",
        stats=stats
    )


# =====================================
# LOGOUT
# =====================================

@app.route("/logout")
def logout():

    session.clear()

    flash("You have been logged out.", "info")

    return redirect(url_for("home"))


# =====================================
# REPORT LOST OR FOUND ITEM
# =====================================

@app.route("/report/<item_type>", methods=["GET", "POST"])
def report_item(item_type):

    if not student_required():
        flash("Please login as a student.", "warning")
        return redirect(url_for("login"))

    if item_type not in ["lost", "found"]:
        return "Invalid item type", 400

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        category = request.form.get("category", "").strip()
        location = request.form.get("location", "").strip()
        date = request.form.get("date", "").strip()

        if not all([
            title,
            description,
            category,
            location,
            date
        ]):
            flash("Please complete all item details.", "warning")
            return redirect(
                url_for("report_item", item_type=item_type)
            )

        item = Item(
            title=title,
            description=description,
            category=category,
            location=location,
            date=date,
            item_type=item_type,
            user_id=session["user_id"],
            status="Open"
        )

        db.session.add(item)
        db.session.commit()

        flash("Item reported successfully.", "success")

        return redirect(url_for("items"))

    return render_template(
        "report_item.html",
        item_type=item_type
    )


# =====================================
# BROWSE AND SEARCH ITEMS
# =====================================

@app.route("/items")
def items():

    search = request.args.get("search", "").strip()

    query = Item.query

    if search:
        query = query.filter(
            or_(
                Item.title.ilike(f"%{search}%"),
                Item.category.ilike(f"%{search}%"),
                Item.location.ilike(f"%{search}%")
            )
        )

    all_items = query.order_by(
        Item.id.desc()
    ).all()

    return render_template(
        "items.html",
        items=all_items,
        search=search
    )


# =====================================
# STUDENT SUBMITS A CLAIM
# =====================================

@app.route("/claim/<int:item_id>", methods=["GET", "POST"])
def claim_item(item_id):

    if not student_required():
        flash("Please login as a student.", "warning")
        return redirect(url_for("login"))

    item = db.session.get(Item, item_id)

    if not item:
        return "Item not found", 404

    if item.item_type != "found" or item.status != "Open":
        flash(
            "Only available found items can be claimed.",
            "warning"
        )
        return redirect(url_for("items"))

    if item.user_id == session["user_id"]:
        flash(
            "You cannot claim your own reported item.",
            "warning"
        )
        return redirect(url_for("items"))

    user = db.session.get(User, session["user_id"])

    if user is None:
        session.clear()
        return redirect(url_for("login"))

    if request.method == "POST":

        existing = Claim.query.filter(
            Claim.item_id == item.id,
            Claim.user_id == user.id,
            Claim.status.in_(["Pending", "Approved"])
        ).first()

        if existing:
            flash(
                "You already have an active claim for this item.",
                "warning"
            )
            return redirect(url_for("my_claims"))

        claimant_name = request.form.get(
            "claimant_name", ""
        ).strip()

        roll_number = request.form.get(
            "roll_number", ""
        ).strip()

        department = request.form.get(
            "department", ""
        ).strip()

        phone = request.form.get(
            "phone", ""
        ).strip()

        college_email = request.form.get(
            "college_email", ""
        ).strip().lower()

        message = request.form.get(
            "message", ""
        ).strip()

        if not all([
            claimant_name,
            roll_number,
            department,
            phone,
            college_email,
            message
        ]):
            flash("Please complete every field.", "warning")
            return redirect(
                url_for("claim_item", item_id=item.id)
            )

        claim = Claim(
            item_id=item.id,
            user_id=user.id,
            status="Pending",
            claimant_name=claimant_name,
            roll_number=roll_number,
            department=department,
            phone=phone,
            college_email=college_email,
            message=message
        )

        db.session.add(claim)
        db.session.commit()

        flash(
            "Claim submitted. Visit the Lost & Found room for physical verification.",
            "success"
        )

        return redirect(url_for("my_claims"))

    return render_template(
        "claim_item.html",
        item=item,
        user=user
    )


# =====================================
# STUDENT'S OWN CLAIMS
# =====================================

@app.route("/my-claims")
def my_claims():

    if not student_required():
        flash("Please login as a student.", "warning")
        return redirect(url_for("login"))

    claims = Claim.query.filter_by(
        user_id=session["user_id"]
    ).order_by(
        Claim.id.desc()
    ).all()

    return render_template(
        "my_claims.html",
        claims=claims
    )


# =====================================
# STAFF: VIEW ALL CLAIMS
# =====================================

@app.route("/staff-claims")
def staff_claims():

    if not staff_required():
        flash("Staff login required.", "warning")
        return redirect(url_for("staff_login"))

    claims = Claim.query.order_by(
        Claim.id.desc()
    ).all()

    return render_template(
        "staff_claims.html",
        claims=claims
    )


# =====================================
# STAFF: COMPLETE INVENTORY
# =====================================

@app.route("/staff-inventory")
def staff_inventory():

    if not staff_required():
        flash("Staff login required.", "warning")
        return redirect(url_for("staff_login"))

    status_filter = request.args.get("status", "all")
    type_filter = request.args.get("type", "all")
    search = request.args.get("search", "").strip()

    query = Item.query

    if status_filter == "unclaimed":
        query = query.filter_by(status="Open")

    elif status_filter == "pending":
        query = query.filter(
            Item.claims.any(Claim.status == "Pending")
        )

    elif status_filter == "approved":
        query = query.filter(
            Item.claims.any(Claim.status == "Approved")
        )

    elif status_filter == "returned":
        query = query.filter_by(status="Returned")

    if type_filter in ["lost", "found"]:
        query = query.filter_by(item_type=type_filter)

    if search:
        query = query.filter(
            or_(
                Item.title.ilike(f"%{search}%"),
                Item.category.ilike(f"%{search}%"),
                Item.location.ilike(f"%{search}%")
            )
        )

    inventory = query.order_by(
        Item.id.desc()
    ).all()

    return render_template(
        "staff_inventory.html",
        items=inventory,
        status_filter=status_filter,
        type_filter=type_filter,
        search=search
    )


# =====================================
# STAFF: APPROVE OR REJECT CLAIM
# =====================================

@app.route("/staff-review/<int:claim_id>", methods=["POST"])
def staff_review(claim_id):

    if not staff_required():
        flash("Staff login required.", "warning")
        return redirect(url_for("staff_login"))

    claim = db.session.get(Claim, claim_id)

    if not claim:
        return "Claim not found", 404

    if claim.status != "Pending":
        flash(
            "This claim has already been reviewed.",
            "warning"
        )
        return redirect(url_for("staff_claims"))

    item = db.session.get(Item, claim.item_id)

    if not item or item.status != "Open":
        flash(
            "This item is no longer available.",
            "warning"
        )
        return redirect(url_for("staff_claims"))

    if request.form.get("physically_verified") != "yes":
        flash(
            "Confirm physical identity and ownership verification first.",
            "warning"
        )
        return redirect(url_for("staff_claims"))

    decision = request.form.get("status")
    reason = request.form.get("reason", "").strip()

    if decision not in ["Approved", "Rejected"]:
        flash("Invalid decision.", "danger")
        return redirect(url_for("staff_claims"))

    if decision == "Rejected" and not reason:
        flash(
            "Please enter a rejection reason.",
            "warning"
        )
        return redirect(url_for("staff_claims"))

    claim.status = decision
    claim.verified_by = session["user_id"]
    claim.verified_at = datetime.utcnow()

    if decision == "Rejected":
        claim.rejection_reason = reason

    if decision == "Approved":
        item.status = "Pending Handover"

    db.session.commit()

    flash(
        f"Claim {decision.lower()} successfully.",
        "success"
    )

    return redirect(url_for("staff_claims"))


# =====================================
# STAFF: RECORD PHYSICAL HANDOVER
# =====================================

@app.route("/staff-handover/<int:claim_id>", methods=["POST"])
def staff_handover(claim_id):

    if not staff_required():
        flash("Staff login required.", "warning")
        return redirect(url_for("staff_login"))

    claim = db.session.get(Claim, claim_id)

    if not claim:
        return "Claim not found", 404

    if claim.status != "Approved":
        flash(
            "Only approved claims can be handed over.",
            "warning"
        )
        return redirect(url_for("staff_claims"))

    if claim.handed_over_at is not None:
        flash(
            "Physical handover has already been recorded.",
            "warning"
        )
        return redirect(url_for("staff_claims"))

    item = db.session.get(Item, claim.item_id)

    if not item or item.status != "Pending Handover":
        flash(
            "Item is not awaiting handover.",
            "warning"
        )
        return redirect(url_for("staff_claims"))

    item.status = "Returned"
    claim.handed_over_at = datetime.utcnow()

    db.session.commit()

    flash(
        "Physical handover recorded successfully.",
        "success"
    )

    return redirect(url_for("staff_claims"))


# =====================================
# START APPLICATION
# =====================================

if __name__ == "__main__":
    app.run(debug=True)
