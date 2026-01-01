"""
Initialize Database
Run this script to create all database tables
"""
from database import engine, Base
from models import User, PlatformConnection, RawData, NormalizedData, DataExport, AIInsight

def init_db():
    """Create all database tables"""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")
    print("\nTables created:")
    print("- users")
    print("- platform_connections")
    print("- raw_data")
    print("- normalized_data")
    print("- data_exports")
    print("- ai_insights")

if __name__ == "__main__":
    init_db()
