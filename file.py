from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.webdriver.common.by import By
import time
from selenium.common.exceptions import StaleElementReferenceException
from dotenv import load_dotenv
import os


load_dotenv()            
workspace_k = os.getenv("APEX_WORKSPACE")
username_k = os.getenv("APEX_USER")
password_k = os.getenv("APEX_PASS")
tables_str = os.getenv("TABLES")

if tables_str:
    tables = tables_str.split(",")  
    print(tables) 
else:
    tables = []

# Set up the WebDriver
chrome_driver_path = '/usr/bin/chromedriver'  
chrome_options = Options()
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-dev-shm-usage')
service = Service(executable_path=chrome_driver_path)
driver = webdriver.Chrome(service=service, options=chrome_options)

# Open the page
driver.get("https://iacademy2.oracle.com/")

def wait_for_element(locator_type, locator_value, timeout=20):
    """Wait for an element to be visible."""
    return WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located((locator_type, locator_value))
    )

def click_element(locator_type, locator_value):
    """Helper to click an element, handles stale references."""
    while True:
        try:
            element = wait_for_element(locator_type, locator_value)
            element.click()
            return
        except StaleElementReferenceException:
            print("Stale element reference. Retrying...")
            time.sleep(1)

try:
    # Login process
    workspace = wait_for_element(By.ID, 'F4550_P1_COMPANY')
    workspace.send_keys(workspace_k)
    workspace.send_keys(Keys.ENTER)
    print("Workspace is written")

    username = wait_for_element(By.ID, "F4550_P1_USERNAME")
    username.send_keys(username_k)
    username.send_keys(Keys.ENTER)

    password = wait_for_element(By.ID, "F4550_P1_PASSWORD")
    password.send_keys(password_k)

    button = wait_for_element(By.ID, "B232005500580944564")
    button.click()

    sql_workshop = wait_for_element(By.XPATH, '/html/body/form/div[2]/main/div/div[1]/div/div[1]/div[2]/ul/li[2]/a')
    sql_workshop.click()
    
    u_link = wait_for_element(By.XPATH, '/html/body/form/div[2]/main/div/div[1]/div/div[1]/div[2]/ul/li[4]/a')
    u_link.click()

    d_w_shop = wait_for_element(By.XPATH, '/html/body/form/div[3]/main/div[2]/div[2]/ul/li[1]/a')
    d_w_shop.click()
    
    time.sleep(2)

    # Click unload button
    click_element(By.XPATH, '/html/body/form/div[3]/main/div[1]/ul/li[2]/a')

    print("Waiting for the parent dialog to be visible...")
    parent_dialog = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, '.ui-dialog.ui-front'))
    )

    # Find the iframe inside the parent dialog (first interaction)
    print("Trying to find the iframe inside the parent dialog...")
    iframe = WebDriverWait(parent_dialog, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, '#apex_dialog_1 iframe'))
    )
    print("Iframe found:", iframe.get_attribute('outerHTML'))

    # Step 1: Switch to the iframe context
    driver.switch_to.frame(iframe)
    print("Switched to iframe successfully.")

    # Interact with elements inside the iframe
    iframe_element = wait_for_element(By.ID, 'B3768160696041279')
    print("Element inside iframe found:", iframe_element.get_attribute('outerHTML'))
    iframe_element.click()
    print("Element inside iframe clicked.")

    for table in tables:
        print(f"Selecting table: {table}")
        time.sleep(2)
        # Handle dropdown for table selection
        dropdown_element = wait_for_element(By.ID, "F4300_P160_ASC_EXPORT_TABLE", timeout=20)
        select = Select(dropdown_element)
        select.select_by_visible_text(table)

        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, "/html/body/form/div/div/div[2]/div/div[2]/div[3]/div[2]/select/option[1]"))
        )
        dropdown_element = wait_for_element(By.ID, "F4300_P170_ASC_EXPORT_COLUMNS")
        select = Select(dropdown_element)

        # Select all options in the columns dropdown
        for option in select.options:
            select.select_by_value(option.get_attribute('value'))

        # Click the next button
        next2 = wait_for_element(By.ID, 'B27154700232825500')  
        next2.click()

        # Wait for checkbox to appear and click it
        checkbox = wait_for_element(By.ID, 'F4300_P180_INC_COLUMN_NAME_0')
        driver.execute_script("arguments[0].scrollIntoView(true);", checkbox)
        driver.execute_script("arguments[0].click();", checkbox)

        # Click the unload data button
        unload_data = wait_for_element(By.ID, 'B27163504640971637')  
        unload_data.click()

        print(f"Action completed for table: {table}")

        # Click the next button, after the unload data button is clicked
        b1 = wait_for_element(By.ID, 'B27164230828990784')
        b1.click()

except Exception as e:
    print("Error:", e)

# Close the browser
driver.quit()
