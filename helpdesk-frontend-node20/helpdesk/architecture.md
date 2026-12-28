# Helpdesk frontend architecture

## Scope and system boundary

This project is the React/Vite frontend for the user's existing NeuraDesk/HelpDesk system. The FastAPI backend stays separate and owns authentication, authorization, persistence, AI processing, ticket state, and actions. The browser app calls the backend's existing REST API through a central Axios service module. It does not duplicate business rules or claim to execute the backend's mock IT operations.

## Frontend structure

- `src/main.jsx`: route tree and role-specific protected layouts.
- `src/components/`: reusable shell, alerts, status tags, forms, ticket panels, and role navigation.
- `src/pages/`: login, employee dashboard, administrator dashboard, escalation manager, support-agent dashboard, and ticket detail.
- `src/services/`: Axios client, authentication, ticket and escalation API operations.
- `src/hooks/`: reusable loading/error/reload behavior for API-backed views.
- `public/manus-routes.json`: primary route manifest for direct navigation.

Keep the API response shapes and paths aligned to `backend/src/helpdesk/api/main.py`. Store only the current access token and profile in browser storage as the existing API requires, clear both when the token expires, and obtain the authoritative profile from `/auth/me` for route authorization.

## Existing design direction

Preserve the supplied internal-tool UI: a calm slate background, white cards, indigo primary actions, compact data tables, and clear color-coded status/priority badges. Use a responsive application shell with simple navigation that changes with role. Keep forms and data density practical rather than adding decorative marketing imagery. Use visible focus rings, readable contrast, semantic headings, and status/error announcements.

## Backend connection

- During local Vite development, frontend requests use `/api` and Vite proxies to `VITE_API_PROXY_TARGET` or `VITE_API_BASE_URL`, defaulting to `http://127.0.0.1:8000`; the prefix is removed before the request reaches FastAPI.
- In a deployed build, `VITE_API_BASE_URL` may provide an API origin. If frontend and backend have different origins, the backend must permit that frontend origin through CORS or an equivalent reverse proxy.
- Keep example environment files free of credentials. A frontend API URL is configuration, not a secret; provider keys and JWT signing secrets must never be embedded in the browser bundle.

## Existing API workflows

- Authentication: `POST /auth/login`, `GET /auth/me`.
- Tickets: `GET /tickets`, `GET /tickets/{ticket_id}`, `POST /tickets`.
- Employee clarification: `POST /tickets/{ticket_id}/clarification`.
- Administrator decision: `POST /tickets/{ticket_id}/approval`.
- Admin escalations: `GET /admin/escalations`, `POST /admin/escalations/{ticket_id}/assign`.
- Support agents: `GET/POST /admin/support-agents`, `GET /agent/escalations`, `PATCH /escalations/{ticket_id}`.

## Runtime and verification

Use npm with a checked-in `package-lock.json`. Support Node.js 20.18.0 and newer with Vite 6, `@vitejs/plugin-react` 4, and Tailwind CSS 3. Vite serves port 3000. JavaScript/JSX, JSON, CSS and HTML diagnostics are enabled where supported. The frontend build and route manifest are checked before delivery. E2E interaction with ticket creation and workflow resumption requires a running FastAPI backend, a database, working LLM credentials, and valid test accounts; do not claim those paths were tested if those dependencies are unavailable.
