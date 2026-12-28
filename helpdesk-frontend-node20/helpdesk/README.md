# NeuraDesk Helpdesk frontend

React/JSX frontend for the existing FastAPI IT helpdesk API. The backend remains a separate service.

## Requirements

- Node.js 20.18.0 or newer
- npm 10 or newer

## Local development

1. Start the backend from its project root with the environment variables it requires:

   ```powershell
   uvicorn src.helpdesk.api.main:app --reload
   ```

2. In this frontend folder, install dependencies and create a local environment file if needed:

   ```powershell
   npm install
   if (!(Test-Path .env.local)) { Copy-Item .env.example .env.local }
   npm run dev
   ```

3. Open the Vite address printed in the terminal. The development server forwards `/api/*` to `http://127.0.0.1:8000` and strips `/api` before the request reaches FastAPI. Set `VITE_API_PROXY_TARGET` in `.env.local` if the API listens elsewhere.

For a production build, set `VITE_API_BASE_URL` to the deployed API origin or configure a same-origin reverse proxy, then run `npm run build`. If the frontend and API use separate origins, configure the FastAPI deployment to allow the frontend origin through CORS. Never put Groq/provider keys or the JWT signing secret in frontend environment variables.

## Included workflows

Employee ticket submission, history, detail and clarification; administrator ticket review, approval, rejection, escalation assignment and support-agent creation; support-agent assignment queue, progress updates and resolution notes.

The frontend does not execute real password resets or VPN provisioning. Those backend operations are currently approval-gated mock actions.
