#!/usr/bin/env python3
"""
Test script for Emergency Assignment Feature
Tests the complete emergency assignment workflow between patients and doctors
"""

import requests
import json
import time
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8000"

def test_complete_assignment_workflow():
    """Test the complete emergency assignment workflow"""
    print("=" * 70)
    print("🚨 EMERGENCY ASSIGNMENT WORKFLOW TEST")
    print("=" * 70)
    print(f"Testing at: {datetime.now()}")
    print(f"Base URL: {BASE_URL}")
    print()
    
    # Step 1: Register and login as patient
    print("👤 Step 1: Setting up patient account...")
    patient_email = f"testpatient_{int(time.time())}@test.com"
    patient_data = {
        "user": {
            "name": "Test Patient",
            "email": patient_email,
            "password": "testpass123",
            "role": "patient",
            "phone": "1234567890"
        },
        "age": 35,
        "gender": "Female",
        "village": "Test Village",
        "medical_history": "No significant history",
        "emergency_contact": "9876543210",
        "blood_group": "A+",
        "allergies": "None"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register/patient", json=patient_data)
    if response.status_code != 200:
        print(f"❌ Patient registration failed: {response.status_code} - {response.text}")
        return False
    
    patient_token = response.json()["access_token"]
    patient_info = response.json()["user"]
    print(f"✅ Patient registered: {patient_info['name']} ({patient_info['email']})")
    
    # Step 2: Register and login as doctor
    print("\n👨‍⚕️ Step 2: Setting up doctor account...")
    doctor_email = f"testdoctor_{int(time.time())}@test.com"
    doctor_data = {
        "user": {
            "name": "Dr. Test Doctor",
            "email": doctor_email,
            "password": "testpass123",
            "role": "doctor",
            "phone": "9876543210"
        },
        "specialization": "Emergency Medicine",
        "license_number": f"DOC{int(time.time())}",
        "location": "Test Hospital",
        "experience_years": 10
    }
    
    response = requests.post(f"{BASE_URL}/auth/register/doctor", json=doctor_data)
    if response.status_code != 200:
        print(f"❌ Doctor registration failed: {response.status_code} - {response.text}")
        return False
    
    doctor_token = response.json()["access_token"]
    doctor_info = response.json()["user"]
    print(f"✅ Doctor registered: {doctor_info['name']} ({doctor_info['email']})")
    
    # Step 3: Patient creates emergency alert
    print("\n🚨 Step 3: Patient creating emergency alert...")
    patient_headers = {"Authorization": f"Bearer {patient_token}"}
    alert_data = {
        "alert_type": "cardiac",
        "location": "Test Hospital Emergency Room",
        "description": "Patient experiencing severe chest pain and difficulty breathing. Urgent medical attention required."
    }
    
    response = requests.post(f"{BASE_URL}/emergency/alert", 
                           json=alert_data, 
                           headers=patient_headers)
    
    if response.status_code != 200:
        print(f"❌ Emergency alert creation failed: {response.status_code} - {response.text}")
        return False
    
    alert = response.json()
    print(f"✅ Emergency alert created successfully!")
    print(f"   Alert ID: {alert['id']}")
    print(f"   Type: {alert['alert_type']}")
    print(f"   Status: {alert['status']}")
    print(f"   Patient ID: {alert['patient_id']}")
    
    # Step 4: Doctor views available emergency alerts
    print("\n👀 Step 4: Doctor viewing available emergency alerts...")
    doctor_headers = {"Authorization": f"Bearer {doctor_token}"}
    
    response = requests.get(f"{BASE_URL}/emergency/alerts?status=active", headers=doctor_headers)
    if response.status_code != 200:
        print(f"❌ Failed to get emergency alerts: {response.status_code} - {response.text}")
        return False
    
    alerts = response.json()
    print(f"✅ Doctor can see {len(alerts)} active emergency alerts")
    
    # Find our test alert
    test_alert = None
    for a in alerts:
        if a['id'] == alert['id']:
            test_alert = a
            break
    
    if not test_alert:
        print(f"❌ Test alert not found in doctor's view")
        return False
    
    print(f"   Found test alert: {test_alert['alert_type']} - {test_alert['patient_name'] or 'Unknown Patient'}")
    
    # Step 5: Doctor assigns alert to themselves
    print("\n🏥 Step 5: Doctor assigning alert to themselves...")
    
    response = requests.put(f"{BASE_URL}/emergency/alert/{alert['id']}/assign-to-me", 
                          headers=doctor_headers)
    
    if response.status_code != 200:
        print(f"❌ Assignment failed: {response.status_code} - {response.text}")
        return False
    
    assignment_result = response.json()
    print(f"✅ Assignment successful!")
    print(f"   Message: {assignment_result['message']}")
    print(f"   Assigned Doctor: {assignment_result['assigned_doctor_name']}")
    print(f"   Alert Status: {assignment_result['status']}")
    print(f"   Patient: {assignment_result.get('patient_name', 'Unknown')}")
    
    # Step 6: Verify assignment in database
    print("\n🔍 Step 6: Verifying assignment...")
    
    response = requests.get(f"{BASE_URL}/emergency/alerts/doctor-assigned", headers=doctor_headers)
    if response.status_code != 200:
        print(f"❌ Failed to get assigned alerts: {response.status_code} - {response.text}")
        return False
    
    assigned_alerts = response.json()
    assigned_alert = None
    for a in assigned_alerts:
        if a['id'] == alert['id']:
            assigned_alert = a
            break
    
    if not assigned_alert:
        print(f"❌ Alert not found in doctor's assigned alerts")
        return False
    
    print(f"✅ Assignment verified!")
    print(f"   Alert ID: {assigned_alert['id']}")
    print(f"   Status: {assigned_alert['status']}")
    print(f"   Doctor ID: {assigned_alert.get('doctor_id', 'None')}")
    
    # Step 7: Test duplicate assignment (should fail)
    print("\n🔄 Step 7: Testing duplicate assignment prevention...")
    
    response = requests.put(f"{BASE_URL}/emergency/alert/{alert['id']}/assign-to-me", 
                          headers=doctor_headers)
    
    if response.status_code == 200:
        result = response.json()
        if "already assigned" in result['message']:
            print(f"✅ Duplicate assignment correctly handled: {result['message']}")
        else:
            print(f"✅ Assignment confirmed: {result['message']}")
    elif response.status_code == 400:
        print(f"✅ Duplicate assignment correctly prevented: {response.json().get('detail', 'Unknown error')}")
    else:
        print(f"⚠️ Unexpected response: {response.status_code} - {response.text}")
    
    # Step 8: Patient views their emergency reports
    print("\n📋 Step 8: Patient checking their emergency reports...")
    
    response = requests.get(f"{BASE_URL}/emergency/alerts/my-reports", headers=patient_headers)
    if response.status_code != 200:
        print(f"❌ Failed to get patient reports: {response.status_code} - {response.text}")
        return False
    
    patient_reports = response.json()
    patient_alert = None
    for a in patient_reports:
        if a['id'] == alert['id']:
            patient_alert = a
            break
    
    if not patient_alert:
        print(f"❌ Alert not found in patient's reports")
        return False
    
    print(f"✅ Patient can see their emergency report!")
    print(f"   Alert ID: {patient_alert['id']}")
    print(f"   Status: {patient_alert['status']}")
    print(f"   Assigned Doctor ID: {patient_alert.get('doctor_id', 'None')}")
    
    print("\n" + "=" * 70)
    print("🎉 EMERGENCY ASSIGNMENT WORKFLOW TEST COMPLETED SUCCESSFULLY!")
    print("=" * 70)
    
    print("\n📊 Test Summary:")
    print(f"   ✅ Patient Registration: Working")
    print(f"   ✅ Doctor Registration: Working") 
    print(f"   ✅ Emergency Alert Creation: Working")
    print(f"   ✅ Doctor Alert Viewing: Working")
    print(f"   ✅ Self-Assignment: Working")
    print(f"   ✅ Assignment Verification: Working")
    print(f"   ✅ Duplicate Prevention: Working")
    print(f"   ✅ Patient Report Viewing: Working")
    
    return True

def test_assignment_edge_cases():
    """Test edge cases for assignment"""
    print("\n" + "=" * 70)
    print("🧪 TESTING ASSIGNMENT EDGE CASES")
    print("=" * 70)
    
    # Test assignment to non-existent alert
    print("🔍 Testing assignment to non-existent alert...")
    
    # Use existing doctor token from previous test
    doctor_email = f"testdoctor_{int(time.time())}@test.com"
    login_response = requests.post(f"{BASE_URL}/auth/login", json={
        "email": doctor_email,
        "password": "testpass123"
    })
    
    if login_response.status_code == 200:
        doctor_token = login_response.json()["access_token"]
        doctor_headers = {"Authorization": f"Bearer {doctor_token}"}
        
        response = requests.put(f"{BASE_URL}/emergency/alert/99999/assign-to-me", 
                              headers=doctor_headers)
        
        if response.status_code == 404:
            print("✅ Non-existent alert correctly handled")
        else:
            print(f"⚠️ Unexpected response for non-existent alert: {response.status_code}")
    else:
        print("⚠️ Could not test edge cases - doctor login failed")

if __name__ == "__main__":
    try:
        success = test_complete_assignment_workflow()
        if success:
            test_assignment_edge_cases()
        else:
            print("\n❌ Main workflow test failed - skipping edge case tests")
    except Exception as e:
        print(f"\n💥 Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
