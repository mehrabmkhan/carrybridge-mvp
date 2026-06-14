from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app import get_db

trips_bp = Blueprint("trips", __name__, url_prefix="/trips")


@trips_bp.route("/")
def list_trips():
    db = get_db()
    origin = request.args.get("origin", "").strip()
    destination = request.args.get("destination", "").strip()

    query = """
        SELECT t.*, u.name AS traveler_name
        FROM trips t
        JOIN users u ON t.traveler_id = u.id
        WHERE t.departure_date >= date('now')
    """
    params = []

    if origin:
        query += " AND LOWER(t.origin) LIKE ?"
        params.append(f"%{origin.lower()}%")
    if destination:
        query += " AND LOWER(t.destination) LIKE ?"
        params.append(f"%{destination.lower()}%")

    query += " ORDER BY t.departure_date ASC"
    trips = db.execute(query, params).fetchall()
    return render_template("trips/list.html", trips=trips, origin=origin, destination=destination)


@trips_bp.route("/create", methods=["GET", "POST"])
@login_required
def create_trip():
    if request.method == "POST":
        origin = request.form.get("origin", "").strip()
        destination = request.form.get("destination", "").strip()
        departure_date = request.form.get("departure_date", "").strip()
        arrival_date = request.form.get("arrival_date", "").strip()
        max_weight_kg = request.form.get("max_weight_kg", "").strip()
        price_per_kg = request.form.get("price_per_kg", "").strip()
        notes = request.form.get("notes", "").strip()

        error = None
        if not origin:
            error = "Origin is required."
        elif not destination:
            error = "Destination is required."
        elif not departure_date:
            error = "Departure date is required."
        elif not arrival_date:
            error = "Arrival date is required."
        elif arrival_date < departure_date:
            error = "Arrival date must be after departure date."

        try:
            max_weight_kg = float(max_weight_kg)
            price_per_kg = float(price_per_kg)
            if max_weight_kg <= 0 or price_per_kg < 0:
                error = "Weight and price must be positive numbers."
        except (ValueError, TypeError):
            error = "Weight and price must be valid numbers."

        if error is None:
            db = get_db()
            db.execute(
                """INSERT INTO trips
                   (traveler_id, origin, destination, departure_date, arrival_date,
                    max_weight_kg, price_per_kg, notes)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (current_user.id, origin, destination, departure_date, arrival_date,
                 max_weight_kg, price_per_kg, notes),
            )
            db.commit()
            flash("Trip posted successfully!", "success")
            return redirect(url_for("trips.list_trips"))

        flash(error, "danger")

    return render_template("trips/create.html")


@trips_bp.route("/<int:trip_id>")
def trip_detail(trip_id):
    db = get_db()
    trip = db.execute(
        "SELECT t.*, u.name AS traveler_name FROM trips t JOIN users u ON t.traveler_id = u.id WHERE t.id = ?",
        (trip_id,),
    ).fetchone()
    if trip is None:
        abort(404)
    return render_template("trips/detail.html", trip=trip)


@trips_bp.route("/<int:trip_id>/edit", methods=["GET", "POST"])
@login_required
def edit_trip(trip_id):
    db = get_db()
    trip = db.execute("SELECT * FROM trips WHERE id = ?", (trip_id,)).fetchone()
    if trip is None:
        abort(404)
    if trip["traveler_id"] != current_user.id:
        abort(403)

    if request.method == "POST":
        origin = request.form.get("origin", "").strip()
        destination = request.form.get("destination", "").strip()
        departure_date = request.form.get("departure_date", "").strip()
        arrival_date = request.form.get("arrival_date", "").strip()
        max_weight_kg = request.form.get("max_weight_kg", "").strip()
        price_per_kg = request.form.get("price_per_kg", "").strip()
        notes = request.form.get("notes", "").strip()

        error = None
        try:
            max_weight_kg = float(max_weight_kg)
            price_per_kg = float(price_per_kg)
        except (ValueError, TypeError):
            error = "Weight and price must be valid numbers."

        if not error and arrival_date < departure_date:
            error = "Arrival date must be after departure date."

        if error is None:
            db.execute(
                """UPDATE trips SET origin=?, destination=?, departure_date=?,
                   arrival_date=?, max_weight_kg=?, price_per_kg=?, notes=?
                   WHERE id=?""",
                (origin, destination, departure_date, arrival_date,
                 max_weight_kg, price_per_kg, notes, trip_id),
            )
            db.commit()
            flash("Trip updated.", "success")
            return redirect(url_for("trips.trip_detail", trip_id=trip_id))

        flash(error, "danger")

    return render_template("trips/create.html", trip=trip, editing=True)


@trips_bp.route("/<int:trip_id>/delete", methods=["POST"])
@login_required
def delete_trip(trip_id):
    db = get_db()
    trip = db.execute("SELECT * FROM trips WHERE id = ?", (trip_id,)).fetchone()
    if trip is None:
        abort(404)
    if trip["traveler_id"] != current_user.id:
        abort(403)
    db.execute("DELETE FROM trips WHERE id = ?", (trip_id,))
    db.commit()
    flash("Trip deleted.", "info")
    return redirect(url_for("trips.list_trips"))


@trips_bp.route("/mine")
@login_required
def my_trips():
    db = get_db()
    trips = db.execute(
        "SELECT * FROM trips WHERE traveler_id = ? ORDER BY departure_date DESC",
        (current_user.id,),
    ).fetchall()
    return render_template("trips/list.html", trips=trips, my_trips=True)
