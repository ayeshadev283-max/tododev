import requests
import json

# Test login directly since user already exists
login_url = "http://127.0.0.1:8001/api/auth/login"
login_data = {
    "email": "test@example.com",
    "password": "testpassword123"
}

print("Testing login...")
try:
    response = requests.post(login_url, json=login_data)
    print(f"Login Response Status: {response.status_code}")
    print(f"Login Response Body: {response.text}")

    if response.status_code == 200:
        response_data = response.json()
        print("\nLogin successful!")
        print(f"User ID: {response_data.get('user_id')}")
        print(f"Email: {response_data.get('email')}")
        print(f"Token received: {'Yes' if response_data.get('token') else 'No'}")
    else:
        print("\nLogin failed!")

except Exception as e:
    print(f"Error making request: {e}")

# Also test with a new user
print("\n" + "="*50)
print("Testing with a new user...")

signup_url = "http://127.0.0.1:8001/api/auth/signup"
signup_data = {
    "email": "completelynewuser@example.com",
    "password": "newpassword123"
}

print("Testing signup with new user...")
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
                "email": "completelynewuser@example.com",
                "password": "newpassword123"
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

except Exception as e:
    print(f"Error making request: {e}")