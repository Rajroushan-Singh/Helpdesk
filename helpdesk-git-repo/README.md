# Helpdesk Frontend

A role-aware React application for submitting and managing IT support tickets through the existing FastAPI Helpdesk API. It includes employee, administrator, and support-agent workspaces and uses the backend as the authority for authentication, permissions, ticket state, and actions.

> The frontend and backend are separate services. This repository contains the frontend only.

## Screenshots

Sanitized screenshots will be added to [`docs/screenshots/`](docs/screenshots/README.md) after they are supplied. Do not include real credentials, access tokens, or private employee data in screenshots.

## Features

| Role | Main workflows |
| --- | --- |
| Employee | Submit support requests, view ticket history and details, read AI analysis and policy sources, answer clarification requests, and refresh status. |
| Administrator | Search and filter tickets, review details, approve or reject pending actions, manage escalations, create support-agent accounts, and assign open escalations. |
| Support agent | Review assigned escalations, record investigation notes, update progress, and resolve cases with a resolution note. |

The application does not perform actual password resets or VPN provisioning. Those operations remain backend-controlled mock actions and may require administrator approval.

## Technology

- React 19 with JavaScript/JSX
- Vite 6 and `@vitejs/plugin-react` 4
- Tailwind CSS 3
- Axios and React Router
- Node.js 20.18.0 or newer; npm 10 or newer

## Quick start on Windows

Install a compatible Node.js version, extract this repository, and open PowerShell in the folder that contains `package.json`:

```powershell
node --version
npm --version
npm ci
if (!(Test-Path .env.local)) { Copy-Item .env.example .env.local }
npm run dev
```

Open the local URL printed by Vite, normally `http://localhost:3000`. If you are using macOS or Linux, replace the environment-file copy command with `cp .env.example .env.local`.

The Vite development server proxies `/api/*` to `http://127.0.0.1:8000` by default and removes the `/api` prefix. Start the FastAPI service separately. If it is hosted elsewhere, set `VITE_API_PROXY_TARGET` in `.env.local`. A running frontend without a reachable backend can display its shell, but login and ticket actions will not work.

## Environment variables

| Variable | Purpose | Default |
| --- | --- | --- |
| `VITE_API_BASE_URL` | API origin for a deployed frontend; can also be used as the development proxy target when no proxy-specific value is set. | Empty in built frontend; local API fallback is `http://127.0.0.1:8000`. |
| `VITE_API_PROXY_TARGET` | FastAPI target used by the local Vite `/api` proxy. | `http://127.0.0.1:8000` |

Only browser-safe API origins belong in frontend environment variables. Never place provider keys, database credentials, or JWT signing secrets in a `VITE_*` variable. Vite embeds those variables in browser-delivered code.

## Common commands

```bash
npm ci          # reproducible dependency installation
npm run dev     # start local development server
npm test        # run frontend tests
npm run build   # create the production build in dist/
npm run preview # serve the production build locally
```

## Application routes

The primary routes are `/login`, `/employee`, `/employee/tickets/:ticketId`, `/admin`, `/admin/tickets/:ticketId`, `/admin/escalations`, and `/support-agent`. `/` redirects to sign-in. The route manifest is maintained at [`public/manus-routes.json`](public/manus-routes.json).

## Project documentation

- [`architecture.md`](architecture.md) — system boundary, data flow, API integration, routes, and security assumptions.
- [`requirements.md`](requirements.md) — product scope and acceptance criteria.
- [`CONTRIBUTING.md`](CONTRIBUTING.md) — local workflow and change checklist.
- [`SECURITY.md`](SECURITY.md) — handling security reports and sensitive data.
- [`docs/screenshots/README.md`](docs/screenshots/README.md) — screenshot naming and privacy guidance.

## Backend and end-to-end testing

The backend owns authentication, authorization, persistence, AI processing, ticket transitions, and escalations. A full workflow test needs the backend, its database and provider configuration, and test accounts for each role. Do not use production credentials in screenshots or issue reports.

## License

No open-source license has been selected or included yet. Choose a license before inviting external reuse or distributing the project publicly.
