# Telugu Calendar API 2027

A bilingual REST API providing Telugu calendar information for 2027, including daily Tithi (astrology), festivals, Gregorian dates and monthly calendar images. Built with Python, Flask and BeautifulSoup, it is designed for integration with web and mobile applications.


# API Url : <a href="https://calendar-2027-rest-api-web-scraped.onrender.com">`https://calendar-2027-rest-api-web-scraped.onrender.com`</a>

## Features

-   Complete calendar for all 12 months of 2027 (365 days).
-   Telugu and English festival and Tithi information.
-   Multiple festivals supported on a single day.
-   Monthly calendar image URLs.
-   Retrieve months by number or name.
-   Live scraped data and a separate local-data endpoint.
-   JSON responses and CORS support for frontend integration.

## Technology Stack

  Technology               Purpose
  ------------------------ -----------------------------------------
  Python                   Backend programming language
  Flask                    REST API and routing
  Flask-CORS               Cross-origin requests
  Requests                 Fetch source webpages
  BeautifulSoup4           Extract HTML table data
  lxml                     HTML parser
  calendar, datetime, re   Date generation, validation and parsing

## Getting Started

### Prerequisites

Python 3.10 or later is recommended, along with pip and an internet connection for startup scraping.

### Installation

``` bash
python -m venv .venv
source .venv/bin/activate
pip install flask flask-cors requests beautifulsoup4 lxml
```

On Windows, activate the environment with `.venv\Scripts\activate` instead.

Suggested project structure (assuming the supplied server code is saved as `app.py`):

``` text
telugu-calendar-api/
├── app.py
├── calendar_data.py
├── requirements.txt
└── README.md
```

`calendar_data.py` must export a JSON-serializable variable named `data` for `/get-all` to work. Its contents are not included in the supplied server code.

Suggested `requirements.txt`:

``` text
Flask
flask-cors
requests
beautifulsoup4
lxml
```

### Run the server

``` bash
python app.py
```

**Base URL:** `http://localhost:500`

The server listens on `0.0.0.0` at port **500**, not the standard Flask port 5000. On Linux, binding to port 500 may require additional permissions. If necessary, change the application port to 5000 and update the example URLs accordingly.

## API Reference

All endpoints use HTTP GET. No authentication, request body or query parameters are required by the supplied implementation. Responses are JSON when the route completes normally.

  -----------------------------------------------------------------------------------------------------------
  Method            Endpoint                        Description                             Success
  ----------------- ------------------------------- --------------------------------------- -----------------
  GET               `/`                             All scraped monthly records             200

  GET               `/health`                       API health message                      200

  GET               `/get-all`                      Data imported from `calendar_data.py`   200

  GET               `/months/<int:month_number>`    Retrieve a month by number              200

  GET               `/months/<string:month_name>`   Retrieve a month by English name        200
  -----------------------------------------------------------------------------------------------------------

The calendar examples below are illustrative, shortened responses, not verified live API output. Actual month objects contain every day of that month.

### 1. Get the complete calendar

**Method:** `GET`\
**URL:** `http://localhost:500/`

``` bash
curl http://localhost:500/
```

**Expected response --- 200 OK**

``` json
[
  {
    "id": 1,
    "name": "january",
    "image": "https://manatelugucalendar.com/wp-content/uploads/2026/12/Mana-Telugu-Calendar-2027-January-Month-scaled.webp",
    "total_days": 31,
    "days": [1, 2, 3],
    "daily_details": [
      {
        "dd": 1,
        "mm": 1,
        "yy": 2027,
        "astrology": {"te": "బహుళ నవమి", "en": "Krishna Navami"},
        "festivals": {"te": ["ఆంగ్ల సంవత్సరాది"], "en": ["New Year’s Day"]}
      }
    ]
  }
]
```

Returns an array of 12 month objects, ordered January through December. The example omits the remaining days and months for readability.

### 2. Health check

**Method:** `GET`\
**URL:** `http://localhost:500/health`

``` bash
curl http://localhost:500/health
```

**Expected response --- 200 OK**

``` json
{
  "message": "Api Running successfully"
}
```

This confirms the route is reachable. It does not independently check the upstream website or the local data file. Because scraping occurs before startup, the health route cannot respond until initialization succeeds.

### 3. Get local calendar data

**Method:** `GET`\
**URL:** `http://localhost:500/get-all`

``` bash
curl http://localhost:500/get-all
```

**Expected response --- 200 OK:** the JSON representation of `calendar_data.data`.

For example, if that variable stores the same calendar schema, the response is an array of month objects like endpoint 1. The exact response cannot be guaranteed without inspecting `calendar_data.py`.

If the module is missing or cannot be imported, the route can return a server error (500). This endpoint does not scrape the source website itself, although startup scraping still occurs before it is available.

### 4. Get a month by number

**Method:** `GET`\
**URL:** `http://localhost:500/months/1`

  Parameter      Type      Required   Description
  -------------- --------- ---------- --------------------------
  month_number   Integer   Yes        1--12, January--December

``` bash
curl http://localhost:500/months/1
```

**Expected response --- 200 OK**

``` json
{
  "id": 1,
  "name": "january",
  "image": "https://manatelugucalendar.com/wp-content/uploads/2026/12/Mana-Telugu-Calendar-2027-January-Month-scaled.webp",
  "total_days": 31,
  "days": [1, 2, 3],
  "daily_details": [
    {
      "dd": 1,
      "mm": 1,
      "yy": 2027,
      "astrology": {"te": "బహుళ నవమి", "en": "Krishna Navami"},
      "festivals": {"te": ["ఆంగ్ల సంవత్సరాది"], "en": ["New Year’s Day"]}
    }
  ]
}
```

Unlike the root endpoint, this returns a single object rather than an array.

**Invalid month:** `GET /months/13` --- 404 Not Found

``` json
{"error": "Month not found"}
```

### 5. Get a month by name

**Method:** `GET`\
**URL:** `http://localhost:500/months/january`

  Parameter    Type     Required   Description
  ------------ -------- ---------- -------------------------
  month_name   String   Yes        Full English month name

``` bash
curl http://localhost:500/months/January
```

**Expected response --- 200 OK:** the same single month object as `GET /months/1`.

Names are normalized using `strip().lower()`, so `January`, `JANUARY` and `january` are equivalent. Abbreviations such as `jan` are not supported.

**Invalid name:** `GET /months/unknown` --- 404 Not Found

``` json
{"error": "Month not found"}
```

## Response Schema

### Month object

  Field           Type            Description
  --------------- --------------- --------------------------------------
  id              Integer         Month number, 1--12
  name            String          Lowercase English month name
  image           String          Constructed calendar image URL
  total_days      Integer         Number of days in the month
  days            Integer array   All day numbers from 1 to total_days
  daily_details   Object array    Daily calendar records in date order

### Daily object

  Field          Type           Description
  -------------- -------------- ------------------------
  dd             Integer        Day of month
  mm             Integer        Month number
  yy             Integer        Year (2027)
  astrology.te   String         Telugu Tithi
  astrology.en   String         English Tithi
  festivals.te   String array   Telugu festival names
  festivals.en   String array   English festival names

A day without festival entries contains `"festivals": {"te": [], "en": []}`. Missing astrology entries remain empty strings. Festival fields are arrays even when only one festival exists. The two language arrays are populated independently, so their lengths need not match when translations are missing.

## Architecture and Data Flow

``` mermaid
flowchart TD
    A[Source calendar website] --> B[Requests: fetch 12 monthly pages]
    B --> C[BeautifulSoup and lxml]
    C --> D[Extract festival and astrology tables]
    D --> E[Validate dates and normalize languages]
    E --> F[Build monthly records]
    F --> G[In-memory DATA]
    G --> H[Flask REST endpoints]
    I[calendar_data.py] --> H
    H --> J[React / Mobile / API client]
```

### Internal Functions

  ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  Function                                                      Responsibility
  ------------------------------------------------------------- --------------------------------------------------------------------------------------------------------------
  `parse_date_day(value, expected_month)`                       Extract DD-MM-YYYY, validate the date, month and year, and return the day number

  `split_bilingual(value)`                                      Split Telugu and English text at `/`; leave English empty if no separator exists

  `parse_astrology_rows(values, daily_details, month_number)`   Process groups of three cells; extract Tithi before `–` and assign it to the corresponding day

  `parse_festival_rows(values, daily_details, month_number)`    Process date/festival pairs and append nonempty translations to festival arrays

  `build_month_record(month_number, soup)`                      Initialize every date, extract the first two matching tables, parse data and construct the month object

  `load_calendar_data()`                                        Fetch all 12 monthly pages sequentially, enforce a 20-second request timeout and assemble the yearly dataset
  ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------

### Data source

-   Website: [Mana Telugu Calendar](https://manatelugucalendar.com/)
-   Monthly page pattern: `https://manatelugucalendar.com/calendar-telugu-2027/{month}/`
-   Image pattern: `https://manatelugucalendar.com/wp-content/uploads/2026/12/Mana-Telugu-Calendar-2027-{Month}-Month-scaled.webp`

The scraper expects the first matching table to contain festivals and the second to contain astrology. It selects `figure.wp-block-table.is-style-stripes` and `td.has-text-align-left` elements. Images are referenced by constructed URLs, not downloaded or validated by the API.

## Frontend Integration

### JavaScript Fetch API

``` javascript
const BASE_URL = 'http://localhost:500';

async function getMonth(month) {
  const response = await fetch(`${BASE_URL}/months/${month}`);
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return response.json();
}

getMonth('january').then(console.log).catch(console.error);
```

### React Example (JSX)

``` jsx
import { useEffect, useState } from 'react';

export default function Calendar() {
  const [month, setMonth] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    fetch('http://localhost:500/months/1')
      .then(res => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then(setMonth)
      .catch(err => setError(err.message));
  }, []);

  if (error) return <p>{error}</p>;
  if (!month) return <p>Loading calendar...</p>;

  return (
    <div className="p-4">
      <h1 className="text-2xl font-bold capitalize">{month.name} 2027</h1>
      <div className="grid grid-cols-7 gap-2 mt-4">
        {month.daily_details.map(day => (
          <div key={day.dd} className="border rounded-lg p-2">
            <strong>{day.dd}</strong>
            <p>{day.astrology.te}</p>
            {day.festivals.te.map((festival, i) => (
              <p key={i} className="text-orange-600">{festival}</p>
            ))}
          </div>
        ))}
      </div>
    </div>
  );
}
```

This example assumes Tailwind CSS is configured. It displays daily records in a grid; weekday headings and leading blank cells must be added for a correctly aligned monthly calendar.

## HTTP Status Codes and Error Handling

  ---------------------------------------------------------------------------------------------------------------
  Status                  Meaning                 Current behavior
  ----------------------- ----------------------- ---------------------------------------------------------------
  200                     OK                      Successful endpoint response

  404                     Not Found               Invalid month or unknown route

  405                     Method Not Allowed      Unsupported methods, such as POST

  500                     Internal Server Error   Unhandled runtime errors, such as a missing local data module
  ---------------------------------------------------------------------------------------------------------------

Invalid month routes explicitly return JSON errors. Other Flask errors may use HTML responses. Startup failures from network errors, invalid dates or unexpected source HTML can prevent the server from starting rather than produce an HTTP error response.

## Testing

``` bash
curl -i http://localhost:500/health
curl -i http://localhost:500/
curl -i http://localhost:500/get-all
curl -i http://localhost:500/months/12
curl -i http://localhost:500/months/DECEMBER
curl -i http://localhost:500/months/13
curl -i http://localhost:500/months/unknown
```

Expected statuses, assuming successful initialization and an available local module: 200, 200, 200, 200, 200, 404, 404.

## Limitations and Production Considerations

-   The year is hardcoded to 2027; there is no year-selection endpoint.
-   All 12 pages are scraped sequentially at startup. Slow or unavailable upstream pages can delay or prevent startup.
-   `DATA` is cached in process memory and is not automatically refreshed.
-   Source HTML changes can break parsing. There is no retry or fallback logic.
-   CORS is enabled broadly; restrict allowed origins for production.
-   There is no authentication, rate limiting or persistent database in the supplied implementation.
-   Flask's development server is not intended for production. Use a production WSGI server such as Gunicorn on a suitable platform.
-   Check the source website's terms, scraping permissions and image reuse rights before public deployment.

## Future Enhancements

-   Date-specific endpoint such as `/dates/2027-01-01`.
-   Festival search and filtering by language or month.
-   Dynamic year selection and multilingual support.
-   Persistent caching, retries and scheduled data refresh.
-   OpenAPI/Swagger documentation and automated tests.
-   React frontend with personalized greetings, saved favorite days, festival reminders and localStorage preferences.

These are proposed enhancements, not implemented API features.

## Credits and License

Calendar information and referenced images originate from Mana Telugu Calendar. This project is an independent API implementation; no affiliation is implied. No project license was supplied. Add a license only after deciding how the code may be distributed and checking applicable third-party content rights.
