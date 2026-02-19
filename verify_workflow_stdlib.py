import urllib.request
import urllib.parse
import http.cookiejar
import sqlite3
import os

def test():
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    
    base_url = "http://127.0.0.1:5050"
    username = "teststd3"
    
    # Register
    print(f"Registering {username}...")
    data = urllib.parse.urlencode({
        "username": username,
        "password": "password",
        "role": "student"
    }).encode()
    
    try:
        resp = opener.open(f"{base_url}/register", data=data)
        content = resp.read().decode()
    except Exception as e:
        print(f"Registration request failed: {e}")
        return

    # Login (Expect Fail/Pending)
    print("Logging in (Expect Pending)...")
    data = urllib.parse.urlencode({
        "username": username,
        "password": "password"
    }).encode()
    
    resp = opener.open(f"{base_url}/login", data=data) 
    content = resp.read().decode()
    
    if "Pending Blockchain Centre approval" in content:
        print("PASS 1: Pending message found.")
    elif "dashboard" not in resp.geturl():
        print("PASS 1: Stayed on Login/Register page (implies access denied). checking content...")
        if "Pending" in content or "approval" in content:
            print("Confirmed Pending message.")
        else:
            print("Warning: Pending message not explicitly found in text, but access denied.")
    else:
        print(f"FAIL 1: Logged in successfully? URL: {resp.geturl()}")
        
    # Approve
    print("Approving in DB...")
    db_path = 'instance/db.sqlite'
    if not os.path.exists(db_path): db_path = 'db.sqlite'
    
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute(f"UPDATE user SET is_approved=1 WHERE username='{username}'")
    conn.commit()
    conn.close()
    
    # Login (Expect Success)
    print("Logging in Again...")
    resp = opener.open(f"{base_url}/login", data=data)
    content = resp.read().decode()
    
    # Check for dashboard elements
    if "dashboard" in resp.geturl() or "Balance" in content or "Welcome" in content:
        print(f"PASS 2: Accessed Dashboard. URL: {resp.geturl()}")
    else:
        print(f"FAIL 2: Login failed. URL: {resp.geturl()}")

if __name__ == '__main__':
    test()
