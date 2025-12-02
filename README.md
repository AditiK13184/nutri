## Nutrition Monitoring & Surveillance Web App (MVP)

**Stack:** Flask (Python), MongoDB (PyMongo), HTML/CSS/JS (Fetch API), Chart.js  

This MVP lets a user sign up, set a nutrition profile, log meals from a local MongoDB nutrition table, and see daily/weekly summaries.

### Setup

1. **Create virtual environment & install dependencies**

```bash
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

2. **Start MongoDB**

Make sure a MongoDB server is running locally (default `mongodb://localhost:27017`).

3. **Seed the nutrition table**

```bash
python seed_nutrition.py
```

This populates the `nutrition_table` collection with ~50 common foods.

4. **Run the app**

```bash
python app.py
```

Then open `http://localhost:5000` in your browser.

### Environment variables (optional)

- **`MONGO_URI`** – default `mongodb://localhost:27017`
- **`MONGO_DB_NAME`** – default `nutri_db`
- **`SECRET_KEY`** – Flask secret key (set a strong value in production)

### Core Endpoints

- `POST /signup` – Email/password signup
- `POST /login` – Email/password login
- `POST /profile` – Save age, gender, height, weight, goal and compute targets
- `POST /add-meal` – Log a meal by food name + quantity
- `GET /daily-summary?date=YYYY-MM-DD` – Daily macro summary vs targets
- `GET /weekly-summary` – Last 7 days calories & protein for Chart.js

### Frontend Pages

- `index.html` – Login
- `signup.html` – Registration
- `profile.html` – Profile & targets
- `add_meal.html` – Meal logging
- `dashboard.html` – Daily dashboard + weekly trend charts


