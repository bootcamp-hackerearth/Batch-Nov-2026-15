from app import create_app
from app.extensions import db

app = create_app()

with app.app_context():
    try:
        db.session.execute(db.text("SELECT 1"))
        print("MySQL database connected successfully")
    except Exception as e:
        print("Database connection failed:", e)

if __name__ == "__main__":
    app.run(debug=True)