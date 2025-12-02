"""
Simple script to seed the `nutrition_table` collection with common foods.

Run once after setting MONGO_URI / MONGO_DB_NAME env vars or using defaults.
    python seed_nutrition.py
"""

import os

from pymongo import MongoClient


def get_db():
    mongo_uri = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
    mongo_db_name = os.environ.get("MONGO_DB_NAME", "nutri_db")
    client = MongoClient(mongo_uri)
    return client[mongo_db_name]


def main():
    db = get_db()
    col = db["nutrition_table"]

    if col.estimated_document_count() > 0:
        print("nutrition_table already has data, skipping.")
        return

    foods = [
        # Indian staples
        {"food": "chapati", "calories": 100, "protein": 3, "carbs": 18, "fat": 2, "iron": 1, "calcium": 10},
        {"food": "rice, cooked", "calories": 130, "protein": 2.5, "carbs": 28, "fat": 0.3, "iron": 0.2, "calcium": 10},
        {"food": "dal (lentil curry)", "calories": 180, "protein": 9, "carbs": 25, "fat": 4, "iron": 2, "calcium": 25},
        {"food": "idli", "calories": 60, "protein": 2, "carbs": 12, "fat": 0.4, "iron": 0.3, "calcium": 8},
        {"food": "dosa", "calories": 140, "protein": 3, "carbs": 20, "fat": 5, "iron": 0.5, "calcium": 15},
        {"food": "poha", "calories": 150, "protein": 3, "carbs": 27, "fat": 3, "iron": 1, "calcium": 15},
        {"food": "upma", "calories": 190, "protein": 5, "carbs": 28, "fat": 6, "iron": 1.5, "calcium": 20},
        {"food": "paratha", "calories": 180, "protein": 4, "carbs": 22, "fat": 8, "iron": 1, "calcium": 15},
        {"food": "sambar", "calories": 80, "protein": 3, "carbs": 10, "fat": 3, "iron": 1.2, "calcium": 20},
        {"food": "curd (plain yogurt)", "calories": 60, "protein": 3.5, "carbs": 4, "fat": 3, "iron": 0.1, "calcium": 120},
        # Proteins
        {"food": "boiled egg", "calories": 78, "protein": 6, "carbs": 0.6, "fat": 5.3, "iron": 0.6, "calcium": 25},
        {"food": "egg white", "calories": 17, "protein": 3.6, "carbs": 0.2, "fat": 0.05, "iron": 0, "calcium": 2},
        {"food": "chicken breast, cooked", "calories": 165, "protein": 31, "carbs": 0, "fat": 3.6, "iron": 1, "calcium": 15},
        {"food": "paneer", "calories": 260, "protein": 18, "carbs": 6, "fat": 20, "iron": 0.7, "calcium": 480},
        {"food": "tofu", "calories": 80, "protein": 8, "carbs": 2, "fat": 4, "iron": 1.6, "calcium": 180},
        {"food": "rajma (kidney beans, cooked)", "calories": 110, "protein": 7, "carbs": 19, "fat": 0.5, "iron": 2, "calcium": 25},
        {"food": "chole (chickpeas curry)", "calories": 210, "protein": 10, "carbs": 29, "fat": 6, "iron": 2.5, "calcium": 80},
        # Fruits
        {"food": "banana, medium", "calories": 105, "protein": 1.3, "carbs": 27, "fat": 0.3, "iron": 0.3, "calcium": 6},
        {"food": "apple, medium", "calories": 95, "protein": 0.5, "carbs": 25, "fat": 0.3, "iron": 0.2, "calcium": 11},
        {"food": "orange, medium", "calories": 62, "protein": 1.2, "carbs": 15, "fat": 0.2, "iron": 0.1, "calcium": 52},
        {"food": "grapes, 100g", "calories": 70, "protein": 0.6, "carbs": 18, "fat": 0.2, "iron": 0.3, "calcium": 10},
        {"food": "mango, 100g", "calories": 60, "protein": 0.8, "carbs": 15, "fat": 0.4, "iron": 0.2, "calcium": 11},
        # Vegetables
        {"food": "spinach, cooked 100g", "calories": 23, "protein": 2.9, "carbs": 3.6, "fat": 0.4, "iron": 2.7, "calcium": 99},
        {"food": "broccoli, cooked 100g", "calories": 55, "protein": 3.7, "carbs": 11, "fat": 0.6, "iron": 0.7, "calcium": 47},
        {"food": "carrot, 100g", "calories": 41, "protein": 0.9, "carbs": 10, "fat": 0.2, "iron": 0.3, "calcium": 33},
        {"food": "potato, boiled 100g", "calories": 87, "protein": 1.9, "carbs": 20, "fat": 0.1, "iron": 0.3, "calcium": 5},
        {"food": "tomato, 100g", "calories": 18, "protein": 0.9, "carbs": 3.9, "fat": 0.2, "iron": 0.3, "calcium": 10},
        # Snacks & others
        {"food": "almonds, 10 pieces", "calories": 70, "protein": 2.6, "carbs": 2.5, "fat": 6, "iron": 0.5, "calcium": 30},
        {"food": "peanuts, roasted 30g", "calories": 170, "protein": 7, "carbs": 6, "fat": 14, "iron": 1.3, "calcium": 30},
        {"food": "biscuit, 1 piece", "calories": 50, "protein": 1, "carbs": 7, "fat": 2, "iron": 0.2, "calcium": 5},
        {"food": "milk, 1 cup", "calories": 120, "protein": 8, "carbs": 12, "fat": 4.5, "iron": 0.1, "calcium": 300},
        {"food": "buttermilk, 1 glass", "calories": 40, "protein": 3, "carbs": 5, "fat": 1, "iron": 0.1, "calcium": 120},
        {"food": "tea with milk & sugar, 1 cup", "calories": 60, "protein": 2, "carbs": 9, "fat": 2, "iron": 0.1, "calcium": 80},
        {"food": "coffee with milk & sugar, 1 cup", "calories": 70, "protein": 2, "carbs": 10, "fat": 2.5, "iron": 0.2, "calcium": 90},
        # Western basics
        {"food": "oats, cooked 1 cup", "calories": 150, "protein": 6, "carbs": 27, "fat": 3, "iron": 1.7, "calcium": 20},
        {"food": "bread, 1 slice", "calories": 70, "protein": 3, "carbs": 13, "fat": 1, "iron": 0.7, "calcium": 30},
        {"food": "peanut butter, 1 tbsp", "calories": 95, "protein": 4, "carbs": 3, "fat": 8, "iron": 0.3, "calcium": 8},
        {"food": "white rice, 1 cup cooked", "calories": 205, "protein": 4.2, "carbs": 45, "fat": 0.4, "iron": 1.9, "calcium": 16},
        {"food": "brown rice, 1 cup cooked", "calories": 215, "protein": 5, "carbs": 45, "fat": 1.8, "iron": 0.8, "calcium": 20},
        {"food": "pasta, 1 cup cooked", "calories": 200, "protein": 7, "carbs": 40, "fat": 1, "iron": 1.3, "calcium": 10},
        {"food": "cheese, 1 slice", "calories": 70, "protein": 4, "carbs": 1, "fat": 6, "iron": 0.2, "calcium": 200},
        {"food": "yogurt, low-fat 100g", "calories": 59, "protein": 10, "carbs": 3.6, "fat": 0.4, "iron": 0.1, "calcium": 110},
        {"food": "butter, 1 tsp", "calories": 34, "protein": 0, "carbs": 0, "fat": 3.8, "iron": 0, "calcium": 1},
        {"food": "olive oil, 1 tsp", "calories": 40, "protein": 0, "carbs": 0, "fat": 4.5, "iron": 0, "calcium": 0},
        # Simple sweets
        {"food": "gulab jamun, 1 piece", "calories": 175, "protein": 3, "carbs": 30, "fat": 6, "iron": 0.2, "calcium": 60},
        {"food": "laddu, 1 piece", "calories": 150, "protein": 3, "carbs": 20, "fat": 7, "iron": 0.4, "calcium": 40},
        {"food": "chocolate, 1 small piece", "calories": 50, "protein": 0.6, "carbs": 6, "fat": 3, "iron": 0.3, "calcium": 10},
    ]

    result = col.insert_many(foods)
    print(f"Inserted {len(result.inserted_ids)} food items into nutrition_table.")


if __name__ == "__main__":
    main()


