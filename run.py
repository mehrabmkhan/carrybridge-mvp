import os
from app import create_app, init_db

env = os.environ.get("FLASK_ENV", "development")
app = create_app(env)

# Auto-initialize DB if it doesn't exist yet
with app.app_context():
    init_db(app)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

