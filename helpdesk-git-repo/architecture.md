# Architecture

## System boundary

This repository contains the React frontend only. The FastAPI service remains a separate application and is authoritative for identity, role authorization, persistence, AI workflows, ticket state, escalation assignment, and ticket actions. The browser calls the backend's existing REST contract; it does not contain a mock backend or execute the backend's simulated IT operations.

## Runtime and build

The frontend is JavaScript/JSX built with React 19, Vite 6, `@vitejs/plugin-react` 4, and Tailwind CSS 3. The checked-in npm lockfile supports reproducible installation. The local toolchain target is Node.js 20.18.0 or newer with npm 10 or newer. Vite serves port 3000. GitHub Actions runs the frontend tests and production build without requiring backend secrets.

## Application structure

| Location | Responsibility |
| --- | --- |
| `src/main.jsx` | Application routes and role-specific protected layouts. |
| `src/components/` | Shared shell, alerts, forms, ticket panels, status badges, and navigation. |
| `src/pages/` | Sign-in, employee dashboard, administrator views, support-agent dashboard, and ticket details. |
| `src/services/tickets.js` | Shared Axios client, authentication headers, API calls, and request error handling. |
| `src/hooks/` | Reusable API loading, error, and reload behavior. |
| `src/utils/session.js` | Browser session/profile helpers and role landing routes. |
| `public/manus-routes.json` | Stable route manifest for direct navigation. |

## Authentication and authorization

Login uses `POST /auth/login`; the authenticated profile is validated through `GET /auth/me`. The application maps backend roles to their own dashboard: `employee` to `/employee`, `admin` to `/admin`, and `support_agent` to `/support-agent`. Protected routes rely on the server profile rather than trusting a client-selected role. The browser stores the access token and profile required by the current API contract, attaches the bearer token to requests, and clears session state when authorization expires. Backend permissions remain authoritative.

## Request and data flow

During development, the frontend sends requests through same-origin `/api`. Vite proxies them to `VITE_API_PROXY_TARGET`, or `VITE_API_BASE_URL` when a proxy-specific target is absent, and strips the `/api` prefix. The default target is `http://127.0.0.1:8000`. For deployment, configure `VITE_API_BASE_URL` to a browser-reachable API origin or place a same-origin reverse proxy in front of the two services. Cross-origin deployments must allow the frontend origin through FastAPI CORS configuration.

## API mapping

| Workflow | Backend routes |
| --- | --- |
| Authentication | `POST /auth/login`, `GET /auth/me` |
| Ticket list, detail, creation | `GET /tickets`, `GET /tickets/{ticket_id}`, `POST /tickets` |
| Employee clarification | `POST /tickets/{ticket_id}/clarification` |
| Administrator approval | `POST /tickets/{ticket_id}/approval` |
| Escalation review and assignment | `GET /admin/escalations`, `POST /admin/escalations/{ticket_id}/assign` |
| Agent account management | `GET /admin/support-agents`, `POST /admin/support-agents` |
| Agent escalation workflow | `GET /agent/escalations`, `PATCH /escalations/{ticket_id}` |

Keep API paths and response handling aligned with `backend/src/helpdesk/api/main.py`. When that API changes, update the relevant service calls and add or update frontend tests.

## Security and privacy

Only browser-safe settings may use the `VITE_*` prefix because Vite embeds them in the client build. Provider credentials, JWT signing keys, database connection strings, local SQLite databases, and backend checkpoints must stay outside this repository. Keep `.env.local` private; commit only `.env.example`. Screenshots and issue reports must use synthetic or redacted user and ticket data.

## Known limitations

End-to-end ticket execution cannot be established from this frontend repository alone. It requires the separate FastAPI service, a database, configured AI/provider services where applicable, and valid test accounts. Password reset and VPN provisioning are simulated backend actions and are not performed by this UI.
