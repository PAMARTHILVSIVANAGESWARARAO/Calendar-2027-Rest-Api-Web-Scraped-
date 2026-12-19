import calendar
import re
from datetime import date

import requests
from bs4 import BeautifulSoup
from flask import Flask, jsonify
from flask_cors import CORS

import os

app = Flask(__name__)
CORS(app)


YEAR = 2027
MONTHS = [
    "january", "february", "march", "april",
    "may", "june", "july", "august",
    "september", "october", "november", "december",
]
BASE_URL = f"https://manatelugucalendar.com/calendar-telugu-{YEAR}/"
IMAGE_BASE_URL = (
    "https://manatelugucalendar.com/wp-content/uploads/2026/12/"
    "Mana-Telugu-Calendar-2027-"
)


def parse_date_day(value, expected_month):
    match = re.match(r"^\s*(\d{2})-(\d{2})-(\d{4})", value)
    if not match:
        raise ValueError(f"Expected a date in DD-MM-YYYY format: {value!r}")

    day, month, year = map(int, match.groups())
    try:
        date(year, month, day)
    except ValueError as error:
        raise ValueError(f"Invalid date in calendar data: {value!r}") from error

    if month != expected_month or year != YEAR:
        raise ValueError(f"Unexpected date for {MONTHS[expected_month - 1]}: {value!r}")
    return day


def split_bilingual(value):
    parts = value.split(" / ", maxsplit=1)
    if len(parts) == 1:
        return {"te": parts[0].strip(), "en": ""}
    return {"te": parts[0].strip(), "en": parts[1].strip()}


def parse_astrology_rows(values, daily_details, month_number):
    if len(values) % 3:
        raise ValueError("Astrology data must contain date, label, and value for each day")

    for index in range(0, len(values), 3):
        day = parse_date_day(values[index], month_number)
        tithi = values[index + 2].split(" – ", maxsplit=1)[0].strip()
        daily_details[day - 1]["astrology"] = split_bilingual(tithi)


def parse_festival_rows(values, daily_details, month_number):
    if len(values) % 2:
        raise ValueError("Festival data must contain a date and a festival for each entry")

    for index in range(0, len(values), 2):
        day = parse_date_day(values[index], month_number)
        festival = split_bilingual(values[index + 1])
        localized_festivals = daily_details[day - 1]["festivals"]

        for language in ("te", "en"):
            if festival[language]:
                localized_festivals[language].append(festival[language])


def build_month_record(month_number, soup):
    month_name = MONTHS[month_number - 1]
    total_days = calendar.monthrange(YEAR, month_number)[1]
    daily_details = [
        {
            "dd": day,
            "mm": month_number,
            "yy": YEAR,
            "astrology": {"te": "", "en": ""},
            "festivals": {"te": [], "en": []},
        }
        for day in range(1, total_days + 1)
    ]

    tables = soup.find_all("figure", class_="wp-block-table is-style-stripes")
    if len(tables) < 2:
        raise ValueError(f"Expected festival and astrology tables for {month_name}")

    festival_values = [
        tag.get_text(strip=True)
        for tag in tables[0].find_all("td", class_="has-text-align-left")
    ]
    astrology_values = [
        tag.get_text(strip=True)
        for tag in tables[1].find_all("td", class_="has-text-align-left")
    ]

    parse_astrology_rows(astrology_values, daily_details, month_number)
    parse_festival_rows(festival_values, daily_details, month_number)

    return {
        "id": month_number,
        "name": month_name,
        "image": f"{IMAGE_BASE_URL}{month_name.capitalize()}-Month-scaled.webp",
        "total_days": total_days,
        "days": list(range(1, total_days + 1)),
        "daily_details": daily_details,
    }


def load_calendar_data():
    data = []
    for month_number, month_name in enumerate(MONTHS, start=1):
        response = requests.get(f"{BASE_URL}{month_name}/", timeout=20)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "lxml")
        data.append(build_month_record(month_number, soup))
    return data


DATA = load_calendar_data()


@app.route("/", methods=["GET"])
def status():
    return jsonify(DATA), 200

@app.route("/health" , methods=["GET"])
def health():
    return jsonify({"message" : "Api Running successfully"}) , 200 

@app.route("/get-all" , methods=["GET"])
def get_all():
    from calendar_data import data
    return jsonify(data) , 200


@app.route("/months/<int:month_number>", methods=["GET"])
def get_month_by_number(month_number):
    if not 1 <= month_number <= len(DATA):
        return jsonify({"error": "Month not found"}), 404
    return jsonify(DATA[month_number - 1]), 200


@app.route("/months/<string:month_name>", methods=["GET"])
def get_month_by_name(month_name):
    normalized_name = month_name.strip().lower()
    month = next((item for item in DATA if item["name"] == normalized_name), None)
    if month is None:
        return jsonify({"error": "Month not found"}), 404
    return jsonify(month), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
