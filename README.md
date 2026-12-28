# Helpdesk — AI-Assisted IT Support Platform

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-REST_API-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19-149eca?logo=react&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js-20.18%2B-339933?logo=nodedotjs&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-agent_workflows-5B5BD6)
![RAG](https://img.shields.io/badge/RAG-FAISS_%2B_BM25-146C5B)

Helpdesk is a full-stack IT support prototype. Employees submit support tickets through a React application. A FastAPI service classifies each ticket, extracts issue details, searches IT policies, drafts a grounded response, and routes the request for clarification, administrator approval, or human support when needed.

The system combines an AI workflow with role-based support operations. It is a development project, not a production IT automation service: password resets and VPN access changes are simulated and are not carried out against real systems.

## Contents

- [Project capabilities](#project-capabilities)
- [How a ticket is processed](#how-a-ticket-is-processed)
- [The five AI agents](#the-five-ai-agents)
- [Animated agent workflow](#animated-agent-workflow)
- [System architecture](#system-architecture)
- [Technology stack](#technology-stack)
- [Recommended repository layout](#recommended-repository-layout)
- [Requirements](#requirements)
- [Run the backend](#run-the-backend)
- [Run the frontend](#run-the-frontend)
- [User roles and screens](#user-roles-and-screens)
- [API routes](#api-routes)
- [Data and AI components](#data-and-ai-components)
- [Testing and evaluation](#testing-and-evaluation)
- [Evaluation results and examples](#evaluation-results-and-examples)
- [Configuration](#configuration)
- [Security and privacy](#security-and-privacy)
- [Screenshots](#screenshots)
- [Git and repository hygiene](#git-and-repository-hygiene)
- [Known limitations](#known-limitations)
- [License](#license)

## Project capabilities

### Employee experience

- Sign in with an employee account.
- Submit an IT support ticket and view its status.
- Review ticket history, AI analysis, and policy sources.
- Reply when the workflow requests clarification.

### Administrator experience

- View and filter tickets and inspect their AI-generated details.
- Approve or reject requests that require human authorization.
- Review escalations, create support-agent accounts, and assign cases.

### Support-agent experience

- View escalations assigned to the signed-in agent.
- Mark assigned work as in progress.
- Resolve a case with required resolution notes.

### AI-assisted support workflow

- Predict a ticket category with a saved scikit-learn classifier.
- Extract a summary, affected system, requested action, urgency, and business impact with an LLM.
- Assign a P1–P4 priority using rule-based logic.
- Search policy content with hybrid semantic and keyword retrieval.
- Ask the LLM to answer from retrieved policy evidence and identify sources.
- Pause the workflow for clarification or administrator approval, then resume it from saved graph state.
- Create a human handoff for cases that meet escalation rules.

## How a ticket is processed

1. An employee submits a subject and description in the React frontend.
2. The FastAPI API records the ticket and starts the LangGraph support workflow.
3. The intake step classifies the ticket, extracts structured details, and assigns a rule-based priority.
4. If required details are missing, the workflow pauses and asks the employee for clarification.
5. The knowledge step retrieves relevant passages from the IT policy collection and generates a response using that evidence.
6. The action step checks for supported mock operations. Sensitive requests can pause for administrator approval.
7. Escalation rules decide whether a human handoff is needed.
8. An administrator can assign an escalated ticket to a support agent. The agent records progress and resolution notes.

LangGraph uses the ticket ID as the workflow thread ID. A SQLite checkpoint database stores paused graph state so the workflow can continue after a clarification or approval response.

## The five AI agents

| Agent | Responsibility | Main result |
| --- | --- | --- |
| **Intake Agent** | Classifies the ticket, extracts structured details, and assigns priority. | Category, issue summary, affected system, requested action, urgency, and P1–P4 priority. |
| **Clarification Agent** | Checks whether the request has enough information to continue. | Continues the workflow or pauses for an employee response. |
| **Knowledge Agent** | Retrieves company IT policy evidence and drafts a grounded response. | Answer with relevant policy sources, or an abstention when evidence is insufficient. |
| **Action Agent** | Checks whether the requested operation matches a supported action. | Mock action result or a request for administrator approval. |
| **Escalation Agent** | Evaluates whether the case should be handed to human support. | No handoff, or an escalation for administrator assignment. |

The administrator approval step is a human gate in the workflow, not a sixth AI agent. The support-agent role is also human: assigned agents investigate and record resolution notes.

## Animated agent workflow

The animation highlights each of the five agents in order. Clarification, approval, and human handoff are conditional branches, so a ticket may skip them.

![Animated Helpdesk workflow highlighting the five agents](docs/agent-workflow.gif)

## System architecture

The architecture connects the role-based React workspaces to the FastAPI API, then to the LangGraph workflow, AI and retrieval components, and SQLite persistence.

![Helpdesk full-stack system architecture](docs/helpdesk-architecture.png)

```mermaid
flowchart TD
  EMP[Employee] --> UI[React 19 frontend]
  ADMIN[Administrator] --> UI
  HUMAN[Support agent] --> UI
  UI --> API[FastAPI API<br/>JWT and SQLAlchemy]

  API --> INTAKE[Intake Agent]
  subgraph WORKFLOW[LangGraph support workflow]
    INTAKE --> CLARIFY[Clarification Agent]
    CLARIFY --> KNOWLEDGE[Knowledge Agent]
    KNOWLEDGE --> ACTION[Action Agent]
    ACTION --> ESCALATION[Escalation Agent]
    CLARIFY -. missing details .-> WAIT[Pause and save checkpoint]
    WAIT -. employee reply resumes .-> CLARIFY
    ACTION -. sensitive mock action .-> APPROVAL[Administrator approval gate]
    APPROVAL --> ESCALATION
  end

  CLASSIFIER[scikit-learn classifier] -.-> INTAKE
  EXTRACTOR[Groq extraction] -.-> INTAKE
  POLICIES[15 Markdown policy documents] --> RETRIEVAL[Sentence Transformers, FAISS, BM25, rank fusion, reranker]
  RETRIEVAL --> KNOWLEDGE
  KNOWLEDGE -. grounded answer .-> GROQ[Groq answer generator]

  ESCALATION -->|handoff| QUEUE[Administrator escalation queue]
  QUEUE --> ASSIGNED[Assigned support agent]
  ESCALATION -->|no handoff| DONE[Ticket completed]
  API --> DB[(SQLite users and tickets)]
  WORKFLOW --> CHECKPOINT[(SQLite LangGraph checkpoints)]
```

Editable diagram sources: [Mermaid architecture](docs/helpdesk-architecture.mmd), [architecture visual source](docs/helpdesk-architecture.html), and [animated workflow source](docs/agent-workflow.html).

## Technology stack

| Area | Technology |
| --- | --- |
| Frontend | React 19, JavaScript/JSX, Vite 6, Tailwind CSS 3, Axios, React Router |
| Backend API | Python, FastAPI, Pydantic, Uvicorn |
| Workflow orchestration | LangGraph and LangChain ecosystem |
| Text classification | scikit-learn and a saved LinearSVC model |
| Ticket extraction and answer generation | Groq API |
| Retrieval | Sentence Transformers, FAISS, BM25, reciprocal-rank fusion, and cross-encoder reranking |
| Persistence | SQLite and SQLAlchemy |
| Authentication | JWT bearer tokens and hashed passwords |
| Testing and observability | Pytest, LangSmith, and project evaluation scripts |
| Generator experiment | DSPy is included as an alternative/evaluation path; the runtime answer flow uses the Groq generator |

## Recommended repository layout

The commands in this README assume a monorepo organized like this. If the backend or frontend folders have different names, adjust the `cd` commands to match your repository.

```text
helpdesk/
├── backend/
│   ├── config/
│   ├── data/
│   │   ├── processed/policies/
│   │   └── processed/vector_store/
│   ├── scripts/
│   ├── src/helpdesk/
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   ├── package-lock.json
│   └── .env.example
├── docs/
│   ├── agent-workflow.gif
│   ├── agent-workflow.html
│   ├── helpdesk-architecture.html
│   ├── helpdesk-architecture.mmd
│   ├── helpdesk-architecture.png
│   └── screenshots/
├── .gitignore
└── README.md
```

The backend archive may contain backend files at its root rather than inside a folder named `backend`. Place those files under `backend/` for the commands below, or run the backend commands from the directory containing `requirements.txt`.

## Requirements

- Python 3.10 or newer.
- Node.js 20.18.0 or newer.
- npm 10 or newer.
- A Groq API key and a Groq model ID supported by your account for ticket extraction and answer generation.
- Internet access on the first run if the sentence-transformer model has not been cached locally.

The checked-in backend `requirements.txt` uses unpinned dependency versions. For reproducible installations, consider adding a tested lockfile or constraints file after validating the dependency set in your target environment.

## Run the backend

Open a terminal at the repository root. Create and activate a Python virtual environment in the backend folder.

### Windows PowerShell

```powershell
cd backend
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### macOS or Linux

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Create a private `backend/.env` file. Do not commit it. The backend requires a Groq API key, a Groq model ID, and a JWT signing secret.

```dotenv
GROQ_API_KEY=replace_with_your_groq_api_key
GROQ_MODEL=replace_with_a_supported_groq_model_id
JWT_SECRET_KEY=replace_with_a_long_random_secret
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=60
```

Generate a strong JWT secret instead of reusing an example value. Optional LangSmith tracing can be configured with your LangSmith project credentials in the backend environment. Never put provider or signing keys in a frontend `VITE_*` variable.

Create local demo accounts only after reviewing `scripts/create_users.py`. That script contains fixed development credentials; change them before running it, and never reuse them outside a local test environment.

```bash
python scripts/create_users.py
```

Start the API from the backend directory:

```bash
python -m uvicorn src.helpdesk.api.main:app --reload --host 127.0.0.1 --port 8000
```

The API is available at `http://127.0.0.1:8000`. Interactive API documentation is at `http://127.0.0.1:8000/docs`, and the health endpoint is `http://127.0.0.1:8000/health`.

The backend creates its SQLite database and LangGraph checkpoint store under `backend/data/` when it starts. The policy documents, classifier artifact, and processed vector-store assets must also be present in their expected project paths for the AI workflow to run. Do not use a database copied from another person's machine as a production database.

## Run the frontend

Keep the backend running in its own terminal. Open a second terminal at the repository root.

### Windows PowerShell

```powershell
cd frontend
node --version
npm --version
npm ci
if (!(Test-Path .env.local)) { Copy-Item .env.example .env.local }
npm run dev
```

### macOS or Linux

```bash
cd frontend
node --version
npm --version
npm ci
cp -n .env.example .env.local
npm run dev
```

Open the local address printed by Vite, normally `http://localhost:3000`. During development, Vite proxies `/api` requests to `http://127.0.0.1:8000` by default. Set `VITE_API_PROXY_TARGET` in `frontend/.env.local` if the backend runs at another address. The frontend and backend must both be running for login and ticket workflows to work.

Useful frontend commands:

```bash
npm run dev       # start the Vite development server
npm test          # run frontend tests
npm run build     # create the production build in dist/
npm run preview   # preview the production build locally
```

For a deployed frontend, set `VITE_API_BASE_URL` to a browser-reachable API origin or configure a same-origin reverse proxy. A cross-origin deployment also needs an explicit, secure CORS policy on the backend.

## User roles and screens

| Role | Main route | Capabilities |
| --- | --- | --- |
| Employee | `/employee` | Submit tickets, review personal ticket history and details, and answer clarification requests. |
| Administrator | `/admin` | Review tickets, decide pending approvals, manage escalations, and create or assign support agents. |
| Support agent | `/support-agent` | Work assigned escalations, update progress, and resolve cases with notes. |

The backend is the authority for user identity and permissions. Frontend route protection improves navigation but does not replace backend authorization.

## API routes

All routes are served by the FastAPI backend. Protected routes require a bearer access token obtained from `POST /auth/login`.

| Method | Route | Purpose |
| --- | --- | --- |
| `POST` | `/auth/login` | Authenticate with employee ID and password. |
| `GET` | `/auth/me` | Return the signed-in user's profile. |
| `POST` | `/tickets` | Create a ticket and run the workflow until it completes or pauses. |
| `GET` | `/tickets` | List tickets visible to the current user. |
| `GET` | `/tickets/{ticket_id}` | Read a ticket visible to the current user. |
| `POST` | `/tickets/{ticket_id}/clarification` | Submit the employee's clarification response. |
| `POST` | `/tickets/{ticket_id}/approval` | Approve or reject a pending action as an administrator. |
| `GET` | `/admin/escalations` | List escalated tickets for administrators. |
| `GET` | `/admin/support-agents` | List active support agents. |
| `POST` | `/admin/support-agents` | Create a support-agent account. |
| `POST` | `/admin/escalations/{ticket_id}/assign` | Assign an escalated ticket to an agent. |
| `GET` | `/agent/escalations` | List escalations assigned to the signed-in agent. |
| `PATCH` | `/escalations/{ticket_id}` | Update assigned escalation status and resolution notes. |
| `GET` | `/health` | Check API health. |

The exact request and response schemas are available in the FastAPI OpenAPI documentation at `/docs` while the backend is running.

## Data and AI components

### Ticket classification and priority

The saved scikit-learn classifier predicts a ticket category from the subject and description. Project notes report a LinearSVC baseline trained on 490 synthetic ticket records across eight categories, with 73.47% test accuracy and a 0.7096 test macro-F1 score. Treat those values as a development baseline, not a production accuracy guarantee.

Priority is assigned separately by rule-based logic. The rules map outages, security issues, work-blocking cases, and routine requests to P1–P4 levels.

### Policy retrieval and answer generation

The runtime RAG pipeline uses Markdown IT policies as its knowledge base. It creates or loads vector embeddings, combines FAISS semantic search with BM25 keyword search, fuses ranked results, reranks candidates, and sends a small set of passages to the Groq answer generator. The answer prompt instructs the model to use only the supplied policy evidence and to say when the evidence is insufficient.

The bundled runtime index contains 421 chunks built from 15 policy documents. The configured embedding model is `sentence-transformers/all-MiniLM-L6-v2`; the chunk size is 220 tokens with 40-token overlap. The current retrieval relevance threshold is a simple prototype setting and should be calibrated against representative queries before operational use.

### Human approval and escalation

Password-reset and VPN-provisioning requests are simulated. The application can create a pending request and record an administrator's decision, but it does not connect to an identity provider, VPN system, or real IT service. VPN status checks are also mock responses.

Escalations can be assigned to human support agents in the UI. The assigned agent can record progress and resolution notes; these actions update the project database.

## Testing and evaluation

Run backend tests from the backend directory after installing dependencies and configuring the required environment variables:

```bash
pytest -q
```

The backend tests cover API access, ticket workflows, clarification and approval pauses, checkpoint persistence, retrieval behavior, escalation logic, and related components. Provider-backed evaluation scripts are separate and may require API credentials, network access, and additional evaluation configuration.

Run the frontend tests and production build from the frontend directory:

```bash
npm test
npm run build
```

### Evaluation results and examples

The saved reports measure different parts of the system. The 45-case behavior set, 35-case generator comparison, five-question RAGAS run, and manual review worksheet are separate evaluation artifacts; do not combine their scores.

| Evaluation | Coverage | Result from the saved run |
| --- | --- | --- |
| RAG behavior suite | 45 cases: 35 `ANSWER`, 5 `ABSTAIN`, 5 `CLARIFY` | All 35 answer cases have expected supporting-document labels. The 10 remaining cases test abstention and clarification behavior. |
| Retrieval benchmark | 35 answerable cases | Expected-document Recall@5 was **81.82%**; all expected documents were retrieved in **28/35** cases. |
| Groq vs. DSPy generation | 35 answerable cases, with the same retrieved context supplied to both generators | Non-empty answers: Groq **33/35 (94.29%)**, DSPy **34/35 (97.14%)**. Average latency across attempts: Groq **8.06 s**, DSPy **26.19 s**. |
| RAGAS baseline | 5 questions | Faithfulness **0.503** (4/5 valid scores), answer relevancy **0.620**, context precision **0.544**, context recall **0.483**. |

The generator manual-review worksheet is a separate, small sample: three claims and three facts from one answer, plus one abstention case. In that sample, DSPy had **3/3 supported claims** and **3/3 covered facts**, compared with Groq's **2/3** for each; both generators correctly abstained in the one reviewed abstention case. These labels correspond to **66.67% vs. 100%** faithfulness/completeness and **33.33% vs. 0%** unsupported claims. They are directional observations, not a 35-case human quality score. DSPy was slower: paired successful cases averaged **26.41 s** versus **8.26 s** for Groq (**219.7% higher latency**).

#### Example: grounded answer to a stolen-laptop question

The stored comparison case asks, “My company laptop was stolen. What should I do?” Both generators receive the same retrieved context. One retrieved policy passage says to report a lost or stolen device to IT immediately—within one hour if possible—so IT can remotely wipe it and secure company data.

**Groq excerpt:** “Give IT the laptop’s serial number, last known location…” and “Ask IT for confirmation that the device has been wiped…” Those additional steps do not appear in the retrieved passages for this case.

**DSPy excerpt:** “Report the theft to IT immediately—ideally within one hour…” and “No other actions are specified in the retrieved policies.” In this example, DSPy stays closer to the retrieved evidence, while Groq gives more operational detail than the context supports. This is an illustrative stored output, not a separate manual score for this particular case.

#### Example: abstention when policy evidence is out of scope

In the saved RAGAS run, the question “What is the company’s policy on paid vacation?” is answered by stating that the IT policy documents do not contain vacation information. This is an example of the system abstaining instead of inventing an answer. The 45-case behavior set also includes vague requests such as “My account is not working. What should I do?” with `CLARIFY` as the expected behavior; that entry is a test case, not a reported scored output.

The RAGAS results are a five-question baseline, and one faithfulness score failed to parse. The generator quality labels cover only the small manual sample described above. Use these results to identify areas for iteration, not as broad production-quality claims. The saved artifacts are under `backend/data/processed/reports/`; the comparison and RAGAS runners are in `backend/scripts/evaluation/`.

## Configuration

| Variable | Application | Required | Purpose |
| --- | --- | --- | --- |
| `GROQ_API_KEY` | Backend | Yes for AI workflow | Authenticates the backend with Groq. |
| `GROQ_MODEL` | Backend | Yes for AI workflow | Selects the supported Groq model used by the runtime generator. |
| `JWT_SECRET_KEY` | Backend | Yes | Signs and verifies access tokens. Use a unique, strong secret. |
| `JWT_ALGORITHM` | Backend | No | JWT signing algorithm. Defaults to `HS256`. |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | Backend | No | Token lifetime in minutes. Defaults to `60`. |
| `VITE_API_BASE_URL` | Frontend | Deployment-dependent | Browser-reachable API origin for production builds. |
| `VITE_API_PROXY_TARGET` | Frontend | No | API target used by the local Vite proxy. Defaults to `http://127.0.0.1:8000`. |

Only browser-safe configuration belongs in frontend environment variables. Vite exposes `VITE_*` values to the browser bundle.

## Security and privacy

- Keep `.env`, `.env.local`, API keys, JWT secrets, and credentials out of Git and ZIP files. Commit sanitized `.env.example` templates instead.
- Rotate any credentials that were included in a previously shared archive or repository. Removing a secret in a later commit does not remove it from Git history.
- Do not commit Python virtual environments such as `venv/`, `venv_new/`, `.venv/`, or `env/`. Reinstall dependencies from `requirements.txt`; virtual environments can contain very large binary files.
- Do not commit local SQLite databases or LangGraph checkpoint files. They may contain ticket content, account metadata, password hashes, or workflow state.
- Review any bundled database before sharing it. Remove real or private ticket data and use synthetic accounts for demonstrations.
- The frontend currently stores its bearer token in `localStorage`. For production, review the session design and add appropriate XSS defenses, secure headers, HTTPS, rate limits, logging controls, and account lifecycle protections.
- Ticket content is sent to the configured LLM provider for processing. Do not submit sensitive or regulated data without an approved provider and data-handling policy.
- Approval currently records a decision; it does not execute the requested IT operation. Connect real systems only after adding verified authorization, audit logging, idempotency, and failure handling.

## Screenshots

Add sanitized screenshots to `docs/screenshots/`. Use synthetic accounts and ticket data. Remove names, email addresses, tokens, browser profiles, API keys, and other private information before committing images.

Suggested screenshots include the employee dashboard, ticket details, administrator escalation queue, approval panel, and support-agent workspace. Embed each approved image here with a relative Markdown path, for example:

```md
![Employee dashboard](docs/screenshots/employee-dashboard.png)
```

## Git and repository hygiene

Before the first commit, confirm that generated and private files are ignored. At minimum, the repository `.gitignore` should cover:

```gitignore
# Python
.venv/
venv*/
env/
__pycache__/
*.py[cod]

# Node
node_modules/
frontend/dist/

# Secrets and local configuration
.env
.env.*
!.env.example

# Local databases and workflow checkpoints
backend/data/*.db
backend/data/*.sqlite
backend/data/*.sqlite3
```

Keep the policy Markdown, classifier artifact, and vector-store files that the runtime needs, unless the repository uses a documented process to rebuild them. Review their licenses and ensure they contain no private material.

Check for accidentally tracked virtual environments before pushing:

```powershell
git ls-files | Select-String '(^|/)(venv[^/]*|\.venv|env)(/|$)'
```

If the command lists a virtual environment, remove it from Git's index, add the ignore rules, and amend or create a cleanup commit before pushing. Do not use Git LFS for disposable virtual environments.

## Known limitations

- The classifier is a baseline trained on synthetic data and needs broader evaluation on representative, consented support tickets.
- The RAG relevance cutoff is a simple threshold and needs calibration. Retrieval and answer quality should be monitored on a larger, reviewed dataset.
- Ticket actions are mock operations. No real password reset, VPN provisioning, or live service-health integration is performed.
- The backend uses SQLite for local development. A production deployment needs a managed database, schema migrations, backups, and operational monitoring.
- Backend dependency versions are not fully pinned in the provided requirements file.
- LangSmith tracing and provider-backed evaluation require external credentials and should be configured with privacy controls.
- A deployment needs HTTPS, a production-grade secret-management process, CORS or reverse-proxy configuration, rate limiting, and security review.

## License

No open-source license is currently selected. Add a `LICENSE` file before inviting outside contributions or granting reuse rights.

