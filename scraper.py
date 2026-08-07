from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
import pandas as pd
import time
import os

def categorize_business(description_text):
    """
    Scans the website description text and forces a clean marketplace 
    category. If no keywords match, it assigns a clear default.
    """
    text = str(description_text).lower().strip()
    
    # 1. Automotive Components
    if any(word in text for word in ["brake", "automotive", "auto", "tractor", "motor", "clutch", "assembly", "assemblies", "vehicle"]):
        return "Automotive & Components"
    
    # 2. Metals & Fabrication
    elif any(word in text for word in ["steel", "metal", "sheet", "stamped", "forge", "casting", "iron", "aluminum", "turned"]):
        return "Metals & Fabrication"
    
    # 3. Plastics & Polymers
    elif any(word in text for word in ["plastic", "moulding", "rubber", "pvc", "polymer", "injection"]):
        return "Plastics & Polymers"
    
    # 4. Electrical & Electronics
    elif any(word in text for word in ["electronics", "circuit", "wire", "cable", "switch", "panel", "electric", "led"]):
        return "Electrical & Electronics"
    
    # 5. Industrial Machinery & Tools
    elif any(word in text for word in ["machine", "tool", "fastener", "gear", "bearing", "valves", "nut", "bolt", "equipment"]):
        return "Industrial Machinery"
    
    # Clean default to show it went through the function
    return "Industrial Manufacturing"

print("🤖 Starting the Dynamic EZ Connect Scraper...")

# Initialize Chrome
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
url = "https://fiafaridabad.com/fiamembers/"
driver.get(url)

time.sleep(5) 
scraped_data = []

# Locate rows
business_cards = driver.find_elements(By.CLASS_NAME, "industrydisplaymain")
print(f"📊 Found {len(business_cards)} entries on the page. Processing columns...\n")

for card in business_cards:
    try:
        store_name = card.find_element(By.CLASS_NAME, "nameofindus").text
        raw_description = card.find_element(By.CLASS_NAME, "changecolcor").text
        phone = card.find_element(By.CLASS_NAME, "mobno").text
        
        phone_cleaned = phone.replace(" ", "").split(",")[0]
        
        # Calculate category dynamically
        clean_category = categorize_business(raw_description)
        
        # Print directly to your terminal so you can verify the category matching live
        print(f"🏭 {store_name} -> Matched Category: {clean_category}")
        
        scraped_data.append({
            "STORE_NAME": store_name,
            "PRIMARY_CATEGORY": clean_category, 
            "TOP_SELLING": raw_description[:90] + "...", 
            "CITY": "Faridabad",
            "CONTACT_NUMBER": phone_cleaned,
            "DO_DELIVERY": "Yes",
            "IS_MANUFACTURER": "Yes"
        })
        
    except Exception as e:
        continue

driver.quit()
print("\n🛑 Extraction complete. Syncing with Excel database...")

new_df = pd.DataFrame(scraped_data)
excel_file = 'B2B_DATA.xlsx'

if os.path.exists(excel_file):
    existing_df = pd.read_excel(excel_file)
    
    # Clean up any whitespace in existing headers to avoid alignment gaps
    existing_df.columns = existing_df.columns.str.strip()
    new_df.columns = new_df.columns.str.strip()
    
    # Combine datasets
    combined_df = pd.concat([existing_df, new_df], ignore_index=True)
    combined_df.to_excel(excel_file, index=False)
    print("🚀 Data successfully merged into B2B_DATA.xlsx with dynamic categories!")
else:
    new_df.to_excel(excel_file, index=False)
    print("🚀 Created a brand new structured file.")

#This is the data of  only Faridabad which is from website to Excel sheet by Scraper   