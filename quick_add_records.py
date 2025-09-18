#!/usr/bin/env python3
"""
Quick Add Sample Health Records
Simple script to add sample health records to existing users
"""

import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def quick_test():
    """Quick test to add sample records"""
    print("🚀 Quick Health Records Test")
    print("=" * 40)
    
    # Test backend connection
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"✅ Backend connected: {response.json()['message']}")
    except:
        print("❌ Backend not accessible. Make sure it's running on http://127.0.0.1:8000")
        return
    
    # Try to register a test patient
    patient_data = {
        "user": {
            "name": "Test Patient",
            "email": "test@patient.com",
            "password": "test123",
            "role": "patient",
            "phone": "1234567890"
        },
        "age": 30,
        "gender": "male",
        "village": "Test Village",
        "medical_history": "No significant history",
        "emergency_contact": "1234567891",
        "blood_group": "O+",
        "allergies": "None"
    }
    
    try:
        reg_response = requests.post(f"{BASE_URL}/auth/register/patient", json=patient_data)
        if reg_response.status_code == 200:
            print("✅ Test patient registered")
        else:
            print("⚠️ Patient might already exist")
    except Exception as e:
        print(f"❌ Registration error: {e}")
    
    # Login patient
    try:
        login_data = {"username": "test@patient.com", "password": "test123"}
        login_response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
        
        if login_response.status_code == 200:
            token = login_response.json()["access_token"]
            print("✅ Patient logged in successfully")
            
            # Test health records API
            headers = {"Authorization": f"Bearer {token}"}
            records_response = requests.get(f"{BASE_URL}/records/my-records", headers=headers)
            
            if records_response.status_code == 200:
                records = records_response.json()
                print(f"✅ Health records API working: {len(records.get('records', []))} records found")
            else:
                print(f"❌ Health records API error: {records_response.status_code}")
                print(f"Response: {records_response.text}")
        else:
            print(f"❌ Login failed: {login_response.status_code}")
            
    except Exception as e:
        print(f"❌ Login error: {e}")

if __name__ == "__main__":
    quick_test()
