# Lab 2 — Structure and data

## Class diagram (domain model)

```mermaid
classDiagram
  direction LR

  class User {
    name
    email
    role : UserRole
  }

  class Report {
    description
    status : ReportStatus
    createdAt
  }

  class Category {
    name
  }

  class Location {
    address
    latitude
    longitude
  }

  class Attachment {
    filePath
    uploadedAt
  }

  class StatusHistory {
    previousStatus : ReportStatus
    newStatus : ReportStatus
    changedAt
  }

  class UserRole {
    <<enumeration>>
    Resident
    CityServiceWorker
  }

  class ReportStatus {
    <<enumeration>>
    Submitted
    Accepted
    InProgress
    Resolved
    Rejected
  }

  User "1" -- "0..*" Report : submits
  Category "1" -- "0..*" Report : classifies
  Report "1" -- "1" Location : has
  Report "1" -- "0..*" Attachment : contains
  Report "1" -- "0..*" StatusHistory : has
  User "1" -- "0..*" StatusHistory : records

  User ..> UserRole
  Report ..> ReportStatus
  StatusHistory ..> ReportStatus
```

How to read it:

- User може подати будь-яку кількість Report; кожен Report має рівно одного автора.
- Category може містити будь-яку кількість Report; кожен Report належить до однієї Category.
- Кожен Report має рівно один Location; кожен Location належить одному Report.
- Report може містити будь-яку кількість Attachment або не містити жодного; кожен Attachment належить одному Report.
- Report може мати будь-яку кількість записів StatusHistory; кожен запис StatusHistory належить одному Report.
- User може створити будь-яку кількість записів StatusHistory; кожен запис пов'язаний з одним User.

A rule that the diagram cannot show:

Лише User з роллю CityServiceWorker може змінювати статус Report після його подання. Прийняти або відхилити можна лише Report зі статусом Submitted.

## ERD

```mermaid
erDiagram
    users ||--o{ reports : submits
    categories ||--o{ reports : classifies
    reports ||--|| locations : has
    reports ||--o{ attachments : contains
    reports ||--o{ status_history : has
    users ||--o{ status_history : records

    users {
        integer id PK
        text name
        text email UK
        text role
    }

    reports {
        integer id PK
        integer user_id FK
        integer category_id FK
        text description
        text status
        datetime created_at
    }

    categories {
        integer id PK
        text name UK
    }

    locations {
        integer id PK
        integer report_id FK, UK
        text address
        real latitude
        real longitude
    }

    attachments {
        integer id PK
        integer report_id FK
        text file_path
        datetime uploaded_at
    }

    status_history {
        integer id PK
        integer report_id FK
        integer user_id FK
        text previous_status
        text new_status
        datetime changed_at
    }
```

## From the class diagram to the ERD

| In the class diagram | In the ERD | Rule used |
|---|---|---|
| class `User` | table `users` | Клас перетворюється на таблицю. |
| class `Report` | table `reports` | Клас перетворюється на таблицю. |
| class `Category` | table `categories` | Клас перетворюється на таблицю. |
| class `Location` | table `locations` | Клас перетворюється на таблицю. |
| class `Attachment` | table `attachments` | Клас перетворюється на таблицю. |
| class `StatusHistory` | table `status_history` | Клас перетворюється на таблицю. |
| `User "1" -- "0..*" Report` | `reports.user_id` FK | Зв'язок один-до-багатьох: зовнішній ключ розміщується на стороні багатьох. |
| `Category "1" -- "0..*" Report` | `reports.category_id` FK | Зв'язок один-до-багатьох. |
| `Report "1" -- "1" Location` | `locations.report_id` FK, UK | Зв'язок один-до-одного: зовнішній ключ має обмеження унікальності. |
| `Report "1" -- "0..*" Attachment` | `attachments.report_id` FK | Зв'язок один-до-багатьох. |
| `Report "1" -- "0..*" StatusHistory` | `status_history.report_id` FK | Зв'язок один-до-багатьох. |
| `User "1" -- "0..*" StatusHistory` | `status_history.user_id` FK | Зв'язок один-до-багатьох. |
| enum `UserRole` | `users.role` | Значення переліку зберігається як текстове поле з обмеженням допустимих значень. |
| enum `ReportStatus` | `reports.status`, `status_history.previous_status`, `status_history.new_status` | Значення переліку зберігаються як текстові поля з обмеженням допустимих значень. |
| Attributes in camelCase | Columns in snake_case | Назви атрибутів адаптуються до стилю бази даних. |
| Domain classes | `id` PK in each table | Для кожної таблиці додається первинний ключ. |

**A rule the ERD cannot express — and where it will be enforced:**

- BR-1: Report можна подати лише за наявності опису, категорії та дійсного місця розташування. Наявність обов'язкових даних перевірятиметься на рівні бізнес-логіки та обмежень бази даних, а дійсність місця розташування — через Maps Service перед збереженням Report.
- BR-2: Прийняти або відхилити Report може лише CityServiceWorker, якщо поточний статус Report — Submitted. Це правило забезпечуватиметься на рівні бізнес-логіки перед зміною статусу.
- Кожен Report повинен мати рівно один Location. Унікальний зовнішній ключ забезпечує наявність не більше одного Location для Report, а обов'язкова наявність Location забезпечуватиметься створенням обох записів в одній транзакції.