#!/usr/bin/env python3
"""
Test Health Records API
Quick script to test if the health records API is working and returning data
"""

import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_health_records_api():
    print("🔍 Testing Health Records API")
    print("=" * 50)
    
    # Step 1: Test if records endpoint exists
    try:
        response = requests.get(f"{BASE_URL}/docs")
        if response.status_code == 200:
            print("✅ Backend is accessible")
        else:
            print(f"❌ Backend issue: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ Cannot connect to backend: {e}")
        return
    
    # Step 2: Try to login with mock patient
    print("\n🔐 Testing Authentication...")
    
    # Try logging in with our mock patient
    login_data = {
        "username": "priya.sharma@example.com",
        "password": "patient123"
    }
    
    try:
        login_response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
        
        if login_response.status_code == 200:
            token = login_response.json()["access_token"]
            print("✅ Successfully logged in as mock patient")
            print(f"Token: {token[:50]}...")
            
            # Step 3: Test health records endpoint
            print("\n📋 Testing Health Records Endpoint...")
            
            headers = {"Authorization": f"Bearer {token}"}
            records_response = requests.get(f"{BASE_URL}/records/my-records", headers=headers)
            
            if records_response.status_code == 200:
                data = records_response.json()
                print("✅ Health Records API is working!")
                print(f"📊 Response structure: {list(data.keys())}")
                print(f"📋 Records found: {len(data.get('records', []))}")
                print(f"📈 Total records: {data.get('total', 0)}")
                
                # Show sample record if available
                if data.get('records') and len(data['records']) > 0:
                    sample_record = data['records'][0]
                    print(f"\n📄 Sample Record:")
                    print(f"   Type: {sample_record.get('type', 'N/A')}")
                    print(f"   Date: {sample_record.get('date', 'N/A')}")
                    print(f"   Doctor: {sample_record.get('doctor_name', 'N/A')}")
                    print(f"   Summary: {sample_record.get('summary', 'N/A')[:100]}...")
                    print(f"   Symptoms: {sample_record.get('symptoms', 'N/A')[:100]}...")
                    print(f"   Diagnosis: {sample_record.get('diagnosis', 'N/A')[:100]}...")
                else:
                    print("⚠️ No records found in response")
                    
            else:
                print(f"❌ Health Records API failed: {records_response.status_code}")
                print(f"Response: {records_response.text}")
                
        else:
            print(f"❌ Login failed: {login_response.status_code}")
            print(f"Response: {login_response.text}")
            
            # Try with other mock patients
            other_patients = [
                "rajesh.kumar@example.com",
                "meera.devi@example.com",
                "suresh.patel@example.com",
                "anita.singh@example.com"
            ]
            
            print("\n🔄 Trying other mock patients...")
            for email in other_patients:
                login_data["username"] = email
                try:
                    alt_response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
                    if alt_response.status_code == 200:
                        print(f"✅ Successfully logged in as {email}")
                        token = alt_response.json()["access_token"]
                        
                        # Test records for this patient
                        headers = {"Authorization": f"Bearer {token}"}
                        records_response = requests.get(f"{BASE_URL}/records/my-records", headers=headers)
                        
                        if records_response.status_code == 200:
                            data = records_response.json()
                            print(f"📋 Records for {email}: {len(data.get('records', []))} found")
                            return  # Success, exit
                        break
                except:
                    continue
            
    except Exception as e:
        print(f"❌ Authentication error: {e}")
    
    # Step 4: Check if records exist in database (alternative approach)
    print("\n🗄️ Checking Database Status...")
    
    # Try to get doctors list (doesn't require patient auth)
    try:
        # First login as doctor to check if any records exist
        doctor_login = {
            "username": "dr.amit.verma@example.com",
            "password": "doctor123"
        }
        
        doctor_response = requests.post(f"{BASE_URL}/auth/login", data=doctor_login)
        if doctor_response.status_code == 200:
            doctor_token = doctor_response.json()["access_token"]
            print("✅ Successfully logged in as mock doctor")
            
            # Check if doctor can see any records they created
            headers = {"Authorization": f"Bearer {doctor_token}"}
            doctor_records = requests.get(f"{BASE_URL}/records/my-records", headers=headers)
            
            if doctor_records.status_code == 200:
                data = doctor_records.json()
                print(f"📋 Doctor's records: {len(data.get('records', []))} found")
                
                if len(data.get('records', [])) > 0:
                    print("✅ Records exist in database!")
                    sample = data['records'][0]
                    print(f"   Sample: {sample.get('diagnosis', 'N/A')}")
                else:
                    print("⚠️ No records found - mock data might not have been created")
            else:
                print(f"❌ Doctor records API failed: {doctor_records.status_code}")
        else:
            print(f"❌ Doctor login failed: {doctor_response.status_code}")
            
    except Exception as e:
        print(f"❌ Doctor test error: {e}")

if __name__ == "__main__":
    test_health_records_api()
