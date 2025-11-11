from flask import Flask, render_template, request, redirect, url_for, session
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)

# ------------------- Главная -------------------
@app.route('/')
def index():
    if session.get('username'):
        return render_template('index.html', username=session['username'])
    return redirect(url_for('register'))

# ------------------- Регистрация -------------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        session['username'] = username
        session['email'] = email

        return redirect(url_for('index'))
    return render_template('register.html')

# ------------------- Ввод данных пользователя -------------------
@app.route('/user_data', methods=['GET', 'POST'])
def user_data():
    if not session.get('username'):
        return redirect(url_for('register'))

    if request.method == 'POST':
        session['age'] = request.form['age']
        session['weight'] = request.form['weight']
        session['height'] = request.form['height']
        session['activity_level'] = request.form['activity_level']
        return redirect(url_for('recommendations'))

    return render_template('user_data.html')

# ------------------- Рекомендации по калориям -------------------
@app.route('/recommendations')
def recommendations():
    if not session.get('username'):
        return redirect(url_for('register'))

    age = int(session.get('age', 25))
    weight = float(session.get('weight', 60))
    height = float(session.get('height', 165))
    activity_level = session.get('activity_level', 'medium')

    # Множитель активности
    if activity_level == 'low':
        multiplier = 1.2
    elif activity_level == 'medium':
        multiplier = 1.55
    elif activity_level == 'high':
        multiplier = 1.9
    else:
        multiplier = 1.4

    # Рассчет BMR
    if age < 30:
        bmr = 15.3 * weight + 679
    elif 30 <= age < 60:
        bmr = 11.6 * weight + 879
    else:
        bmr = 13.5 * weight + 487

    calories_needed = bmr * multiplier
    return render_template('recommendations.html', username=session['username'], calories_needed=int(calories_needed))

# ------------------- Совет и калькулятор -------------------
@app.route('/advice_and_calculator')
def advice_and_calculator():
    if not session.get('username'):
        return redirect(url_for('register'))
    return render_template('advice_and_calculator.html')

# ------------------- Рецепты -------------------
@app.route('/recipes')
def recipes():
    if not session.get('username'):
        return redirect(url_for('register'))

    recipes_list = []
    for i in range(1, 51):
        recipes_list.append({
            'name': f'Рецепт {i}',
            'calories_per_100g': 150,
            'ingredients': [f'Ингредиент {j}' for j in range(1, 4)],
            'instructions': f'Инструкция приготовления рецепта {i}'
        })
    return render_template('recipes.html', recipes=recipes_list)

# ------------------- Избранные рецепты -------------------
@app.route('/favorites')
def favorites():
    if not session.get('username'):
        return redirect(url_for('register'))
    favorite_recipes = session.get('favorites', [])
    return render_template('favorites.html', favorite_recipes=favorite_recipes)

@app.route('/add_to_favorites', methods=['POST'])
def add_to_favorites():
    recipe_name = request.form['recipe_name']
    if 'favorites' not in session:
        session['favorites'] = []
    if recipe_name not in session['favorites']:
        session['favorites'].append(recipe_name)
    session.modified = True
    return redirect(url_for('favorites'))

@app.route('/remove_from_favorites', methods=['POST'])
def remove_from_favorites():
    recipe_name = request.form['recipe_name']
    if recipe_name in session.get('favorites', []):
        session['favorites'].remove(recipe_name)
    session.modified = True
    return redirect(url_for('favorites'))

# ------------------- Прогресс -------------------
@app.route('/progress')
def progress():
    if not session.get('username'):
        return redirect(url_for('register'))
    progress_list = session.get('progress', [])
    return render_template('progress.html', progress_list=progress_list)

@app.route('/save_progress', methods=['POST'])
def save_progress():
    if 'progress' not in session:
        session['progress'] = []

    data = {
        'weight': request.form['weight'],
        'steps': request.form['steps'],
        'mood': request.form['mood']
    }
    session['progress'].append(data)
    session.modified = True
    return redirect(url_for('progress'))

# ------------------- Выход -------------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('register'))

# ------------------- Запуск -------------------
if __name__ == '__main__':
    app.run(debug=True)
