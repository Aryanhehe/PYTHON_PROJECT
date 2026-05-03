# analysis/nutrition.py
import pandas as pd
import numpy as np
from config import CSV_PATH, UNIT_GRAM, UNIT_PIECE


def load_food_data():
    try:
        df=pd.read_csv(CSV_PATH)
        return df
    except FileNotFoundError:
        return pd.DataFrame()


def get_food_names(df):
    if df.empty:
        return []
    return sorted(df["food_name"].tolist())


def get_food_row(df,food_name):
    row=df[df["food_name"].str.lower()==food_name.lower()]
    if row.empty:
        return None
    return row.iloc[0].to_dict()


def calculate_nutrition(food_row,quantity):
    unit_type=int(food_row["unit_type"])
    factor=(quantity/100.0) if unit_type==UNIT_GRAM else quantity

    return {
        "food_name":food_row["food_name"],
        "quantity":quantity,
        "unit_type":unit_type,
        "unit_label":food_row.get("unit_label",""),
        "calories": float(food_row["calories_per_unit"])*factor,
        "protein":  float(food_row["protein_per_unit"])*factor,
        "carbs":  float(food_row["carbs_per_unit"])*factor,
        "fat":    float(food_row["fat_per_unit"])*factor,
    }


def sum_nutrition(entries):
    if not entries:
        return {"calories":0.0,"protein":0.0,"carbs":0.0,"fat":0.0}

    arr=np.array([[e["calories"],e["protein"],e["carbs"],e["fat"]] for e in entries])
    t=arr.sum(axis=0)

    return {
        "calories":float(t[0]),
        "protein":float(t[1]),
        "carbs":float(t[2]),
        "fat":float(t[3]),
    }