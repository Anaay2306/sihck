import requests
import json
from datetime import datetime

def debug_user_registration():
    """Debug registration with user's specific data patterns"""
    
    BASE_URL = "http://localhost:8000"
    
    print("=== DEBUGGING USER-SPECIFIC REGISTRATION ===")
    print(f"Time: {datetime.now()}")
    print("="*50)
    
    # Test with common data validation issues
    test_cases = [
        {
            "name": "Email Format Test",
            "data": {
                "user": {
                    "name": "Test User",
                    "email": "invalid-email-format",  # Invalid email
                    "password": "password123",
                    "role": "patient",
                    "phone": "+91-9876543210"
                },
                "age": 25,
                "gender": "male",
                "village": "Test Village"
            },
            "endpoint": "/auth/register/patient",
            "expected_error": "Email validation"
        },
        {
            "name": "Password Length Test",
            "data": {
                "user": {
                    "name": "Test User",
                    "email": "test.short.password@example.com",
                    "password": "123",  # Too short
                    "role": "patient",
                    "phone": "+91-9876543210"
                },
                "age": 25,
                "gender": "male",
                "village": "Test Village"
            },
            "endpoint": "/auth/register/patient",
            "expected_error": "Password validation"
        },
        {
            "name": "Special Characters in Name",
            "data": {
                "user": {
                    "name": "Test User @#$%",  # Special characters
                    "email": "test.special.chars@example.com",
                    "password": "password123",
                    "role": "patient",
                    "phone": "+91-9876543210"
                },
                "age": 25,
                "gender": "male",
                "village": "Test Village"
            },
            "endpoint": "/auth/register/patient",
            "expected_error": "Name validation"
        },
        {
            "name": "Invalid Phone Format",
            "data": {
                "user": {
                    "name": "Test User",
                    "email": "test.phone.format@example.com",
                    "password": "password123",
                    "role": "patient",
                    "phone": "invalid-phone"  # Invalid phone
                },
                "age": 25,
                "gender": "male",
                "village": "Test Village"
            },
            "endpoint": "/auth/register/patient",
            "expected_error": "Phone validation"
        },
        {
            "name": "Negative Age Test",
            "data": {
                "user": {
                    "name": "Test User",
                    "email": "test.negative.age@example.com",
                    "password": "password123",
                    "role": "patient",
                    "phone": "+91-9876543210"
                },
                "age": -5,  # Negative age
                "gender": "male",
                "village": "Test Village"
            },
            "endpoint": "/auth/register/patient",
            "expected_error": "Age validation"
        },
        {
            "name": "Very Long Name Test",
            "data": {
                "user": {
                    "name": "A" * 500,  # Very long name
                    "email": "test.long.name@example.com",
                    "password": "password123",
                    "role": "patient",
                    "phone": "+91-9876543210"
                },
                "age": 25,
                "gender": "male",
                "village": "Test Village"
            },
            "endpoint": "/auth/register/patient",
            "expected_error": "Name length validation"
        },
        {
            "name": "Empty Required Fields",
            "data": {
                "user": {
                    "name": "",  # Empty name
                    "email": "test.empty.name@example.com",
                    "password": "password123",
                    "role": "patient",
                    "phone": "+91-9876543210"
                },
                "age": 25,
                "gender": "male",
                "village": "Test Village"
            },
            "endpoint": "/auth/register/patient",
            "expected_error": "Required field validation"
        },
        {
            "name": "Unicode Characters Test",
            "data": {
                "user": {
                    "name": "राम कुमार",  # Hindi name
                    "email": "test.unicode@example.com",
                    "password": "password123",
                    "role": "patient",
                    "phone": "+91-9876543210"
                },
                "age": 25,
                "gender": "male",
                "village": "गांव"  # Hindi village name
            },
            "endpoint": "/auth/register/patient",
            "expected_error": "Should work"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. {test_case['name']}...")
        
        try:
            response = requests.post(f"{BASE_URL}{test_case['endpoint']}", json=test_case['data'])
            
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 200:
                print(f"   ✅ Success: Registration completed")
            else:
                error_detail = response.json().get('detail', 'Unknown error')
                print(f"   ❌ Error: {error_detail}")
                
                # Show validation errors if available
                if response.status_code == 422:
                    try:
                        validation_errors = response.json().get('detail', [])
                        if isinstance(validation_errors, list):
                            for error in validation_errors:
                                if isinstance(error, dict):
                                    field = error.get('loc', ['unknown'])[-1]
                                    msg = error.get('msg', 'Validation error')
                                    print(f"      Field '{field}': {msg}")
                    except:
                        pass
                        
        except requests.exceptions.ConnectionError:
            print(f"   ❌ Connection Error: Backend server not running")
        except Exception as e:
            print(f"   ❌ Exception: {e}")
    
    print("\n" + "="*50)
    print("COMMON REGISTRATION ISSUES TO CHECK:")
    print("="*50)
    print("1. Email format: Must be valid email (user@domain.com)")
    print("2. Password: Should be at least 6 characters")
    print("3. Phone: Use format like +91-9876543210")
    print("4. Age: Must be positive number (0-150)")
    print("5. Name: Cannot be empty")
    print("6. Role: Must be 'patient', 'doctor', or 'admin'")
    print("7. Special characters: Some fields may not accept special chars")
    print("8. Field length: Very long values may be rejected")
    print("\nTo test with your specific data:")
    print("1. Replace the test data in this script with your actual data")
    print("2. Run the script to see the exact error")
    print("3. Check the validation error details")

def test_with_custom_data():
    """Template function to test with user's actual data"""
    
    print("\n" + "="*50)
    print("CUSTOM DATA TEST TEMPLATE")
    print("="*50)
    print("Replace the data below with your actual registration data:")
    
    # Template for user to modify
    custom_data = {
        "user": {
            "name": "YOUR_ACTUAL_NAME",
            "email": "your.actual.email@domain.com",
            "password": "your_actual_password",
            "role": "patient",  # or "doctor"
            "phone": "your_actual_phone"
        },
        "age": 25,  # your actual age
        "gender": "male",  # or "female"
        "village": "Your Village Name"
        # Add other fields as needed
    }
    
    print("Data template:")
    print(json.dumps(custom_data, indent=2))
    print("\nTo test:")
    print("1. Modify the custom_data dictionary above")
    print("2. Uncomment the test code below")
    print("3. Run this script")
    
    # Uncomment and modify this section to test with actual data
    """
    try:
        response = requests.post("http://localhost:8000/auth/register/patient", json=custom_data)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"Error: {e}")
    """

if __name__ == "__main__":
    debug_user_registration()
    test_with_custom_data()
