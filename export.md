# Personal Expense Tracker

This Flask web app is a student project for learning how to build a personal spending tracker. The goal is for each user to sign in, record daily expenses, review spending history, and correct or delete entries.

## Current status

The app displays a homepage, a registration page, and a login page. The forms have no backend account handling yet. The app cannot authenticate users or save expenses.

| Feature | Status |
| --- | --- |
| Homepage | Implemented |
| Registration and login | Pages only |
| SQLite database | Setup instructions only |
| Profile and logout | Placeholder routes |
| Add, edit, and delete expenses | Placeholder routes |
| View spending history | Planned |

## Intended workflow

1. Register or sign in.
2. Open the profile and review past expenses.
3. Add a new expense, edit an entry, or delete one.
4. Save changes in SQLite so they are available at the next login.
5. Log out.

## Technologies

Python and Flask handle routing and render HTML templates. CSS provides styling, and JavaScript supports browser interactions. The project plans to use SQLite for storage. Its dependencies also include Werkzeug, pytest, and pytest-flask.

## Project structure

```text
expense-tracker/
├── app.py                Flask application and routes
├── requirements.txt      Python dependencies
├── database/
│   ├── __init__.py       Python package marker
│   └── db.py             Instructions for SQLite setup
├── static/
│   ├── css/style.css     Styles
│   └── js/main.js        Browser scripts
└── templates/
    ├── base.html         Shared page layout
    ├── landing.html      Homepage
    ├── login.html        Login page
    └── register.html     Registration page
```

## Learning goals

Completing the app gives students practice connecting forms to Flask routes, managing user sessions, and implementing create, read, update, and delete (CRUD) operations in SQLite.
