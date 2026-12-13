# Журнал рев'ю

## ЛР3

Таблиці ротації на момент роботи ще не було, тому за правилом кроку 6 взято
обидва запасні pull request курсу.

- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/3
  Запасний PR курсу. Найважливіше: зріз `items[offset:limit]` замість
  `items[offset : offset + limit]` ламає всі сторінки, крім першої, а тест
  `total >= 0` цього не ловить.
- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/4
  Запасний PR курсу. Найважливіше: PATCH неіснуючого id створює запис замість 404,
  оновлення не часткове, а `created_at` береться з часу імпорту модуля.

Власний PR рефакторингу: https://github.com/PRTSK557/engineering-culture-2026/pull/17.
Коментарів від інших до нього не надійшло.
