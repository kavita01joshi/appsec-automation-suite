import os
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def close_banner_if_present(driver):
    """Dismisses the persistent Juice Shop welcome banners."""
    try:
        WebDriverWait(driver, 3).until(
            EC.element_to_be_clickable((By.XPATH, "//button[@aria-label='Close Welcome Banner']"))
        ).click()
    except:
        pass

def dismiss_cookie_banner(driver):
    """Clicks the 'Dismiss' button on the cookie policy overlay banner if visible."""
    try:
        # Look for the cookie consent close/dismiss button tracking link
        cookie_btn = WebDriverWait(driver, 3).until(
            EC.element_to_be_clickable((By.XPATH, "//a[@aria-label='dismiss cookie message']"))
        )
        driver.execute_script("arguments[0].click();", cookie_btn)
        print("[*] Dismissed the cookie consent notification banner.")
    except:
        pass

def register_new_customer(driver, email, password):
    """Handles the complete step-by-step registration workflow."""
    sec_answer = os.getenv("SECURITY_ANSWER") or "SecurityAnswer123"
    sec_index = os.getenv("SECURITY_QUESTION_INDEX") or "1"

    print("[*] Clicking 'Not yet a customer?' link to open registration...")
    register_link = WebDriverWait(driver, 5).until(
        EC.element_to_be_clickable((By.ID, "newCustomerLink"))
    )
    driver.execute_script("arguments[0].click();", register_link)
    
    time.sleep(1)
    # Clear the cookie banner right after changing layout views
    dismiss_cookie_banner(driver)
    
    print(f"[*] Filling registration form for user: {email}")
    driver.find_element(By.ID, "emailControl").send_keys(email)
    driver.find_element(By.ID, "passwordControl").send_keys(password)
    driver.find_element(By.ID, "repeatPasswordControl").send_keys(password)
    
    # Handle the mandatory security dropdown via JavaScript Click to bypass overlays
    sec_dropdown = driver.find_element(By.NAME, "securityQuestion")
    driver.execute_script("arguments[0].click();", sec_dropdown)
    time.sleep(0.5)
    
    # Select the dynamic dropdown index option defined in environmental file configuration context
    target_option_xpath = f"(//mat-option)[{sec_index}]"
    option_element = WebDriverWait(driver, 5).until(
        EC.element_to_be_clickable((By.XPATH, target_option_xpath))
    )
    driver.execute_script("arguments[0].click();", option_element)
    
    # Input the security question response values dynamically
    driver.find_element(By.ID, "securityAnswerControl").send_keys(sec_answer)
    
    # Click Register Button
    register_btn = driver.find_element(By.ID, "registerButton")
    driver.execute_script("arguments[0].click();", register_btn)
    print("[+] User registration completed successfully!")
    time.sleep(2)

def login_user(driver, url, email, password):
    """Tries to log in; if user missing, clicks 'Not yet a customer' and registers."""
    driver.get(url)
    close_banner_if_present(driver)
    dismiss_cookie_banner(driver)
    
    print(f"[*] Attempting login authentication for: {email}")
    WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.ID, "email"))).send_keys(email)
    driver.find_element(By.ID, "password").send_keys(password)
    
    login_btn = driver.find_element(By.ID, "loginButton")
    driver.execute_script("arguments[0].click();", login_btn)
    time.sleep(2)
    
    # Check if login failed by looking for an active session token
    token = driver.execute_script("return localStorage.getItem('token');")
    
    if not token:
        print("[-] User does not exist or auth failed. Initiating registration path...")
        driver.get(url)
        close_banner_if_present(driver)
        dismiss_cookie_banner(driver)
        
        # Trigger modular registration sequence
        register_new_customer(driver, email, password)
        
        # Retry login now that user profile exists
        print("[*] Account created. Retrying login sequence...")
        WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.ID, "email"))).send_keys(email)
        driver.find_element(By.ID, "password").send_keys(password)
        
        login_btn_retry = driver.find_element(By.ID, "loginButton")
        driver.execute_script("arguments[0].click();", login_btn_retry)
        time.sleep(2)
        
        token = driver.execute_script("return localStorage.getItem('token');")
        
    return token
