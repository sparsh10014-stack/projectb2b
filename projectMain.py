import pandas as pd

# 1. Read and clean the Excel File (This runs once when the server starts)
try:
    df = pd.read_excel('B2B_DATA.xlsx')
    # Clean the column names instantly
    df.columns = df.columns.str.strip().str.replace(' ', '_').str.upper()
    print("✅ Successfully loaded the B2B database for the web server!")
except FileNotFoundError:
    print("❌ Error: Could not find 'B2B_DATA.xlsx'.")
    df = None 

# ---------------------------------------------------------
# 🚀 THE UPGRADED B2B CONSULTATION ENGINE (Location-Specific)
# ---------------------------------------------------------

# Notice we added user_budget here to match the HTML form we built!
def run_area_consultation(target_city, user_budget=None):

    target_city = target_city.strip().upper()  # Clean the input for matching
    
    if df is None:
        return {"error": "Database file is missing on the server."}

    # Step A: Filter the database to ONLY look at the requested city
    city_data = df[df['CITY'].str.contains(target_city, case=False, na=False)]
    
    # If the city doesn't exist, we send an error message back to the website
    if len(city_data) == 0:
        return {"error": f"No data found for '{target_city}' yet. Please try another city."}

    # Step B: Group the data by category for THIS CITY ONLY
    market_counts = city_data.groupby('PRIMARY_CATEGORY').size().reset_index(name='TOTAL_COMPETITORS')
    market_counts = market_counts.sort_values(by='TOTAL_COMPETITORS', ascending=False)

    # Step C: The Consultation Logic
    most_crowded = market_counts.iloc[0]
    least_crowded = market_counts.iloc[-1]

    # Step D: Let's grab the best supplier IN THIS SPECIFIC CITY
    best_suppliers = city_data[city_data['PRIMARY_CATEGORY'] == least_crowded['PRIMARY_CATEGORY']]
    first_supplier = best_suppliers.iloc[0]

    # 🚨 THE MAGIC STEP: Package everything into a dictionary instead of printing it!
    # This dictionary gets sent directly to your HTML page.
    return {
        "city": target_city.upper(),
        "avoid_category": most_crowded['PRIMARY_CATEGORY'],
        "avoid_competitors": most_crowded['TOTAL_COMPETITORS'],
        "recommend_category": least_crowded['PRIMARY_CATEGORY'],
        "recommend_competitors": least_crowded['TOTAL_COMPETITORS'],
        "supplier_name": first_supplier['STORE_NAME'],
        "supplier_contact": first_supplier['CONTACT_NUMBER'],
        "supplier_specialty": first_supplier['TOP_SELLING']
    }