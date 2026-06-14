from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app import get_db

packages_bp = Blueprint("packages", __name__, url_prefix="/packages")


@packages_bp.route("/")
def list_packages():
    db = get_db()
    origin = request.args.get("origin", "").strip()
    destination = request.args.get("destination", "").strip()

    query = """
        SELECT p.*, u.name AS sender_name
        FROM packages p
        JOIN users u ON p.sender_id = u.id
        WHERE p.status = 'open'
    """
    params = []

    if origin:
        query += " AND LOWER(p.origin) LIKE ?"
        params.append(f"%{origin.lower()}%")
    if destination:
        query += " AND LOWER(p.destination) LIKE ?"
        params.append(f"%{destination.lower()}%")

    query += " ORDER BY p.deadline_date ASC"
    packages = db.execute(query, params).fetchall()
    return render_template("packages/list.html", packages=packages, origin=origin, destination=destination)


@packages_bp.route("/create", methods=["GET", "POST"])
@login_required
def create_package():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        origin = request.form.get("origin", "").strip()
        destination = request.form.get("destination", "").strip()
        weight_kg = request.form.get("weight_kg", "").strip()
        deadline_date = request.form.get("deadline_date", "").strip()
        offered_price = request.form.get("offered_price", "").strip()

        error = None
        if not title:
            error = "Title is required."
        elif not origin:
            error = "Origin is required."
        elif not destination:
            error = "Destination is required."
        elif not deadline_date:
            error = "Deadline date is required."

        try:
            weight_kg = float(weight_kg)
            offered_price = float(offered_price)
            if weight_kg <= 0 or offered_price < 0:
                error = "Weight and price must be positive numbers."
        except (ValueError, TypeError):
            if not error:
                error = "Weight and price must be valid numbers."

        if error is None:
            db = get_db()
            db.execute(
                """INSERT INTO packages
                   (sender_id, title, description, origin, destination,
                    weight_kg, deadline_date, offered_price)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (current_user.id, title, description, origin, destination,
                 weight_kg, deadline_date, offered_price),
            )
            db.commit()
            flash("Package posted successfully!", "success")
            return redirect(url_for("packages.list_packages"))

        flash(error, "danger")

    return render_template("packages/create.html")


@packages_bp.route("/<int:pkg_id>")
def package_detail(pkg_id):
    db = get_db()
    pkg = db.execute(
        "SELECT p.*, u.name AS sender_name FROM packages p JOIN users u ON p.sender_id = u.id WHERE p.id = ?",
        (pkg_id,),
    ).fetchone()
    if pkg is None:
        abort(404)

    # Find matching trips for the booking button
    trips = db.execute(
        """SELECT t.*, u.name AS traveler_name FROM trips t
           JOIN users u ON t.traveler_id = u.id
           WHERE LOWER(t.origin) LIKE ? AND LOWER(t.destination) LIKE ?
           AND t.departure_date >= date('now')
           ORDER BY t.departure_date ASC""",
        (f"%{pkg['origin'].lower()}%", f"%{pkg['destination'].lower()}%"),
    ).fetchall()

    return render_template("packages/detail.html", pkg=pkg, trips=trips)


@packages_bp.route("/<int:pkg_id>/edit", methods=["GET", "POST"])
@login_required
def edit_package(pkg_id):
    db = get_db()
    pkg = db.execute("SELECT * FROM packages WHERE id = ?", (pkg_id,)).fetchone()
    if pkg is None:
        abort(404)
    if pkg["sender_id"] != current_user.id:
        abort(403)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        origin = request.form.get("origin", "").strip()
        destination = request.form.get("destination", "").strip()
        weight_kg = request.form.get("weight_kg", "").strip()
        deadline_date = request.form.get("deadline_date", "").strip()
        offered_price = request.form.get("offered_price", "").strip()

        error = None
        try:
            weight_kg = float(weight_kg)
            offered_price = float(offered_price)
        except (ValueError, TypeError):
            error = "Weight and price must be valid numbers."

        if error is None:
            db.execute(
                """UPDATE packages SET title=?, description=?, origin=?, destination=?,
                   weight_kg=?, deadline_date=?, offered_price=? WHERE id=?""",
                (title, description, origin, destination, weight_kg, deadline_date, offered_price, pkg_id),
            )
            db.commit()
            flash("Package updated.", "success")
            return redirect(url_for("packages.package_detail", pkg_id=pkg_id))

        flash(error, "danger")

    return render_template("packages/create.html", pkg=pkg, editing=True)


@packages_bp.route("/<int:pkg_id>/delete", methods=["POST"])
@login_required
def delete_package(pkg_id):
    db = get_db()
    pkg = db.execute("SELECT * FROM packages WHERE id = ?", (pkg_id,)).fetchone()
    if pkg is None:
        abort(404)
    if pkg["sender_id"] != current_user.id:
        abort(403)
    db.execute("DELETE FROM packages WHERE id = ?", (pkg_id,))
    db.commit()
    flash("Package deleted.", "info")
    return redirect(url_for("packages.list_packages"))


@packages_bp.route("/mine")
@login_required
def my_packages():
    db = get_db()
    pkgs = db.execute(
        "SELECT * FROM packages WHERE sender_id = ? ORDER BY created_at DESC",
        (current_user.id,),
    ).fetchall()
    return render_template("packages/list.html", packages=pkgs, my_packages=True)
