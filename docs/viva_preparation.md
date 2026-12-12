# MealMate Viva Preparation Guide (40+ Questions)

**Student:** Shivam Gupta | **Roll No:** 29 | **Case Study:** 05 (Variant E – Kolkata)

## A. Basic Project Questions
1. **What is your project about?**  
   My project is MealMate, a food delivery management and analytics system for Kolkata built with Python and SQLite.
2. **Why did you choose this project?**  
   Food delivery startups handle thousands of orders monthly and need structured data management instead of scattered spreadsheets.
3. **What problem does it solve?**  
   It eliminates duplicate orders, billing errors, missing delivery timestamps, and lack of partner performance tracking.
4. **Why Kolkata?**  
   Kolkata is the assigned city for Variant E, modeled with 50 restaurants and ~4,500 monthly orders.
5. **What is the main business question?**  
   To identify which delivery partners have the best on-time record and calculate their performance-based bonus.

## B. Python & OOP Questions
6. **What is Python?** A high-level, interpreted programming language.
7. **What is OOP?** Object-Oriented Programming organizes code into classes and objects.
8. **What is a class?** A blueprint for creating objects.
9. **What is an object?** An instance of a class.
10. **What is inheritance?** A mechanism where a child class reuses attributes and methods of a parent class.
11. **How did you use inheritance in MealMate?**  
    `FullTimePartner` and `PartTimePartner` inherit from `DeliveryPartner` and override `calculate_payout()`.
12. **What is method overriding?** Redefining a parent class method in a child class with specialized logic.
13. **What is exception handling?** Managing runtime errors using `try`, `except`, and `finally`.
14. **What is CRUD?** Create, Read, Update, and Delete operations.
15. **Why use `pathlib`?** For clean, cross-platform file path handling on macOS/Linux/Windows.

## C. Database & SQL Questions
16. **What is SQLite?** A lightweight, file-based relational database engine.
17. **What is a Primary Key?** A column that uniquely identifies each row in a table.
18. **What is a Foreign Key?** A column that links two tables and enforces referential integrity.
19. **Why `PRAGMA foreign_keys = ON`?** SQLite disables foreign key enforcement by default, so this enables it.
20. **What is 3NF?** Third Normal Form: no transitive dependencies; every non-key attribute depends only on the primary key.
21. **What is `INNER JOIN`?** Returns only matching rows from both tables.
22. **What is `LEFT JOIN`?** Returns all rows from the left table and matching rows from the right table.
23. **What is `GROUP BY`?** Groups rows sharing a value for aggregate functions like `COUNT`, `SUM`, `AVG`.
24. **What is a CTE?** Common Table Expression (`WITH` clause) that creates a temporary named result set.
25. **What is `RANK()`?** A window function that assigns a rank to each row based on an ordering.
26. **What is a Running Total?** A cumulative sum computed across ordered rows using `SUM() OVER (ORDER BY ...)`.
27. **What is a `VIEW`?** A saved SQL query that acts like a virtual table.
28. **What is an `INDEX`?** A data structure that speeds up `SELECT` queries.
29. **What does `EXPLAIN QUERY PLAN` do?** Shows whether SQLite uses a full table scan or an index.
30. **Why use parameterized queries (`?`)?** To prevent SQL injection attacks.

## D. Pandas, ETL & Weather API Questions
31. **What is Pandas?** A Python library for data cleaning, manipulation, and analysis.
32. **How did you clean data in Pandas?** Using `drop_duplicates()`, `fillna()`, `str.strip().str.title()`, and `pd.to_datetime()`.
33. **What is ETL?** Extract, Transform, Load.
34. **How is your ETL re-runnable?** Using `INSERT OR IGNORE` and `ON CONFLICT DO UPDATE` so re-runs create zero duplicates.
35. **What is Open-Meteo?** A free weather API used to fetch Kolkata temperature, precipitation, and weather codes.
36. **Why integrate weather data?** To study the correlation between rain/weather and delivery delays.

## E. Testing & Code Quality Questions
37. **What is `pytest`?** A Python testing framework for automated unit and integration tests.
38. **What is a fixture?** A reusable setup function (like `temp_db` in `conftest.py`) for tests.
39. **What is `flake8`?** A Python linter that checks PEP8 style and syntax issues.
40. **What is `logging`?** Recording runtime events, errors, and ETL summaries to `logs/mealmate.log`.
41. **What is `requirements.txt`?** Lists all Python packages needed to run the project.
