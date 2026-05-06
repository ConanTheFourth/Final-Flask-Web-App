import pandas as pd
from app import calculate_survival_chances, Character

# Create sample char from DB sample
temp_char = Character(name='Test', age=17, sex='M', sibsp=2, parch=2, pclass=1, embarked='S')
print("Sample char created")

chances = calculate_survival_chances(temp_char)
print("Prediction result:", chances)
print(f"Survival rate: {chances.get('survival_rate', 'MISSING')}")
print(f"Matches: {chances.get('matches_count', 'MISSING')}")

