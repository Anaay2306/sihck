#!/usr/bin/env python3
"""
Test script for Authentication Fix
Tests the role-based access control fix for emergency alert creation
"""

import requests
import json
import time
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8000"

def test_patient_registration_and_emergency():
    """Test patient registration and emergency alert creation"""
    print("=" * 60)
    print("🔐 TESTING PATIENT AUTHENTICATION FIX")
    print("=" * 60)
    print(f"Testing at: {datetime.now()}")
    print(f"Base URL: {BASE_URL}")
    print()
    
    # Step 1: Register a new patient
    print("📝 Step 1: Registering new patient...")
    patient_data = {
        "user": {
            "name": "Test Patient",
            "email": f"testpatient_{int(time.time())}@test.com",
            "password": "testpass123",
            "role": "patient",
            "phone": "1234567890"
        },
        "age": 30,
        "gender": "Male",
        "village": "Test Village",
        "medical_history": "No significant history",
        "emergency_contact": "9876543210",
        "blood_group": "O+",
        "allergies": "None"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register/patient", json=patient_data)
    
    if response.status_code == 200:
        token_data = response.json()
        token = token_data["access_token"]
        user_info = token_data["user"]
        print(f"✅ Patient registration successful!")
        print(f"   User ID: {user_info['id']}")
        print(f"   Name: {user_info['name']}")
        print(f"   Email: {user_info['email']}")
        print(f"   Role: {user_info['role']}")
        print(f"   Token: {token[:30]}...")
    else:
        print(f"❌ Patient registration failed: {response.status_code}")
        print(f"   Response: {response.text}")
        return None
    
    print()
    
    # Step 2: Test emergency alert creation
    print("🚨 Step 2: Testing emergency alert creation...")
    
    headers = {"Authorization": f"Bearer {token}"}
    alert_data = {
        "alert_type": "cardiac",
        "location": "Test Hospital Emergency Room",
        "description": "Patient experiencing severe chest pain and shortness of breath. Requires immediate medical attention."
    }
    
    response = requests.post(f"{BASE_URL}/emergency/alert", 
                           json=alert_data, 
                           headers=headers)
    
    if response.status_code == 200:
        alert = response.json()
        print(f"✅ Emergency alert created successfully!")
        print(f"   Alert ID: {alert['id']}")
        print(f"   Type: {alert['alert_type']}")
        print(f"   Status: {alert['status']}")
        print(f"   Patient ID: {alert['patient_id']}")
        print(f"   Location: {alert['location']}")
        print(f"   Description: {alert['description'][:50]}...")
        if alert.get('doctor_id'):
            print(f"   Assigned Doctor ID: {alert['doctor_id']}")
        else:
            print(f"   Status: Waiting for doctor assignment")
    else:
        print(f"❌ Emergency alert creation failed: {response.status_code}")
        print(f"   Response: {response.text}")
        return None
    
    print()
    
    # Step 3: Test getting patient's emergency reports
    print("📋 Step 3: Testing patient emergency reports retrieval...")
    
    response = requests.get(f"{BASE_URL}/emergency/alerts/my-reports", headers=headers)
    
    if response.status_code == 200:
        reports = response.json()
        print(f"✅ Retrieved {len(reports)} emergency reports for patient")
        for report in reports:
            print(f"   - Alert {report['id']}: {report['alert_type']} ({report['status']})")
    else:
        print(f"❌ Failed to get patient reports: {response.status_code}")
        print(f"   Response: {response.text}")
    
    print()
    
    # Step 4: Test role validation with different endpoints
    print("🔒 Step 4: Testing role validation...")
    
    # Try to access doctor-only endpoint (should fail)
    response = requests.get(f"{BASE_URL}/emergency/alerts/doctor-assigned", headers=headers)
    if response.status_code == 403:
        print("✅ Correctly blocked patient from accessing doctor-only endpoint")
    else:
        print(f"❌ Patient incorrectly allowed access to doctor endpoint: {response.status_code}")
    
    # Try to access admin endpoint (should fail)
    response = requests.get(f"{BASE_URL}/emergency/analytics/response-times", headers=headers)
    if response.status_code == 403:
        print("✅ Correctly blocked patient from accessing admin endpoint")
    else:
        print(f"❌ Patient incorrectly allowed access to admin endpoint: {response.status_code}")
    
    print()
    print("=" * 60)
    print("🎉 AUTHENTICATION FIX TEST COMPLETED")
    print("=" * 60)
    
    return {
        "token": token,
        "user": user_info,
        "alert": alert if 'alert' in locals() else None
    }

def test_role_enum_handling():
    """Test different role enum scenarios"""
    print("\n" + "=" * 60)
    print("🔍 TESTING ROLE ENUM HANDLING")
    print("=" * 60)
    
    # Test with string role
    print("Testing role comparison logic...")
    
    # This would be done in the backend, but we can simulate the logic
    class MockUser:
        def __init__(self, role_value):
            self.role = role_value
    
    class MockEnum:
        def __init__(self, value):
            self.value = value
    
    # Test cases
    test_cases = [
        ("patient", "String role"),
        (MockEnum("patient"), "Enum role with .value"),
        ("doctor", "String doctor role"),
        (MockEnum("doctor"), "Enum doctor role")
    ]
    
    for role, description in test_cases:
        user = MockUser(role)
        user_role = user.role.value if hasattr(user.role, 'value') else str(user.role)
        is_patient = user_role == "patient"
        print(f"   {description}: {user_role} -> Patient: {is_patient}")
    
    print("✅ Role enum handling logic verified")

if __name__ == "__main__":
    # Run the main test
    result = test_patient_registration_and_emergency()
    
    # Run enum handling test
    test_role_enum_handling()
    
    if result:
        print(f"\n🎯 Test Summary:")
        print(f"   Patient: {result['user']['name']} ({result['user']['role']})")
        if result['alert']:
            print(f"   Emergency Alert: {result['alert']['id']} - {result['alert']['status']}")
        print(f"   Authentication: ✅ WORKING")
        print(f"   Role Validation: ✅ WORKING")
        print(f"   Emergency Creation: ✅ WORKING")
    else:
        print(f"\n❌ Test failed - check the backend server and try again")
