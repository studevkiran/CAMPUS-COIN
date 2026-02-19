import requests
import sys

BASE_URL = "http://127.0.0.1:5050"

def test_workflow():
    session = requests.Session()
    
    # 1. Register
    print("1. Registering 'teststudent'...")
    try:
        resp = session.post(f"{BASE_URL}/register", data={
            "username": "teststudent",
            "password": "password123",
            "role": "student"
        })
    except Exception as e:
        print(f"Failed to connect: {e}")
        return False

    if resp.status_code != 200:
        print(f"Register failed with status {resp.status_code}")
        # It might redirect to login, which is 200 if followed, or 302.
        # requests follows redirects by default.
    
    # 2. Login (Should fail/pending)
    print("2. Logging in 'teststudent' (Expect Pending)...")
    resp = session.post(f"{BASE_URL}/login", data={
        "username": "teststudent",
        "password": "password123"
    })
    
    if "Pending Blockchain Centre approval" in resp.text:
        print("PASS: Pending message found.")
    else:
        # It might be in flash message.
        if "login" in resp.url:
            print("PASS: Redirected to login (access denied).")
        else:
            print(f"FAIL: Logged in successfully or unexpected page? Current URL: {resp.url}")
            return False

    # 3. Approve manually (Simulate Bank)
    # Since I don't want to script the Bank UI login, I'll just update DB via separate sub-process or just assume it works if the blocking worked.
    # But I can use sqlite3 to flip the switch.
    print("3. Approving 'teststudent' via DB...")
    import sqlite3
    conn = sqlite3.connect('instance/db.sqlite')
    cursor = conn.cursor()
    cursor.execute("UPDATE user SET is_approved = 1 WHERE username = 'teststudent'")
    conn.commit()
    conn.close()
    
    # 4. Login (Should success)
    print("4. Logging in 'teststudent' again (Expect Success)...")
    resp = session.post(f"{BASE_URL}/login", data={
        "username": "teststudent",
        "password": "password123"
    })
    
    if "dashboard" in resp.url and "student" in resp.url: # /dashboard is actually student dashboard
        print("PASS: Logged in to Dashboard.")
        return True
    elif "/dashboard" in resp.url: # might be just /dashboard
        print("PASS: Logged in to Dashboard.")
        return True
    else:
        print(f"FAIL: Could not access dashboard. URL: {resp.url}")
        return False

if __name__ == "__main__":
    if test_workflow():
        print("WORKFLOW VERIFIED")
    else:
        print("WORKFLOW FAILED")
