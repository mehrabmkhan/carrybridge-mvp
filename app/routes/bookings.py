from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app import get_db

bookings_bp = Blueprint("bookings", __name__, url_prefix="/bookings")

VALID_TRANSITIONS = {
    # who can make this transition: (current_status -> new_status)
    "traveler": {
        "pending": ["accepted", "rejected"],
        "accepted": ["completed"],
    },
    "sender": {
        "pending": ["cancelled"],
        "accepted": ["cancelled"],
    },
}


def _get_booking_or_404(booking_id):
    db = get_db()
    booking = db.execute(
        """SELECT b.*,
                  p.title AS pkg_title, p.origin AS pkg_origin, p.destination AS pkg_destination,
                  p.weight_kg, p.offered_price, p.sender_id,
                  t.origin AS trip_origin, t.destination AS trip_destination,
                  t.departure_date, t.arrival_date, t.traveler_id,
                  us.name AS sender_name, ut.name AS traveler_name
           FROM bookings b
           JOIN packages p ON b.package_id = p.id
           JOIN trips t ON b.trip_id = t.id
           JOIN users us ON p.sender_id = us.id
           JOIN users ut ON t.traveler_id = ut.id
           WHERE b.id = ?""",
        (booking_id,),
    ).fetchone()
    if booking is None:
        abort(404)
    return booking


@bookings_bp.route("/create", methods=["POST"])
@login_required
def create_booking():
    package_id = request.form.get("package_id", type=int)
    trip_id = request.form.get("trip_id", type=int)
    message = request.form.get("message", "").strip()

    if not package_id or not trip_id:
        flash("Invalid booking request.", "danger")
        return redirect(url_for("packages.list_packages"))

    db = get_db()
    pkg = db.execute("SELECT * FROM packages WHERE id = ?", (package_id,)).fetchone()
    trip = db.execute("SELECT * FROM trips WHERE id = ?", (trip_id,)).fetchone()

    if pkg is None or trip is None:
        abort(404)

    # Only the package sender can initiate a booking
    if pkg["sender_id"] != current_user.id:
        flash("You can only book trips for your own packages.", "warning")
        return redirect(url_for("packages.package_detail", pkg_id=package_id))

    # Prevent duplicate bookings
    existing = db.execute(
        "SELECT id FROM bookings WHERE package_id = ? AND trip_id = ?",
        (package_id, trip_id),
    ).fetchone()
    if existing:
        flash("You have already booked this trip for this package.", "warning")
        return redirect(url_for("packages.package_detail", pkg_id=package_id))

    db.execute(
        "INSERT INTO bookings (package_id, trip_id, message) VALUES (?, ?, ?)",
        (package_id, trip_id, message),
    )
    db.execute("UPDATE packages SET status = 'booked' WHERE id = ?", (package_id,))
    db.commit()

    flash("Booking request sent! Waiting for traveler confirmation.", "success")
    return redirect(url_for("bookings.my_bookings"))


@bookings_bp.route("/")
@login_required
def my_bookings():
    db = get_db()
    uid = current_user.id

    # Bookings where I am the sender
    as_sender = db.execute(
        """SELECT b.*, p.title AS pkg_title, p.origin AS pkg_origin,
                  p.destination AS pkg_destination, p.offered_price,
                  t.departure_date, ut.name AS traveler_name
           FROM bookings b
           JOIN packages p ON b.package_id = p.id
           JOIN trips t ON b.trip_id = t.id
           JOIN users ut ON t.traveler_id = ut.id
           WHERE p.sender_id = ?
           ORDER BY b.created_at DESC""",
        (uid,),
    ).fetchall()

    # Bookings where I am the traveler
    as_traveler = db.execute(
        """SELECT b.*, p.title AS pkg_title, p.origin AS pkg_origin,
                  p.destination AS pkg_destination, p.offered_price, p.weight_kg,
                  t.departure_date, us.name AS sender_name
           FROM bookings b
           JOIN packages p ON b.package_id = p.id
           JOIN trips t ON b.trip_id = t.id
           JOIN users us ON p.sender_id = us.id
           WHERE t.traveler_id = ?
           ORDER BY b.created_at DESC""",
        (uid,),
    ).fetchall()

    return render_template("bookings/my_bookings.html", as_sender=as_sender, as_traveler=as_traveler)


@bookings_bp.route("/<int:booking_id>/update", methods=["POST"])
@login_required
def update_booking(booking_id):
    booking = _get_booking_or_404(booking_id)
    new_status = request.form.get("status", "").strip()

    is_traveler = booking["traveler_id"] == current_user.id
    is_sender = booking["sender_id"] == current_user.id

    if not is_traveler and not is_sender:
        abort(403)

    role = "traveler" if is_traveler else "sender"
    current_status = booking["status"]
    allowed = VALID_TRANSITIONS.get(role, {}).get(current_status, [])

    if new_status not in allowed:
        flash(f"Cannot change status to '{new_status}'.", "danger")
        return redirect(url_for("bookings.my_bookings"))

    db = get_db()
    db.execute("UPDATE bookings SET status = ? WHERE id = ?", (new_status, booking_id))

    # Unlock package if booking is rejected/cancelled
    if new_status in ("rejected", "cancelled"):
        db.execute("UPDATE packages SET status = 'open' WHERE id = ?", (booking["package_id"],))

    # Mark package complete if delivery confirmed
    if new_status == "completed":
        db.execute("UPDATE packages SET status = 'completed' WHERE id = ?", (booking["package_id"],))

    db.commit()
    flash(f"Booking status updated to '{new_status}'.", "success")
    return redirect(url_for("bookings.my_bookings"))


@bookings_bp.route("/<int:booking_id>")
@login_required
def booking_detail(booking_id):
    booking = _get_booking_or_404(booking_id)
    if booking["traveler_id"] != current_user.id and booking["sender_id"] != current_user.id:
        abort(403)
    return render_template("bookings/confirm.html", booking=booking)
