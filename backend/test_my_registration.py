import requests
import json
from datetime import datetime

def test_my_registration():
    """
    Test registration with your actual data
    INSTRUCTIONS: Replace the data below with your actual information
    """
    
    BASE_URL = "http://localhost:8000"
    
    print("=== TESTING YOUR REGISTRATION DATA ===")
    print(f"Time: {datetime.now()}")
    print("="*50)
    
    # REPLACE THIS DATA WITH YOUR ACTUAL INFORMATION
    my_data = {
        "user": {
            "name": "Your Full Name Here",           # Replace with your actual name
            "email": "your.email@example.com",      # Replace with your actual email
            "password": "your_password_here",       # Replace with your desired password
            "role": "patient",                      # Change to "doctor" if registering as doctor
            "phone": "+91-9876543210"              # Replace with your actual phone number
        },
        # Patient-specific fields (only needed if role is "patient")
        "age": 25,                                 # Replace with your actual age
        "gender": "male",                          # Replace with "male", "female", or "other"
        "village": "Your Village Name",            # Replace with your village/city
        "blood_group": "O+",                       # Replace with your blood group (optional)
        "medical_history": "",                     # Add any medical history (optional)
        "emergency_contact": "+91-9876543210",     # Emergency contact number
        "allergies": ""                            # Any allergies (optional)
    }
    
    # Doctor-specific data (only needed if role is "doctor")
    doctor_data = {
        "user": {
            "name": "Dr. Your Name",               # Replace with your actual name
            "email": "doctor.email@example.com",   # Replace with your actual email
            "password": "your_password_here",      # Replace with your desired password
            "role": "doctor",
            "phone": "+91-9876543210"             # Replace with your actual phone number
        },
        "specialization": "General Medicine",      # Replace with your specialization
        "license_number": "DOC123456",            # Replace with your license number
        "location": "Your Hospital/Clinic",       # Replace with your location
        "experience_years": 5                     # Replace with your experience in years
    }
    
    # Choose which data to use based on role
    if my_data["user"]["role"] == "patient":
        test_data = my_data
        endpoint = "/auth/register/patient"
        print("Testing PATIENT registration...")
    else:
        test_data = doctor_data
        endpoint = "/auth/register/doctor"
        print("Testing DOCTOR registration...")
    
    print(f"Endpoint: {BASE_URL}{endpoint}")
    print("Data being sent:")
    print(json.dumps(test_data, indent=2))
    print("-" * 50)
    
    try:
        # Test the registration
        response = requests.post(f"{BASE_URL}{endpoint}", json=test_data)
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ SUCCESS! Registration completed successfully!")
            print(f"User ID: {result['user']['id']}")
            print(f"User Name: {result['user']['name']}")
            print(f"User Email: {result['user']['email']}")
            print(f"User Role: {result['user']['role']}")
            print(f"Access Token: {result['access_token'][:50]}...")
            
        elif response.status_code == 400:
            error_detail = response.json().get('detail', 'Unknown error')
            print(f"❌ BAD REQUEST: {error_detail}")
            
            if "Email already registered" in error_detail:
                print("\n💡 SOLUTION: This email is already registered.")
                print("   Try using a different email address or login instead.")
                
        elif response.status_code == 422:
            print("❌ VALIDATION ERROR: There's an issue with your data format")
            try:
                validation_errors = response.json().get('detail', [])
                if isinstance(validation_errors, list):
                    print("\nSpecific validation errors:")
                    for error in validation_errors:
                        if isinstance(error, dict):
                            field_path = " -> ".join(str(x) for x in error.get('loc', ['unknown']))
                            msg = error.get('msg', 'Validation error')
                            input_value = error.get('input', 'N/A')
                            print(f"   Field '{field_path}': {msg}")
                            print(f"   Your input: '{input_value}'")
                            
                            # Provide specific solutions
                            if 'email' in field_path.lower():
                                print("   💡 Solution: Make sure email format is correct (e.g., user@domain.com)")
                            elif 'password' in field_path.lower():
                                print("   💡 Solution: Password should be at least 6 characters")
                            elif 'phone' in field_path.lower():
                                print("   💡 Solution: Use format like +91-9876543210")
                            elif 'age' in field_path.lower():
                                print("   💡 Solution: Age should be a positive number")
                            print()
                else:
                    print(f"Validation error: {validation_errors}")
            except Exception as e:
                print(f"Could not parse validation errors: {e}")
                print(f"Raw response: {response.text}")
                
        else:
            print(f"❌ UNEXPECTED ERROR: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ CONNECTION ERROR: Cannot connect to the backend server")
        print("\n💡 SOLUTIONS:")
        print("1. Make sure the backend server is running:")
        print("   cd c:\\Users\\anaay\\OneDrive\\Desktop\\sihs\\medicaree\\backend")
        print("   python -m uvicorn main:app --reload --port 8000")
        print("2. Check if the server is accessible at http://localhost:8000")
        
    except Exception as e:
        print(f"❌ UNEXPECTED ERROR: {e}")
    
    print("\n" + "="*50)
    print("NEXT STEPS:")
    print("="*50)
    print("1. If successful: You can now login with your credentials")
    print("2. If failed: Check the error messages above and fix the data")
    print("3. If connection error: Make sure both backend and frontend servers are running")
    print("4. For more help: Share the exact error message you see")

if __name__ == "__main__":
    print("IMPORTANT: Before running this script, replace the sample data")
    print("with your actual registration information in the 'my_data' dictionary.")
    print("="*60)
    
    # Uncomment the line below after updating your data
    test_my_registration()
