# Repository Guidelines

## Project Structure

The Flask application has its own Git repository in `expense-tracker/`. Run application commands and commit code changes from that directory. The outer workspace has a separate Git history.

- `app.py` defines routes and starts the development server. Several expense routes still return placeholder text.
- `templates/` contains Jinja pages and the shared `base.html` layout.
- `static/css/style.css` holds styles. Add client-side behavior in `static/js/main.js`.
- `database/db.py` outlines the planned SQLite helpers for connections, schema creation, and sample data.

## Local Development

From the workspace root, run these PowerShell commands.

```powershell
Set-Location expense-tracker
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Create the virtual environment only if it is missing. Activate it in each new shell. The install command loads pinned application and test dependencies. Open `http://127.0.0.1:5001/` to view the app. Debug mode is enabled for local development. No separate asset build is required.

## Coding Style and Naming

Use four spaces for Python indentation and `snake_case` for functions. Keep route handlers short and use descriptive names such as `delete_expense`. Match page templates to route names where practical, as in `/privacy` and `privacy.html`. Follow surrounding formatting in HTML and CSS. No formatter or linter is configured.

## Testing

The project includes pytest and pytest-flask. No tests or coverage threshold are currently defined. Add tests under `tests/` using names such as `test_routes.py` and `test_privacy_page`. Run `python -m pytest` from the application directory. For page changes, check the response status and expected content, then verify the layout in a browser.

## Commits and Pull Requests

Recent application commits use short lowercase summaries, sometimes prefixed with an area, such as `landing: redesign hero section to match mockup`. Follow that pattern and keep each commit focused. In pull requests, describe the behavior change, link relevant issues, list verification steps, and include screenshots for visible changes.