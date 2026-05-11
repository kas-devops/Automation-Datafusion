from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import re
import logging
from datetime import datetime

# -------------------------------------------------
# CONFIG
# -------------------------------------------------
URL       = "https://datafusionx-frontend-trqrqr6kxa-uc.a.run.app/#/login"
EMAIL     = "admin.demo@rctech.org"
PASSWORD  = "DataFusionX@Demo2026"
THRESHOLD = 80.0

# -------------------------------------------------
# COLORS
# -------------------------------------------------
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
RESET  = "\033[0m"

# -------------------------------------------------
# LOG FILE
# -------------------------------------------------
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
LOG_FILE = f"test_report_{timestamp}.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler()
    ]
)

log = logging.getLogger()

# -------------------------------------------------
# TEST RESULT STORAGE
# -------------------------------------------------
test_results = []

def record(tc_id, description, passed, detail=""):
    status = "PASS" if passed else "FAIL"
    color = GREEN if passed else RED

    # Terminal
    print(f"{color}{BOLD}[{status}] {tc_id} | {description}{RESET}")

    if detail:
        print(f"   -> {detail}")

    # Log file
    log.info(f"[{status}] {tc_id} | {description} | {detail}")

    # Store result
    test_results.append({
        "id": tc_id,
        "desc": description,
        "status": status,
        "detail": detail
    })

# -------------------------------------------------
# DRIVER SETUP
# -------------------------------------------------
driver = webdriver.Chrome()
driver.maximize_window()

wait = WebDriverWait(driver, 60)

print(f"\n{'='*60}")
print("DataFusionX Automation Test Suite")
print(f"Started : {timestamp}")
print(f"{'='*60}\n")

# =================================================
# TC001 LOGIN
# =================================================
print("\n[TC001] Login Validation")

try:
    driver.get(URL)
    time.sleep(3)

    email_field = wait.until(
        EC.presence_of_element_located(
            (By.XPATH, "//input[@type='email']")
        )
    )

    email_field.send_keys(EMAIL)

    pwd_field = driver.find_element(By.XPATH, "//input[@type='password']")
    pwd_field.send_keys(PASSWORD)

    login_btn = driver.find_element(By.XPATH, "//button[@type='submit']")
    driver.execute_script("arguments[0].click();", login_btn)

    time.sleep(5)

    assert "login" not in driver.current_url.lower()

    record(
        "TC001",
        "Login with valid credentials",
        True,
        f"Redirected to: {driver.current_url}"
    )

except Exception as e:
    record(
        "TC001",
        "Login with valid credentials",
        False,
        str(e)
    )

# =================================================
# TC002 METADATA PAGE
# =================================================
print("\n[TC002] Metadata Page Load")

try:
    driver.get(
        "https://datafusionx-frontend-trqrqr6kxa-uc.a.run.app/#/discover/metadata"
    )

    time.sleep(3)

    heading = wait.until(
        EC.presence_of_element_located(
            (By.XPATH, "//*[contains(text(),'Metadata')]")
        )
    )

    record(
        "TC002",
        "Metadata page loaded",
        True,
        heading.text
    )

except Exception as e:
    record(
        "TC002",
        "Metadata page loaded",
        False,
        str(e)
    )

# =================================================
# TC003 RUN METADATA EXTRACTION
# =================================================
print("\n[TC003] Run Metadata Extraction")

try:
    run_btn = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH,
             "//button[contains(text(),'Run Metadata Extraction')]")
        )
    )

    driver.execute_script("arguments[0].click();", run_btn)

    time.sleep(2)

    record(
        "TC003",
        "Run Metadata Extraction clicked",
        True,
        "Button clicked"
    )

except Exception as e:
    record(
        "TC003",
        "Run Metadata Extraction clicked",
        False,
        str(e)
    )

# =================================================
# TC004 PIPELINE COMPLETION
# =================================================
print("\n[TC004] Pipeline Completion")

pipeline_done = False

for i in range(36):

    try:
        driver.find_element(
            By.XPATH,
            "//*[contains(text(),'Browse Assets')]"
        )

        pipeline_done = True
        break

    except:
        pass

    print(f"Waiting... {(i+1)*5}s")
    time.sleep(5)

try:
    assert pipeline_done

    record(
        "TC004",
        "Metadata pipeline completed",
        True,
        "Pipeline completed"
    )

except Exception as e:
    record(
        "TC004",
        "Metadata pipeline completed",
        False,
        str(e)
    )

# =================================================
# TC005 BROWSE ASSETS
# =================================================
print("\n[TC005] Browse Assets Navigation")

try:
    browse_btn = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH,
             "//button[contains(text(),'Browse Assets')]")
        )
    )

    driver.execute_script("arguments[0].click();", browse_btn)

    time.sleep(3)

    assert "catalogue" in driver.current_url.lower()

    record(
        "TC005",
        "Browse Assets navigation",
        True,
        driver.current_url
    )

except Exception as e:
    record(
        "TC005",
        "Browse Assets navigation",
        False,
        str(e)
    )

# =================================================
# TC006 SOURCE FILTER
# =================================================
print("\n[TC006] Source Filter")

try:
    source_dd = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH,
             "//*[contains(text(),'All Sources')]")
        )
    )

    driver.execute_script("arguments[0].click();", source_dd)

    time.sleep(2)

    option = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH,
             "//*[contains(text(),'Test-mysql')]")
        )
    )

    driver.execute_script("arguments[0].click();", option)

    time.sleep(2)

    record(
        "TC006",
        "Source filter applied",
        True,
        "Test-mysql selected"
    )

except Exception as e:
    record(
        "TC006",
        "Source filter applied",
        False,
        str(e)
    )

# =================================================
# TC007 EMPLOYEES TABLE
# =================================================
print("\n[TC007] Employees Table")

try:
    emp = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH,
             "//*[normalize-space(text())='employees']")
        )
    )

    driver.execute_script("arguments[0].click();", emp)

    time.sleep(3)

    record(
        "TC007",
        "employees table clicked",
        True,
        driver.current_url
    )

except Exception as e:
    record(
        "TC007",
        "employees table clicked",
        False,
        str(e)
    )

# =================================================
# TC008 PROFILE THIS TABLE
# =================================================
print("\n[TC008] Profile This Table")

try:
    profile_btn = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH,
             "//button[normalize-space()='Profile This Table']")
        )
    )

    driver.execute_script("arguments[0].click();", profile_btn)

    time.sleep(3)

    record(
        "TC008",
        "Profile This Table clicked",
        True,
        "Button clicked"
    )

except Exception as e:
    record(
        "TC008",
        "Profile This Table clicked",
        False,
        str(e)
    )

# =================================================
# TC009 DQ PAGE LOAD
# =================================================
print("\n[TC009] DQ Profiling Page")

try:
    driver.get(
        "https://datafusionx-frontend-trqrqr6kxa-uc.a.run.app/#/dq/profiling"
    )

    time.sleep(4)

    heading = wait.until(
        EC.presence_of_element_located(
            (By.XPATH,
             "//*[contains(text(),'Data Profiling')]")
        )
    )

    record(
        "TC009",
        "DQ Profiling page loaded",
        True,
        heading.text
    )

except Exception as e:
    record(
        "TC009",
        "DQ Profiling page loaded",
        False,
        str(e)
    )

# =================================================
# TC010 DQ SCORE
# =================================================
print("\n[TC010] DQ Score Validation")

score_text = ""

try:
    score_elem = wait.until(
        EC.presence_of_element_located(
            (By.XPATH,
             "//*[contains(text(),'%')]")
        )
    )

    score_text = score_elem.text.strip()

    numbers = re.findall(r'\d+\.?\d*', score_text)

    score = float(numbers[0])

    if score >= THRESHOLD:

        print("\n--------------------------------")
        print(f"DQ Score  : {score}%")
        print(f"Threshold : {THRESHOLD}%")
        print("Result    : PASS")
        print("--------------------------------\n")

        record(
            "TC010",
            f"DQ Score >= {THRESHOLD}%",
            True,
            f"Score = {score}%"
        )

    else:

        print("\n--------------------------------")
        print(f"DQ Score  : {score}%")
        print(f"Threshold : {THRESHOLD}%")
        print("Result    : FAIL")
        print("--------------------------------\n")

        record(
            "TC010",
            f"DQ Score >= {THRESHOLD}%",
            False,
            f"Score = {score}%"
        )

except Exception as e:
    record(
        "TC010",
        f"DQ Score >= {THRESHOLD}%",
        False,
        str(e)
    )

# =================================================
# FINAL SUMMARY
# =================================================
passed = [r for r in test_results if r["status"] == "PASS"]
failed = [r for r in test_results if r["status"] == "FAIL"]

total = len(test_results)

rate = (len(passed) / total * 100) if total else 0

print("\n" + "="*60)
print("FINAL TEST SUMMARY")
print("="*60)

print(f"Total Test Cases : {total}")
print(f"Passed            : {len(passed)}")
print(f"Failed            : {len(failed)}")
print(f"Pass Rate         : {rate:.1f}%")

print("-"*60)

for r in test_results:

    print(f"{r['id']} | {r['desc']} | {r['status']}")

    if r["detail"]:
        print(f"   -> {r['detail']}")

print("="*60)

print(f"Log saved : {LOG_FILE}")

print("="*60)

# LOG SUMMARY
log.info("="*60)
log.info("FINAL SUMMARY")

for r in test_results:
    log.info(
        f"{r['id']} | {r['desc']} | {r['status']} | {r['detail']}"
    )

log.info(f"Log saved : {LOG_FILE}")

# CLOSE
input("\nPress Enter to close browser...")

driver.quit()