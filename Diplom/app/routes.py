from flask import render_template_string, redirect, url_for, flash, request, get_flashed_messages
from flask_login import login_user, current_user, logout_user, login_required
from app import app, db, bcrypt
from app.models import User, Test, Question, Attempt
from datetime import datetime
from datetime import datetime, timedelta

# Базовый HTML шаблон
base_html = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} - LinguaGroup</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{
            max-width: 1200px;
            width: 95%;
            margin: 0 auto;
            background: white;
            padding: 30px 40px;
            border-radius: 10px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            margin-bottom: 20px;
            font-size: 28px;
            text-align: center;
        }}
        h2 {{
            color: #555;
            margin-bottom: 20px;
            font-size: 22px;
        }}
        .form-group {{
            margin-bottom: 20px;
        }}
        label {{
            display: block;
            margin-bottom: 5px;
            color: #555;
            font-weight: 500;
        }}
        input[type="text"], input[type="email"], input[type="password"], input[type="datetime-local"], textarea, select {{
            width: 100%;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 5px;
            font-size: 16px;
        }}
        input:focus, textarea:focus, select:focus {{
            outline: none;
            border-color: #667eea;
        }}
        .btn {{
            display: inline-block;
            padding: 10px 20px;
            background: #667eea;
            color: white;
            border: none;
            border-radius: 5px;
            font-size: 16px;
            cursor: pointer;
            text-decoration: none;
            text-align: center;
        }}
        .btn:hover {{
            background: #764ba2;
        }}
        .btn-secondary {{
            background: #6c757d;
        }}
        .btn-secondary:hover {{
            background: #5a6268;
        }}
        .nav-buttons {{
            display: flex;
            gap: 10px;
            justify-content: center;
            margin-top: 20px;
            flex-wrap: wrap;
        }}
        .links {{
            text-align: center;
            margin-top: 20px;
        }}
        .links a {{
            color: #667eea;
            text-decoration: none;
        }}
        .flash-messages {{
            margin-bottom: 20px;
        }}
        .flash-message {{
            padding: 12px;
            border-radius: 5px;
            margin-bottom: 10px;
            text-align: center;
        }}
        .flash-success {{
            background: #d4edda;
            color: #155724;
        }}
        .flash-error {{
            background: #f8d7da;
            color: #721c24;
        }}
        .flash-info {{
            background: #d1ecf1;
            color: #0c5460;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        th, td {{
            padding: 12px;
            text-align: center;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background: #667eea;
            color: white;
        }}
        tr:hover {{
            background: #f5f5f5;
        }}
        .profile-info {{
            text-align: center;
            margin-bottom: 30px;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 5px;
        }}
        textarea {{
            resize: vertical;
        }}
        small {{
            display: block;
            color: #666;
            margin-top: 5px;
            font-size: 12px;
        }}
    </style>
</head>
<body>
    <div class="container">
        {flash_messages}
        {content}
    </div>
</body>
</html>
"""


# Главная страница
@app.route('/')
@app.route('/index')
def index():
    # Получаем flash сообщения
    flash_messages = ''
    messages = get_flashed_messages(with_categories=True)
    for category, message in messages:
        flash_messages += f'<div class="flash-message flash-{category if category else "info"}">{message}</div>'
    if flash_messages:
        flash_messages = f'<div class="flash-messages">{flash_messages}</div>'

    content = """
    <h1>Добро пожаловать в LinguaGroup!</h1>
    <p style="text-align: center; color: #666; margin-bottom: 30px;">
        Платформа для групповой практики иностранных языков
    </p>
    <div class="nav-buttons">
        <a href="/login" class="btn">Войти</a>
        <a href="/register" class="btn btn-secondary">Регистрация</a>
    </div>
    """

    html = base_html.format(
        title='Главная',
        flash_messages=flash_messages,
        content=content
    )
    return render_template_string(html)


# Страница входа
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('profile'))

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()

        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            flash('Вход выполнен успешно!', 'success')
            return redirect(url_for('profile'))
        else:
            flash('Неверный email или пароль', 'error')

    # Получаем flash сообщения
    flash_messages = ''
    messages = get_flashed_messages(with_categories=True)
    for category, message in messages:
        flash_messages += f'<div class="flash-message flash-{category if category else "info"}">{message}</div>'
    if flash_messages:
        flash_messages = f'<div class="flash-messages">{flash_messages}</div>'

    content = """
    <h1>LinguaGroup</h1>
    <h2>Вход в аккаунт</h2>

    <form method="POST">
        <div class="form-group">
            <label for="email">Email</label>
            <input type="email" id="email" name="email" required placeholder="Введите ваш email">
        </div>

        <div class="form-group">
            <label for="password">Пароль</label>
            <input type="password" id="password" name="password" required placeholder="Введите пароль">
        </div>

        <button type="submit" class="btn">Войти</button>
    </form>

    <div class="links">
        <a href="/register">Нет аккаунта? Зарегистрироваться</a><br>
        <a href="/">Вернуться на главную</a>
    </div>
    """

    html = base_html.format(
        title='Вход',
        flash_messages=flash_messages,
        content=content
    )
    return render_template_string(html)


# Страница регистрации
@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('profile'))

    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if password != confirm_password:
            flash('Пароли не совпадают!', 'error')
        else:
            user_exists = User.query.filter_by(email=email).first()
            if user_exists:
                flash('Пользователь с таким email уже существует!', 'error')
            else:
                hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
                user = User(username=username, email=email, password=hashed_password)

                db.session.add(user)
                db.session.commit()

                flash('Регистрация прошла успешно! Теперь можно войти.', 'success')
                return redirect(url_for('login'))

    # Получаем flash сообщения
    flash_messages = ''
    messages = get_flashed_messages(with_categories=True)
    for category, message in messages:
        flash_messages += f'<div class="flash-message flash-{category if category else "info"}">{message}</div>'
    if flash_messages:
        flash_messages = f'<div class="flash-messages">{flash_messages}</div>'

    content = """
    <h1>LinguaGroup</h1>
    <h2>Регистрация</h2>

    <form method="POST">
        <div class="form-group">
            <label for="username">Имя пользователя</label>
            <input type="text" id="username" name="username" required placeholder="Придумайте имя">
        </div>

        <div class="form-group">
            <label for="email">Email</label>
            <input type="email" id="email" name="email" required placeholder="Введите email">
        </div>

        <div class="form-group">
            <label for="password">Пароль</label>
            <input type="password" id="password" name="password" required placeholder="Придумайте пароль">
        </div>

        <div class="form-group">
            <label for="confirm_password">Подтвердите пароль</label>
            <input type="password" id="confirm_password" name="confirm_password" required placeholder="Повторите пароль">
        </div>

        <button type="submit" class="btn">Зарегистрироваться</button>
    </form>

    <div class="links">
        <a href="/login">Уже есть аккаунт? Войти</a><br>
        <a href="/">Вернуться на главную</a>
    </div>
    """

    html = base_html.format(
        title='Регистрация',
        flash_messages=flash_messages,
        content=content
    )
    return render_template_string(html)


# Личный кабинет
# Личный кабинет
@app.route('/profile')
@login_required
def profile():
    # Получаем flash сообщения
    flash_messages = ''
    messages = get_flashed_messages(with_categories=True)
    for category, message in messages:
        flash_messages += f'<div class="flash-message flash-{category if category else "info"}">{message}</div>'
    if flash_messages:
        flash_messages = f'<div class="flash-messages">{flash_messages}</div>'

    content = f"""
    <h1>Личный кабинет</h1>

    <div class="profile-info">
        <p><strong>Имя пользователя:</strong> {current_user.username}</p>
        <p><strong>Email:</strong> {current_user.email}</p>
    </div>

    <div class="nav-buttons">
        <a href="/test/create" class="btn">📝 Создать тест</a>
        <a href="/test/join" class="btn btn-secondary">🔑 Открыть по коду</a>
        <a href="/my-results" class="btn">📊 Мои результаты</a>
        <a href="/my-tests" class="btn">📈 Мои тесты</a>
        <a href="/" class="btn btn-secondary">🏠 На главную</a>
        <a href="/logout" class="btn btn-secondary">🚪 Выйти</a>
    </div>
    """

    html = base_html.format(
        title='Личный кабинет',
        flash_messages=flash_messages,
        content=content
    )
    return render_template_string(html)


@app.route('/test/create', methods=['GET', 'POST'])
@login_required
def create_test():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        code = request.form.get('code').upper().replace(' ', '')
        deadline_str = request.form.get('deadline')

        # Проверка на уникальность кода
        existing = Test.query.filter_by(code=code).first()
        if existing:
            flash('Такой код уже существует! Придумайте другой.', 'error')
            return redirect(url_for('create_test'))

        # Обработка дедлайна
        deadline = None
        if deadline_str:
            from datetime import datetime
            deadline = datetime.strptime(deadline_str, '%Y-%m-%dT%H:%M')

        test = Test(
            title=title,
            description=description,
            code=code,
            deadline=deadline,
            created_by=current_user.id
        )
        db.session.add(test)
        db.session.commit()

        flash('Тест создан! Теперь добавьте вопросы.', 'success')
        return redirect(url_for('edit_test', test_id=test.id))

    # GET-запрос: показываем форму
    content = """
    <h1>Создать новый тест</h1>
    <form method="POST">
        <div class="form-group">
            <label>Название теста</label>
            <input type="text" name="title" required placeholder="Например: Irregular Verbs">
        </div>
        <div class="form-group">
            <label>Описание (необязательно)</label>
            <textarea name="description" rows="3" placeholder="О чём этот тест?"></textarea>
        </div>
        <div class="form-group">
            <label>Код-пароль</label>
            <input type="text" name="code" required placeholder="Например: VERBS42" 
                   style="text-transform:uppercase">
            <small>Другие будут вводить этот код, чтобы открыть тест</small>
        </div>
        <div class="form-group">
            <label>Дедлайн (необязательно)</label>
            <input type="datetime-local" name="deadline">
            <small>Если оставить пустым — тест будет доступен бессрочно</small>
        </div>
        <button type="submit" class="btn">Создать тест</button>
    </form>
    <p><a href="/profile">← Назад</a></p>
    """

    return render_template_string(
        base_html.format(
            title='Создание теста',
            flash_messages='',
            content=content
        )
    )


@app.route('/test/<int:test_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_test(test_id):
    test = Test.query.get_or_404(test_id)

    # Проверяем, что это создатель теста
    if test.created_by != current_user.id:
        flash('Это не ваш тест', 'error')
        return redirect(url_for('profile'))

    if request.method == 'POST':
        # Добавление нового вопроса
        text = request.form.get('text')
        option1 = request.form.get('option1')
        option2 = request.form.get('option2')
        option3 = request.form.get('option3')
        option4 = request.form.get('option4')
        correct = int(request.form.get('correct'))
        explanation = request.form.get('explanation')

        question = Question(
            text=text,
            option1=option1,
            option2=option2,
            option3=option3,
            option4=option4,
            correct=correct,
            explanation=explanation,
            test_id=test.id
        )
        db.session.add(question)
        db.session.commit()

        flash('Вопрос добавлен', 'success')
        return redirect(url_for('edit_test', test_id=test.id))

    # Показываем все вопросы теста
    questions_html = ''
    for q in test.questions:
        questions_html += f"""
        <div style="border:1px solid #ccc; padding:10px; margin-bottom:10px; border-radius:5px;">
            <p><strong>Вопрос:</strong> {q.text}</p>
            <p>1. {q.option1}</p>
            <p>2. {q.option2}</p>
            <p>3. {q.option3}</p>
            <p>4. {q.option4}</p>
            <p><strong>Правильный ответ:</strong> {q.correct}</p>
            <p><strong>Объяснение:</strong> {q.explanation or '—'}</p>
            <div style="margin-top:10px;">
                <a href="/question/{q.id}/edit" class="btn" style="background:#ffc107; color:#333; padding:5px 10px; font-size:14px;">✏️ Редактировать</a>
                <a href="/question/{q.id}/delete" class="btn" style="background:#dc3545; padding:5px 10px; font-size:14px;" onclick="return confirm('Вы уверены?')">🗑️ Удалить</a>
            </div>
        </div>
        """

    content = f"""
    <h1>Редактирование теста: {test.title}</h1>
    <p>Код: <strong>{test.code}</strong></p>
    <p><strong>Дедлайн:</strong> {test.deadline.strftime('%d.%m.%Y %H:%M') if test.deadline else 'Бессрочно'}</p>

    <h2>Добавить вопрос</h2>
    <form method="POST">
        <div class="form-group">
            <label>Текст вопроса</label>
            <input type="text" name="text" required>
        </div>
        <div class="form-group">
            <label>Вариант 1</label>
            <input type="text" name="option1" required>
        </div>
        <div class="form-group">
            <label>Вариант 2</label>
            <input type="text" name="option2" required>
        </div>
        <div class="form-group">
            <label>Вариант 3</label>
            <input type="text" name="option3" required>
        </div>
        <div class="form-group">
            <label>Вариант 4</label>
            <input type="text" name="option4" required>
        </div>
        <div class="form-group">
            <label>Правильный ответ (номер)</label>
            <select name="correct">
                <option value="1">Вариант 1</option>
                <option value="2">Вариант 2</option>
                <option value="3">Вариант 3</option>
                <option value="4">Вариант 4</option>
            </select>
        </div>
        <div class="form-group">
            <label>Объяснение правильного ответа</label>
            <textarea name="explanation" rows="3"></textarea>
        </div>
        <button type="submit" class="btn">Добавить вопрос</button>
    </form>

    <h2>Существующие вопросы</h2>
    {questions_html or '<p>Пока нет вопросов</p>'}

    <p><a href="/profile">← Завершить редактирование</a></p>
    """

    return render_template_string(
        base_html.format(
            title='Редактирование теста',
            flash_messages='',
            content=content
        )
    )


@app.route('/question/<int:question_id>/delete')
@login_required
def delete_question(question_id):
    question = Question.query.get_or_404(question_id)
    test = Test.query.get(question.test_id)

    # Проверяем, что текущий пользователь — создатель теста
    if test.created_by != current_user.id:
        flash('Вы не можете удалить вопрос из этого теста', 'error')
        return redirect(url_for('profile'))

    db.session.delete(question)
    db.session.commit()

    flash('Вопрос успешно удалён!', 'success')
    return redirect(url_for('edit_test', test_id=test.id))


@app.route('/question/<int:question_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_question(question_id):
    question = Question.query.get_or_404(question_id)
    test = Test.query.get(question.test_id)

    # Проверяем, что текущий пользователь — создатель теста
    if test.created_by != current_user.id:
        flash('Вы не можете редактировать вопрос из этого теста', 'error')
        return redirect(url_for('profile'))

    if request.method == 'POST':
        # Получаем данные из формы
        question.text = request.form.get('text')
        question.option1 = request.form.get('option1')
        question.option2 = request.form.get('option2')
        question.option3 = request.form.get('option3')
        question.option4 = request.form.get('option4')
        question.correct = int(request.form.get('correct'))
        question.explanation = request.form.get('explanation')

        db.session.commit()

        flash('Вопрос успешно обновлён!', 'success')
        return redirect(url_for('edit_test', test_id=test.id))

    # GET запрос — показываем форму с текущими данными вопроса
    content = f"""
    <h1>Редактирование вопроса</h1>
    <p>Тест: <strong>{test.title}</strong></p>

    <form method="POST">
        <div class="form-group">
            <label>Текст вопроса</label>
            <input type="text" name="text" value="{question.text}" required style="width:100%;">
        </div>

        <div class="form-group">
            <label>Вариант 1</label>
            <input type="text" name="option1" value="{question.option1}" required style="width:100%;">
        </div>

        <div class="form-group">
            <label>Вариант 2</label>
            <input type="text" name="option2" value="{question.option2}" required style="width:100%;">
        </div>

        <div class="form-group">
            <label>Вариант 3</label>
            <input type="text" name="option3" value="{question.option3}" required style="width:100%;">
        </div>

        <div class="form-group">
            <label>Вариант 4</label>
            <input type="text" name="option4" value="{question.option4}" required style="width:100%;">
        </div>

        <div class="form-group">
            <label>Правильный ответ</label>
            <select name="correct" style="width:100%; padding:10px;">
                <option value="1" {'selected' if question.correct == 1 else ''}>Вариант 1</option>
                <option value="2" {'selected' if question.correct == 2 else ''}>Вариант 2</option>
                <option value="3" {'selected' if question.correct == 3 else ''}>Вариант 3</option>
                <option value="4" {'selected' if question.correct == 4 else ''}>Вариант 4</option>
            </select>
        </div>

        <div class="form-group">
            <label>Объяснение правильного ответа</label>
            <textarea name="explanation" rows="4" style="width:100%;">{question.explanation or ''}</textarea>
        </div>

        <button type="submit" class="btn">💾 Сохранить изменения</button>
        <a href="/test/{test.id}/edit" class="btn btn-secondary">← Отмена</a>
    </form>
    """

    flash_messages = ''
    for category, message in get_flashed_messages(with_categories=True):
        flash_messages += f'<div class="flash-message flash-{category if category else "info"}">{message}</div>'
    if flash_messages:
        flash_messages = f'<div class="flash-messages">{flash_messages}</div>'

    return render_template_string(
        base_html.format(
            title='Редактирование вопроса',
            flash_messages=flash_messages,
            content=content
        )
    )


@app.route('/test/<int:test_id>/delete')
@login_required
def delete_test(test_id):
    test = Test.query.get_or_404(test_id)

    # Проверяем, что текущий пользователь — создатель теста
    if test.created_by != current_user.id:
        flash('Вы не можете удалить этот тест', 'error')
        return redirect(url_for('profile'))

    # Удаляем все попытки, связанные с тестом
    Attempt.query.filter_by(test_id=test.id).delete()

    # Удаляем все вопросы, связанные с тестом
    Question.query.filter_by(test_id=test.id).delete()

    # Удаляем сам тест
    db.session.delete(test)
    db.session.commit()

    flash(f'Тест "{test.title}" успешно удалён!', 'success')
    return redirect(url_for('my_tests'))


@app.route('/test/join', methods=['GET', 'POST'])
@login_required
def join_test():
    if request.method == 'POST':
        code = request.form.get('code').upper().replace(' ', '')

        # Ищем тест по коду
        test = Test.query.filter_by(code=code).first()

        # Проверяем дедлайн (без учёта UTC, просто сравниваем строки)
        if test.deadline:
            # Получаем текущее местное время
            now_local = datetime.now()
            # Сравниваем с дедлайном (который хранится как местное время)
            if now_local > test.deadline:
                flash('Срок прохождения этого теста истёк!', 'error')
                return redirect(url_for('join_test'))

        if not test:
            flash('Тест с таким кодом не найден', 'error')
            return redirect(url_for('join_test'))

        # Проверяем, не проходил ли уже пользователь этот тест
        attempt = Attempt.query.filter_by(
            user_id=current_user.id,
            test_id=test.id
        ).first()

        if attempt:
            flash('Вы уже проходили этот тест!', 'info')
            return redirect(url_for('test_result', test_id=test.id))

        # Всё хорошо — переходим к тесту
        return redirect(url_for('take_test', test_id=test.id))

    # GET запрос — показываем форму
    content = """
    <h1>Введите код теста</h1>

    <form method="POST">
        <div class="form-group">
            <label for="code">Код теста</label>
            <input type="text" id="code" name="code" required 
                   placeholder="Например: VERBS42" 
                   style="text-transform:uppercase; text-align:center; font-size:24px; letter-spacing:2px;">
        </div>
        <button type="submit" class="btn">🔑 Открыть тест</button>
    </form>

    <div class="links">
        <a href="/profile">← Назад</a>
    </div>
    """

    flash_messages = ''
    for category, message in get_flashed_messages(with_categories=True):
        flash_messages += f'<div class="flash-message flash-{category if category else "info"}">{message}</div>'
    if flash_messages:
        flash_messages = f'<div class="flash-messages">{flash_messages}</div>'

    return render_template_string(
        base_html.format(
            title='Вход по коду',
            flash_messages=flash_messages,
            content=content
        )
    )


@app.route('/test/<int:test_id>/take', methods=['GET', 'POST'])
@login_required
def take_test(test_id):
    test = Test.query.get_or_404(test_id)

    # Проверяем, не проходил ли уже пользователь этот тест
    attempt = Attempt.query.filter_by(
        user_id=current_user.id,
        test_id=test.id
    ).first()

    if attempt:
        flash('Вы уже проходили этот тест!', 'info')
        return redirect(url_for('test_result', test_id=test.id))

    if request.method == 'POST':
        # Подсчитываем результаты
        score = 0
        total = len(test.questions)

        for question in test.questions:
            answer = request.form.get(f'q_{question.id}')
            if answer and int(answer) == question.correct:
                score += 1

        # Сохраняем попытку
        attempt = Attempt(
            user_id=current_user.id,
            test_id=test.id,
            score=score,
            total=total
        )
        db.session.add(attempt)
        db.session.commit()

        return redirect(url_for('test_result', test_id=test.id))

    # GET запрос — показываем вопросы
    questions_html = ''
    for q in test.questions:
        questions_html += f"""
        <div class="form-group" style="border:1px solid #ddd; padding:15px; margin-bottom:20px; border-radius:5px;">
            <p><strong>Вопрос:</strong> {q.text}</p>

            <div style="margin:10px 0;">
                <label style="display:block; margin:5px 0;">
                    <input type="radio" name="q_{q.id}" value="1" required> 
                    {q.option1}
                </label>
                <label style="display:block; margin:5px 0;">
                    <input type="radio" name="q_{q.id}" value="2"> 
                    {q.option2}
                </label>
                <label style="display:block; margin:5px 0;">
                    <input type="radio" name="q_{q.id}" value="3"> 
                    {q.option3}
                </label>
                <label style="display:block; margin:5px 0;">
                    <input type="radio" name="q_{q.id}" value="4"> 
                    {q.option4}
                </label>
            </div>
        </div>
        """

    content = f"""
    <h1>Тест: {test.title}</h1>
    <p>{test.description or ''}</p>
    <p><strong>Всего вопросов:</strong> {len(test.questions)}</p>

    <form method="POST">
        {questions_html}

        <button type="submit" class="btn">Завершить тест</button>
    </form>

    <p><a href="/profile">← Отменить и выйти</a></p>
    """

    flash_messages = ''
    for category, message in get_flashed_messages(with_categories=True):
        flash_messages += f'<div class="flash-message flash-{category if category else "info"}">{message}</div>'
    if flash_messages:
        flash_messages = f'<div class="flash-messages">{flash_messages}</div>'

    return render_template_string(
        base_html.format(
            title=f'Прохождение: {test.title}',
            flash_messages=flash_messages,
            content=content
        )
    )


@app.route('/test/<int:test_id>/result')
@login_required
def test_result(test_id):
    test = Test.query.get_or_404(test_id)
    attempt = Attempt.query.filter_by(
        user_id=current_user.id,
        test_id=test.id
    ).first_or_404()

    content = f"""
    <h1>Результат теста: {test.title}</h1>

    <div style="text-align:center; font-size:24px; margin:30px 0;">
        <strong>{attempt.score} / {attempt.total}</strong>
    </div>

    <h2>Правильные ответы:</h2>
    """

    for q in test.questions:
        correct = getattr(q, f'option{q.correct}')
        content += f"""
        <div style="border:1px solid #ddd; padding:15px; margin-bottom:15px; border-radius:5px;">
            <p><strong>Вопрос:</strong> {q.text}</p>
            <p><strong>Правильный ответ:</strong> {correct}</p>
            <p><strong>Объяснение:</strong> {q.explanation or '—'}</p>
        </div>
        """

    content += """
    <div class="nav-buttons">
        <a href="/profile" class="btn">В личный кабинет</a>
        <a href="/" class="btn btn-secondary">На главную</a>
    </div>
    """

    flash_messages = ''
    for category, message in get_flashed_messages(with_categories=True):
        flash_messages += f'<div class="flash-message flash-{category if category else "info"}">{message}</div>'
    if flash_messages:
        flash_messages = f'<div class="flash-messages">{flash_messages}</div>'

    return render_template_string(
        base_html.format(
            title='Результат',
            flash_messages=flash_messages,
            content=content
        )
    )


@app.route('/my-results')
@login_required
def my_results():
    # Получаем все попытки текущего пользователя
    attempts = Attempt.query.filter_by(user_id=current_user.id).order_by(Attempt.date.desc()).all()

    if not attempts:
        content = """
        <h1>Мои результаты</h1>
        <p style="text-align:center; margin:30px 0;">Вы ещё не прошли ни одного теста.</p>
        <div class="nav-buttons">
            <a href="/test/join" class="btn">🔑 Пройти тест по коду</a>
            <a href="/profile" class="btn btn-secondary">← Назад</a>
        </div>
        """
    else:
        # Формируем таблицу с результатами
        table_rows = ''
        for a in attempts:
            test = Test.query.get(a.test_id)
            # Добавляем поправку часового пояса (+2 часа для Калининграда)
            local_date = a.date + timedelta(hours=2)
            table_rows += f"""
            <tr>
                <td>{test.title}</td>
                <td>{a.score} / {a.total}</td>
                <td>{local_date.strftime('%d.%m.%Y %H:%M')}</td>
                <td>
                    <a href="/test/{test.id}/result" class="btn" style="padding:5px 10px; font-size:14px;">
                        Посмотреть
                    </a>
                </td>
            </tr>
            """

        content = f"""
        <h1>Мои результаты</h1>

        <table style="width:100%; border-collapse:collapse; margin:20px 0;">
            <thead>
                <tr style="background:#667eea; color:white;">
                    <th style="padding:10px;">Тест</th>
                    <th style="padding:10px;">Результат</th>
                    <th style="padding:10px;">Дата</th>
                    <th style="padding:10px;">Действие</th>
                </tr>
            </thead>
            <tbody>
                {table_rows}
            </tbody>
        </table>

        <div class="nav-buttons">
            <a href="/test/join" class="btn">🔑 Пройти ещё тест</a>
            <a href="/profile" class="btn btn-secondary">← В личный кабинет</a>
        </div>
        """

    # Добавляем немного CSS для таблицы
    style = """
    <style>
        table {
            border: 1px solid #ddd;
            border-radius: 5px;
            overflow: hidden;
        }
        td {
            padding: 10px;
            text-align: center;
            border-bottom: 1px solid #ddd;
        }
        tr:hover {
            background: #f5f5f5;
        }
    </style>
    """

    flash_messages = ''
    for category, message in get_flashed_messages(with_categories=True):
        flash_messages += f'<div class="flash-message flash-{category if category else "info"}">{message}</div>'
    if flash_messages:
        flash_messages = f'<div class="flash-messages">{flash_messages}</div>'

    return render_template_string(
        base_html.format(
            title='Мои результаты',
            flash_messages=flash_messages,
            content=style + content
        )
    )


@app.route('/test/<int:test_id>/stats')
@login_required
def test_stats(test_id):
    test = Test.query.get_or_404(test_id)

    # Проверяем, что текущий пользователь — создатель теста
    if test.created_by != current_user.id:
        flash('Вы не можете смотреть статистику этого теста', 'error')
        return redirect(url_for('profile'))

    # Получаем все попытки прохождения этого теста
    attempts = Attempt.query.filter_by(test_id=test.id).order_by(Attempt.date.desc()).all()

    # Подсчитываем общую статистику
    total_attempts = len(attempts)
    avg_score = 0
    if total_attempts > 0:
        total_score = sum(a.score for a in attempts)
        avg_score = round(total_score / total_attempts, 1)

    # Формируем таблицу с результатами (ИСПРАВЛЕННЫЙ БЛОК)
    table_rows = ''
    for a in attempts:
        user = User.query.get(a.user_id)
        local_date = a.date + timedelta(hours=2)
        table_rows += '<tr>'
        table_rows += f'<td>{user.username}</td>'
        table_rows += f'<td>{a.score} / {a.total}</td>'
        table_rows += f'<td>{local_date.strftime("%d.%m.%Y %H:%M")}</td>'
        table_rows += f'<td><a href="/attempt/{a.id}/result" class="btn" style="padding:5px 10px; font-size:14px;">Подробнее</a></td>'
        table_rows += '</tr>'

    content = f"""
    <h1>Статистика теста: {test.title}</h1>

    <div style="display:flex; justify-content:space-between; margin:20px 0;">
        <div style="background:#667eea; color:white; padding:20px; border-radius:10px; text-align:center; flex:1; margin-right:10px;">
            <div style="font-size:24px; font-weight:bold;">{test.code}</div>
            <div>Код доступа</div>
        </div>
        <div style="background:#764ba2; color:white; padding:20px; border-radius:10px; text-align:center; flex:1; margin-left:10px;">
            <div style="font-size:24px; font-weight:bold;">{total_attempts}</div>
            <div>Всего попыток</div>
        </div>
        <div style="background:#28a745; color:white; padding:20px; border-radius:10px; text-align:center; flex:1; margin-left:10px;">
            <div style="font-size:16px; font-weight:bold;">{test.deadline.strftime('%d.%m.%Y %H:%M') if test.deadline else 'Бессрочно'}</div>
            <div>Дедлайн</div>
        </div>
    </div>

    <div style="background:#f8f9fa; padding:15px; border-radius:10px; margin-bottom:20px; text-align:center;">
        <div style="font-size:20px;"><strong>Средний результат:</strong> {avg_score} / {len(test.questions)}</div>
        <div style="font-size:14px; color:#666;">Количество вопросов: {len(test.questions)}</div>
    </div>

    <h2>Результаты участников</h2>

    <table style="width:100%; border-collapse:collapse; margin:20px 0;">
        <thead>
            <tr style="background:#667eea; color:white;">
                <th style="padding:10px;">Участник</th>
                <th style="padding:10px;">Результат</th>
                <th style="padding:10px;">Дата</th>
                <th style="padding:10px;">Действие</th>
             </tr>
        </thead>
        <tbody>
            {table_rows if table_rows else '<tr><td colspan="4" style="text-align:center;">Пока никто не прошёл этот тест</td></tr>'}
        </tbody>
    </table>

    <div class="nav-buttons">
        <a href="/test/{test.id}/edit" class="btn">✏️ Редактировать тест</a>
        <a href="/profile" class="btn btn-secondary">← В личный кабинет</a>
    </div>
    """

    # Добавляем CSS для таблицы
    style = """
    <style>
        table {
            border: 1px solid #ddd;
            border-radius: 5px;
            overflow: hidden;
            width: 100%;
        }
        th, td {
            padding: 12px;
            text-align: center;
            border-bottom: 1px solid #ddd;
        }
        tr:hover {
            background: #f5f5f5;
        }
    </style>
    """

    flash_messages = ''
    for category, message in get_flashed_messages(with_categories=True):
        flash_messages += f'<div class="flash-message flash-{category if category else "info"}">{message}</div>'
    if flash_messages:
        flash_messages = f'<div class="flash-messages">{flash_messages}</div>'

    return render_template_string(
        base_html.format(
            title=f'Статистика: {test.title}',
            flash_messages=flash_messages,
            content=style + content
        )
    )


@app.route('/my-tests')
@login_required
def my_tests():
    tests = Test.query.filter_by(created_by=current_user.id).order_by(Test.created_at.desc()).all()

    if not tests:
        content = """
        <h1>Мои тесты</h1>
        <p style="text-align:center; margin:30px 0;">Вы ещё не создали ни одного теста.</p>
        <div class="nav-buttons">
            <a href="/test/create" class="btn">📝 Создать первый тест</a>
            <a href="/profile" class="btn btn-secondary">← Назад</a>
        </div>
        """
    else:
        table_rows = ''
        for t in tests:
            attempts_count = Attempt.query.filter_by(test_id=t.id).count()
            questions_count = len(t.questions)
            deadline_str = t.deadline.strftime('%d.%m.%y %H:%M') if t.deadline else '∞'
            # Обрезаем длинные названия
            title_short = t.title[:25] + '...' if len(t.title) > 25 else t.title

            table_rows += f"""
            <tr style="border-bottom:1px solid #eee;">
                <td style="padding:10px 5px;">{title_short}</td>
                <td style="padding:10px 5px; font-family:monospace;">{t.code}</td>
                <td style="padding:10px 5px; font-size:13px;">{deadline_str}</td>
                <td style="padding:10px 5px; text-align:center;">{questions_count}</td>
                <td style="padding:10px 5px; text-align:center;">{attempts_count}</td>
                <td style="padding:10px 5px; white-space:nowrap;">
                    <a href="/test/{t.id}/stats" style="background:#17a2b8; color:white; padding:4px 8px; border-radius:4px; text-decoration:none; font-size:12px; margin:0 2px;">📈</a>
                    <a href="/test/{t.id}/edit" style="background:#ffc107; color:#333; padding:4px 8px; border-radius:4px; text-decoration:none; font-size:12px; margin:0 2px;">✏️</a>
                    <a href="/test/{t.id}/delete" style="background:#dc3545; color:white; padding:4px 8px; border-radius:4px; text-decoration:none; font-size:12px; margin:0 2px;" onclick="return confirm('Удалить тест "{t.title}"?')">🗑️</a>
                </td>
            </tr>
            """

        content = f"""
        <h1>Мои тесты</h1>

        <table style="width:100%; border-collapse:collapse; font-size:14px;">
            <thead>
                <tr style="background:#667eea; color:white;">
                    <th style="padding:10px 5px; text-align:left;">Название</th>
                    <th style="padding:10px 5px;">Код</th>
                    <th style="padding:10px 5px;">Дедлайн</th>
                    <th style="padding:10px 5px;">Вопр.</th>
                    <th style="padding:10px 5px;">Поп.</th>
                    <th style="padding:10px 5px;">Действия</th>
                </tr>
            </thead>
            <tbody>
                {table_rows}
            </tbody>
        </table>

        <div class="nav-buttons" style="margin-top:25px;">
            <a href="/test/create" class="btn">📝 Создать новый тест</a>
            <a href="/profile" class="btn btn-secondary">← В личный кабинет</a>
        </div>
        """

    flash_messages = ''
    for category, message in get_flashed_messages(with_categories=True):
        flash_messages += f'<div class="flash-message flash-{category if category else "info"}">{message}</div>'
    if flash_messages:
        flash_messages = f'<div class="flash-messages">{flash_messages}</div>'

    return render_template_string(
        base_html.format(
            title='Мои тесты',
            flash_messages=flash_messages,
            content=content
        )
    )


@app.route('/attempt/<int:attempt_id>/result')
@login_required
def attempt_result(attempt_id):
    attempt = Attempt.query.get_or_404(attempt_id)
    test = Test.query.get(attempt.test_id)

    # Проверяем, что пользователь либо создатель теста, либо владелец попытки
    if test.created_by != current_user.id and attempt.user_id != current_user.id:
        flash('У вас нет доступа к этому результату', 'error')
        return redirect(url_for('profile'))

    # Получаем все вопросы теста для отображения правильных ответов
    questions = Question.query.filter_by(test_id=test.id).all()

    # Добавляем поправку часового пояса (+2 часа для Калининграда)
    local_date = attempt.date + timedelta(hours=2)
    user = User.query.get(attempt.user_id)

    content = f"""
    <h1>Результат теста: {test.title}</h1>
    <p>Участник: {user.username}</p>
    <p>Дата прохождения: {local_date.strftime('%d.%m.%Y %H:%M')}</p>

    <div style="text-align:center; font-size:24px; margin:30px 0;">
        <strong>{attempt.score} / {attempt.total}</strong>
    </div>

    <h2>Правильные ответы:</h2>
    """

    for q in questions:
        correct_option = getattr(q, f'option{q.correct}')
        content += f"""
        <div style="border:1px solid #ddd; padding:15px; margin-bottom:15px; border-radius:5px;">
            <p><strong>Вопрос:</strong> {q.text}</p>
            <p><strong>Правильный ответ:</strong> {correct_option}</p>
            <p><strong>Объяснение:</strong> {q.explanation or '—'}</p>
        </div>
        """

    content += """
    <div class="nav-buttons">
        <a href="javascript:history.back()" class="btn">← Назад</a>
    </div>
    """

    flash_messages = ''
    for category, message in get_flashed_messages(with_categories=True):
        flash_messages += f'<div class="flash-message flash-{category if category else "info"}">{message}</div>'
    if flash_messages:
        flash_messages = f'<div class="flash-messages">{flash_messages}</div>'

    return render_template_string(
        base_html.format(
            title='Результат попытки',
            flash_messages=flash_messages,
            content=content
        )
    )

@app.route('/logout')
def logout():
    logout_user()
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('index'))