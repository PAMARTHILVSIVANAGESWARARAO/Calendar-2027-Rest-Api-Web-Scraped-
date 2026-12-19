from flask import Flask , jsonify
import requests 
from bs4 import BeautifulSoup

app = Flask(__name__)


#Constants 
MONTHS = [
    "january", "february", "march", "april",
    "may", "june", "july", "august",
    "september", "october", "november", "december"
]
BASE_URL = "https://manatelugucalendar.com/calendar-telugu-2027/"

URLS = [f"{BASE_URL}{month}/" for month in MONTHS]

DATA = []
ID = 1
for url in URLS:
    RECORD = {}

    response = requests.get(url)
    
    soup  = BeautifulSoup(response.text , "lxml")

    #Month Number
    RECORD["id"] = ID

    current_month = MONTHS[ID-1]

    #Month Name
    RECORD["name"] = current_month

    image_url = f"https://manatelugucalendar.com/wp-content/uploads/2026/12/Mana-Telugu-Calendar-2027-{current_month.capitalize()}-Month-scaled.webp"

    # Calendar Image 
    RECORD["image"] = image_url

    # Telugu Festivals 
    telugu_festivals = soup.find("figure", class_="wp-block-table is-style-stripes")

    if telugu_festivals:
        raw_tags = telugu_festivals.find_all("td", class_="has-text-align-left")
        RECORD["telugu_festivals"] = [tag.get_text(strip=True) for tag in raw_tags]
        
    #Astrology Details 
    astrology_details = soup.find_all("figure", class_="wp-block-table is-style-stripes")[1]
    if astrology_details:
        raw_tags = astrology_details.find_all("td", class_="has-text-align-left")
        RECORD["astrology_details"] = [tag.get_text(strip=True) for tag in raw_tags]
        

    DATA.append(RECORD)
    ID+=1

    


@app.route("/", methods=["GET"])
def status():
    return jsonify(DATA), 200

if __name__ == "__main__":
    app.run(debug=True)