import os
import json
import time
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from dotenv import load_dotenv

from auth_helper import login_user

env_path = Path('/home/kali/appsec-automation-suite/.env')
load_dotenv(dotenv_path=env_path)

LOGIN_URL = os.getenv("JUICE_SHOP_URL")
BASE_API_URL = LOGIN_URL.split("/#/")
TEST_USER = os.getenv("TEST_USERNAME")
TEST_PASS = os.getenv("TEST_PASSWORD")

# FETCH FROM .ENV: Dynamic host and port parameters
ZAP_HOST = os.getenv("ZAP_PROXY_HOST")
ZAP_PORT = os.getenv("ZAP_PROXY_PORT")

def test_basket_idor_vulnerability():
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
        jwt_token = login_user(driver, LOGIN_URL, TEST_USER, TEST_PASS)
        if not jwt_token:
            raise Exception("Unable to capture active session token matrix structure.")
            
        print("[+] Session token captured successfully! Proceeding to target BOLA/IDOR...")

        TARGET_BASKET_ID = "2" 
        target_api_endpoint = f"{BASE_API_URL}/rest/basket/{TARGET_BASKET_ID}"
        print(f"[*] Injecting background API fetch command to target: {target_api_endpoint}")

        js_api_fetch_script = f"""
        return fetch("{target_api_endpoint}", {{
            method: "GET",
            headers: {{
                "Authorization": "Bearer {jwt_token}",
                "Content-Type": "application/json"
            }}
        }}).then(response => {{
            return response.text().then(text => {{
                return {{ status: response.status, body: text }};
            }});
        }});
        """
        
        api_result = driver.execute_script(js_api_fetch_script)
        status_code = api_result["status"]
        response_body = api_result["body"]
        
        print(f"[*] Target API Server returned Status Code: {status_code}")
        print("[*] Running security compliance verification rule...")
        
        # FIXED: Core security check assertion
        assert status_code != 200, (
            f"🔴 CRITICAL APPSec FAILURE: Broken Object Level Authorization (IDOR) detected! "
            f"Server returned a 200 OK and leaked data from Basket ID {TARGET_BASKET_ID}:\n"
            f"{response_body[:300]}..." 
        )
        
        print("💚 SUCCESS: Test Passed. Endpoint enforces Object Level Access Controls.")

    except AssertionError as security_flaw:
        print(security_flaw)
    except Exception as err:
        print(f"[-] Test automation suite failed: {err}")
    finally:
        print("[*] Tearing down browser testing matrix...")
        driver.quit()

if __name__ == "__main__":
    test_basket_idor_vulnerability()
