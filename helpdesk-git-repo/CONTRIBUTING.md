# Contributing

Thanks for helping improve the Helpdesk frontend. Keep changes aligned with the existing FastAPI API contract and preserve the separate frontend/backend boundary.

## Local setup

Use Node.js 20.18.0 or newer and npm 10 or newer. From the folder containing `package.json`, run:

```bash
npm ci
npm run dev
```

Create `.env.local` from `.env.example` when you need to point the frontend at a local or non-default backend. Keep credentials and personal data out of Git.

## Before opening a pull request

Run the checks relevant to your change:

```bash
npm test
npm run build
```

For UI changes, verify the affected employee, admin, or support-agent route at mobile and desktop widths. For workflow changes, confirm that the frontend calls the existing API endpoint and refreshes from the backend response. Do not replace backend behavior with production mocks.

## Pull request checklist

- Describe the user-visible change and the roles/routes it affects.
- Include test results and note any backend behavior that could not be verified locally.
- Add sanitized before/after screenshots for visible UI changes under `docs/screenshots/`.
- Confirm `.env.local`, credentials, databases, provider keys, and private user data are not staged.
- Update `README.md`, `architecture.md`, or `requirements.md` if setup, API behavior, or product scope changes.
