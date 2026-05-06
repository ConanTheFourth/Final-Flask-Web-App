from flask import Flask, render_template, request, jsonify, session, flash, redirect
from flask_sqlalchemy import SQLAlchemy
import os, csv, random
from pathlib import Path
import json
from datetime import datetime, timezone
import pandas as pd
from sqlalchemy import func

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-for-theme')
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', f'sqlite:///{os.path.abspath("instance/app.db")}')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

from flask import session

class Character(db.Model):
    __tablename__ = 'characters'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    age = db.Column(db.Integer, nullable=False)
    sex = db.Column(db.String(10), nullable=False)
    sibsp = db.Column(db.Integer, default=0)
    parch = db.Column(db.Integer, default=0)
    pclass = db.Column(db.Integer, nullable=False)
    embarked = db.Column(db.String(1), nullable=False)

LEADERBOARD_FILE = Path('leaderboard.json')

def load_leaderboard() -> list[dict]:
    if LEADERBOARD_FILE.exists():
        try:
            return json.loads(LEADERBOARD_FILE.read_text(encoding='utf-8'))
        except Exception:
            return []
    return []

def save_leaderboard(entries: list[dict]):
    LEADERBOARD_FILE.write_text(json.dumps(entries, indent=2), encoding='utf-8')

@app.before_request
def before_request():
    if 'theme' not in session:
        session['theme'] = 'light'
    if request.path == '/toggle_theme':
        return
    if request.method == 'GET' and request.args.get('theme'):
        session['theme'] = request.args.get('theme')

@app.route('/toggle_theme', methods=['POST'])
def toggle_theme():
    if session.get('theme') == 'light':
        session['theme'] = 'dark'
    else:
        session['theme'] = 'light'
    return jsonify({'theme': session['theme']})

@app.route('/')
def index():
    theme = session.get('theme', 'light')
    return render_template('index.html', theme=theme)

@app.route('/titanic-logs')
def titanic_logs():
    # load CSV
    with open('titanic.csv', newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        data = [dict(row) for row in reader]  # type: list[dict[str, str]]

    # helpers to coerce numeric values or return None for "Unknown"
    def to_float(val: str) -> float | None:
        try:
            v = val.strip()
            return None if v == '' or v.lower() == 'unknown' else float(v)
        except ValueError:
            return None

    def to_int(val: str) -> int | None:
        f = to_float(val)
        return int(f) if f is not None else None

    # read filters / sort parameters from query string
    q = request.args
    sort_by = q.get('sort_by', '')
    order = q.get('order', 'asc')

    # simple equality filters
    sex = q.get('sex', '').strip().lower()
    pclass = q.get('pclass', '').strip()
    embarked = q.get('embarked', '').strip().upper()
    survived = q.get('survived', '').strip()

    # range filters
    min_age = to_float(q.get('min_age', '')) if q.get('min_age') else None
    max_age = to_float(q.get('max_age', '')) if q.get('max_age') else None
    min_fare = to_float(q.get('min_fare', '')) if q.get('min_fare') else None
    max_fare = to_float(q.get('max_fare', '')) if q.get('max_fare') else None

    # substring / text filters
    name_contains = q.get('name_contains', '').strip().lower()

    def row_matches(row: dict[str, str]) -> bool:
        # sex
        if sex and row.get('Sex', '').strip().lower() != sex:
            return False
        # pclass
        if pclass and row.get('Pclass', '').strip() != pclass:
            return False
        # embarked
        if embarked and row.get('Embarked', '').strip().upper() != embarked:
            return False
        # survived
        if survived and row.get('Survived', '').strip() != survived:
            return False
        # age range
        age = to_float(row.get('Age', ''))
        if min_age is not None and (age is None or age < min_age):
            return False
        if max_age is not None and (age is None or age > max_age):
            return False
        # fare range
        fare = to_float(row.get('Fare', ''))
        if min_fare is not None and (fare is None or fare < min_fare):
            return False
        if max_fare is not None and (fare is None or fare > max_fare):
            return False
        # name contains
        if name_contains and name_contains not in row.get('Name', '').lower():
            return False
        return True

    # apply filters
    data = [r for r in data if row_matches(r)]

    # sorting
    if sort_by:
        numeric_fields = {'Age', 'Fare', 'Pclass', 'PassengerId', 'Survived'}
        def sort_key(row: dict[str, str]):
            val = row.get(sort_by, '')
            if sort_by in ('Age', 'Fare'):
                n = to_float(val)
            elif sort_by in ('Pclass', 'PassengerId', 'Survived'):
                n = to_int(val)
            else:
                n = None
            if n is not None:
                return (0, n)
            return (1, val.lower())
        data.sort(key=sort_key, reverse=(order == 'desc'))

    theme = session.get('theme', 'light')
    return render_template('titanic_logs.html', data=data, filters=request.args, theme=theme)

@app.route('/random_passenger')
def random_passenger():
    """Return a random passenger row from titanic.csv as JSON."""
    try:
        with open('titanic.csv', newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            rows = [dict(row) for row in reader]
    except Exception:
        return jsonify({'error': 'could not read data'}), 500

    if not rows:
        return jsonify({'error': 'no data available'}), 404

    row = random.choice(rows)
    return jsonify(row)

@app.route('/predict_survival')
def predict_survival():
    theme = session.get('theme', 'light')
    return render_template('predict_survival.html', theme=theme)

@app.route('/save_score', methods=['POST'])
def save_score():
    payload = request.get_json(silent=True) or request.form
    name = (payload.get('name') or '').strip()[:50]
    try:
        correct = int(payload.get('correct', 0))
        wrong = int(payload.get('wrong', 0))
    except ValueError:
        return jsonify({'error': 'invalid score values'}), 400
    if not name:
        return jsonify({'error': 'name required'}), 400

    entry = {
        'name': name,
        'correct': correct,
        'wrong': wrong,
        'timestamp': datetime.now(timezone.utc).isoformat()
    }

    entries = load_leaderboard()
    entries.append(entry)
    entries.sort(key=lambda e: (-e.get('correct', 0), e.get('wrong', 0), e.get('timestamp', '')))
    save_leaderboard(entries)
    return jsonify({'status': 'ok', 'entry': entry})

@app.route('/leaderboard')
def leaderboard():
    theme = session.get('theme', 'light')
    entries = load_leaderboard()
    return render_template('leaderboard.html', entries=entries, theme=theme)

@app.route('/character_stats', methods=['GET', 'POST'])
def character_stats():
    theme = session.get('theme', 'light')
    if request.method == 'POST':
        Character.query.delete()
        db.session.commit()
        flash('Database cleared! All fictional characters removed.', 'success')
        return redirect(url_for('character_stats'))
    
    db_stats = get_db_stats()
    chars = Character.query.order_by(Character.id.desc()).limit(20).all()
    chars_list = [{'id': c.id, 'name': c.name, 'age': c.age, 'sex': c.sex, 'pclass': c.pclass, 'sibsp': c.sibsp, 'parch': c.parch, 'embarked': c.embarked} for c in chars]
    for char_dict in chars_list:
        temp_char = Character(
            name=char_dict['name'],
            age=char_dict['age'],
            sex=char_dict['sex'],
            sibsp=char_dict['sibsp'],
            parch=char_dict['parch'],
            pclass=char_dict['pclass'],
            embarked=char_dict['embarked']
        )
        char_dict['chances'] = calculate_survival_chances(temp_char)
    return render_template('character_stats.html', db_stats=db_stats, chars=chars_list, theme=theme)

@app.route('/analytics')
def analytics():
    """Return simple aggregated survival analytics as JSON."""
    try:
        df = pd.read_csv('titanic.csv')
        total = len(df)
        overall_died = (df['Survived'] == 0).sum()

        def pct(part, whole):
            return round(100 * part / whole, 1) if whole else 0.0

        # By Pclass
        pclass_stats = {}
        for pc in [1, 2, 3]:
            subset = df[df['Pclass'] == pc]
            died = (subset['Survived'] == 0).sum()
            pclass_stats[str(pc)] = {'total': len(subset), 'died': died, 'died_pct': pct(died, len(subset))}

        # By Sex
        sex_stats = {}
        for s in ['male', 'female']:
            subset = df[df['Sex'].str.lower() == s]
            died = (subset['Survived'] == 0).sum()
            sex_stats[s] = {'total': len(subset), 'died': died, 'died_pct': pct(died, len(subset))}

        # By Embarked
        emb_stats = {}
        for e in ['S', 'C', 'Q']:
            subset = df[df['Embarked'] == e]
            died = (subset['Survived'] == 0).sum()
            emb_stats[e] = {'total': len(subset), 'died': died, 'died_pct': pct(died, len(subset))}

        return jsonify({
            'total_passengers': total,
            'overall_died': overall_died,
            'overall_died_pct': pct(overall_died, total),
            'by_pclass': pclass_stats,
            'by_sex': sex_stats,
            'by_embarked': emb_stats,
        })
    except Exception:
        return jsonify({'error': 'could not read data'}), 500

@app.route('/add_character', methods=['GET', 'POST'])
def add_character():
    theme = session.get('theme', 'light')
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        try:
            age = int(request.form.get('age', 0))
            sex = request.form.get('sex', '').strip().upper()
            sibsp = int(request.form.get('sibsp', 0))
            parch = int(request.form.get('parch', 0))
            pclass = int(request.form.get('pclass', 3))
            embarked = request.form.get('embarked', 'S').strip().upper()
        except ValueError:
            return render_template('add_character.html', error='Invalid numeric fields.', theme=theme)

        if not name or age <= 0 or sex not in ['M', 'F'] or pclass not in [1,2,3]:
            return render_template('add_character.html', error='Name required, age >0, sex M/F, pclass 1-3.', theme=theme)

        if Character.query.filter_by(name=name).first():
            return render_template('add_character.html', error='Name already exists.', theme=theme)

        character = Character(name=name, age=age, sex=sex, sibsp=sibsp, parch=parch, pclass=pclass, embarked=embarked)
        db.session.add(character)
        db.session.commit()
        db.session.refresh(character)

        chances = calculate_survival_chances(character)
        db_stats = get_db_stats()
        similar_chars = get_similar_chars(character)
        success = f"Successfully added {character.name}!"

        return render_template('add_character.html', success=success, chances=chances, db_stats=db_stats, similar_chars=similar_chars, theme=theme)

    return render_template('add_character.html', theme=theme)

def calculate_survival_chances(character: Character) -> dict:
    try:
        df = pd.read_csv('titanic.csv')
        # Clean data - map CSV headers
        df['SibSp'] = pd.to_numeric(df['Siblings and Spouse'], errors='coerce').fillna(0)
        df['Parch'] = pd.to_numeric(df['Parents and Children'], errors='coerce').fillna(0)
        df['Age'] = pd.to_numeric(df['Age'], errors='coerce')
        df['Survived'] = pd.to_numeric(df['Survived'], errors='coerce')
        df['Sex'] = df['Sex'].str.upper().map({'MALE': 'M', 'FEMALE': 'F'})
        df['Pclass'] = pd.to_numeric(df['Pclass'], errors='coerce')
        df['Embarked'] = df['Embarked'].str.upper()
        
        # Primary mask: exact sex/pclass/embarked, loose age/family
        mask = (
            (df['Sex'] == character.sex) &
            (df['Pclass'] == character.pclass) &
            (df['Embarked'] == character.embarked) &
            (df['Age'].notna()) &
            (abs(df['Age'] - character.age) <= 10) &
            (abs(df['SibSp'] - character.sibsp) <= 1) &
            (abs(df['Parch'] - character.parch) <= 1)
        )
        
        matching = df[mask]
        matches_count = len(matching)
        if matches_count > 0:
            survival_rate = matching['Survived'].mean()
            confidence = matching['Survived'].std() if matches_count > 1 else None
        else:
            # Fallback: sex/pclass only
            mask_fallback = (
                (df['Sex'] == character.sex) &
                (df['Pclass'] == character.pclass)
            )
            fallback_df = df[mask_fallback]
            survival_rate = fallback_df['Survived'].mean() if len(fallback_df) > 0 else 0.38
            confidence = None
            matches_count = len(fallback_df)
        
        return {
            'survival_rate': float(survival_rate),
            'confidence': float(confidence) if confidence is not None else None,
            'matches_count': matches_count,
            'character_features': f"Pclass{character.pclass} {character.sex} {character.embarked} age~{character.age}"
        }
    except Exception as e:
        print(f"Prediction error: {e}")
        return {'survival_rate': 0.38, 'confidence': None, 'matches_count': 0, 'character_features': 'Error'}

def get_db_stats() -> dict:
    """Get aggregate stats from DB characters."""
    total = db.session.query(func.count(Character.id)).scalar()
    avg_age = db.session.query(func.avg(Character.age)).scalar() or 0
    male_count = db.session.query(func.count(Character.id)).filter(Character.sex == 'M').scalar()
    female_count = total - male_count
    pclass_stats = {}
    for pc in [1,2,3]:
        count = db.session.query(func.count(Character.id)).filter(Character.pclass == pc).scalar()
        pclass_stats[pc] = {'count': count}
    return {
        'total_characters': total,
        'avg_age': round(float(avg_age), 1),
        'by_sex': {'M': male_count, 'F': female_count},
        'by_pclass': pclass_stats
    }

def get_similar_chars(character: Character, limit: int = 5) -> list[dict]:
    """Get top similar chars from DB. Return list of dicts."""
    from sqlalchemy import case
    age_diff = case(
        (Character.age >= character.age, Character.age - character.age),
        else_= character.age - Character.age
    )
    sibsp_diff = case(
        (Character.sibsp >= character.sibsp, Character.sibsp - character.sibsp),
        else_= character.sibsp - Character.sibsp
    )
    parch_diff = case(
        (Character.parch >= character.parch, Character.parch - character.parch),
        else_= character.parch - Character.parch
    )
    similars = db.session.query(Character).filter(
        Character.sex == character.sex,
        Character.pclass == character.pclass,
        Character.embarked == character.embarked,
        age_diff <= 10,
        sibsp_diff <= 1,
        parch_diff <= 1
    ).limit(limit).all()
    return [{'id': c.id, 'name': c.name, 'age': c.age, 'sibsp': c.sibsp, 'parch': c.parch} for c in similars]

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)

