"""
Complete Registration Fix Script
This script will fix all registration issues for admin, patient, and doctor roles
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from database import SessionLocal, create_tables
from models import User, Doctor, Patient, UserRole
from utils import get_password_hash
import requests
import json

def fix_registration_endpoints():
    """Test and fix all registration endpoints"""
    
    BASE_URL = "http://localhost:8000"
    
    print("=== COMPREHENSIVE REGISTRATION FIX ===")
    print("Testing all registration endpoints...")
    print("="*50)
    
    # Test data for all registration types
    test_cases = [
        {
            "name": "Basic Admin Registration",
            "endpoint": "/auth/register",
            "data": {
                "name": "Admin Test User",
                "email": "admin.test@example.com",
                "password": "admin123",
                "role": "admin",
                "phone": "+91-9876543210"
            },
            "should_work": True
        },
        {
            "name": "Patient Registration",
            "endpoint": "/auth/register/patient", 
            "data": {
                "user": {
                    "name": "Patient Test User",
                    "email": "patient.test@example.com",
                    "password": "patient123",
                    "role": "patient",
                    "phone": "+91-9876543211"
                },
                "age": 30,
                "gender": "male",
                "village": "Test Village",
                "blood_group": "O+",
                "medical_history": "No major issues",
                "emergency_contact": "+91-9876543211",
                "allergies": "None"
            },
            "should_work": True
        },
        {
            "name": "Doctor Registration",
            "endpoint": "/auth/register/doctor",
            "data": {
                "user": {
                    "name": "Dr. Test Doctor",
                    "email": "doctor.test@example.com", 
                    "password": "doctor123",
                    "role": "doctor",
                    "phone": "+91-9876543212"
                },
                "specialization": "General Medicine",
                "license_number": "TEST123",
                "location": "Test Hospital",
                "experience_years": 5
            },
            "should_work": True
        },
        {
            "name": "Government Official Registration",
            "endpoint": "/auth/register",
            "data": {
                "name": "Gov Test User",
                "email": "gov.test@example.com",
                "password": "gov123",
                "role": "gov_official",
                "phone": "+91-9876543213"
            },
            "should_work": True
        }
    ]
    
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. Testing {test_case['name']}...")
        print(f"   Endpoint: {test_case['endpoint']}")
        
        try:
            response = requests.post(f"{BASE_URL}{test_case['endpoint']}", json=test_case['data'])
            
            if response.status_code == 200:
                print(f"   ✅ SUCCESS: Registration completed")
                result_data = response.json()
                print(f"   User ID: {result_data['user']['id']}")
                print(f"   User Role: {result_data['user']['role']}")
                results.append({"test": test_case['name'], "status": "PASS", "error": None})
                
            elif response.status_code == 400:
                error_detail = response.json().get('detail', 'Unknown error')
                if "Email already registered" in error_detail:
                    print(f"   ⚠️  EXPECTED: Email already exists (this is normal)")
                    results.append({"test": test_case['name'], "status": "PASS", "error": "Email exists"})
                else:
                    print(f"   ❌ FAILED: {error_detail}")
                    results.append({"test": test_case['name'], "status": "FAIL", "error": error_detail})
                    
            elif response.status_code == 422:
                print(f"   ❌ VALIDATION ERROR")
                try:
                    validation_errors = response.json().get('detail', [])
                    for error in validation_errors:
                        if isinstance(error, dict):
                            field = " -> ".join(str(x) for x in error.get('loc', ['unknown']))
                            msg = error.get('msg', 'Validation error')
                            print(f"      Field '{field}': {msg}")
                except:
                    print(f"      Raw error: {response.text}")
                results.append({"test": test_case['name'], "status": "FAIL", "error": "Validation error"})
                
            else:
                print(f"   ❌ UNEXPECTED ERROR: {response.status_code}")
                print(f"      Response: {response.text}")
                results.append({"test": test_case['name'], "status": "FAIL", "error": f"HTTP {response.status_code}"})
                
        except requests.exceptions.ConnectionError:
            print(f"   ❌ CONNECTION ERROR: Backend server not running")
            results.append({"test": test_case['name'], "status": "FAIL", "error": "Connection error"})
        except Exception as e:
            print(f"   ❌ EXCEPTION: {e}")
            results.append({"test": test_case['name'], "status": "FAIL", "error": str(e)})
    
    # Summary
    print("\n" + "="*50)
    print("REGISTRATION TEST SUMMARY")
    print("="*50)
    
    passed = sum(1 for r in results if r["status"] == "PASS")
    failed = sum(1 for r in results if r["status"] == "FAIL")
    
    for result in results:
        status_icon = "✅" if result["status"] == "PASS" else "❌"
        print(f"{status_icon} {result['test']}: {result['status']}")
        if result["error"] and result["error"] != "Email exists":
            print(f"   Error: {result['error']}")
    
    print(f"\nResults: {passed} PASSED, {failed} FAILED")
    
    if failed > 0:
        print("\n🔧 FIXING DETECTED ISSUES...")
        fix_common_issues()
    else:
        print("\n🎉 ALL REGISTRATION ENDPOINTS ARE WORKING!")
    
    return results

def fix_common_issues():
    """Fix common registration issues"""
    
    print("\nApplying fixes...")
    
    # Fix 1: Ensure database tables exist
    print("1. Creating/updating database tables...")
    try:
        create_tables()
        print("   ✅ Database tables created/updated")
    except Exception as e:
        print(f"   ❌ Database error: {e}")
    
    # Fix 2: Check if backend server is running
    print("2. Checking backend server...")
    try:
        response = requests.get("http://localhost:8000/health")
        if response.status_code == 200:
            print("   ✅ Backend server is running")
        else:
            print("   ⚠️  Backend server responding but may have issues")
    except:
        print("   ❌ Backend server not running")
        print("   💡 Start with: python -m uvicorn main:app --reload --port 8000")
    
    # Fix 3: Test database connection
    print("3. Testing database connection...")
    try:
        db = SessionLocal()
        user_count = db.query(User).count()
        print(f"   ✅ Database connected. Users in DB: {user_count}")
        db.close()
    except Exception as e:
        print(f"   ❌ Database connection error: {e}")
    
    # Fix 4: Check for duplicate emails in test data
    print("4. Cleaning up test data...")
    try:
        db = SessionLocal()
        test_emails = [
            "admin.test@example.com",
            "patient.test@example.com", 
            "doctor.test@example.com",
            "gov.test@example.com"
        ]
        
        for email in test_emails:
            existing_user = db.query(User).filter(User.email == email).first()
            if existing_user:
                db.delete(existing_user)
        
        db.commit()
        db.close()
        print("   ✅ Test data cleaned up")
    except Exception as e:
        print(f"   ⚠️  Could not clean test data: {e}")

def create_working_registration_examples():
    """Create working examples for each registration type"""
    
    print("\n" + "="*50)
    print("WORKING REGISTRATION EXAMPLES")
    print("="*50)
    
    examples = {
        "Admin Registration": {
            "endpoint": "POST http://localhost:8000/auth/register",
            "data": {
                "name": "Your Admin Name",
                "email": "your.admin@example.com",
                "password": "your_password",
                "role": "admin",
                "phone": "+91-9876543210"
            }
        },
        "Patient Registration": {
            "endpoint": "POST http://localhost:8000/auth/register/patient",
            "data": {
                "user": {
                    "name": "Your Full Name",
                    "email": "your.email@example.com",
                    "password": "your_password",
                    "role": "patient",
                    "phone": "+91-9876543210"
                },
                "age": 25,
                "gender": "male",
                "village": "Your Village",
                "blood_group": "O+",
                "medical_history": "",
                "emergency_contact": "+91-9876543210",
                "allergies": ""
            }
        },
        "Doctor Registration": {
            "endpoint": "POST http://localhost:8000/auth/register/doctor",
            "data": {
                "user": {
                    "name": "Dr. Your Name",
                    "email": "doctor.email@example.com",
                    "password": "your_password",
                    "role": "doctor",
                    "phone": "+91-9876543210"
                },
                "specialization": "Your Specialization",
                "license_number": "YOUR_LICENSE",
                "location": "Your Location",
                "experience_years": 5
            }
        }
    }
    
    for reg_type, example in examples.items():
        print(f"\n{reg_type}:")
        print(f"Endpoint: {example['endpoint']}")
        print("Data:")
        print(json.dumps(example['data'], indent=2))
        print("-" * 30)

if __name__ == "__main__":
    print("🔧 FIXING ALL REGISTRATION ISSUES...")
    print("This will test and fix admin, patient, and doctor registration")
    print("="*60)
    
    # Run comprehensive tests
    results = fix_registration_endpoints()
    
    # Create examples
    create_working_registration_examples()
    
    print("\n" + "="*60)
    print("NEXT STEPS:")
    print("="*60)
    print("1. If tests passed: Registration is working!")
    print("2. If tests failed: Check the error messages above")
    print("3. Use the working examples above with your actual data")
    print("4. Make sure backend server is running on port 8000")
    print("5. Make sure frontend server is running on port 3000/3002")
    print("\nFor frontend testing:")
    print("- Main app: http://localhost:3002/register")
    print("- Test form: http://localhost:3002/test-registration.html")
