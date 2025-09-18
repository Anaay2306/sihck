import requests
import json

def test_admin_dashboard():
    """Test the admin dashboard endpoint"""
    
    # First, login as admin to get token
    login_url = "http://localhost:8000/auth/login"
    login_data = {
        "email": "admin@ruralhealth.gov.in",
        "password": "admin123"
    }
    
    try:
        print("Logging in as admin...")
        login_response = requests.post(login_url, json=login_data)
        
        if login_response.status_code == 200:
            token_data = login_response.json()
            access_token = token_data["access_token"]
            print("✓ Admin login successful")
            
            # Test dashboard stats endpoint
            dashboard_url = "http://localhost:8000/admin/dashboard/stats"
            headers = {
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json"
            }
            
            print("Fetching dashboard stats...")
            dashboard_response = requests.get(dashboard_url, headers=headers)
            
            if dashboard_response.status_code == 200:
                stats = dashboard_response.json()
                print("✓ Dashboard stats fetched successfully!")
                print("\n" + "="*50)
                print("REAL-TIME DASHBOARD STATISTICS")
                print("="*50)
                print(f"Total Patients: {stats['totalPatients']}")
                print(f"Active Doctors: {stats['totalDoctors']}")
                print(f"Active Consultations: {stats['activeConsultations']}")
                print(f"Emergency Cases: {stats['emergencyCases']}")
                print(f"Waiting Queue: {stats['waitingQueue']}")
                print(f"Last Updated: {stats['lastUpdated']}")
                
                if stats['recentActivities']:
                    print(f"\nRecent Activities ({len(stats['recentActivities'])}):")
                    for activity in stats['recentActivities']:
                        print(f"• {activity['message']} ({activity['priority']})")
                
                print("\n" + "="*50)
                return True
            else:
                print(f"✗ Dashboard request failed: {dashboard_response.status_code}")
                print(f"Error: {dashboard_response.text}")
                return False
        else:
            print(f"✗ Login failed: {login_response.status_code}")
            print(f"Error: {login_response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("✗ Connection error - make sure the backend server is running on port 8000")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

if __name__ == "__main__":
    test_admin_dashboard()
