# CityFix — City Problem Reports

CityFix — це система для подання та опрацювання повідомлень про проблеми міської інфраструктури. Мешканці міста можуть повідомляти про пошкоджені дороги, несправне вуличне освітлення, сміття та інші проблеми, а працівники міських служб — розглядати повідомлення та контролювати їх усунення. Зараз такі повідомлення часто подаються телефоном або через різні канали зв'язку, через що їх складно відстежувати. CityFix забезпечує централізоване збереження повідомлень та дозволяє мешканцям відстежувати статус їх опрацювання.

| | |
|---|---|
| **Author** | Іжевський Юрій Геннадійович, ІПЗ-32 |
| **Roles** | Resident, City Service Worker |
| **Main use case** | UC1 Submit Problem Report |
| **Entity with a life cycle** | Report: Submitted → Accepted → InProgress → Resolved; Submitted → Rejected |
| **External system** | Maps Service |

## Labs

| Lab | What is in it | Page |
|---|---|---|
| 1 — Requirements | use case diagram; the specification of one use case | [docs/1-requirements](docs/1-requirements/README.md) |
| 2 — Structure and data | class diagram; ERD; how one maps to the other | [docs/2-structure](docs/2-structure/README.md) |
| 3 — Behavior | one sequence diagram; one state machine with its state-event table | [docs/3-behavior](docs/3-behavior/README.md) |
| 4 — Architecture | C4 model: system context and container views; one decision record | [docs/4-architecture](docs/4-architecture/README.md) |
| 5 — Build and check | the code of the main use case, and the code compared with the models | [docs/5-build](docs/5-build/README.md) |

How AI was used: [docs/ai-log.md](docs/ai-log.md).

## Business rules

| # | Rule |
|---|---|
| BR-1 | Повідомлення про проблему можна подати лише за наявності опису, категорії та дійсного місця розташування. |
| BR-2 | Працівник міської служби може прийняти або відхилити лише повідомлення зі статусом Submitted. |
| BR-3 | Лише користувач з роллю CityServiceWorker може змінювати статус повідомлення після його подання. |
| BR-4 | Кожне повідомлення повинно мати рівно одне місце розташування. |
| BR-5 | Розпочати усунення проблеми можна лише для повідомлення зі статусом Accepted. |
| BR-6 | Завершити усунення проблеми можна лише для повідомлення зі статусом InProgress. |
| BR-7 | Статуси Resolved та Rejected є кінцевими та не допускають подальших переходів. |
| BR-8 | Кожна успішна зміна статусу повідомлення повинна зберігатися в StatusHistory. |
