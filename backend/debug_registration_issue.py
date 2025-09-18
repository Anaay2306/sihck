import requests
import json
from datetime import datetime

def test_registration_scenarios():
    """Test various registration scenarios to identify the issue"""
    
    BASE_URL = "http://localhost:8000"
    
    print("=== DEBUGGING REGISTRATION ISSUES ===")
    print(f"Testing against: {BASE_URL}")
    print(f"Time: {datetime.now()}")
    print("="*50)
    
    # Test 1: Patient Registration with minimal data
    print("\n1. Testing Patient Registration (Minimal Data)...")
    patient_minimal = {
        "user": {
            "name": "John Doe",
            "email": "john.doe.minimal@test.com",
            "password": "password123",
            "role": "patient",
            "phone": "+91-9876543210"
        },
        "age": 25,
        "gender": "male",
        "village": "Test Village"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register/patient", json=patient_minimal)
        print(f"✓ Status: {response.status_code}")
        if response.status_code != 200:
            print(f"✗ Error: {response.text}")
        else:
            print("✓ Success: Patient registered with minimal data")
    except Exception as e:
        print(f"✗ Exception: {e}")
    
    # Test 2: Patient Registration with complete data
    print("\n2. Testing Patient Registration (Complete Data)...")
    patient_complete = {
        "user": {
            "name": "Jane Smith",
            "email": "jane.smith.complete@test.com",
            "password": "password123",
            "role": "patient",
            "phone": "+91-9876543211"
        },
        "age": 30,
        "gender": "female",
        "village": "Complete Village",
        "medical_history": "No major issues",
        "emergency_contact": "+91-9876543212",
        "blood_group": "A+",
        "allergies": "None known"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register/patient", json=patient_complete)
        print(f"✓ Status: {response.status_code}")
        if response.status_code != 200:
            print(f"✗ Error: {response.text}")
        else:
            print("✓ Success: Patient registered with complete data")
    except Exception as e:
        print(f"✗ Exception: {e}")
    
    # Test 3: Doctor Registration
    print("\n3. Testing Doctor Registration...")
    doctor_data = {
        "user": {
            "name": "Dr. Sarah Wilson",
            "email": "dr.sarah.wilson@test.com",
            "password": "password123",
            "role": "doctor",
            "phone": "+91-9876543213"
        },
        "specialization": "Cardiology",
        "license_number": "DOC12345",
        "location": "City Hospital",
        "experience_years": 8
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register/doctor", json=doctor_data)
        print(f"✓ Status: {response.status_code}")
        if response.status_code != 200:
            print(f"✗ Error: {response.text}")
        else:
            print("✓ Success: Doctor registered successfully")
    except Exception as e:
        print(f"✗ Exception: {e}")
    
    # Test 4: Basic Registration (Admin/Gov)
    print("\n4. Testing Basic Registration...")
    basic_user = {
        "name": "Admin User",
        "email": "admin.user@test.com",
        "password": "password123",
        "role": "admin",
        "phone": "+91-9876543214"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=basic_user)
        print(f"✓ Status: {response.status_code}")
        if response.status_code != 200:
            print(f"✗ Error: {response.text}")
        else:
            print("✓ Success: Basic user registered successfully")
    except Exception as e:
        print(f"✗ Exception: {e}")
    
    # Test 5: Duplicate Email Registration
    print("\n5. Testing Duplicate Email Registration...")
    duplicate_user = {
        "user": {
            "name": "Duplicate User",
            "email": "john.doe.minimal@test.com",  # Same as first test
            "password": "password123",
            "role": "patient",
            "phone": "+91-9876543215"
        },
        "age": 35,
        "gender": "male",
        "village": "Duplicate Village"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register/patient", json=duplicate_user)
        print(f"✓ Status: {response.status_code}")
        if response.status_code == 400:
            print("✓ Expected: Duplicate email properly rejected")
        else:
            print(f"✗ Unexpected: {response.text}")
    except Exception as e:
        print(f"✗ Exception: {e}")
    
    # Test 6: Invalid Role Registration
    print("\n6. Testing Invalid Role Registration...")
    invalid_role = {
        "name": "Invalid Role User",
        "email": "invalid.role@test.com",
        "password": "password123",
        "role": "invalid_role",
        "phone": "+91-9876543216"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=invalid_role)
        print(f"✓ Status: {response.status_code}")
        if response.status_code == 422:
            print("✓ Expected: Invalid role properly rejected")
        else:
            print(f"✗ Unexpected: {response.text}")
    except Exception as e:
        print(f"✗ Exception: {e}")
    
    # Test 7: Missing Required Fields
    print("\n7. Testing Missing Required Fields...")
    missing_fields = {
        "user": {
            "name": "Missing Fields User",
            "email": "missing.fields@test.com",
            # Missing password
            "role": "patient",
            "phone": "+91-9876543217"
        },
        "age": 25
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register/patient", json=missing_fields)
        print(f"✓ Status: {response.status_code}")
        if response.status_code == 422:
            print("✓ Expected: Missing fields properly rejected")
        else:
            print(f"✗ Unexpected: {response.text}")
    except Exception as e:
        print(f"✗ Exception: {e}")
    
    print("\n" + "="*50)
    print("DEBUGGING COMPLETE")
    print("="*50)

if __name__ == "__main__":
    test_registration_scenarios()
