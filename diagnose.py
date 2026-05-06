from app import app, db, Character, calculate_survival_chances, get_db_stats
from flask_sqlalchemy import SQLAlchemy

with app.app_context():
    print("=== DB Stats ===")
    print(f"Total characters: {get_db_stats()['total_characters']}")
    
    print("\n=== Recent characters ===")
    chars = Character.query.order_by(Character.id.desc()).limit(5).all()
    for c in chars:
        print(f"ID: {c.id}, Name: {c.name}, Age: {c.age}, Sex: {c.sex}, Pclass: {c.pclass}")
    
    if chars:
        print("\n=== Test prediction on first char ===")
        chances = calculate_survival_chances(chars[0])
        print(f"Chances: {chances}")
    else:
        print("No characters to test.")
    
    print("\n=== Raw query ===")
    result = db.engine.execute("SELECT COUNT(*) FROM characters").scalar()
    print(f"Raw count: {result}")

