import os
from datetime import datetime, timedelta

from flask import Flask, request, jsonify, session, redirect, url_for, render_template
from pymongo import MongoClient
from bson import ObjectId
from werkzeug.security import generate_password_hash, check_password_hash


def create_app():
    app = Flask(__name__, static_folder="static", template_folder="templates")

    # Basic config
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-in-production")
    mongo_uri = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
    mongo_db_name = os.environ.get("MONGO_DB_NAME", "nutri_db")

    client = MongoClient(mongo_uri)
    db = client[mongo_db_name]

    users_col = db["users"]
    meals_col = db["meals"]
    nutrition_col = db["nutrition_table"]
    rda_col = db["rda"]

    # ----------------- Helpers ----------------- #

    def login_required(fn):
        def wrapper(*args, **kwargs):
            if "user_id" not in session:
                return redirect(url_for("index"))
            return fn(*args, **kwargs)

        wrapper.__name__ = fn.__name__
        return wrapper

    def mifflin_st_jeor(age, gender, height_cm, weight_kg):
        """
        Calculate BMR using Mifflin-St Jeor equation.
        Returns daily calorie target (no activity factor for MVP).
        """
        if gender.lower().startswith("m"):
            s = 5
        else:
            s = -161
        return 10 * weight_kg + 6.25 * height_cm - 5 * age + s

    def macro_split(goal):
        goal = goal.lower()
        if goal == "lose":
            return {"protein_pct": 0.30, "carbs_pct": 0.40, "fat_pct": 0.30}
        if goal == "gain":
            return {"protein_pct": 0.35, "carbs_pct": 0.45, "fat_pct": 0.20}
        # maintain default
        return {"protein_pct": 0.25, "carbs_pct": 0.50, "fat_pct": 0.25}

    def compute_targets(age, gender, height_cm, weight_kg, goal):
        calories = mifflin_st_jeor(age, gender, height_cm, weight_kg)
        split = macro_split(goal)
        # Convert macro calories to grams (protein/carb 4 kcal/g, fat 9 kcal/g)
        protein_g = calories * split["protein_pct"] / 4
        carbs_g = calories * split["carbs_pct"] / 4
        fat_g = calories * split["fat_pct"] / 9
        return {
            "daily_calorie_target": round(calories),
            "macro_targets": {
                "protein": round(protein_g),
                "carbs": round(carbs_g),
                "fat": round(fat_g),
            },
        }

    def current_user():
        uid = session.get("user_id")
        if not uid:
            return None
        return users_col.find_one({"_id": ObjectId(uid)})

    # ----------------- Page routes ----------------- #

    @app.route("/")
    def index():
        if "user_id" in session:
            return redirect(url_for("dashboard_page"))
        return render_template("index.html")

    @app.route("/signup-page")
    def signup_page():
        return render_template("signup.html")

    @app.route("/profile-page")
    @login_required
    def profile_page():
        return render_template("profile.html")

    @app.route("/add-meal-page")
    @login_required
    def add_meal_page():
        return render_template("add_meal.html")

    @app.route("/dashboard-page")
    @login_required
    def dashboard_page():
        return render_template("dashboard.html")

    # ----------------- Auth APIs ----------------- #

    @app.post("/signup")
    def signup():
        data = request.get_json() or request.form
        name = data.get("name", "").strip()
        email = data.get("email", "").strip().lower()
        password = data.get("password", "")

        if not (name and email and password):
            return jsonify({"error": "Missing fields"}), 400

        if users_col.find_one({"email": email}):
            return jsonify({"error": "Email already exists"}), 400

        hashed = generate_password_hash(password)
        user_doc = {
            "name": name,
            "email": email,
            "password": hashed,
        }
        res = users_col.insert_one(user_doc)
        session["user_id"] = str(res.inserted_id)
        return jsonify({"message": "Signup successful"})

    @app.post("/login")
    def login():
        data = request.get_json() or request.form
        email = data.get("email", "").strip().lower()
        password = data.get("password", "")

        user = users_col.find_one({"email": email})
        if not user or not check_password_hash(user["password"], password):
            return jsonify({"error": "Invalid credentials"}), 401

        session["user_id"] = str(user["_id"])
        return jsonify({"message": "Login successful"})

    @app.post("/logout")
    def logout():
        session.clear()
        return jsonify({"message": "Logged out"})

    # ----------------- Profile & Targets ----------------- #

    @app.post("/profile")
    @login_required
    def save_profile():
        data = request.get_json() or request.form
        age = int(data.get("age", 0))
        gender = data.get("gender", "")
        height = float(data.get("height", 0))  # cm
        weight = float(data.get("weight", 0))  # kg
        goal = data.get("goal", "maintain").lower()

        if not (age and gender and height and weight and goal):
            return jsonify({"error": "Missing fields"}), 400

        targets = compute_targets(age, gender, height, weight, goal)
        update = {
            "age": age,
            "gender": gender,
            "height": height,
            "weight": weight,
            "goal": goal,
            "daily_calorie_target": targets["daily_calorie_target"],
            "macro_targets": targets["macro_targets"],
        }

        uid = ObjectId(session["user_id"])
        users_col.update_one({"_id": uid}, {"$set": update})
        return jsonify({"message": "Profile saved", "targets": update})

    # ----------------- Nutrition & Meals ----------------- #

    def find_food(food_name):
        return nutrition_col.find_one({"food": {"$regex": f"^{food_name}$", "$options": "i"}})

    @app.post("/add-meal")
    @login_required
    def add_meal():
        data = request.get_json() or request.form
        food_name = data.get("food_name", "").strip()
        quantity = float(data.get("quantity", 0))
        date_str = data.get("date")  # optional

        if not food_name or quantity <= 0:
            return jsonify({"error": "Invalid input"}), 400

        food_doc = find_food(food_name)
        if not food_doc:
            return jsonify({"error": "Food not found in nutrition table"}), 404

        # Multiply nutrients by quantity
        nutrients_fields = ["calories", "protein", "carbs", "fat", "iron", "calcium"]
        nutrients = {}
        for field in nutrients_fields:
            if field in food_doc:
                nutrients[field] = float(food_doc[field]) * quantity

        if date_str:
            date = datetime.strptime(date_str, "%Y-%m-%d").date()
        else:
            date = datetime.utcnow().date()

        meal_doc = {
            "user_id": ObjectId(session["user_id"]),
            "food_name": food_doc["food"],
            "quantity": quantity,
            "nutrients": nutrients,
            "date": date.isoformat(),
        }
        meals_col.insert_one(meal_doc)
        return jsonify({"message": "Meal added", "meal": meal_doc})

    # ----------------- Summaries ----------------- #

    @app.get("/daily-summary")
    @login_required
    def daily_summary():
        date_str = request.args.get("date")
        if date_str:
            try:
                target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            except ValueError:
                return jsonify({"error": "Invalid date format"}), 400
        else:
            target_date = datetime.utcnow().date()

        uid = ObjectId(session["user_id"])
        day_str = target_date.isoformat()
        meals = list(meals_col.find({"user_id": uid, "date": day_str}))

        totals = {"calories": 0.0, "protein": 0.0, "carbs": 0.0, "fat": 0.0}
        for meal in meals:
            n = meal.get("nutrients", {})
            for k in totals.keys():
                totals[k] += float(n.get(k, 0.0))

        user = current_user()
        if not user or "daily_calorie_target" not in user or "macro_targets" not in user:
            return jsonify({"error": "Profile/targets not set"}), 400

        resp = {
            "calories": {
                "consumed": round(totals["calories"]),
                "required": user["daily_calorie_target"],
            },
            "protein": {
                "consumed": round(totals["protein"]),
                "required": user["macro_targets"]["protein"],
            },
            "carbs": {
                "consumed": round(totals["carbs"]),
                "required": user["macro_targets"]["carbs"],
            },
            "fat": {
                "consumed": round(totals["fat"]),
                "required": user["macro_targets"]["fat"],
            },
        }
        return jsonify(resp)

    @app.get("/weekly-summary")
    @login_required
    def weekly_summary():
        uid = ObjectId(session["user_id"])
        today = datetime.utcnow().date()
        start_date = today - timedelta(days=6)

        pipeline = [
            {
                "$match": {
                    "user_id": uid,
                    "date": {
                        "$gte": start_date.isoformat(),
                        "$lte": today.isoformat(),
                    },
                }
            },
            {
                "$group": {
                    "_id": "$date",
                    "calories": {"$sum": "$nutrients.calories"},
                    "protein": {"$sum": "$nutrients.protein"},
                }
            },
            {"$sort": {"_id": 1}},
        ]

        results = list(meals_col.aggregate(pipeline))
        # Ensure all 7 days are present
        by_date = {r["_id"]: r for r in results}
        days = []
        for i in range(7):
            d = start_date + timedelta(days=i)
            key = d.isoformat()
            rec = by_date.get(key, {"calories": 0, "protein": 0})
            days.append(
                {
                    "date": key,
                    "calories": round(float(rec.get("calories", 0) or 0)),
                    "protein": round(float(rec.get("protein", 0) or 0)),
                }
            )

        return jsonify({"days": days})

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)


