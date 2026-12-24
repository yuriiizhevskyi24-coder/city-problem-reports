# Lab 1 — Requirements

## Use case diagram

![Use case diagram](use-case-diagram.svg)

Source: [use-case-diagram.puml](use-case-diagram.puml)

| Actor | Kind | What they want from the system |
|---|---|---|
| **Resident** | primary, a person | Подавати повідомлення про міські проблеми та відстежувати статус їх опрацювання. |
| **City Service Worker** | primary, a person | Розглядати повідомлення, приймати або відхиляти їх та контролювати усунення проблем. |
| **Maps Service** | supporting, an external system | Перевіряти дійсність місця розташування проблеми. |

## Use case specification: UC1 Submit Problem Report

| Field | Content |
|---|---|
| **Primary actor** | Resident |
| **Level** | user goal |
| **Precondition** | Resident авторизований у системі. |
| **Success guarantee** | У системі збережено новий Report зі статусом Submitted, пов'язаний із Resident, категорією та перевіреним місцем розташування. |

**Main success scenario**

1. Resident вводить опис проблеми, вибирає категорію та вказує місце розташування. За бажанням додає фотографію.
2. Resident надсилає повідомлення.
3. System перевіряє наявність обов'язкових даних.
4. System перевіряє місце розташування через Maps Service та отримує підтвердження його дійсності.
5. System створює та зберігає Report зі статусом Submitted, пов'язуючи його з Resident.
6. System повідомляє Resident про успішне подання повідомлення та надає його ідентифікатор.

**Extensions**

- **3a.** Відсутні обов'язкові дані:
  System повідомляє про необхідність заповнення обов'язкових полів. Report не створюється. Сценарій завершується.

- **4a.** Maps Service визначив місце розташування як недійсне:
  System повідомляє про некоректне місце розташування. Report не створюється. Сценарій завершується.

- **4b.** Maps Service недоступний:
  System повідомляє про неможливість перевірити місце розташування та пропонує повторити спробу пізніше. Report не створюється. Сценарій завершується.

**Words used above.**

- **Report** — повідомлення мешканця про проблему міської інфраструктури.
- **Submitted** — початковий статус успішно поданого повідомлення, яке очікує на розгляд працівником міської служби.
- **Maps Service** — зовнішній сервіс перевірки місця розташування проблеми.