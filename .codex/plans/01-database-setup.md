# 01 — Database setup implementation plan

Build the SQLite foundation for Spendly using only the standard library and Werkzeug.

## Implementation

1. In database/db.py, resolve spendly.db from the application root and exclude it from Git. Have get_db() return a fresh SQLite connection with sqlite3.Row access and foreign keys enabled.
2. In init_db(), create users before expenses with CREATE TABLE IF NOT EXISTS. Follow the column types, nullability, autoincrement IDs and timestamp defaults in [the specification](../01-database-setup.md). Enforce unique email and reference users.id from expenses.user_id.
3. In seed_db(), skip any populated users table. Otherwise insert Demo User (demo@spendly.com) with a Werkzeug hash of demo123. Use lastrowid and parameterized executemany() for the following current-month expenses with ISO dates.

| Day | Category | Amount | Description |
| --- | --- | ---: | --- |
| 1 | Food | 250.00 | Lunch |
| 4 | Transport | 120.00 | Cab ride |
| 7 | Bills | 1500.00 | Electricity bill |
| 10 | Health | 500.00 | Medicines |
| 13 | Entertainment | 350.00 | Movie tickets |
| 16 | Shopping | 1200.00 | Clothing |
| 20 | Other | 200.00 | Miscellaneous |
| 24 | Food | 450.00 | Dinner |

4. Use transactions for schema creation and seeding. Commit on success, roll back on errors, propagate exceptions and close connections.
5. Import all three helpers in app.py. Run init_db() then seed_db() inside the Flask application context immediately after app creation. Preserve routes, debug settings and port 5001.

## Verification

Run pytest and smoke-test startup against a temporary database. Inspect both schemas, named row access, foreign keys, password verification, expense dates, categories and ownership. Repeat startup and confirm counts stay at one user and eight expenses. Check that an existing user prevents seeding, a failed expense insert rolls back the demo user, and duplicate emails and orphan expenses raise integrity errors. Verify existing routes and Git exclusion of the database.

## Defaults

Sample amounts and descriptions are development examples. Keep authentication, CRUD, UI changes, migrations, new dependencies and permanent test files outside this step.
