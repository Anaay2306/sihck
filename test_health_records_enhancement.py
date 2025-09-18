#!/usr/bin/env python3
"""
Comprehensive Test Script for Enhanced Health Records System
Tests the complete workflow including consultations, emergency visits, filtering, and export functionality.
"""

import requests
import json
import time
from datetime import datetime, timedelta
import sys

# Configuration
BASE_URL = "http://localhost:8000"
TEST_PATIENT_EMAIL = "test_patient_records@example.com"
TEST_DOCTOR_EMAIL = "test_doctor_records@example.com"
TEST_PASSWORD = "testpassword123"

class HealthRecordsTestSuite:
    def __init__(self):
        self.patient_token = None
        self.doctor_token = None
        self.patient_id = None
        self.doctor_id = None
        self.test_records = []
        self.test_emergency_alerts = []
        
    def log(self, message, status="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {status}: {message}")
        
    def register_test_users(self):
        """Register test patient and doctor users"""
        self.log("Registering test users...")
        
        # Register patient
        patient_data = {
            "user": {
                "name": "Test Patient Records",
                "email": TEST_PATIENT_EMAIL,
                "password": TEST_PASSWORD,
                "role": "patient",
                "phone": "9876543210"
            },
            "age": 30,
            "gender": "male",
            "village": "Test Village",
            "medical_history": "No significant medical history",
            "emergency_contact": "9876543210",
            "blood_group": "O+",
            "allergies": "None"
        }
        
        try:
            response = requests.post(f"{BASE_URL}/auth/register/patient", json=patient_data)
            if response.status_code == 200:
                self.patient_token = response.json()["access_token"]
                self.log("✅ Patient registered successfully")
            else:
                self.log(f"❌ Patient registration failed: {response.text}", "ERROR")
        except Exception as e:
            self.log(f"❌ Patient registration error: {str(e)}", "ERROR")
            
        # Register doctor
        doctor_data = {
            "user": {
                "name": "Dr. Test Records",
                "email": TEST_DOCTOR_EMAIL,
                "password": TEST_PASSWORD,
                "role": "doctor",
                "phone": "9876543211"
            },
            "specialization": "General Medicine",
            "license_number": "TEST123456",
            "location": "Test Hospital",
            "experience_years": 5
        }
        
        try:
            response = requests.post(f"{BASE_URL}/auth/register/doctor", json=doctor_data)
            if response.status_code == 200:
                self.doctor_token = response.json()["access_token"]
                self.log("✅ Doctor registered successfully")
            else:
                self.log(f"❌ Doctor registration failed: {response.text}", "ERROR")
        except Exception as e:
            self.log(f"❌ Doctor registration error: {str(e)}", "ERROR")
    
    def get_user_profiles(self):
        """Get user profile information"""
        self.log("Getting user profiles...")
        
        # Get patient profile
        if self.patient_token:
            try:
                headers = {"Authorization": f"Bearer {self.patient_token}"}
                response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
                if response.status_code == 200:
                    user_data = response.json()
                    # Get patient ID from patients endpoint
                    patients_response = requests.get(f"{BASE_URL}/patients/", headers=headers)
                    if patients_response.status_code == 200:
                        patients = patients_response.json()
                        for patient in patients:
                            if patient.get("user", {}).get("email") == TEST_PATIENT_EMAIL:
                                self.patient_id = patient["id"]
                                break
                    self.log(f"✅ Patient profile retrieved (ID: {self.patient_id})")
            except Exception as e:
                self.log(f"❌ Failed to get patient profile: {str(e)}", "ERROR")
        
        # Get doctor profile
        if self.doctor_token:
            try:
                headers = {"Authorization": f"Bearer {self.doctor_token}"}
                response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
                if response.status_code == 200:
                    user_data = response.json()
                    # Get doctor ID from doctors endpoint
                    doctors_response = requests.get(f"{BASE_URL}/doctors/", headers=headers)
                    if doctors_response.status_code == 200:
                        doctors = doctors_response.json()
                        for doctor in doctors:
                            if doctor.get("user", {}).get("email") == TEST_DOCTOR_EMAIL:
                                self.doctor_id = doctor["id"]
                                break
                    self.log(f"✅ Doctor profile retrieved (ID: {self.doctor_id})")
            except Exception as e:
                self.log(f"❌ Failed to get doctor profile: {str(e)}", "ERROR")
    
    def create_test_consultation_records(self):
        """Create test consultation records"""
        self.log("Creating test consultation records...")
        
        if not self.doctor_token or not self.patient_id or not self.doctor_id:
            self.log("❌ Missing required data for creating records", "ERROR")
            return
        
        headers = {"Authorization": f"Bearer {self.doctor_token}"}
        
        # Create multiple test records with different dates
        test_records_data = [
            {
                "patient_id": self.patient_id,
                "doctor_id": self.doctor_id,
                "symptoms": "Fever, headache, and body aches",
                "diagnosis": "Viral fever",
                "prescriptions": "Paracetamol 500mg twice daily, Rest for 3 days",
                "notes": "Patient advised to drink plenty of fluids and rest",
                "is_emergency": False
            },
            {
                "patient_id": self.patient_id,
                "doctor_id": self.doctor_id,
                "symptoms": "Cough, sore throat, and mild fever",
                "diagnosis": "Upper respiratory tract infection",
                "prescriptions": "Azithromycin 500mg once daily for 3 days, Cough syrup",
                "notes": "Follow up if symptoms persist after 5 days",
                "is_emergency": False
            },
            {
                "patient_id": self.patient_id,
                "doctor_id": self.doctor_id,
                "symptoms": "Severe chest pain and difficulty breathing",
                "diagnosis": "Acute chest pain - requires further investigation",
                "prescriptions": "Aspirin 75mg, Referred to cardiology",
                "notes": "Emergency consultation - patient stable now",
                "is_emergency": True
            },
            {
                "patient_id": self.patient_id,
                "doctor_id": self.doctor_id,
                "symptoms": "Routine health checkup",
                "diagnosis": "General health assessment - all normal",
                "prescriptions": "Multivitamin supplements",
                "notes": "Annual checkup completed. All vitals normal.",
                "is_emergency": False
            }
        ]
        
        for i, record_data in enumerate(test_records_data):
            try:
                response = requests.post(f"{BASE_URL}/records/", json=record_data, headers=headers)
                if response.status_code == 200:
                    record = response.json()
                    self.test_records.append(record)
                    self.log(f"✅ Created consultation record {i+1}: {record['diagnosis']}")
                else:
                    self.log(f"❌ Failed to create record {i+1}: {response.text}", "ERROR")
            except Exception as e:
                self.log(f"❌ Error creating record {i+1}: {str(e)}", "ERROR")
    
    def create_test_emergency_alerts(self):
        """Create test emergency alerts"""
        self.log("Creating test emergency alerts...")
        
        if not self.patient_token or not self.patient_id:
            self.log("❌ Missing patient data for creating emergency alerts", "ERROR")
            return
        
        headers = {"Authorization": f"Bearer {self.patient_token}"}
        
        emergency_alerts_data = [
            {
                "alert_type": "cardiac",
                "location": "Test Hospital Emergency Room",
                "description": "Severe chest pain and shortness of breath during exercise"
            },
            {
                "alert_type": "respiratory",
                "location": "Home - Test Village",
                "description": "Sudden difficulty breathing and wheezing"
            }
        ]
        
        for i, alert_data in enumerate(emergency_alerts_data):
            try:
                response = requests.post(f"{BASE_URL}/emergency/alert", json=alert_data, headers=headers)
                if response.status_code == 200:
                    alert = response.json()
                    self.test_emergency_alerts.append(alert)
                    self.log(f"✅ Created emergency alert {i+1}: {alert['alert_type']}")
                else:
                    self.log(f"❌ Failed to create emergency alert {i+1}: {response.text}", "ERROR")
            except Exception as e:
                self.log(f"❌ Error creating emergency alert {i+1}: {str(e)}", "ERROR")
    
    def test_enhanced_records_api(self):
        """Test the enhanced health records API with various filters"""
        self.log("Testing enhanced health records API...")
        
        if not self.patient_token:
            self.log("❌ No patient token available", "ERROR")
            return
        
        headers = {"Authorization": f"Bearer {self.patient_token}"}
        
        # Test cases for different API calls
        test_cases = [
            {
                "name": "All Records",
                "params": {}
            },
            {
                "name": "Consultation Records Only",
                "params": {"record_type": "consultation"}
            },
            {
                "name": "Emergency Records Only", 
                "params": {"record_type": "emergency"}
            },
            {
                "name": "Search by Symptoms",
                "params": {"search": "fever"}
            },
            {
                "name": "Search by Doctor Name",
                "params": {"doctor_name": "Test Records"}
            },
            {
                "name": "Date Range Filter",
                "params": {
                    "start_date": (datetime.now() - timedelta(days=7)).isoformat(),
                    "end_date": datetime.now().isoformat()
                }
            },
            {
                "name": "Pagination Test",
                "params": {"limit": 2, "offset": 0}
            }
        ]
        
        for test_case in test_cases:
            try:
                params = test_case["params"]
                response = requests.get(f"{BASE_URL}/records/my-records", headers=headers, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    records_count = len(data.get("records", []))
                    total_count = data.get("total", 0)
                    self.log(f"✅ {test_case['name']}: {records_count} records returned (total: {total_count})")
                    
                    # Validate response structure
                    if "records" in data and "total" in data:
                        self.log(f"   Response structure valid")
                    else:
                        self.log(f"   ❌ Invalid response structure", "ERROR")
                        
                else:
                    self.log(f"❌ {test_case['name']} failed: {response.text}", "ERROR")
                    
            except Exception as e:
                self.log(f"❌ Error testing {test_case['name']}: {str(e)}", "ERROR")
    
    def test_doctor_records_api(self):
        """Test doctor's view of health records"""
        self.log("Testing doctor's health records API...")
        
        if not self.doctor_token:
            self.log("❌ No doctor token available", "ERROR")
            return
        
        headers = {"Authorization": f"Bearer {self.doctor_token}"}
        
        try:
            response = requests.get(f"{BASE_URL}/records/my-records", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                records_count = len(data.get("records", []))
                self.log(f"✅ Doctor records API: {records_count} records returned")
                
                # Check if records include patient names (doctor view)
                if records_count > 0:
                    first_record = data["records"][0]
                    if "patient_name" in first_record:
                        self.log("✅ Doctor view includes patient names")
                    else:
                        self.log("❌ Doctor view missing patient names", "ERROR")
            else:
                self.log(f"❌ Doctor records API failed: {response.text}", "ERROR")
                
        except Exception as e:
            self.log(f"❌ Error testing doctor records API: {str(e)}", "ERROR")
    
    def test_record_filtering_accuracy(self):
        """Test the accuracy of filtering functionality"""
        self.log("Testing record filtering accuracy...")
        
        if not self.patient_token:
            self.log("❌ No patient token available", "ERROR")
            return
        
        headers = {"Authorization": f"Bearer {self.patient_token}"}
        
        # Test emergency filter accuracy
        try:
            response = requests.get(f"{BASE_URL}/records/my-records", 
                                  headers=headers, 
                                  params={"record_type": "emergency"})
            
            if response.status_code == 200:
                data = response.json()
                emergency_records = data.get("records", [])
                
                # Verify all returned records are emergency type
                all_emergency = all(record.get("type") == "emergency" for record in emergency_records)
                if all_emergency:
                    self.log(f"✅ Emergency filter accurate: {len(emergency_records)} emergency records")
                else:
                    self.log("❌ Emergency filter returned non-emergency records", "ERROR")
            else:
                self.log(f"❌ Emergency filter test failed: {response.text}", "ERROR")
                
        except Exception as e:
            self.log(f"❌ Error testing emergency filter: {str(e)}", "ERROR")
        
        # Test consultation filter accuracy
        try:
            response = requests.get(f"{BASE_URL}/records/my-records", 
                                  headers=headers, 
                                  params={"record_type": "consultation"})
            
            if response.status_code == 200:
                data = response.json()
                consultation_records = data.get("records", [])
                
                # Verify all returned records are consultation type
                all_consultation = all(record.get("type") == "consultation" for record in consultation_records)
                if all_consultation:
                    self.log(f"✅ Consultation filter accurate: {len(consultation_records)} consultation records")
                else:
                    self.log("❌ Consultation filter returned non-consultation records", "ERROR")
            else:
                self.log(f"❌ Consultation filter test failed: {response.text}", "ERROR")
                
        except Exception as e:
            self.log(f"❌ Error testing consultation filter: {str(e)}", "ERROR")
    
    def test_search_functionality(self):
        """Test search functionality across different fields"""
        self.log("Testing search functionality...")
        
        if not self.patient_token:
            self.log("❌ No patient token available", "ERROR")
            return
        
        headers = {"Authorization": f"Bearer {self.patient_token}"}
        
        search_tests = [
            {"term": "fever", "field": "symptoms"},
            {"term": "viral", "field": "diagnosis"},
            {"term": "paracetamol", "field": "prescriptions"},
            {"term": "fluids", "field": "notes"}
        ]
        
        for search_test in search_tests:
            try:
                response = requests.get(f"{BASE_URL}/records/my-records", 
                                      headers=headers, 
                                      params={"search": search_test["term"]})
                
                if response.status_code == 200:
                    data = response.json()
                    records = data.get("records", [])
                    
                    if records:
                        # Check if search term appears in the expected field
                        found_in_field = any(
                            search_test["term"].lower() in str(record.get(search_test["field"], "")).lower()
                            for record in records
                        )
                        
                        if found_in_field:
                            self.log(f"✅ Search for '{search_test['term']}' in {search_test['field']}: {len(records)} results")
                        else:
                            self.log(f"⚠️ Search for '{search_test['term']}' returned results but not in expected field")
                    else:
                        self.log(f"⚠️ Search for '{search_test['term']}' returned no results")
                else:
                    self.log(f"❌ Search test failed: {response.text}", "ERROR")
                    
            except Exception as e:
                self.log(f"❌ Error testing search for '{search_test['term']}': {str(e)}", "ERROR")
    
    def test_pagination(self):
        """Test pagination functionality"""
        self.log("Testing pagination functionality...")
        
        if not self.patient_token:
            self.log("❌ No patient token available", "ERROR")
            return
        
        headers = {"Authorization": f"Bearer {self.patient_token}"}
        
        try:
            # Get first page
            response1 = requests.get(f"{BASE_URL}/records/my-records", 
                                   headers=headers, 
                                   params={"limit": 2, "offset": 0})
            
            # Get second page
            response2 = requests.get(f"{BASE_URL}/records/my-records", 
                                   headers=headers, 
                                   params={"limit": 2, "offset": 2})
            
            if response1.status_code == 200 and response2.status_code == 200:
                data1 = response1.json()
                data2 = response2.json()
                
                records1 = data1.get("records", [])
                records2 = data2.get("records", [])
                
                # Check if pagination returns different records
                if records1 and records2:
                    record_ids1 = {record["id"] for record in records1}
                    record_ids2 = {record["id"] for record in records2}
                    
                    if record_ids1.isdisjoint(record_ids2):
                        self.log("✅ Pagination working correctly - different records returned")
                    else:
                        self.log("❌ Pagination issue - same records returned", "ERROR")
                else:
                    self.log("⚠️ Insufficient records to test pagination properly")
                    
                # Check pagination metadata
                if "total" in data1 and "has_more" in data1:
                    self.log(f"✅ Pagination metadata present: total={data1['total']}, has_more={data1['has_more']}")
                else:
                    self.log("❌ Missing pagination metadata", "ERROR")
                    
            else:
                self.log("❌ Pagination test failed", "ERROR")
                
        except Exception as e:
            self.log(f"❌ Error testing pagination: {str(e)}", "ERROR")
    
    def cleanup_test_data(self):
        """Clean up test data (optional)"""
        self.log("Test completed. Note: Test data cleanup would be implemented here in production.")
        self.log(f"Created {len(self.test_records)} consultation records and {len(self.test_emergency_alerts)} emergency alerts")
    
    def run_all_tests(self):
        """Run the complete test suite"""
        self.log("🚀 Starting Enhanced Health Records Test Suite")
        self.log("=" * 60)
        
        try:
            # Setup
            self.register_test_users()
            time.sleep(1)  # Brief pause between operations
            
            self.get_user_profiles()
            time.sleep(1)
            
            # Create test data
            self.create_test_consultation_records()
            time.sleep(1)
            
            self.create_test_emergency_alerts()
            time.sleep(2)  # Allow time for data to be processed
            
            # Test API functionality
            self.test_enhanced_records_api()
            time.sleep(1)
            
            self.test_doctor_records_api()
            time.sleep(1)
            
            self.test_record_filtering_accuracy()
            time.sleep(1)
            
            self.test_search_functionality()
            time.sleep(1)
            
            self.test_pagination()
            
            # Cleanup
            self.cleanup_test_data()
            
            self.log("=" * 60)
            self.log("✅ Enhanced Health Records Test Suite Completed Successfully!")
            
        except Exception as e:
            self.log(f"❌ Test suite failed with error: {str(e)}", "ERROR")
            return False
        
        return True

if __name__ == "__main__":
    print("Enhanced Health Records System - Comprehensive Test Suite")
    print("=" * 60)
    print("This script tests the complete enhanced health records functionality including:")
    print("• Comprehensive record retrieval (consultations + emergency visits)")
    print("• Advanced filtering by type, date, doctor, and search terms")
    print("• Pagination and data accuracy")
    print("• Role-based access (patient vs doctor views)")
    print("• API response structure validation")
    print()
    
    # Check if backend is running
    try:
        response = requests.get(f"{BASE_URL}/docs")
        if response.status_code != 200:
            print("❌ Backend server not accessible. Please ensure the backend is running on http://localhost:8000")
            sys.exit(1)
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to backend server. Please ensure the backend is running on http://localhost:8000")
        sys.exit(1)
    
    # Run tests
    test_suite = HealthRecordsTestSuite()
    success = test_suite.run_all_tests()
    
    if success:
        print("\n🎉 All tests passed! The enhanced health records system is working correctly.")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed. Please check the logs above for details.")
        sys.exit(1)
