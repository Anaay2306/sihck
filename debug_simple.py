#!/usr/bin/env python3
"""
Simple Health Records Debug
Quick check to see what's happening with the health records
"""

import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def simple_debug():
    print("🔍 Simple Health Records Debug")
    print("=" * 40)
    
    # Test 1: Check if backend is running
    try:
        response = requests.get(f"{BASE_URL}/")
        print("✅ Backend is running")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"❌ Backend not accessible: {e}")
        return
    
    # Test 2: Try to login with mock patient
    print("\n🔐 Testing Login...")
    login_data = {
        "username": "priya.sharma@example.com",
        "password": "patient123"
    }
    
    try:
        login_response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
        print(f"Login Status: {login_response.status_code}")
        
        if login_response.status_code == 200:
            token = login_response.json()["access_token"]
            print("✅ Login successful")
            
            # Test 3: Try to get health records
            print("\n📋 Testing Health Records...")
            headers = {"Authorization": f"Bearer {token}"}
            
            records_response = requests.get(f"{BASE_URL}/records/my-records", headers=headers)
            print(f"Records API Status: {records_response.status_code}")
            
            if records_response.status_code == 200:
                data = records_response.json()
                print("✅ Health Records API working")
                print(f"Records found: {len(data.get('records', []))}")
                print(f"Total: {data.get('total', 0)}")
                
                if len(data.get('records', [])) > 0:
                    print("✅ DATA FOUND! Records exist in database")
                    sample = data['records'][0]
                    print(f"Sample record type: {sample.get('type')}")
                    print(f"Sample doctor: {sample.get('doctor_name')}")
                    print(f"Sample summary: {sample.get('summary', '')[:100]}")
                else:
                    print("❌ NO DATA: Records array is empty")
                    print("This means the mock data was not created or not associated with this patient")
                    
            else:
                print(f"❌ Health Records API failed: {records_response.status_code}")
                print(f"Error: {records_response.text}")
                
        else:
            print(f"❌ Login failed: {login_response.status_code}")
            print(f"Error: {login_response.text}")
            print("\nThis means either:")
            print("1. The mock patient was not created")
            print("2. The password is wrong")
            print("3. There's an authentication issue")
            
    except Exception as e:
        print(f"❌ Error during testing: {e}")
    
    # Test 4: Check if any users exist
    print("\n👥 Checking if any users exist...")
    try:
        # Try to register a new patient to see if registration works
        test_patient = {
            "user": {
                "name": "Test Patient",
                "email": "test.debug@example.com",
                "password": "test123",
                "role": "patient",
                "phone": "1234567890"
            },
            "age": 25,
            "gender": "male",
            "village": "Test Village",
            "medical_history": "None",
            "emergency_contact": "1234567891",
            "blood_group": "O+",
            "allergies": "None"
        }
        
        reg_response = requests.post(f"{BASE_URL}/auth/register/patient", json=test_patient)
        if reg_response.status_code == 200:
            print("✅ Registration works - database is accessible")
        else:
            print(f"⚠️ Registration response: {reg_response.status_code}")
            
    except Exception as e:
        print(f"❌ Registration test error: {e}")

if __name__ == "__main__":
    simple_debug()
