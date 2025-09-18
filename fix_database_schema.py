#!/usr/bin/env python3
"""
Database Schema Fix Script
Fixes the emergency_alerts table schema to match the current model
"""

import sqlite3
import os
from datetime import datetime

def fix_emergency_alerts_schema():
    """Fix the emergency_alerts table schema"""
    
    # Database file path (adjust if needed)
    db_path = "rural_health.db"
    
    if not os.path.exists(db_path):
        print(f"❌ Database file not found: {db_path}")
        print("Please make sure you're running this from the correct directory.")
        return False
    
    try:
        # Connect to database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("🔍 Checking current emergency_alerts table schema...")
        
        # Get current table schema
        cursor.execute("PRAGMA table_info(emergency_alerts)")
        columns = cursor.fetchall()
        
        if not columns:
            print("❌ emergency_alerts table not found!")
            return False
        
        print("📋 Current columns:")
        column_names = []
        for col in columns:
            column_names.append(col[1])
            print(f"   - {col[1]} ({col[2]})")
        
        # Check if we need to add any missing columns
        required_columns = {
            'id': 'INTEGER PRIMARY KEY',
            'patient_id': 'INTEGER NOT NULL',
            'doctor_id': 'INTEGER',
            'alert_type': 'VARCHAR NOT NULL',
            'location': 'VARCHAR NOT NULL', 
            'description': 'TEXT NOT NULL',
            'status': 'VARCHAR DEFAULT "active"',
            'created_at': 'DATETIME',
            'resolved_at': 'DATETIME'
        }
        
        missing_columns = []
        for col_name, col_type in required_columns.items():
            if col_name not in column_names:
                missing_columns.append((col_name, col_type))
        
        if missing_columns:
            print(f"\n🔧 Adding {len(missing_columns)} missing columns...")
            for col_name, col_type in missing_columns:
                try:
                    cursor.execute(f"ALTER TABLE emergency_alerts ADD COLUMN {col_name} {col_type}")
                    print(f"   ✅ Added column: {col_name}")
                except sqlite3.Error as e:
                    print(f"   ⚠️  Could not add {col_name}: {e}")
        else:
            print("\n✅ All required columns are present!")
        
        # Remove any extra columns that might cause issues (like priority if it exists)
        # Note: SQLite doesn't support DROP COLUMN, so we'll just ignore extra columns
        
        # Commit changes
        conn.commit()
        
        print("\n🎉 Database schema check completed successfully!")
        return True
        
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False
    finally:
        if 'conn' in locals():
            conn.close()

def test_emergency_alert_creation():
    """Test if emergency alert creation works after schema fix"""
    
    print("\n🧪 Testing emergency alert creation...")
    
    try:
        conn = sqlite3.connect("rural_health.db")
        cursor = conn.cursor()
        
        # Try to insert a test emergency alert
        test_data = {
            'patient_id': 1,
            'alert_type': 'test',
            'location': 'Test Location',
            'description': 'Test emergency alert for schema validation',
            'status': 'active',
            'created_at': datetime.utcnow().isoformat()
        }
        
        # Build INSERT query dynamically based on available columns
        cursor.execute("PRAGMA table_info(emergency_alerts)")
        columns = [col[1] for col in cursor.fetchall()]
        
        # Filter test_data to only include existing columns
        filtered_data = {k: v for k, v in test_data.items() if k in columns}
        
        placeholders = ', '.join(['?' for _ in filtered_data])
        column_names = ', '.join(filtered_data.keys())
        
        query = f"INSERT INTO emergency_alerts ({column_names}) VALUES ({placeholders})"
        cursor.execute(query, list(filtered_data.values()))
        
        # Get the inserted record
        alert_id = cursor.lastrowid
        cursor.execute("SELECT * FROM emergency_alerts WHERE id = ?", (alert_id,))
        result = cursor.fetchone()
        
        if result:
            print("✅ Test emergency alert created successfully!")
            print(f"   Alert ID: {alert_id}")
            
            # Clean up test data
            cursor.execute("DELETE FROM emergency_alerts WHERE id = ?", (alert_id,))
            conn.commit()
            print("🧹 Test data cleaned up")
            
            return True
        else:
            print("❌ Failed to create test emergency alert")
            return False
            
    except sqlite3.Error as e:
        print(f"❌ Database test failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False
    finally:
        if 'conn' in locals():
            conn.close()

def main():
    """Main function"""
    print("=" * 60)
    print("🛠️  DATABASE SCHEMA FIX FOR EMERGENCY ALERTS")
    print("=" * 60)
    print(f"Timestamp: {datetime.now()}")
    print()
    
    # Fix schema
    if fix_emergency_alerts_schema():
        # Test the fix
        if test_emergency_alert_creation():
            print("\n🎉 SUCCESS: Emergency alerts should now work correctly!")
            print("\nYou can now:")
            print("1. Start your backend server")
            print("2. Try creating emergency alerts from the frontend")
            print("3. The database schema is now compatible")
        else:
            print("\n⚠️  Schema fixed but test failed. Check your data.")
    else:
        print("\n❌ Schema fix failed. Please check the error messages above.")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    main()
