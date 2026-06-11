# CrimeSphere — Crime Management System

A web-based Crime Management System built with **Flask** and **MySQL**, designed for police officers to manage crime records and for the public to look up crimes by locality.

## Features

### Officer Portal
- **Station Management** — Add, edit, and delete police stations
- **Officer Management** — Manage officer profiles linked to stations
- **Crime Management** — Log crimes with date, location, description, and status
- **Crime Type Management** — Maintain a catalog of crime categories
- **Locality Management** — Manage localities with city, state, and pincode
- **Criminal Management** — Track criminals and their crime counts
- **Participant Management** — Assign Victims and Witnesses to crimes
- **Crime–Criminal Association** — Link criminals to specific crimes
- **Reports & Analytics** — Visual charts for crime statistics, locality breakdowns, and trends over time

### User Portal
- Search crimes by locality name
- View crime details relevant to a specific area

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3, Flask |
| Database | MySQL (`mysql-connector-python`) |
| Analytics | Pandas, Matplotlib, Seaborn |
| Frontend | HTML5, CSS3, Jinja2 |

## Project Structure

```
crime-management-system/
├── app.py
├── templates/
│   ├── login.html
│   ├── register.html
│   ├── officer_dashboard.html
│   ├── user_dashboard.html
│   ├── manage_stations.html
│   ├── manage_officers.html
│   ├── manage_crimes.html
│   ├── manage_crime_types.html
│   ├── manage_localities.html
│   ├── manage_criminals.html
│   ├── manage_participants.html
│   ├── manage_crime_criminal.html
│   └── reports_and_analytics.html
└── static/
    └── images/
```

## Setup & Installation

### 1. Clone the repository
```bash
git clone https://github.com/Jesvin-py/crime-management-system.git
cd crime-management-system
```

### 2. Install dependencies
```bash
pip install flask mysql-connector-python pandas matplotlib seaborn
```

### 3. Configure the database

Open `app.py` and update the `create_connection()` function with your MySQL credentials:

```python
connection = mysql.connector.connect(
    host='localhost',
    user='your_mysql_user',
    password='your_password',
    database='Crime_management'
)
```

### 4. Run the application
```bash
python app.py
```

Visit `http://localhost:5002` in your browser.

## Database Tables

| Table | Description |
|-------|-------------|
| `users` | Public user accounts |
| `officers` | Officer login credentials |
| `Station` | Police stations |
| `Officer` | Officer profiles |
| `Crime` | Crime records |
| `Crime_Type` | Crime categories |
| `Locality` | Areas with city/state/pincode |
| `Criminal` | Criminal profiles |
| `Crime_Participants` | Victims and witnesses per crime |
| `Crime_Criminal` | Criminal-to-crime associations |
