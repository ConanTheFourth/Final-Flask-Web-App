from app_fixed import app, db, Character, calculate_survival_chances, get_db_stats
with app.app_context():
    print("DB stats:", get_db_stats())
    chars = Character.query.order_by(Character.id.desc()).limit(3).all()
    print("Chars count:", len(chars))
    for c in chars:
        print(f"Char: {c.name}, sex: '{c.sex}', pclass: {c.pclass}")
        temp_char = Character(name=c.name, age=c.age, sex=c.sex, sibsp=c.sibsp, parch=c.parch, pclass=c.pclass, embarked=c.embarked)
        chances = calculate_survival_chances(temp_char)
        print(f"Chances for {c.name}:", chances)

