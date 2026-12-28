# Security policy

## Reporting a vulnerability

Please do not publish credentials, access tokens, exploitable details, or private employee/ticket data in a public issue. Contact the repository owner privately through the repository host's private vulnerability-reporting feature or another private channel and include the affected component, impact, and steps to reproduce. Avoid sending live production credentials.

## Sensitive data

Never commit `.env` or `.env.local` files, API/provider keys, JWT signing secrets, database files, LangGraph checkpoints, access tokens, or real employee records. Use `.env.example` for safe configuration names and placeholders only. Redact names, email addresses, ticket IDs, and other identifying details from screenshots and logs.

If a secret is accidentally committed, revoke or rotate it immediately. Removing it from a later commit does not make the exposed secret safe again.
