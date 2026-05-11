from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

# ─────────────────────────────────────────
# CONFIGURATION
# ─────────────────────────────────────────
BASE_URL       = "https://datafusionx-frontend-trqrqr6kxa-uc.a.run.app/#/login"
VALID_PASSWORD = "DataFusionX@Demo2026"

USERS = [
    {"email": "admin.demo@rctech.org",         "role": "admin",          "name": "Alex Admin"},
    {"email": "steward.demo@rctech.org",        "role": "data_steward",   "name": "Sam Steward"},
    # {"email": "domain.owner.demo@rctech.org",   "role": "domain_owner",   "name": "Diana Owner"},
    # {"email": "edm.leader.demo@rctech.org",     "role": "edm_leader",     "name": "Edward Leader"},
    # {"email": "edm.playbook.demo@rctech.org",   "role": "edm_playbook",   "name": "Paula Playbook"},
    # {"email": "tech.architect.demo@rctech.org", "role": "tech_architect", "name": "Terry Architect"},
    # {"email": "ai.po.demo@rctech.org",          "role": "ai_spo",          "name": "Priya Product"},
    # {"email": "security.demo@rctech.org",       "role": "security",       "name": "Chris Security"},
    # {"email": "viewer.demo@rctech.org",         "role": "viewer",         "name": "Victor Viewer"},
]

# ─────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────

def new_browser():
    """Spin up a completely fresh Chrome process — zero session bleed."""
    options = webdriver.ChromeOptions()
    options.add_argument("--no-first-run")
    options.add_argument("--no-default-browser-check")
    d = webdriver.Chrome(options=options)
    d.maximize_window()
    w = WebDriverWait(d, 20)
    return d, w


def force_clear(driver):
    """Between test-cases within the same user: wipe storage + back to login."""
    try:
        driver.delete_all_cookies()
        driver.execute_script(
            "window.localStorage.clear(); window.sessionStorage.clear();"
        )
    except:
        pass
    driver.get(BASE_URL)
    time.sleep(3)


def attempt_login(driver, wait, email, password):
    force_clear(driver)
    try:
        if email is not None:
            email_field = wait.until(EC.presence_of_element_located(
                (By.XPATH, "//input[@type='email' or @name='email']")
            ))
            email_field.clear()
            if email != "":
                email_field.send_keys(email)

        if password is not None:
            pwd_field = driver.find_element(By.XPATH, "//input[@type='password']")
            pwd_field.clear()
            if password != "":
                pwd_field.send_keys(password)

        driver.execute_script("arguments[0].click();",
            driver.find_element(By.XPATH, "//button[@type='submit']"))
        time.sleep(4)

        navigated  = "login" not in driver.current_url.lower()
        error_text = ""
        try:
            err = driver.find_element(By.XPATH,
                "//*[contains(@class,'error') or contains(@class,'alert') "
                "or contains(@class,'toast') or contains(@class,'message') "
                "or contains(@class,'notification') or contains(@class,'snack')]"
            )
            error_text = err.text.strip()
        except:
            pass

        return navigated, driver.current_url, error_text

    except Exception as e:
        return False, BASE_URL, str(e)


def result_line(tc_num, name, passed, detail=""):
    status     = "[PASS]" if passed else "[FAIL]"
    detail_str = f" — {detail}" if detail else ""
    print(f"    {status} TC{tc_num:02d}: {name}{detail_str}")
    return "PASS" if passed else "FAIL"


def sep():
    print("    " + "─" * 55)

# ─────────────────────────────────────────
# PER-USER TEST RUNNER
# ─────────────────────────────────────────

def run_tests_for_user(user):
    """
    Open a FRESH browser → run all 10 TCs → quit browser completely.
    Next user gets their own brand-new Chrome process.
    """
    email = user["email"]
    name  = user["name"]
    role  = user["role"]
    tc    = {}

    print(f"\n{'=' * 62}")
    print(f"  USER : {name}  ({role})")
    print(f"  EMAIL: {email}")
    print(f"{'=' * 62}")

    driver, wait = new_browser()

    try:
        # ── TC01 — Valid Login ───────────────────────────────────
        print("\n  [TC01] Valid Login")
        sep()
        nav, url, err = attempt_login(driver, wait, email, VALID_PASSWORD)
        if nav and "dashboard" in url:
            tc["TC01"] = result_line(1, "Valid login → Dashboard", True, url)
        else:
            tc["TC01"] = result_line(1, "Valid login → Dashboard", False, err or url)

        # ── TC02 — Wrong Password ────────────────────────────────
        print("\n  [TC02] Wrong Password")
        sep()
        nav, url, err = attempt_login(driver, wait, email, "WrongPass@999!")
        if not nav:
            tc["TC02"] = result_line(2, "Wrong password rejected", True, err or "Stayed on login page")
        else:
            tc["TC02"] = result_line(2, "Wrong password rejected", False, f"Navigated to {url}")

        # ── TC03 — Wrong Email ───────────────────────────────────
        print("\n  [TC03] Wrong Email")
        sep()
        nav, url, err = attempt_login(driver, wait, "wronguser@rctech.org", VALID_PASSWORD)
        if not nav:
            tc["TC03"] = result_line(3, "Wrong email rejected", True, err or "Stayed on login page")
        else:
            tc["TC03"] = result_line(3, "Wrong email rejected", False, f"Navigated to {url}")

        # ── TC04 — Empty Both Fields ─────────────────────────────
        print("\n  [TC04] Empty Both Fields")
        sep()
        nav, url, err = attempt_login(driver, wait, "", "")
        if not nav:
            tc["TC04"] = result_line(4, "Empty fields blocked", True, err or "Stayed on login page")
        else:
            tc["TC04"] = result_line(4, "Empty fields blocked", False, f"Navigated to {url}")

        # ── TC05 — Empty Email Only ──────────────────────────────
        print("\n  [TC05] Empty Email Only")
        sep()
        nav, url, err = attempt_login(driver, wait, "", VALID_PASSWORD)
        if not nav:
            tc["TC05"] = result_line(5, "Empty email blocked", True, err or "Stayed on login page")
        else:
            tc["TC05"] = result_line(5, "Empty email blocked", False, f"Navigated to {url}")

        # ── TC06 — Empty Password Only ───────────────────────────
        print("\n  [TC06] Empty Password Only")
        sep()
        nav, url, err = attempt_login(driver, wait, email, "")
        if not nav:
            tc["TC06"] = result_line(6, "Empty password blocked", True, err or "Stayed on login page")
        else:
            tc["TC06"] = result_line(6, "Empty password blocked", False, f"Navigated to {url}")

        # ── TC07 — Invalid Email Format ──────────────────────────
        print("\n  [TC07] Invalid Email Format")
        sep()
        nav, url, err = attempt_login(driver, wait, "notanemail", VALID_PASSWORD)
        if not nav:
            tc["TC07"] = result_line(7, "Invalid format blocked", True, err or "Stayed on login page")
        else:
            tc["TC07"] = result_line(7, "Invalid format blocked", False, f"Navigated to {url}")

        # ── TC08 — Case Sensitivity ──────────────────────────────
        print("\n  [TC08] Case Sensitivity — UPPERCASE email")
        sep()
        nav, url, err = attempt_login(driver, wait, email.upper(), VALID_PASSWORD)
        if nav and "dashboard" in url:
            tc["TC08"] = result_line(8, "Uppercase email accepted", True, "App is case-insensitive")
        else:
            tc["TC08"] = result_line(8, "Uppercase email rejected", False,
                                     err or "App is case-sensitive — login failed")

        # ── TC09 — SQL Injection ─────────────────────────────────
        print("\n  [TC09] SQL Injection Attempt")
        sep()
        nav, url, err = attempt_login(driver, wait, "' OR '1'='1", "' OR '1'='1")
        if not nav:
            tc["TC09"] = result_line(9, "SQL injection blocked", True, err or "Stayed on login page")
        else:
            tc["TC09"] = result_line(9, "SQL injection blocked", False,
                                     f"SECURITY RISK — Navigated to {url}")

        # ── TC10 — Session Persistence ───────────────────────────
        print("\n  [TC10] Session Persistence")
        sep()
        attempt_login(driver, wait, email, VALID_PASSWORD)

        driver.execute_script("window.open('');")
        driver.switch_to.window(driver.window_handles[-1])
        driver.get(BASE_URL.replace("#/login", "#/dashboard"))
        time.sleep(3)

        if "dashboard" in driver.current_url and "login" not in driver.current_url:
            tc["TC10"] = result_line(10, "Session persists after new tab", True,
                                     driver.current_url)
        else:
            tc["TC10"] = result_line(10, "Session persists after new tab", False,
                                     "Redirected to login — session not persisted")

    finally:
        # ── Quit this browser completely — next user gets a fresh one ──
        try:
            driver.quit()
        except:
            pass
        print(f"\n  [Browser closed for {name} — next user gets fresh browser]")

    return tc

# ─────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────

descriptions = {
    "TC01": "Valid Login",
    "TC02": "Wrong Password",
    "TC03": "Wrong Email",
    "TC04": "Empty Both Fields",
    "TC05": "Empty Email Only",
    "TC06": "Empty Password Only",
    "TC07": "Invalid Email Format",
    "TC08": "Case Sensitivity",
    "TC09": "SQL Injection",
    "TC10": "Session Persistence",
}

all_results = {}

print("\n" + "=" * 62)
print("  DataFusionX — Full Login Test Suite (All Users)")
print("=" * 62)

for user in USERS:
    # Each iteration: open browser → run 10 TCs → quit browser
    tc_results = run_tests_for_user(user)
    all_results[user["name"]] = {
        "role":    user["role"],
        "results": tc_results,
    }

# ─────────────────────────────────────────
# AGGREGATE SUMMARY TABLE
# ─────────────────────────────────────────

col_w = 16

print("\n\n" + "=" * 62)
print("  AGGREGATE SUMMARY — All Users × All Test Cases")
print("=" * 62)

header = f"  {'Test Case':<12}"
for user in USERS:
    short = user["name"].split()[0][:col_w]
    header += f" {short:>{col_w}}"
print(header)
print("  " + "─" * (12 + (col_w + 1) * len(USERS)))

for tc_key, tc_desc in descriptions.items():
    row = f"  {tc_key + ' ' + tc_desc[:9]:<12}"
    for user in USERS:
        res = all_results[user["name"]]["results"].get(tc_key, "N/A")
        row += f" {res:>{col_w}}"
    print(row)

print("  " + "─" * (12 + (col_w + 1) * len(USERS)))

totals_row = f"  {'TOTAL':<12}"
for user in USERS:
    results = all_results[user["name"]]["results"]
    p       = list(results.values()).count("PASS")
    f_count = list(results.values()).count("FAIL")
    totals_row += f" {f'{p}P/{f_count}F':>{col_w}}"
print(totals_row)

print("\n")

# ─────────────────────────────────────────
# PER-USER BREAKDOWN
# ─────────────────────────────────────────

print("=" * 62)
print("  PER-USER BREAKDOWN")
print("=" * 62)

grand_pass = 0
grand_fail = 0

for user in USERS:
    name    = user["name"]
    role    = user["role"]
    results = all_results[name]["results"]
    passed  = list(results.values()).count("PASS")
    failed  = list(results.values()).count("FAIL")
    grand_pass += passed
    grand_fail += failed
    bar = "█" * passed + "░" * failed
    print(f"  {name:<18} ({role:<14})  {bar}  {passed}/{len(results)} PASS")

print("=" * 62)
print(f"  GRAND TOTAL  :  {grand_pass} PASS  |  {grand_fail} FAIL  |  {grand_pass + grand_fail} Tests")
print("=" * 62)
print("  Test Suite Complete.")
print("=" * 62)