# Spec: Login and Logout

## Overview
Step 03 lets account holders sign in, stay signed in across requests and sign out from any page. It connects the existing login form to SQLite and establishes the session that the upcoming profile and expense pages will use.

## Depends on
Step 01 provides the users table and seeded demo account. Step 02 provides registration for the new-account flow. Registration is currently on `feature/registration-01` and must be integrated before testing that flow on this branch.

## Routes
- `GET /login` — show the existing form or redirect signed-in users to `/` — public
- `POST /login` — verify credentials and redirect to `/` on success or redisplay the form with an error — public
- `POST /logout` — replace the GET placeholder, clear the session and redirect to `/login` — logged-in

## Database changes
No database changes. Read the existing `users.id`, `email` and `password_hash` fields.

## Templates
- **Create:** None.
- **Modify:** `templates/login.html` — retain escaped email after errors, leave the password empty and include a CSRF token.
- **Modify:** `templates/base.html` — show a POST sign-out form with a CSRF token in place of guest navigation when signed in.
- **Modify:** `templates/landing.html` — hide both registration prompts when signed in.

## Files to change
- `app.py` — configure Flask sessions, validate CSRF tokens and implement login and logout.
- `database/db.py` — add a user lookup by email.
- `templates/login.html`, `templates/base.html`, `templates/landing.html` — apply the changes above.
- `static/css/style.css` — match the sign-out button to the existing navigation.

## Files to create
- `tests/test_login_and_logout.py` — test the routes with Flask's test client and a temporary SQLite database.

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs. Use `get_db()`, parameterised queries only and close each connection.
- Passwords are hashed with Werkzeug. Verify with `check_password_hash()`. Trim and lowercase email only. Preserve the password exactly and accept existing short demo credentials.
- Reject missing fields server-side. Use the same error for unknown email and incorrect password. Never log or redisplay passwords.
- Load a stable secret key from the environment. Use HttpOnly and SameSite=Lax cookies, with Secure enabled under HTTPS. Validate a random session-bound CSRF token on both POST forms before changing authentication state.
- Clear the session on successful login before setting `session["user_id"]`. Store no other account data in the cookie. Issue a fresh CSRF token for logout. Clear the entire session on logout.
- Redirect signed-in login requests to `/` without switching accounts. Redirect signed-out logout submissions with a valid token to `/login`. Leave future placeholder pages unchanged.
- Use CSS variables — never hardcode hex values. All page templates extend `base.html`.

## Definition of done
- [ ] A guest opening `/login` receives HTTP 200 and sees email and password inputs.
- [ ] On a seeded database, signing in with `DEMO@Spendly.com` and `demo123` redirects to `/`. Refreshing and visiting `/privacy` still shows Sign out. The landing page hides registration prompts.
- [ ] After step 02 is integrated, a newly registered user can sign in with their original password and the session contains their user ID.
- [ ] Unknown email and wrong password produce the same error. The form retains email only. Submitting missing fields with a valid token also leaves the visitor signed out.
- [ ] Visiting `/login` while signed in redirects to `/`. A separate browser session still shows guest navigation.
- [ ] GET `/logout` returns 405. POST requests to either form with missing or invalid CSRF tokens return 400 and leave authentication unchanged.
- [ ] Selecting Sign out redirects to `/login`. Reloading `/` shows guest links and signing in again succeeds.
