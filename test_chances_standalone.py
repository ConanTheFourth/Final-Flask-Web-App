import pandas as pd
import sqlite3

# Standalone version of calculate_survival_chances
def calculate_survival_chances_standalone(age, sex, pclass, embarked, sibsp=0, parch=0):
    try:
        df = pd.read_csv('titanic.csv')
        df['SibSp'] = pd.to_numeric(df['Siblings and Spouse'], errors='coerce').fillna(0)
        df['Parch'] = pd.to_numeric(df['Parents and Children'], errors='coerce').fillna(0)
        df['Age'] = pd.to_numeric(df['Age'], errors='coerce')
        df['Survived'] = pd.to_numeric(df['Survived'], errors='coerce')
        df['Sex'] = df['Sex'].str.upper().map({'MALE': 'M', 'FEMALE': 'F'})
        df['Pclass'] = pd.to_numeric(df['Pclass'], errors='coerce')
        df['Embarked'] = df['Embarked'].str.upper()
        
        mask = (
            (df['Sex'] == sex) &
            (df['Pclass'] == pclass) &
            (df['Embarked'] == embarked) &
            (df['Age'].notna()) &
            (abs(df['Age'] - age) <= 10) &
            (abs(df['SibSp'] - sibsp) <= 1) &
            (abs(df['Parch'] - parch) <= 1)
        )
        
        matching = df[mask]
        matches_count = len(matching)
        if matches_count > 0:
            survival_rate = matching['Survived'].mean()
            confidence = matching['Survived'].std() if matches_count > 1 else None
        else:
            mask_fallback = (
                (df['Sex'] == sex) &
                (df['Pclass'] == pclass)
            )
            fallback_df = df[mask_fallback]
            survival_rate = fallback_df['Survived'].mean() if len(fallback_df) > 0 else 0.38
            confidence = None
            matches_count = len(fallback_df)
        
        return {
            'survival_rate': float(survival_rate),
            'confidence': float(confidence) if confidence is not None else None,
            'matches_count': matches_count,
        }
    except Exception as e:
        print(f"Error: {e}")
        return {'survival_rate': 0.38, 'matches_count': 0}

# Test with sample from DB
print(calculate_survival_chances_standalone(age=17, sex='M', pclass=1, embarked='S', sibsp=2, parch=2))

