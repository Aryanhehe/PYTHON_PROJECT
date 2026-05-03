# analysis/health_metrics.py
import numpy as np
from config import ACTIVITY_MULTIPLIERS, KCAL_PER_KG

def calculate_bmi(weight_kg,height_cm):
    h=height_cm/100.0
    return weight_kg/(h**2)

def bmi_category(bmi):
    if bmi<18.5:
        return "Underweight"
    elif bmi<25.0:
        return "Normal weight"
    elif bmi<30.0:
        return "Overweight"
    else:
        return "Obese"

def calculate_bmr(weight_kg,height_cm,age,gender):
    w=float(weight_kg)
    h=float(height_cm)
    a=float(age)

    if gender=="Male":
        bmr=88.36+(13.40*w)+(4.80*h)-(5.68*a)
    else:
        bmr=447.60+(9.25*w)+(3.10*h)-(4.33*a)

    return float(bmr)

def calculate_maintenance(bmr,activity_level):
    mult=ACTIVITY_MULTIPLIERS.get(activity_level,1.2)
    return bmr*mult

def calorie_balance(intake,maintenance):
    diff=intake-maintenance

    if diff>50:
        status="Surplus"
    elif diff<-50:
        status="Deficit"
    else:
        status="Maintenance"

    return {"difference":diff,"status":status}

def predict_weight(daily_diff):
    weekly=(daily_diff*7)/KCAL_PER_KG
    monthly=(daily_diff*30)/KCAL_PER_KG
    return {"weekly":weekly,"monthly":monthly}