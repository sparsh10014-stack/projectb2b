import pandas as pd
from pytrends.request import TrendReq
import time

print("📈 Booting Regional Trend Tracker...")

# Connect to Google. hl specifies host language, tz specifies timezone offset
# tz=330 is the offset for India Standard Time (UTC+5:30)
pytrend = TrendReq(hl='en-IN', tz=330) 

# The materials you want to test (Max 5 at a time)
kw_list = ["Plastic Granules", "Sheet Metal", "Cardboard Packaging", "CNC Machining"]

print(f"Tracking keywords: {kw_list}")

try:
    # geo='IN-UP' restricts the data specifically to Uttar Pradesh
    # timeframe='today 3-m' looks at the last 3 months
    pytrend.build_payload(kw_list, timeframe='today 3-m', geo='IN-UP')
    
    # Fetch the historical indexed data for when the keywords were most searched
    trends_df = pytrend.interest_over_time()
    
    # Clean the dataframe
    if 'isPartial' in trends_df.columns:
        trends_df = trends_df.drop(columns=['isPartial'])
        
    print("\n✅ Trend Data Extracted successfully!")
    print(trends_df.tail()) # Shows the most recent weeks of demand scoring (0-100)
    
except Exception as e:
    print(f"🛑 Error fetching trends: {e}")