# Lab004 · Issue Triage

Локальний Mini Issue Tracker. Один репозиторій, послідовні версії. Розпакуйте ZIP перед запуском. Python 3.12.16, залежності зафіксовані з окремого середовища. Перший запуск інсталяції потребує PyPI. На Windows 11 у cmd в корені цієї роботи:

    py -3.12 -m venv .venv
    .venv\Scripts\activate.bat
    python -m pip install -r requirements-lock.txt
    python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

Для Linux або macOS перші дві команди замініть на python3.12 -m venv .venv та source .venv/bin/activate. PowerShell може викликати .venv\Scripts\python.exe без активації. Зупинка Ctrl+C.

Відкрийте http://127.0.0.1:8000/ у браузері. Консоль працює без зовнішніх ресурсів. Виберіть POST /issues, натисніть «Виконати запит». Приклад тіла — {"title":"Save button"}. Очікуйте 201 та id, який автоматично підставиться в наступні запити. Призначте виконавця через PATCH, оберіть PATCH /issues/{id}/status, перевірте GET /issues. Додайте коментар і прочитайте його. Для комбінованого фільтра введіть status=IN_PROGRESS&priority=high. Перезапуск з тієї самої папки зберігає tracker.db. Swagger UI за /docs може вимагати інтернет для ресурсів. Схема доступна за /openapi.json.

Тести після активації середовища в окремому терміналі:

    python scripts/check_spec.py
    python -m pytest -q
    python -m ruff check app tests --select E4,E7,E9,F,I

Тести не використовують робочу БД. Лише навчальні дані. Автор коментаря є записом довідника, перевірки особи немає. Не публікуйте сервіс у мережі. Відтворення історії з history.bundle описано у VERSION.txt. Документація у docs/, результати у reports/.

## Відтворення ЛР3

Прочитайте docs/lab-03.md. Для звичайної перевірки запустіть T1 на чистій копії. Команда python -m scripts.probe покаже контрольні значення на окремій БД.

    python -m pytest --cov=app --cov-branch --cov-report=term-missing
    python -m bandit -r app

За потреби відновіть історію згідно з VERSION.txt. У трьох окремих тестових копіях lab03-verified застосуйте по одному git apply reports/lr3/m1.patch (аналогічно m2 та m3). Не запускайте змінені копії як робочий сервер. Перевірте python -m scripts.probe. Для T0 у кожній новій копії виконайте git restore --source=lab02-implemented -- tests, запустіть pytest. Відновіть git restore --source=lr3-tests -- tests та повторіть. Для M1 і M3 застосуйте відповідний m1-fix.patch або m3-fix.patch, повторіть тести й Bandit. Усі штатні файли app/ залишаються на R0.

## ЛР4 · автономна оцінка

Спочатку активуйте середовище. Команди з кореня:

    python -m pytest -q
    python scripts/evaluate_triage.py --dev
    python scripts/evaluate_triage.py
    python scripts/evaluate_triage.py --demo

Остання команда виконує сценарії A1–A4 і дві пари base/agent за допомогою двійника. Нові результати пишуться в reports/replay/, початкові збережено у reports/lr4/. У консолі створіть заявку, потім виконайте POST /issues/{id}/triage. За замовчуванням TRIAGE_PROVIDER=disabled, TRIAGE_MODE=base. Для демонстрації двох кроків у Windows cmd перед запуском сервера:

    set TRIAGE_PROVIDER=mock
    set TRIAGE_MODE=agent
    python -m uvicorn app.main:app --host 127.0.0.1

У PowerShell використайте $env:TRIAGE_PROVIDER="mock" і $env:TRIAGE_MODE="agent". На Linux додайте TRIAGE_PROVIDER=mock TRIAGE_MODE=agent перед командою python. Для повернення до базового алгоритму встановіть base. Зупиніть попередній сервер перед зміною налаштувань. Фіксований mock під час демонстрації завжди дає other/medium. Персоналізовані тестові сценарії задаються чергою MockLLM. Реальна модель не потрібна й не підключена.

Правила v1. Назва й опис переводяться в нижній регістр. Для кожного префікса картка отримує до одного бала. Зберігаємо до двох додатних результатів з порядком account → backend → frontend → other для рівності балів. Без збігів діє C-OTHER. Базова категорія — перша картка з уточненням явних ознак доступу, сервера та документації. Пріоритет high для ознак порушення доступу, втрати даних чи масового блокування без альтернативи. Для косметичних ознак та побажань low, інакше medium. Підсумок — перші 160 знаків опису. За порожнього опису додається зауваження про брак даних. Розпізнавання заперечень обмежене, остаточне рішення за людиною.

Для ЛР4 таблиця покриття ЛР3 стосується тега lab03-verified. Перед повторенням мутацій відновіть саме цю версію.

Версія v2 уточнює відмінки слова «втрата», випадки неможливості виконати дію всіма, незначне зміщення, описки в назві й явні ознаки «не порушено». Перший прогін v1 збережений у reports/lr4/test.jsonl. Відтворити його можна з тега lr4-first-run. Повторний прогін v2 у reports/lr4/v2/ використовує ті самі дані після перегляду помилок.
