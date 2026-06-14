from flask import render_template
from app import create_app

# Add landing page route after app factory is defined
def register_index(app):
    @app.route("/")
    def index():
        return render_template("index.html")
