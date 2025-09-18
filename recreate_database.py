#!/usr/bin/env python3
"""
Recreate Database Script
Recreates the database with the correct schema for emergency alerts
"""

import os
import sys
import shutil
from datetime import datetime

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def backup_existing_database():
    """Backup existing database if it exists"""
    db_files = ["rural_health.db", "backend/rural_health.db", "database.db"]
    
    for db_file in db_files:
        if os.path.exists(db_file):
            backup_name = f"{db_file}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            shutil.copy2(db_file, backup_name)
            print(f"📦 Backed up {db_file} to {backup_name}")
            return db_file
    
    print("ℹ️  No existing database found to backup")
    return None

def recreate_database():
    """Recreate the database with correct schema"""
    
    try:
        # Import the database modules
        from backend.database import engine, Base
        from backend.models import User, Doctor, Patient, EmergencyAlert, Medicine, Queue, ConsultationQueue, OutbreakAlert
        
        print("🔧 Creating database tables...")
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        
        print("✅ Database tables created successfully!")
        
        # List created tables
        print("\n📋 Created tables:")
        for table in Base.metadata.tables.keys():
            print(f"   - {table}")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure you're running this from the project root directory")
        return False
    except Exception as e:
        print(f"❌ Database creation failed: {e}")
        return False

def test_emergency_alert_model():
    """Test the emergency alert model"""
    
    try:
        from backend.database import get_db
        from backend.models import EmergencyAlert, User, Patient
        from sqlalchemy.orm import Session
        
        print("\n🧪 Testing EmergencyAlert model...")
        
        # Get database session
        db = next(get_db())
        
        # Check if we can query the emergency_alerts table
        count = db.query(EmergencyAlert).count()
        print(f"✅ EmergencyAlert table accessible - {count} records")
        
        # Check table schema by creating a test instance (without saving)
        test_alert = EmergencyAlert(
            patient_id=1,
            alert_type="test",
            location="Test Location", 
            description="Test Description",
            status="active"
        )
        
        print("✅ EmergencyAlert model structure is valid")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ Model test failed: {e}")
        return False

def main():
    """Main function"""
    print("=" * 60)
    print("🗄️  DATABASE RECREATION FOR EMERGENCY ALERTS")
    print("=" * 60)
    print(f"Timestamp: {datetime.now()}")
    print()
    
    # Backup existing database
    backed_up_db = backup_existing_database()
    
    print()
    
    # Recreate database
    if recreate_database():
        print()
        
        # Test the model
        if test_emergency_alert_model():
            print("\n🎉 SUCCESS: Database recreated successfully!")
            print("\nNext steps:")
            print("1. Start your backend server: python backend/main.py")
            print("2. Try creating emergency alerts from the frontend")
            print("3. Emergency alerts should now work without schema errors")
            
            if backed_up_db:
                print(f"\nNote: Your old database was backed up as {backed_up_db}.backup_*")
                print("You may need to re-register users and recreate test data")
        else:
            print("\n⚠️  Database created but model test failed")
    else:
        print("\n❌ Database recreation failed")
        if backed_up_db:
            print(f"Your original database backup is available: {backed_up_db}.backup_*")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    main()
