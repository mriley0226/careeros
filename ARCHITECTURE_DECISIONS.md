# CareerOS architecture decisions

The [founding specification](PROJECT_SPEC.md) governs product scope. This file records accepted decisions and their revisit conditions. Implementation and verification status live in the [README](README.md).

| ID | Decision | Revisit when |
| --- | --- | --- |
| 001 | Local-only public-data baseline | Any private data, hosted access, or write action is proposed |
| 002 | Python/FastAPI API and Next.js/TypeScript web in one repo | The boundary slows delivery or measured load calls for independent scaling |
| 003 | PostgreSQL with forward SQL migrations and source-scoped identity | Releases need richer migration tooling or cross-source matches become actionable |
| 004 | Fixed official feed adapters and conservative freshness | More boards, closure signals, or scheduled runs require different controls |
| 005 | Docker Compose and layered verification | The stack needs production deployment, hardened images, or stronger release guarantees |

## ADR 001 · Local-only public data

**Context and decision.** The first slice queries employer postings and exposes a read-only feed. Compose publishes the web server on host loopback and keeps PostgreSQL and FastAPI off host-published ports. The only write path is an operator running a fixed CLI command. The application has no profile, upload, mail, eligibility, AI, or submission endpoint. Development credentials in Compose are public placeholders for this isolated stack. The host and its Docker operator are trusted. Use Docker Engine 28 or newer for the documented loopback behavior. The operator can inspect JSON run summaries and application logs without job bodies or access-log query strings being intentionally recorded by the API.

**Alternatives and consequences.** Building an identity system today would defer the posting workflow and add sensitive session state. A shared hosted preview would require another trust boundary and deployment controls. Local-only keeps this slice small and useful while leaving cross-device use and private personalization for later. The database role can migrate and write because this is one local stack. Split service roles before broadening the trust boundary.

**Data classification**

| Class | Examples | Treatment |
| --- | --- | --- |
| Public, untrusted | Employer posting titles, locations, links and timestamps | Validate on ingest, render as text, no source HTML, allow only HTTPS posting links |
| Internal operational | Run status and counts, schema versions | Restrict to operator environment, summarize errors, avoid payloads and raw exception text |
| Confidential user data | Profile, private search preferences, applications and correspondence | Outside this slice. User-scoped access, retention/deletion, encryption, and tested restore required before ingestion |
| Restricted | Credentials, government eligibility, clearance declarations and sensitive documents | Outside this slice. Do not infer from history. Design explicit access, retention and disclosure controls before handling |

**Threat model**

| Boundary or event | Risk | Present design and remaining verification |
| --- | --- | --- |
| Employer API → connector | Untrusted content, arbitrary outbound request, redirects, feed exhaustion | Fixed endpoints, HTTPS defaults, redirects disabled, bounded response and retry budget. Unit tests cover malformed results and retry paths. Wall-clock limits and shared rate limits need attention before scheduling |
| Connector → PostgreSQL | Bad writes, duplicate or stale results, SQL injection | Normalize before one transaction, parameterized SQL, unique key, earliest/latest observation rules. PostgreSQL tests are part of acceptance |
| Database → API → browser | Script injection or misleading freshness | React text rendering, HTTPS posting links, distinct date labels, bounded read API. Full-stack render verified by the CI test when it runs |
| Host → local service | Unauthorized access, accidental exposure | Explicit loopback binding, API and database stay inside Compose, no private data. Local processes and the host operator remain trusted |
| Source outage or incomplete run | False closures and missing opportunities | Bounded retries, failed run status, retained rows. No closure inference in this slice |
| Build and dependencies | Supply-chain compromise or drift | Minimal dependencies, non-root app containers, limited workflow token. Lockfiles and dependency scans remain open |
| Future documents → model or tools | PII disclosure and prompt injection | No such path yet. Require provider data review, data minimization, context separated from instructions, and no unapproved tool actions |

**Gate for private data.** Document TLS, encryption at rest, secret handling, least-privilege roles, redacted logging, and protected document storage. Demonstrate server-side authorization and user isolation, retention and deletion, and an encrypted backup restore. Require tested session controls and MFA or passkeys before internet-facing private access. Add audit coverage for consequential actions and test prompt-injection controls before exposing evidence to a model. Treat this as a future acceptance gate, with no compliance claim.

References [Docker port publishing](https://docs.docker.com/engine/network/port-publishing/), [OWASP Authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), [OWASP SSRF Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html).

## ADR 002 · One application boundary, Python API and Next.js UI

**Context and decision.** Keep ingestion, persistence, and HTTP API in a single Python codebase. Use FastAPI for typed inputs and response models, psycopg for SQL, and Next.js with TypeScript for server-rendered screens. The browser calls the web server, which reads the API over the internal Compose network. The jobs page fetches at request time, so a new sync appears on refresh. Limit the initial screen to search, posting links, pagination, and explicit loading, empty, and unavailable states. The HTML form supports a normal request without requiring browser-side application state.

**Alternatives and consequences.** A TypeScript-only Next.js app would ship with one runtime and fewer boundaries. A Python template UI would also reduce build and deployment work. The specified split costs an internal HTTP hop, two dependency trees, and manually aligned types today. It prepares for typed API clients and a richer UI while keeping the Python normalization and future evidence work together. Use synchronous I/O and one connection per request for this low-volume local workload. Profile connection churn and query latency before adding a pool, and generate shared client types if the API grows. Add a worker process under the same codebase before considering distributed services.

References [FastAPI first steps](https://fastapi.tiangolo.com/tutorial/first-steps/), [Next.js App Router](https://nextjs.org/docs/app/getting-started).

## ADR 003 · PostgreSQL, ordered migrations, and source-scoped identity

**Context and decision.** PostgreSQL stores normalized postings and distinct timezone-aware source and observation times. The unique identity is provider, board, and native posting ID. A transactional upsert is an insert or an update controlled by the database. It preserves the earliest observation, advances the latest, and prevents an older run from replacing a newer snapshot. Batch writes are ordered by ID. The migration process records applied SQL filenames and uses a database lock to serialize runners. Treat applied migrations as immutable and make new changes in new files.

**Alternatives and consequences.** JSON files are quick to start but make concurrent updates and queries application responsibilities. SQLite can enforce uniqueness with less setup, while PostgreSQL matches the stated architecture and offers the path to a shared relational dataset. MongoDB can enforce unique indexes but provides little benefit for these structured rows and future evidence relationships. Using raw SQL exposes the constraints clearly and avoids an ORM layer. Alembic is worth revisiting when there are multiple maintainers or more complex schema upgrades. Canonical URL and employer/title/location similarity are follow-up dedup signals. The MVP still needs explicit review of ambiguous matches across boards. Current substring search is bounded and simple. Measure relevance and latency before adding full-text or trigram indexes.

Reference [PostgreSQL INSERT](https://www.postgresql.org/docs/18/sql-insert.html).

## ADR 004 · Official sources and truthful time

**Context and decision.** Start with the Anthropic Greenhouse and OpenAI Ashby boards, selected as real employer feeds to exercise two providers. They do not represent the target job market by themselves. Use a fixed source registry and validate whole responses before writing. Greenhouse provides an update time in its jobs list. Ashby provides a source publication time and public listing status. Treat missing times as null and label observations separately. Use Ashby's posting-link path ID for the configured hosted board. Keep stale rows until there is reliable evidence of closing. Operations stay manual at this stage.

**Alternatives and consequences.** Scraping career pages introduces more fragile markup and weaker freshness semantics. A generic provider framework would be premature with just two real formats. HTTP recovery is limited to one retry for selected transient failures and short permitted cooldowns. A feed outage can delay discoveries while previous rows stay available. Current ingestion excludes description bodies and compensation, so qualification scoring and complete normalization still need work. Review live responses, confirm employer coverage and source terms before expansion, and add durable run history and closure policy before scheduling.

References [Greenhouse Job Board API](https://docs.greenhouse.io/job-board.html), [Ashby public posting API](https://developers.ashbyhq.com/docs/public-job-posting-api).

## ADR 005 · Compose, Git, and layered tests

**Context and decision.** Use one Git repository for requirements, source, and tests. Compose starts PostgreSQL, runs a one-shot migration, and waits for readiness before launching the web tier. CI uses a fresh test volume, runs the production frontend build, runs connector checks and an HTTP stack test, then cleans up. The stack test inserts visibly synthetic rows only in its test environment and cleans them up by fixture ID. Live source smoke tests are separate because rate limits and upstream outages should not turn every code review red.

**Alternatives and consequences.** Native installation would remove Docker as a prerequisite at the cost of OS-specific setup and more version differences. Kubernetes adds operational work without a demonstrated scheduling or reliability need. A simulated database could give faster tests but cannot prove PostgreSQL constraints or migration behavior. This host prevented dependency downloads and did not have Docker installed, so local unit tests use the Python standard library and run under pytest in CI. Pin direct Python dependencies and application framework versions. Freeze transitives and add security scans once the connected build runs. A clean-checkout claim requires observed acceptance evidence. A private GitHub repository gives source continuity and a place for CI.

Reference [Compose startup order](https://docs.docker.com/compose/how-tos/startup-order).
