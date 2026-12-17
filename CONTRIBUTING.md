# Contributing to PaisaLens

Start with the [local setup guide](docs/LOCAL_SETUP.md). You do not need an AI key, a bank login, or a real statement to work on this app. Use the [synthetic CSV walkthrough](docs/LOCAL_SETUP.md#try-the-synthetic-csv) to check changes to the importer or dashboard.

## Report a bug

Include the page or API endpoint, what you expected, what happened, and the shortest steps to reproduce it. For CSV bugs, attach a small synthetic example with the same column layout and date or amount formats. Do not post bank statements, personal transaction details, account identifiers, credentials, or logs containing those details.

## Check a change before opening a pull request

Run these from the respective folders after installing dependencies. On Windows, use the virtual environment's Python path shown in the setup guide.

```bash
# From backend/
.venv/bin/python -m pytest -q

# From frontend/
npm run typecheck
npm run lint
npm run build
```

For a calculation or import fix, add a test with synthetic inputs and explicit expected amounts or row counts. Describe the behavior you changed and list what you verified in the PR. If you only ran an API test, say so rather than marking the browser workflow tested.
