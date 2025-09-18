#!/usr/bin/env python3
"""
Test script for Emergency Alert Workflow
Tests the complete emergency alert creation and management flow
"""

import requests
import json
import time
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8000"
PATIENT_EMAIL = "patient@test.com"
PATIENT_PASSWORD = "testpass123"
DOCTOR_EMAIL = "doctor@test.com"
DOCTOR_PASSWORD = "testpass123"

def test_patient_login():
    """Test patient login"""
    print("🔐 Testing patient login...")
    response = requests.post(f"{BASE_URL}/auth/login", json={
        "email": PATIENT_EMAIL,
        "password": PATIENT_PASSWORD
    })
    
    if response.status_code == 200:
        token = response.json()["access_token"]
        print(f"✅ Patient login successful. Token: {token[:20]}...")
        return token
    else:
        print(f"❌ Patient login failed: {response.status_code} - {response.text}")
        return None

def test_doctor_login():
    """Test doctor login"""
    print("🔐 Testing doctor login...")
    response = requests.post(f"{BASE_URL}/auth/login", json={
        "email": DOCTOR_EMAIL,
        "password": DOCTOR_PASSWORD
    })
    
    if response.status_code == 200:
        token = response.json()["access_token"]
        print(f"✅ Doctor login successful. Token: {token[:20]}...")
        return token
    else:
        print(f"❌ Doctor login failed: {response.status_code} - {response.text}")
        return None

def test_create_emergency_alert(patient_token):
    """Test creating emergency alert"""
    print("🚨 Testing emergency alert creation...")
    
    headers = {"Authorization": f"Bearer {patient_token}"}
    alert_data = {
        "alert_type": "cardiac",
        "location": "Test Hospital, Room 101",
        "description": "Patient experiencing chest pain and difficulty breathing. Urgent medical attention required."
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
        print(f"   Location: {alert['location']}")
        return alert
    else:
        print(f"❌ Emergency alert creation failed: {response.status_code}")
        print(f"   Response: {response.text}")
        return None

def test_get_patient_reports(patient_token):
    """Test getting patient's emergency reports"""
    print("📋 Testing patient emergency reports retrieval...")
    
    headers = {"Authorization": f"Bearer {patient_token}"}
    response = requests.get(f"{BASE_URL}/emergency/alerts/my-reports", headers=headers)
    
    if response.status_code == 200:
        reports = response.json()
        print(f"✅ Retrieved {len(reports)} emergency reports for patient")
        for report in reports:
            print(f"   - Alert {report['id']}: {report['alert_type']} ({report['status']})")
        return reports
    else:
        print(f"❌ Failed to get patient reports: {response.status_code} - {response.text}")
        return []

def test_get_doctor_alerts(doctor_token):
    """Test getting all emergency alerts for doctor"""
    print("👨‍⚕️ Testing doctor emergency alerts retrieval...")
    
    headers = {"Authorization": f"Bearer {doctor_token}"}
    response = requests.get(f"{BASE_URL}/emergency/alerts", headers=headers)
    
    if response.status_code == 200:
        alerts = response.json()
        print(f"✅ Retrieved {len(alerts)} emergency alerts for doctor")
        for alert in alerts:
            patient_name = alert.get('patient_name', f"ID: {alert['patient_id']}")
            print(f"   - Alert {alert['id']}: {alert['alert_type']} - {patient_name} ({alert['status']})")
        return alerts
    else:
        print(f"❌ Failed to get doctor alerts: {response.status_code} - {response.text}")
        return []

def test_assign_alert(doctor_token, alert_id, doctor_id):
    """Test assigning emergency alert to doctor"""
    print(f"🏥 Testing alert assignment (Alert {alert_id} to Doctor {doctor_id})...")
    
    headers = {"Authorization": f"Bearer {doctor_token}"}
    response = requests.put(f"{BASE_URL}/emergency/alert/{alert_id}/assign/{doctor_id}", 
                          headers=headers)
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Alert assigned successfully: {result['message']}")
        return True
    else:
        print(f"❌ Alert assignment failed: {response.status_code} - {response.text}")
        return False

def test_resolve_alert(doctor_token, alert_id):
    """Test resolving emergency alert"""
    print(f"✅ Testing alert resolution (Alert {alert_id})...")
    
    headers = {"Authorization": f"Bearer {doctor_token}"}
    response = requests.put(f"{BASE_URL}/emergency/alert/{alert_id}/resolve", 
                          headers=headers)
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Alert resolved successfully: {result['message']}")
        return True
    else:
        print(f"❌ Alert resolution failed: {response.status_code} - {response.text}")
        return False

def main():
    """Run complete emergency workflow test"""
    print("=" * 60)
    print("🚨 EMERGENCY ALERT WORKFLOW TEST")
    print("=" * 60)
    print(f"Testing at: {datetime.now()}")
    print(f"Base URL: {BASE_URL}")
    print()
    
    # Step 1: Login as patient
    patient_token = test_patient_login()
    if not patient_token:
        print("❌ Cannot proceed without patient token")
        return
    
    print()
    
    # Step 2: Login as doctor
    doctor_token = test_doctor_login()
    if not doctor_token:
        print("❌ Cannot proceed without doctor token")
        return
    
    print()
    
    # Step 3: Create emergency alert as patient
    alert = test_create_emergency_alert(patient_token)
    if not alert:
        print("❌ Cannot proceed without creating alert")
        return
    
    print()
    
    # Step 4: Get patient's reports
    patient_reports = test_get_patient_reports(patient_token)
    
    print()
    
    # Step 5: Get all alerts as doctor
    doctor_alerts = test_get_doctor_alerts(doctor_token)
    
    print()
    
    # Step 6: Test assignment (if alert is not auto-assigned)
    if alert['status'] == 'active' and not alert.get('doctor_id'):
        # We need a doctor ID - let's assume doctor ID 1 for testing
        doctor_id = 1  # This should be dynamically obtained in real scenario
        test_assign_alert(doctor_token, alert['id'], doctor_id)
        print()
    
    # Step 7: Test resolution
    test_resolve_alert(doctor_token, alert['id'])
    
    print()
    print("=" * 60)
    print("🎉 EMERGENCY WORKFLOW TEST COMPLETED")
    print("=" * 60)

if __name__ == "__main__":
    main()
