import requests
import json

# Test signup with a completely new user
signup_url = "http://127.0.0.1:8001/api/auth/signup"
signup_data = {
    "email": "brandnewuser@example.com",
    "password": "securepassword123"
}

print("Testing signup with brand new user...")
try:
    response = requests.post(signup_url, json=signup_data)
    print(f"Signup Response Status: {response.status_code}")
    print(f"Signup Response Body: {response.text}")
    
    if response.status_code == 200 or response.status_code == 201:
        response_data = response.json()
        token = response_data.get('token')
        
        # Test login with the new user
        if token:
            print("\nNew user signup successful! Testing login...")
            login_url = "http://127.0.0.1:8001/api/auth/login"
            new_login_data = {
                "email": "brandnewuser@example.com",
                "password": "securepassword123"
            }
            
            login_response = requests.post(login_url, json=new_login_data)
            print(f"New User Login Response Status: {login_response.status_code}")
            print(f"New User Login Response Body: {login_response.text}")
            
            if login_response.status_code == 200:
                login_data_resp = login_response.json()
                print("\nNew user login successful!")
                print(f"User ID: {login_data_resp.get('user_id')}")
                print(f"Email: {login_data_resp.get('email')}")
                print(f"Token received: {'Yes' if login_data_resp.get('token') else 'No'}")
    else:
        print("\nSignup failed!")
                
except Exception as e:
    print(f"Error making request: {e}")
    import traceback
    traceback.print_exc()

# Also test login with a wrong password to confirm the server is working
print("\n" + "="*50)
print("Testing login with wrong credentials to confirm server is working...")

login_url = "http://127.0.0.1:8001/api/auth/login"
login_data = {
    "email": "brandnewuser@example.com",
    "password": "wrongpassword"
}

try:
    response = requests.post(login_url, json=login_data)
    print(f"Login Response Status: {response.status_code}")
    print(f"Login Response Body: {response.text}")
except Exception as e:
    print(f"Error making request: {e}")