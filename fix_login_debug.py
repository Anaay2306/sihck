#!/usr/bin/env python3
"""
Fix Login Debug - Test different login methods
"""

import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_login_methods():
    print("🔐 Testing Different Login Methods")
    print("=" * 50)
    
    # Test different login formats
    test_accounts = [
        ("priya.sharma@example.com", "patient123"),
        ("dr.amit.verma@example.com", "doctor123"),
        ("test@patient.com", "test123")  # From our earlier test
    ]
    
    for email, password in test_accounts:
        print(f"\n🧪 Testing: {email}")
        
        # Method 1: Form data (most common for FastAPI)
        try:
            login_data = {
                "username": email,
                "password": password
            }
            response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
            print(f"  Form data method: {response.status_code}")
            
            if response.status_code == 200:
                token = response.json()["access_token"]
                print(f"  ✅ SUCCESS! Token: {token[:30]}...")
                
                # Test health records with this token
                headers = {"Authorization": f"Bearer {token}"}
                records_response = requests.get(f"{BASE_URL}/records/my-records", headers=headers)
                print(f"  Records API: {records_response.status_code}")
                
                if records_response.status_code == 200:
                    data = records_response.json()
                    print(f"  📋 Records found: {len(data.get('records', []))}")
                    if len(data.get('records', [])) > 0:
                        print("  🎉 HEALTH RECORDS FOUND!")
                        sample = data['records'][0]
                        print(f"     Type: {sample.get('type')}")
                        print(f"     Doctor: {sample.get('doctor_name')}")
                        print(f"     Summary: {sample.get('summary', '')[:80]}...")
                        return True  # Success!
                else:
                    print(f"  ❌ Records API failed: {records_response.text[:100]}")
            else:
                print(f"  ❌ Login failed: {response.text[:100]}")
                
        except Exception as e:
            print(f"  ❌ Error: {e}")
    
    return False

def create_test_data_manually():
    """Create test data manually if mock creation failed"""
    print("\n🛠️ Creating Test Data Manually")
    print("=" * 40)
    
    # Step 1: Register a test patient
    patient_data = {
        "user": {
            "name": "Test Patient",
            "email": "testpatient@example.com",
            "password": "testpass123",
            "role": "patient",
            "phone": "9999999999"
        },
        "age": 30,
        "gender": "male",
        "village": "Test Village",
        "medical_history": "No significant history",
        "emergency_contact": "9999999998",
        "blood_group": "O+",
        "allergies": "None"
    }
    
    try:
        reg_response = requests.post(f"{BASE_URL}/auth/register/patient", json=patient_data)
        print(f"Patient registration: {reg_response.status_code}")
        
        if reg_response.status_code == 200:
            print("✅ Test patient created")
            
            # Step 2: Register a test doctor
            doctor_data = {
                "user": {
                    "name": "Dr. Test",
                    "email": "testdoctor@example.com",
                    "password": "testpass123",
                    "role": "doctor",
                    "phone": "9999999997"
                },
                "specialization": "General Medicine",
                "license_number": "TEST123",
                "location": "Test Hospital",
                "experience_years": 5
            }
            
            doc_response = requests.post(f"{BASE_URL}/auth/register/doctor", json=doctor_data)
            print(f"Doctor registration: {doc_response.status_code}")
            
            if doc_response.status_code == 200:
                print("✅ Test doctor created")
                
                # Step 3: Login as doctor and create a health record
                login_data = {
                    "username": "testdoctor@example.com",
                    "password": "testpass123"
                }
                
                doc_login = requests.post(f"{BASE_URL}/auth/login", data=login_data)
                if doc_login.status_code == 200:
                    doc_token = doc_login.json()["access_token"]
                    print("✅ Doctor logged in")
                    
                    # Get patient and doctor IDs
                    headers = {"Authorization": f"Bearer {doc_token}"}
                    
                    # Get patients list
                    patients_resp = requests.get(f"{BASE_URL}/patients/", headers=headers)
                    doctors_resp = requests.get(f"{BASE_URL}/doctors/", headers=headers)
                    
                    if patients_resp.status_code == 200 and doctors_resp.status_code == 200:
                        patients = patients_resp.json()
                        doctors = doctors_resp.json()
                        
                        # Find our test patient and doctor
                        test_patient = None
                        test_doctor = None
                        
                        for p in patients:
                            if p.get("user", {}).get("email") == "testpatient@example.com":
                                test_patient = p
                                break
                        
                        for d in doctors:
                            if d.get("user", {}).get("email") == "testdoctor@example.com":
                                test_doctor = d
                                break
                        
                        if test_patient and test_doctor:
                            print(f"✅ Found patient ID: {test_patient['id']}")
                            print(f"✅ Found doctor ID: {test_doctor['id']}")
                            
                            # Create a health record
                            record_data = {
                                "patient_id": test_patient["id"],
                                "doctor_id": test_doctor["id"],
                                "symptoms": "High fever, headache, body aches for 3 days",
                                "diagnosis": "Viral fever",
                                "prescriptions": "Paracetamol 500mg twice daily, rest for 3 days",
                                "notes": "Patient advised to drink plenty of fluids and rest",
                                "is_emergency": False
                            }
                            
                            record_resp = requests.post(f"{BASE_URL}/records/", json=record_data, headers=headers)
                            print(f"Record creation: {record_resp.status_code}")
                            
                            if record_resp.status_code == 200:
                                print("✅ Test health record created!")
                                
                                # Now test login as patient and get records
                                patient_login = {
                                    "username": "testpatient@example.com",
                                    "password": "testpass123"
                                }
                                
                                patient_login_resp = requests.post(f"{BASE_URL}/auth/login", data=patient_login)
                                if patient_login_resp.status_code == 200:
                                    patient_token = patient_login_resp.json()["access_token"]
                                    print("✅ Patient logged in")
                                    
                                    # Get health records
                                    patient_headers = {"Authorization": f"Bearer {patient_token}"}
                                    records_resp = requests.get(f"{BASE_URL}/records/my-records", headers=patient_headers)
                                    
                                    if records_resp.status_code == 200:
                                        data = records_resp.json()
                                        print(f"🎉 SUCCESS! Found {len(data.get('records', []))} health records!")
                                        
                                        if len(data.get('records', [])) > 0:
                                            record = data['records'][0]
                                            print(f"   Doctor: {record.get('doctor_name')}")
                                            print(f"   Diagnosis: {record.get('diagnosis')}")
                                            print(f"   Symptoms: {record.get('symptoms')}")
                                            
                                            print("\n🎯 SOLUTION FOUND!")
                                            print("Use these credentials in your frontend:")
                                            print("Email: testpatient@example.com")
                                            print("Password: testpass123")
                                            return True
                                    else:
                                        print(f"❌ Records fetch failed: {records_resp.text}")
                                else:
                                    print(f"❌ Patient login failed: {patient_login_resp.text}")
                            else:
                                print(f"❌ Record creation failed: {record_resp.text}")
                        else:
                            print("❌ Could not find test patient or doctor")
                    else:
                        print("❌ Could not get patients/doctors list")
                else:
                    print(f"❌ Doctor login failed: {doc_login.text}")
            else:
                print(f"❌ Doctor registration failed: {doc_response.text}")
        else:
            print(f"❌ Patient registration failed: {reg_response.text}")
            
    except Exception as e:
        print(f"❌ Manual creation error: {e}")
    
    return False

if __name__ == "__main__":
    # First try existing accounts
    if not test_login_methods():
        print("\n🔄 Existing accounts failed, creating new test data...")
        create_test_data_manually()
