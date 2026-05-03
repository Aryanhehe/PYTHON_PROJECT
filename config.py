# config.py
import os

BASE_DIR=os.path.dirname(os.path.abspath(__file__))
CSV_PATH=os.path.join(BASE_DIR,"data","food_data.csv")

MONGO_URI="mongodb://localhost:27017/"
DB_NAME="nutrition_tracker"

APP_TITLE="Smart Nutrition Analyser"
APP_WIDTH=950
APP_HEIGHT=620

ACTIVITY_MULTIPLIERS={
    "Sedentary (little or no exercise)":1.2,
    "Light (1-3 days per week)":1.375,
    "Moderate (3-5 days per week)":1.55,
    "Active (6-7 days per week)":1.725,
    "Very Active (hard exercise daily)":1.9,
}

KCAL_PER_KG=7700


UNIT_GRAM=0
UNIT_PIECE=1