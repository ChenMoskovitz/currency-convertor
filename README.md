# Currency Exchange & Wallet

A full-stack app for converting currencies and managing multi-currency user wallets.
FastAPI + SQLite backend, React + TypeScript frontend, tested with pytest and Playwright.

## What it does

- **Bank:** convert between currencies, list supported currencies and exchange rates, add / update / delete a currency
- **Users:** create users and look them up
- **Wallets:** each user has a wallet that can hold several currencies — deposit, withdraw, and convert money inside the wallet
- Input validation on the API (negative amounts, unknown currencies, missing users) returns clear `400` errors

## Tech stack

| Layer    | Tools |
|----------|-------|
| Backend  | Python, FastAPI, SQLite |
| Frontend | React, TypeScript, Vite |
| Testing  | pytest (FastAPI `TestClient`, fixtures), Playwright API tests with the Page Object Model |

## Project structure

```
backend/
  main.py                 # FastAPI app and endpoints
  db.py                   # SQLite schema and queries (currencies, users, wallets)
  requirements.txt        # pinned Python dependencies
  test/                   # pytest tests, fixtures and test database setup
frontend/
  src/api.ts              # functions that call the backend API
  src/components/         # Bank, User and Wallet screens
  playwright/             # Playwright UI and API tests, page objects, test-data helpers
```

## API endpoints

| Area    | Method & path |
|---------|---------------|
| Bank    | `GET /convert` · `GET /currencies` · `GET /rates` · `POST /add_currency` · `PUT /update_currency` · `DELETE /delete_currency` |
| Users   | `POST /add_user` · `GET /get_user` · `GET /get_all_users` |
| Wallets | `GET /wallet` · `POST /deposit` · `POST /withdrawal` · `POST /convert_in_wallet` |

Interactive API docs are available at `http://localhost:8000/docs` when the backend is running.

## Running locally

**Backend**
```bash
# from the repo root
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload   # http://localhost:8000, creates backend/currencies.db on first start
```

**Frontend**
```bash
cd frontend
npm install
npm run dev        # http://localhost:5173
```

## Tests

```bash
# Backend — 27 pytest tests covering conversion, validation, users and wallets
cd backend
pytest

# Playwright UI and API tests for bank, users and wallets
# (backend and frontend dev server must be running)
cd frontend
npx playwright install chromium   # first time only
npm run test:e2e
```

The pytest tests use an isolated SQLite database that is recreated on each run, so they don't touch real data.
