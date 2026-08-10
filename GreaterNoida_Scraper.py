from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By

import pandas as pd
import time
import os
import re
import shutil


# ============================================================
# SETTINGS
# ============================================================

EXCEL_FILE = "B2B_DATA.xlsx"
BACKUP_FILE = "B2B_DATA_backup.xlsx"

GREATER_NOIDA_URL = (
    "https://www.greaternoidaweb.com/"
    "Greater-Noida-local-business-directory"
)

MAX_PAGES = 50
WAIT_TIME = 3


# ============================================================
# CATEGORY FUNCTION
# ============================================================

def categorize_business(text):

    text = str(text).lower()

    # Automotive
    if any(word in text for word in [
        "automotive",
        "automobile",
        "auto parts",
        "vehicle",
        "tractor",
        "brake",
        "clutch",
        "engine",
        "transmission",
        "motor",
        "car parts"
    ]):
        return "Automotive & Components"

    # Metals
    elif any(word in text for word in [
        "steel",
        "metal",
        "iron",
        "aluminium",
        "aluminum",
        "sheet metal",
        "fabrication",
        "forging",
        "forge",
        "casting",
        "stamping",
        "machining"
    ]):
        return "Metals & Fabrication"

    # Plastics
    elif any(word in text for word in [
        "plastic",
        "plastics",
        "polymer",
        "pvc",
        "rubber",
        "moulding",
        "molding",
        "injection molding",
        "injection moulding"
    ]):
        return "Plastics & Polymers"

    # Electrical
    elif any(word in text for word in [
        "electrical",
        "electric",
        "electronics",
        "electronic",
        "circuit",
        "wire",
        "cable",
        "switch",
        "panel",
        "led",
        "transformer",
        "control panel"
    ]):
        return "Electrical & Electronics"

    # Machinery
    elif any(word in text for word in [
        "machine",
        "machinery",
        "industrial equipment",
        "engineering",
        "tool",
        "tools",
        "bearing",
        "gear",
        "valve",
        "pump",
        "compressor",
        "fastener",
        "bolt",
        "nut",
        "equipment"
    ]):
        return "Industrial Machinery"

    return "Industrial Manufacturing"


# ============================================================
# CLEAN TEXT
# ============================================================

def clean_text(text):

    if not text:
        return ""

    return re.sub(
        r"\s+",
        " ",
        str(text)
    ).strip()


# ============================================================
# CLEAN PHONE
# ============================================================

def clean_phone(text):

    if not text:
        return ""

    # Find Indian phone numbers
    numbers = re.findall(
        r"(?:\+91[\s\-]?)?[6-9]\d{9}",
        str(text)
    )

    if numbers:
        number = re.sub(
            r"\D",
            "",
            numbers[0]
        )

        return number[-10:]

    return ""


# ============================================================
# CREATE CHROME DRIVER
# ============================================================

def create_driver():

    options = webdriver.ChromeOptions()

    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")
    options.add_argument(
        "--disable-blink-features=AutomationControlled"
    )

    driver = webdriver.Chrome(
        service=Service(
            ChromeDriverManager().install()
        ),
        options=options
    )

    return driver


# ============================================================
# FIND CATEGORY LINKS
# ============================================================

def find_category_links(driver):

    print("\n🔎 Finding Greater Noida manufacturer categories...")

    driver.get(GREATER_NOIDA_URL)

    time.sleep(WAIT_TIME)

    links = driver.find_elements(
        By.TAG_NAME,
        "a"
    )

    category_links = {}

    keywords = [
        "manufacturer",
        "manufacturers",
        "engineering",
        "machinery",
        "machine",
        "plastic",
        "rubber",
        "steel",
        "metal",
        "electrical",
        "electronics",
        "automotive",
        "automobile",
        "component",
        "industrial",
        "fabrication",
        "equipment",
        "tool"
    ]

    for link in links:

        try:

            name = clean_text(
                link.text
            )

            href = link.get_attribute(
                "href"
            )

            if not name or not href:
                continue

            name_lower = name.lower()

            if any(
                keyword in name_lower
                for keyword in keywords
            ):

                if (
                    "greaternoidaweb.com"
                    in href.lower()
                ):

                    category_links[href] = name

        except:
            continue

    print(
        f"✅ Found {len(category_links)} "
        f"possible manufacturer categories."
    )

    return category_links


# ============================================================
# EXTRACT COMPANY PAGE
# ============================================================

def scrape_company_page(
    driver,
    company_url,
    company_name,
    category_name
):

    try:

        driver.get(company_url)

        time.sleep(1.5)

        body = driver.find_element(
            By.TAG_NAME,
            "body"
        )

        page_text = clean_text(
            body.text
        )

        if len(page_text) < 30:
            return None

        # ----------------------------------------------------
        # PHONE
        # ----------------------------------------------------

        phone = clean_phone(
            page_text
        )

        # ----------------------------------------------------
        # EMAIL
        # ----------------------------------------------------

        emails = re.findall(
            r"[A-Za-z0-9._%+-]+"
            r"@[A-Za-z0-9.-]+\."
            r"[A-Za-z]{2,}",
            page_text
        )

        email = ""

        if emails:
            email = emails[0]

        # ----------------------------------------------------
        # WEBSITE
        # ----------------------------------------------------

        website = ""

        page_links = driver.find_elements(
            By.TAG_NAME,
            "a"
        )

        for link in page_links:

            try:

                href = link.get_attribute(
                    "href"
                )

                if not href:
                    continue

                if (
                    href.startswith("http")
                    and
                    "greaternoidaweb.com"
                    not in href.lower()
                ):

                    website = href
                    break

            except:
                continue

        # ----------------------------------------------------
        # ADDRESS
        # ----------------------------------------------------

        address = ""

        address_keywords = [
            "Greater Noida",
            "GreaterNoida",
            "Ecotech",
            "Kasna",
            "Udyog Kendra",
            "Site-5",
            "Site V",
            "Sector"
        ]

        for line in page_text.split("\n"):

            line = clean_text(line)

            if (
                len(line) > 15
                and any(
                    keyword.lower()
                    in line.lower()
                    for keyword in address_keywords
                )
            ):

                address = line[:250]
                break

        # ----------------------------------------------------
        # CATEGORY
        # ----------------------------------------------------

        category = categorize_business(
            category_name
            + " "
            + company_name
            + " "
            + page_text
        )

        print(
            f"🏭 {company_name} "
            f"-> {category}"
        )

        return {

            "STORE_NAME": company_name,

            "PRIMARY_CATEGORY": category,

            "TOP_SELLING": page_text[:150],

            "CITY": "Greater Noida",

            "CONTACT_NUMBER": phone,

            "DO_DELIVERY": "Yes",

            "IS_MANUFACTURER": "Yes",

            "EMAIL": email,

            "WEBSITE": website,

            "ADDRESS": address,

            "SOURCE_URL": company_url
        }

    except Exception as e:

        print(
            f"⚠️ Failed: {company_name}"
        )

        return None


# ============================================================
# SCRAPE CATEGORY + PAGINATION
# ============================================================

def scrape_category(
    driver,
    category_name,
    category_url
):

    records = []

    print("\n" + "=" * 65)

    print(
        f"📂 CATEGORY: {category_name}"
    )

    print(
        f"🔗 {category_url}"
    )

    print("=" * 65)

    visited_pages = set()

    driver.get(category_url)

    time.sleep(WAIT_TIME)

    for page_number in range(
        1,
        MAX_PAGES + 1
    ):

        current_url = driver.current_url

        if current_url in visited_pages:
            break

        visited_pages.add(
            current_url
        )

        print(
            f"\n📄 Page {page_number}"
        )

        # ----------------------------------------------------
        # FIND LINKS
        # ----------------------------------------------------

        links = driver.find_elements(
            By.TAG_NAME,
            "a"
        )

        company_links = {}

        for link in links:

            try:

                name = clean_text(
                    link.text
                )

                href = link.get_attribute(
                    "href"
                )

                if not name or not href:
                    continue

                if (
                    "greaternoidaweb.com"
                    not in href.lower()
                ):
                    continue

                # Ignore navigation
                ignored = [
                    "home",
                    "login",
                    "register",
                    "contact",
                    "privacy",
                    "terms",
                    "next",
                    "previous",
                    "more",
                    "directory"
                ]

                if name.lower() in ignored:
                    continue

                company_links[href] = name

            except:
                continue

        print(
            f"🔎 Found {len(company_links)} links"
        )

        # ----------------------------------------------------
        # SCRAPE COMPANIES
        # ----------------------------------------------------

        for company_url, company_name in company_links.items():

            # Avoid scraping category page itself
            if company_url.rstrip("/") == category_url.rstrip("/"):
                continue

            result = scrape_company_page(
                driver,
                company_url,
                company_name,
                category_name
            )

            if result:
                records.append(result)

        # ----------------------------------------------------
        # FIND NEXT PAGE
        # ----------------------------------------------------

        try:

            driver.get(current_url)

            time.sleep(1)

            next_buttons = driver.find_elements(
                By.XPATH,
                "//a[contains("
                "translate(normalize-space(.),"
                "'ABCDEFGHIJKLMNOPQRSTUVWXYZ',"
                "'abcdefghijklmnopqrstuvwxyz'),"
                "'next')]"
            )

            next_url = None

            for button in next_buttons:

                try:

                    href = button.get_attribute(
                        "href"
                    )

                    if (
                        href
                        and
                        href not in visited_pages
                    ):

                        next_url = href
                        break

                except:
                    continue

            if not next_url:

                print(
                    "🛑 No more pages."
                )

                break

            print(
                f"➡️ Next page found"
            )

            driver.get(next_url)

            time.sleep(WAIT_TIME)

        except:

            print(
                "🛑 Pagination finished."
            )

            break

    return records


# ============================================================
# GREATER NOIDA SCRAPER
# ============================================================

def scrape_greater_noida():

    print("\n")
    print("=" * 70)
    print("🤖 GREATER NOIDA B2B SCRAPER")
    print("=" * 70)

    driver = create_driver()

    all_records = []

    try:

        # ----------------------------------------------------
        # FIND CATEGORIES
        # ----------------------------------------------------

        categories = find_category_links(
            driver
        )

        # ----------------------------------------------------
        # SCRAPE EACH CATEGORY
        # ----------------------------------------------------

        for category_url, category_name in categories.items():

            try:

                records = scrape_category(
                    driver,
                    category_name,
                    category_url
                )

                all_records.extend(
                    records
                )

            except Exception as e:

                print(
                    f"⚠️ Category failed: "
                    f"{category_name}"
                )

                continue

    finally:

        driver.quit()

    print("\n" + "=" * 70)

    print(
        f"✅ Total Greater Noida records: "
        f"{len(all_records)}"
    )

    print("=" * 70)

    return all_records


# ============================================================
# SAVE TO EXISTING EXCEL
# ============================================================

def save_to_excel(records):

    if not records:

        print(
            "\n⚠️ No Greater Noida records found."
        )

        return

    new_df = pd.DataFrame(
        records
    )

    # --------------------------------------------------------
    # REMOVE DUPLICATES FROM SCRAPED DATA
    # --------------------------------------------------------

    new_df["STORE_NAME"] = (
        new_df["STORE_NAME"]
        .fillna("")
        .astype(str)
        .str.strip()
    )

    new_df["CITY"] = (
        new_df["CITY"]
        .fillna("")
        .astype(str)
        .str.strip()
    )

    new_df["_KEY"] = (
        new_df["STORE_NAME"]
        .str.lower()
        + "|"
        + new_df["CITY"].str.lower()
    )

    new_df = new_df.drop_duplicates(
        subset="_KEY"
    )

    new_df = new_df.drop(
        columns="_KEY"
    )

    # --------------------------------------------------------
    # EXISTING EXCEL
    # --------------------------------------------------------

    if os.path.exists(EXCEL_FILE):

        print(
            f"\n📁 Existing file found: "
            f"{EXCEL_FILE}"
        )

        # Create backup
        shutil.copy2(
            EXCEL_FILE,
            BACKUP_FILE
        )

        print(
            f"💾 Backup created: "
            f"{BACKUP_FILE}"
        )

        existing_df = pd.read_excel(
            EXCEL_FILE
        )

        existing_df.columns = (
            existing_df.columns
            .astype(str)
            .str.strip()
        )

    else:

        print(
            "\n📁 B2B_DATA.xlsx does not exist."
        )

        existing_df = pd.DataFrame()

    # --------------------------------------------------------
    # MAKE COLUMNS COMPATIBLE
    # --------------------------------------------------------

    if not existing_df.empty:

        for column in new_df.columns:

            if column not in existing_df.columns:

                existing_df[column] = ""

        for column in existing_df.columns:

            if column not in new_df.columns:

                new_df[column] = ""

        new_df = new_df[
            existing_df.columns
        ]

    # --------------------------------------------------------
    # APPEND
    # --------------------------------------------------------

    combined_df = pd.concat(
        [
            existing_df,
            new_df
        ],
        ignore_index=True
    )

    # --------------------------------------------------------
    # REMOVE EXISTING DUPLICATES
    # --------------------------------------------------------

    combined_df["_KEY"] = (
        combined_df["STORE_NAME"]
        .fillna("")
        .astype(str)
        .str.lower()
        .str.strip()
        + "|"
        +
        combined_df["CITY"]
        .fillna("")
        .astype(str)
        .str.lower()
        .str.strip()
    )

    before = len(combined_df)

    combined_df = combined_df.drop_duplicates(
        subset="_KEY",
        keep="first"
    )

    combined_df = combined_df.drop(
        columns="_KEY"
    )

    removed = before - len(combined_df)

    # --------------------------------------------------------
    # SAVE
    # --------------------------------------------------------

    combined_df.to_excel(
        EXCEL_FILE,
        index=False
    )

    print("\n" + "=" * 70)

    print(
        "🚀 DATABASE UPDATED SUCCESSFULLY"
    )

    print(
        f"📥 Greater Noida records scraped: "
        f"{len(new_df)}"
    )

    print(
        f"🧹 Duplicates removed: "
        f"{removed}"
    )

    print(
        f"📊 Total records now: "
        f"{len(combined_df)}"
    )

    print(
        f"📁 Saved to: {EXCEL_FILE}"
    )

    print("=" * 70)


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    records = scrape_greater_noida()

    save_to_excel(records)

    print(
        "\n🎉 Greater Noida scraping completed!"
    )