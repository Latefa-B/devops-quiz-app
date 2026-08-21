from app import create_app, db
from migrations.seed_data import seed

app = create_app()

with app.app_context():
    print("Creating database tables...")
    db.create_all()

    print("Seeding database...")
    seed()

    print("Database initialization complete.")
