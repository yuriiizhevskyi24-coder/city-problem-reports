# Lab 3 — Behavior

## Sequence diagram: UC1 Submit Problem Report

```mermaid
sequenceDiagram
    actor Resident
    participant Web as Web App
    participant API
    participant Maps as Maps Service
    participant DB as Database

    Resident->>Web: Enter problem details
    Resident->>Web: Submit problem report
    Web->>API: POST /reports
    API->>API: Validate required data

    alt Required data is missing
        API-->>Web: 400 Bad Request
        Web-->>Resident: Show validation error
    else Required data is present
        API->>Maps: Validate location

        alt Location is invalid
            Maps-->>API: Invalid location
            API-->>Web: 400 Bad Request
            Web-->>Resident: Show location error
        else Maps Service is unavailable
            Maps-->>API: Service unavailable
            API-->>Web: 503 Service Unavailable
            Web-->>Resident: Suggest trying again later
        else Location is valid
            Maps-->>API: Valid location
            API->>DB: Save Report, Location and optional Attachment in transaction
            DB-->>API: Saved report ID
            API-->>Web: 201 Created, report ID and status Submitted
            Web-->>Resident: Show submission confirmation
        end
    end
```

How it follows the use case:

| Use case | In the diagram |
|---|---|
| Step 1 | Resident вводить опис, категорію, місце розташування та за бажанням додає фотографію. |
| Step 2 | Resident надсилає повідомлення, Web App виконує POST /reports. |
| Step 3 | API перевіряє наявність обов'язкових даних. |
| Step 4 | API звертається до Maps Service для перевірки місця розташування. |
| Step 5 | API зберігає Report зі статусом Submitted та пов'язані дані в Database. |
| Step 6 | API повертає 201 Created, а Web App показує підтвердження та ідентифікатор повідомлення. |
| Extension 3a | Гілка Required data is missing: повертається 400 Bad Request. |
| Extension 4a | Гілка Location is invalid: повертається 400 Bad Request. |
| Extension 4b | Гілка Maps Service is unavailable: повертається 503 Service Unavailable. |

## State machine: Report

```mermaid
stateDiagram-v2
    direction LR

    [*] --> Submitted : submitReport

    Submitted --> Accepted : acceptReport [CityServiceWorker]
    Submitted --> Rejected : rejectReport [CityServiceWorker]
    Accepted --> InProgress : startResolution [CityServiceWorker]
    InProgress --> Resolved : completeResolution [CityServiceWorker]

    Resolved --> [*]
    Rejected --> [*]
```

The states are the values of the enumeration in the [class diagram](../2-structure/README.md).

Початковий статус Report — Submitted. Подальші зміни статусу дозволені лише користувачам з роллю CityServiceWorker. Кожна успішна зміна статусу зберігається в StatusHistory.

Resolved та Rejected є кінцевими станами життєвого циклу Report.

## State-event table

| State / Event | acceptReport | rejectReport | startResolution | completeResolution |
|---|---|---|---|---|
| **Submitted** | → Accepted, if CityServiceWorker; else reject | → Rejected, if CityServiceWorker; else reject | reject | reject |
| **Accepted** | reject | reject | → InProgress, if CityServiceWorker; else reject | reject |
| **InProgress** | reject | reject | reject | → Resolved, if CityServiceWorker; else reject |
| **Resolved** | reject | reject | reject | reject |
| **Rejected** | reject | reject | reject | reject |

Подія submitReport створює новий Report зі статусом Submitted, тому вона не є подією зміни статусу вже наявного повідомлення.

У разі відхилення події поточний статус Report залишається незмінним, а запис у StatusHistory не створюється.

## Findings

| # | Cell | What the table showed | Decision |
|---|---|---|---|
| **F1** | Accepted × completeResolution | Працівник міської служби може спробувати завершити усунення проблеми, не розпочавши роботи. | Заборонити прямий перехід з Accepted до Resolved. У діаграмі передбачено обов'язковий проміжний стан InProgress. |
| **F2** | Rejected × acceptReport | Працівник може спробувати повторно прийняти вже відхилене повідомлення. | Визначити Rejected як кінцевий стан без можливості повторного прийняття. |
| **F3** | Resolved × startResolution | Працівник може спробувати повторно розпочати усунення вже вирішеної проблеми. | Визначити Resolved як кінцевий стан без подальших переходів. |

## Tests that follow from the model

| Test | Events | Expected | Covers |
|---|---|---|---|
| TC1 | submitReport → acceptReport → startResolution → completeResolution | Report має статус Resolved | Main path |
| TC2 | submitReport → rejectReport | Report має статус Rejected | Alternative path |
| TC3 | submitReport → acceptReport → completeResolution | Помилка, статус залишається Accepted | Accepted × completeResolution |
| TC4 | submitReport → rejectReport → acceptReport | Помилка, статус залишається Rejected | Rejected × acceptReport |
| TC5 | submitReport → acceptReport від користувача з роллю Resident | Помилка, статус залишається Submitted | Role guard |
| TC6 | submitReport з коректними даними | 201 Created, Report зі статусом Submitted | UC1 main success scenario |
| TC7 | submitReport без обов'язкових даних | 400 Bad Request, Report не створено | Extension 3a |
| TC8 | submitReport з недійсним місцем розташування | 400 Bad Request, Report не створено | Extension 4a |
| TC9 | submitReport при недоступному Maps Service | 503 Service Unavailable, Report не створено | Extension 4b |