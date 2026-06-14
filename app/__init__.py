import sqlite3
import os
import click
from flask import Flask, g
from flask_login import LoginManager
from config import config

login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "Please log in to access this page."
login_manager.login_message_category = "warning"


def create_app(env="default"):
    app = Flask(__name__, instance_relative_config=False)
    app.config.from_object(config[env])

    # Ensure instance folder exists
    os.makedirs(os.path.dirname(app.config["DATABASE"]), exist_ok=True)

    login_manager.init_app(app)

    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.trips import trips_bp
    from app.routes.packages import packages_bp
    from app.routes.bookings import bookings_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(trips_bp)
    app.register_blueprint(packages_bp)
    app.register_blueprint(bookings_bp)

    # DB helpers on app context
    # Landing page route
    from flask import render_template as _render

    @app.route("/")
    def index():
        return _render("index.html")

    app.teardown_appcontext(close_db)

    # CLI command to init DB
    @app.cli.command("init-db")
    def init_db_command():
        """Initialize the database."""
        init_db(app)
        click.echo("Database initialized.")

    return app


def get_db(app=None):
    """Return a database connection, reusing one per request."""
    from flask import current_app
    _app = app or current_app
    if "db" not in g:
        g.db = sqlite3.connect(
            _app.config["DATABASE"],
            detect_types=sqlite3.PARSE_DECLTYPES,
        )
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(app):
    """Create all tables."""
    db_path = app.config["DATABASE"]
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")

    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            email       TEXT UNIQUE NOT NULL,
            password    TEXT NOT NULL,
            created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS trips (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            traveler_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            origin          TEXT NOT NULL,
            destination     TEXT NOT NULL,
            departure_date  DATE NOT NULL,
            arrival_date    DATE NOT NULL,
            max_weight_kg   REAL NOT NULL,
            price_per_kg    REAL NOT NULL,
            notes           TEXT,
            created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS packages (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id       INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            title           TEXT NOT NULL,
            description     TEXT,
            origin          TEXT NOT NULL,
            destination     TEXT NOT NULL,
            weight_kg       REAL NOT NULL,
            deadline_date   DATE NOT NULL,
            offered_price   REAL NOT NULL,
            status          TEXT NOT NULL DEFAULT 'open',
            created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS bookings (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            package_id  INTEGER NOT NULL REFERENCES packages(id) ON DELETE CASCADE,
            trip_id     INTEGER NOT NULL REFERENCES trips(id) ON DELETE CASCADE,
            status      TEXT NOT NULL DEFAULT 'pending',
            message     TEXT,
            created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(package_id, trip_id)
        );
    """)
    conn.commit()
    conn.close()
