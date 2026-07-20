import os
import sys
import json
import base64
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from dotenv import load_dotenv

# Import our custom reusable helper functions from auth_helper.py
from auth_helper import login_user

# Load global environmental variables
env_path = Path('/home/kali/appsec-automation-suite/.env')
load_dotenv(dotenv_path=env_path)

TARGET_URL = os.getenv("JUICE_SHOP_URL")
TEST_USER = os.getenv("TEST_USERNAME")
TEST_PASS = os.getenv("TEST_PASSWORD")

# FETCH FROM .ENV: Dynamic host and port parameters
ZAP_HOST = os.getenv("ZAP_PROXY_HOST")
ZAP_PORT = os.getenv("ZAP_PROXY_PORT")

def decode_jwt_payload(token_string):
    """Splits a standard JWT string and decodes the payload block cleanly."""
    try:
        parts = token_string.split('.')
        if len(parts) < 2:
            return None
        payload_segment = parts[1]
        payload_segment += '=' * (-len(payload_segment) % 4)
        decoded_bytes = base64.b64decode(payload_segment)
        return json.loads(decoded_bytes.decode('utf-8'))
    except Exception as e:
        print(f"[-] Critical failure decoding token structure: {e}")
        return None

def test_jwt_data_exposure():
    print("[*] Initializing automated browser instance via native ARM64 Chromium driver...")
    options = webdriver.ChromeOptions()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--incognito")
    
    
    # DYNAMIC CONFIGURATION: No hardcoded proxy settings here
    PROXY_STRING = f"http://{ZAP_HOST}:{ZAP_PORT}"
    options.add_argument(f"--proxy-server={PROXY_STRING}")
    options.add_argument("--ignore-certificate-errors")
    
    chrome_driver_path = "/usr/bin/chromedriver"
    service_engine = Service(executable_path=chrome_driver_path)
    driver = webdriver.Chrome(service=service_engine, options=options)

    
    try:
        jwt_token = login_user(driver, TARGET_URL, TEST_USER, TEST_PASS)
        if not jwt_token:
            raise Exception("Authentication matrix failed to capture a token value.")
            
        print("[+] Session token captured successfully!")
        payload_data = decode_jwt_payload(jwt_token)
        
        if payload_data is None:
            raise Exception("Failed to generate structural payload claims.")
            
        print(f"[*] Decoded JWT Claims Matrix:\n{json.dumps(payload_data, indent=2)}")
        
        print("[*] Running security compliance verification rule...")
        
        # CORE SECURITY RULE CHECK
        if "password" in payload_data:
            print(f"🔴 CRITICAL APPSec FAILURE: Sensitive password metadata leaked inside public JWT! Found Hash value: {payload_data.get('password')}")
            # Exit with code 1 to explicitly signal a test failure to the pipeline script
            sys.exit(1)
        
        print("💚 SUCCESS: Test Passed. Token structure complies with secure cryptographic rules.")
        
    except Exception as err:
        print(f"[-] Test automation encountered an error: {err}")
        sys.exit(1)
    finally:
        print("[*] Tearing down browser testing matrix...")
        driver.quit()

if __name__ == "__main__":
    test_jwt_data_exposure()
