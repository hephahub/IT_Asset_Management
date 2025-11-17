"""
Simple database seeding script for IT Asset Management
"""
from datetime import datetime, timedelta
from app.database import SessionLocal, engine, Base
from app.models import Asset, User, Category
from app.models.asset import AssetStatus
from app.models.user import UserRole

def seed_database():
    """Seed the database with sample data"""

    # Create tables if they don't exist
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        # Check if already seeded
        if db.query(User).count() > 0:
            print("Database already seeded. Skipping...")
            return

        print("Seeding database with sample data...")

        # Create categories
        categories = [
            Category(name="Laptops", description="Portable computers"),
            Category(name="Desktops", description="Desktop computers"),
            Category(name="Monitors", description="Display screens"),
        ]
        db.add_all(categories)
        db.commit()
        print(f"✓ Created {len(categories)} categories")

        # Create users (password: 'admin123')
        # Pre-computed bcrypt hash for 'admin123'
        hashed_password = "$2b$12$K2tz.Y3NOFsZEvqVZ5Kd8eVlT7/KN.2g3HaOg8n9H7cON2kYH8Wby"
        users = [
            User(
                email="admin@example.com",
                name="Admin User",
                hashed_password=hashed_password,
                role=UserRole.ADMIN
            ),
            User(
                email="user@example.com",
                name="Regular User",
                hashed_password=hashed_password,
                role=UserRole.USER
            ),
        ]
        db.add_all(users)
        db.commit()
        print(f"✓ Created {len(users)} users")

        # Refresh to get IDs
        for user in users:
            db.refresh(user)
        for cat in categories:
            db.refresh(cat)

        # Create simple assets
        assets = [
            Asset(
                name="MacBook Pro 16",
                category_id=categories[0].id,
                serial_number="MB2024001",
                purchase_date=datetime.now() - timedelta(days=100),
                purchase_price=2999.99,
                assigned_to_id=users[0].id,
                status=AssetStatus.IN_USE,
                location="Office 3F",
                notes="M2 Max, 32GB RAM"
            ),
            Asset(
                name="Dell Monitor 27",
                category_id=categories[2].id,
                serial_number="MON2024001",
                purchase_date=datetime.now() - timedelta(days=50),
                purchase_price=599.99,
                assigned_to_id=users[1].id,
                status=AssetStatus.IN_USE,
                location="Office 2F",
                notes="4K Display"
            ),
            Asset(
                name="iMac 27",
                category_id=categories[1].id,
                serial_number="IM2024001",
                purchase_date=datetime.now() - timedelta(days=200),
                purchase_price=3499.99,
                assigned_to_id=None,
                status=AssetStatus.AVAILABLE,
                location="Storage Room A",
                notes="5K Display, i9"
            ),
        ]
        db.add_all(assets)
        db.commit()
        print(f"✓ Created {len(assets)} assets")

        print("\n✅ Database seeded successfully!")
        print("\nLogin credentials:")
        print("  Email: admin@example.com   Password: admin123  (Role: Admin)")
        print("  Email: user@example.com    Password: admin123  (Role: User)")

    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
