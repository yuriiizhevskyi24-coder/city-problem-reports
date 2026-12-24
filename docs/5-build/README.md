# Lab 5 — Build and check

## What was built

Я реалізував основний сценарій UC1 Submit Problem Report від отримання HTTP-запиту до перевірки даних, взаємодії з Maps Service та збереження повідомлення в базі даних SQLite.

Додатково реалізовано перегляд повідомлень, прийняття та відхилення повідомлень, початок і завершення усунення проблеми, перевірку ролей користувачів та збереження історії зміни статусів.

| File | What it is | Model it follows |
|---|---|---|
| `src/app.py` | REST API та обробка HTTP-запитів | Use-case diagram, Sequence diagram, C4 Container diagram |
| `src/database.py` | Підключення до бази даних та її ініціалізація | C4 Container diagram |
| `src/schema.sql` | Структура бази даних, обмеження та початкові дані | ERD, Domain class diagram |
| `src/services.py` | Бізнес-логіка, перевірка ролей та переходи між станами | Business rules, State machine, State-event table |
| `src/maps_service.py` | Симуляція зовнішнього сервісу перевірки місця розташування | Sequence diagram, ADR-001 |
| `tests/test_reports.py` | Автоматизовані тести основних та альтернативних сценаріїв | Test cases TC1–TC9 |

## How to run it

Для запуску необхідний Python 3.14. Проєкт розроблено та перевірено з Python 3.14.8, Flask 3.1.3, SQLite 3.50.4 та pytest 9.2.0.

Створення віртуального середовища:

```powershell
python -m venv .venv
```

Активація віртуального середовища у Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Встановлення залежностей:

```powershell
python -m pip install -r requirements.txt
```

Запуск застосунку:

```powershell
python -m src.app
```

Застосунок доступний за адресою http://127.0.0.1:8080.

База даних `instance/cityfix.db` створюється автоматично під час першого запуску.

Запуск автоматизованих тестів:

```powershell
python -m pytest -v
```

### Demonstration users

| X-User-Id | Name | Role |
|---|---|---|
| 1 | Resident One | Resident |
| 2 | Resident Two | Resident |
| 3 | City Worker | CityServiceWorker |

Для навчальної реалізації ідентифікація користувача здійснюється через HTTP-заголовок `X-User-Id`.

### REST API

| Method | Endpoint | Use case |
|---|---|---|
| POST | `/reports` | UC1 Submit Problem Report |
| GET | `/reports/{id}` | UC2 View Report Status |
| POST | `/reports/{id}/accept` | UC3 Review Problem Report |
| POST | `/reports/{id}/reject` | UC4 Reject Problem Report |
| POST | `/reports/{id}/start` | UC5 Start Problem Resolution |
| POST | `/reports/{id}/complete` | UC6 Complete Problem Resolution |

### Successful request

Подання повідомлення мешканцем:

```http
POST /reports
X-User-Id: 1
Content-Type: application/json
```

```json
{
  "description": "Large pothole on the road",
  "category_id": 1,
  "location": {
    "address": "Ivano-Frankivsk, Nezalezhnosti Street",
    "latitude": 48.9226,
    "longitude": 24.7111
  },
  "file_path": "photos/road-damage.jpg"
}
```

Response: `201 Created`

```json
{
  "id": 1,
  "status": "Submitted"
}
```

Повідомлення зберігається разом із місцем розташування та посиланням на фотографію. Ідентифікатор повідомлення залежить від поточного вмісту бази даних.

### Refused request

Спроба мешканця прийняти повідомлення:

```http
POST /reports/1/accept
X-User-Id: 1
```

Response: `403 Forbidden`

```json
{
  "error": "Access denied"
}
```

Система відхиляє запит, оскільки змінювати статус повідомлення може лише користувач із роллю CityServiceWorker.

## The state machine in the code

Допустимі переходи між станами визначаються у файлі `src/services.py` за допомогою таблиці `TRANSITIONS` та функції `next_status()`.

```python
TRANSITIONS = {
    ("Submitted", "acceptReport"): "Accepted",
    ("Submitted", "rejectReport"): "Rejected",
    ("Accepted", "startResolution"): "InProgress",
    ("InProgress", "completeResolution"): "Resolved",
}

def next_status(current_status, event, role):
    if role != "CityServiceWorker":
        raise ServiceError("Access denied", 403)
    target = TRANSITIONS.get((current_status, event))
    if target is None:
        raise ServiceError("Invalid status transition", 409)
    return target
```

Функція перевіряє роль користувача та допустимість переходу відповідно до таблиці переходів третьої лабораторної роботи.

Після успішного переходу функція `change_report_status()` оновлює статус повідомлення та додає запис до `status_history` в межах однієї транзакції.

## Automated tests

| Test case | Test function | Result |
|---|---|---|
| TC1 | `test_full_report_lifecycle` | Passed |
| TC2 | `test_reject_report` | Passed |
| TC3 | `test_cannot_skip_state` | Passed |
| TC4 | `test_cannot_reopen_report` | Passed |
| TC5 | `test_resident_cannot_change_status` | Passed |
| TC6 | `test_submit_report` | Passed |
| TC7 | `test_missing_required_data` | Passed |
| TC8 | `test_invalid_location` | Passed |
| TC9 | `test_maps_service_unavailable` | Passed |
| Additional | `test_resident_cannot_view_another_report` | Passed |
| Additional | `test_missing_user_id` | Passed |
| Additional | `test_invalid_category` | Passed |
| Additional | `test_submit_without_attachment` | Passed |

TC4 виконується окремо для двох кінцевих станів: Resolved та Rejected.

Для кожного тесту створюється окрема тимчасова база даних, тому автоматизовані тести не змінюють основну базу даних застосунку.

Усі автоматизовані тести пройшли успішно.

## Code against the models

| # | In the models | In the code | Verdict | Decision |
|---|---|---|---|---|
| 1 | UC1 Submit Problem Report | POST `/reports` та функція `submit_report()` | Convergence | Залишити без змін |
| 2 | Шість сутностей ERD | Шість відповідних таблиць у `schema.sql` | Convergence | Залишити без змін |
| 3 | П'ять станів Report та допустимі переходи | `TRANSITIONS` та `next_status()` | Convergence | Залишити без змін |
| 4 | Перевірка ролі CityServiceWorker | Перевірка ролі перед зміною статусу | Convergence | Залишити без змін |
| 5 | Перевірка місця розташування перед збереженням відповідно до ADR-001 | Виклик Maps Service перед створенням Report | Convergence | Залишити без змін |
| 6 | Збереження історії зміни статусів | Таблиця `status_history` та функція `change_report_status()` | Convergence | Залишити без змін |
| 7 | Web App у C4 Container diagram | Реалізовано лише REST API | Absence | Прийняти, оскільки для перевірки бізнес-логіки достатньо API |
| 8 | Зовнішній Maps Service | Локальна симуляція перевірки адреси та координат | Absence | Прийняти для навчальної реалізації без інтеграції із зовнішнім API |
| 9 | Авторизований Resident у передумові UC1 | Ідентифікація через заголовок `X-User-Id` без повноцінної автентифікації | Absence | Прийняти як спрощення навчальної реалізації |
| 10 | Можливість додавання фотографії | Збереження шляху до файлу без завантаження самого файлу | Absence | Прийняти, оскільки достатньо продемонструвати зв'язок Report та Attachment |
| 11 | Перегляд статусу повідомлення мешканцем | Додаткова перевірка належності повідомлення користувачу | Divergence | Прийняти як додаткове обмеження доступу |
| 12 | Вибір категорії під час подання повідомлення | Перевірка існування категорії та початковий набір категорій | Convergence | Залишити без змін |

**What the comparison showed.** Порівняння показало, що реалізована бізнес-логіка відповідає основним вимогам, структурі даних та моделі поведінки системи. Виявлені відмінності пов'язані переважно зі спрощенням навчальної реалізації, зокрема відсутністю графічного інтерфейсу, повноцінної автентифікації та інтеграції із зовнішнім Maps Service. Автоматизовані тести підтвердили коректність перевірених основних та альтернативних сценаріїв.
