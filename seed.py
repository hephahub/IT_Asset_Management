"""
Database seeding script for IT Asset Management
Run this after the database tables are created to populate sample data
"""
from datetime import datetime, timedelta
from app.database import SessionLocal, engine, Base
from app.models import Asset, User, Category
from app.models.asset import AssetStatus
from app.models.user import UserRole
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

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
            Category(name="Laptops", description="Portable computers for employees"),
            Category(name="Desktops", description="Desktop workstations"),
            Category(name="Monitors", description="Display screens"),
            Category(name="Peripherals", description="Keyboards, mice, and other accessories"),
            Category(name="Networking", description="Routers, switches, and network equipment"),
        ]
        db.add_all(categories)
        db.commit()
        print(f"✓ Created {len(categories)} categories")

        # Create users (password: 'admin123')
        # Pre-computed bcrypt hash for 'admin123' to avoid bcrypt compatibility issues
        hashed_password = "$2b$12$K2tz.Y3NOFsZEvqVZ5Kd8eVlT7/KN.2g3HaOg8n9H7cON2kYH8Wby"
        users = [
            User(
                email="admin@example.com",
                name="System Administrator",
                hashed_password=hashed_password,
                role=UserRole.ADMIN
            ),
            User(
                email="user@example.com",
                name="John Doe",
                hashed_password=hashed_password,
                role=UserRole.USER
            ),
        ]
        db.add_all(users)
        db.commit()
        print(f"✓ Created {len(users)} users (password: 'password123')")

        # Create assets
        assets = [
            Asset(
                asset_tag="LT-001",
                name='MacBook Pro 16"',
                description="M2 Max, 32GB RAM, 1TB SSD",
                category_id=categories[0].id,  # Laptops
                status=AssetStatus.IN_USE,
                assigned_to="john.doe@company.com",
                purchase_date=datetime.now() - timedelta(days=300),
                purchase_cost=2999.99,
                location="Office 3F-201",
                serial_number="MB-2024-001"
            ),
            Asset(
                asset_tag="LT-002",
                name="Dell XPS 15",
                description="i7, 16GB RAM, 512GB SSD",
                category_id=categories[0].id,
                status=AssetStatus.IN_USE,
                assigned_to="jane.smith@company.com",
                purchase_date=datetime.now() - timedelta(days=264),
                purchase_cost=1899.99,
                location="Office 2F-105",
                serial_number="DL-2024-002"
            ),
            Asset(
                asset_tag="DT-001",
                name='iMac 27"',
                description="5K Display, i9, 64GB RAM",
                category_id=categories[1].id,  # Desktops
                status=AssetStatus.AVAILABLE,
                assigned_to=None,
                purchase_date=datetime.now() - timedelta(days=250),
                purchase_cost=3499.99,
                location="Storage Room A",
                serial_number="IM-2024-003"
            ),
            Asset(
                asset_tag="MN-001",
                name='Dell UltraSharp 27"',
                description="4K Monitor",
                category_id=categories[2].id,  # Monitors
                status=AssetStatus.IN_USE,
                assigned_to="bob.wilson@company.com",
                purchase_date=datetime.now() - timedelta(days=295),
                purchase_cost=599.99,
                location="Office 3F-210",
                serial_number="MN-2024-004"
            ),
            Asset(
                asset_tag="MN-002",
                name='LG 34" Ultrawide',
                description="Curved monitor",
                category_id=categories[2].id,
                status=AssetStatus.AVAILABLE,
                assigned_to=None,
                purchase_date=datetime.now() - timedelta(days=224),
                purchase_cost=799.99,
                location="Storage Room A",
                serial_number="LG-2024-005"
            ),
            Asset(
                asset_tag="NET-001",
                name="Cisco Switch 24-port",
                description="Gigabit managed switch",
                category_id=categories[4].id,  # Networking
                status=AssetStatus.IN_USE,
                assigned_to=None,
                purchase_date=datetime.now() - timedelta(days=340),
                purchase_cost=899.99,
                location="Server Room",
                serial_number="CS-2023-006"
            ),
            Asset(
                asset_tag="LT-003",
                name="ThinkPad X1 Carbon",
                description="i7, 16GB RAM, 1TB SSD",
                category_id=categories[0].id,
                status=AssetStatus.MAINTENANCE,
                assigned_to=None,
                purchase_date=datetime.now() - timedelta(days=184),
                purchase_cost=1799.99,
                location="IT Workshop",
                serial_number="TP-2024-007"
            ),
            Asset(
                asset_tag="PR-001",
                name="Logitech MX Master 3",
                description="Wireless mouse",
                category_id=categories[3].id,  # Peripherals
                status=AssetStatus.AVAILABLE,
                assigned_to=None,
                purchase_date=datetime.now() - timedelta(days=168),
                purchase_cost=99.99,
                location="Storage Room B",
                serial_number="LG-2024-008"
            ),
            Asset(
                asset_tag="PR-002",
                name="Keychron K8",
                description="Mechanical keyboard",
                category_id=categories[3].id,
                status=AssetStatus.IN_USE,
                assigned_to="alice.jones@company.com",
                purchase_date=datetime.now() - timedelta(days=168),
                purchase_cost=89.99,
                location="Office 2F-108",
                serial_number="KC-2024-009"
            ),
            Asset(
                asset_tag="DT-002",
                name="HP Z4 Workstation",
                description="Xeon, 128GB RAM, RTX 4000",
                category_id=categories[1].id,
                status=AssetStatus.IN_USE,
                assigned_to="design.team@company.com",
                purchase_date=datetime.now() - timedelta(days=119),
                purchase_cost=4999.99,
                location="Office 4F-Design",
                serial_number="HP-2024-010"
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
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
