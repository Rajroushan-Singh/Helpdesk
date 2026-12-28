# Helpdesk frontend requirements

## Product goal

Complete the existing React/Vite frontend so employees, administrators, and support agents can use the ticket workflows already implemented by the FastAPI backend. Preserve the existing Helpdesk visual language and API contract. Do not replace real API behavior with production mock data.

## Functional requirements

- Login by employee ID and password, validate the server session on protected routes, route each role to its own dashboard, and allow logout.
- Employee users can submit validated support tickets, see immediate processing results, review their ticket list and details, read the AI analysis and policy sources, respond to clarification requests, and refresh status.
- Administrators can see/filter/search all tickets, inspect a ticket, approve or reject a pending operation, review escalation queue, list/create support-agent accounts, and assign open escalations.
- Support agents can list their own assignments, mark an open escalation in progress, record investigation notes, and resolve it only with non-empty notes.
- All requests use the existing API endpoints, bearer-token authentication, and backend role permissions. Loading, empty, validation, API errors, and success feedback must be clear.
- Direct links and browser refresh must continue to work on all frontend routes.
- Include a runnable frontend package manifest, example environment configuration, route manifest, and build scripts.
- Local frontend development must support Node.js 20.18.0 with npm, as requested by the user.

## Product constraints

- The FastAPI backend remains a separate service. The frontend must use its real API; no mock backend or fake authentication is part of the shipped app.
- The API host is configurable. Vite development requests use a same-origin `/api` proxy; deployed builds use a configured API base URL or same-origin routing.
- Do not copy the uploaded `.env` files, provider keys, JWT secret, local SQLite databases, or LangGraph checkpoints into the web project.
- “Complete” means implementing and checking the frontend flows and build against the existing API contract. Actual LLM actions, ticket processing, provider credentials, backend deployment, and production security remain backend/deployment concerns.

## Acceptance checks

- Clean npm dependency installation and production build succeed on the supported Node runtime.
- Every supported role can reach only its intended pages and lands on the correct dashboard after login.
- API requests attach the access token, handle expired sessions, and show actionable backend/network errors.
- Each visible create, clarification, approval, escalation, assignment, and resolution action calls the corresponding backend endpoint and refreshes the relevant UI state.
- User inputs have client-side validation consistent with backend constraints; backend validation remains authoritative.
- Layout works at mobile and desktop widths and controls have labels, keyboard focus, and accessible status/error announcements.
