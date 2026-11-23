# CareerOS learning log

Append entries for meaningful decisions. Each entry explains the problem, how the technology works, why it fits CareerOS, the trade-off, and how to defend it in a technical PM interview.

## 2026-11-23 · Public-only trust boundary · ADR 001

**What and how.** Classify data before building features around it. A trust boundary marks where assumptions change, such as employer JSON entering the application or a browser asking for data. Authentication establishes identity. Authorization decides what that identity can access or change. This local posting slice has no account or private-data path.

**Why and trade-off.** A local single-user workflow lets us test whether discovery saves time while postponing an account system. Private profiles or hosted access require tested controls before the first upload. Retrofitting those controls after data collection would make it difficult to prove what was protected and where it went.

**30-second defense.** “This first slice fetches only public employer postings. The web server binds locally, the API and database stay on the internal network, and we have no profile upload. Before private data, I’d require the app to demonstrate who can read which records, how backups restore, and how user data is deleted.”

## 2026-11-23 · Python API and TypeScript UI · ADR 002

**What and how.** FastAPI turns typed Python functions into HTTP endpoints. Next.js renders the HTML on the server and queries FastAPI inside the local network. TypeScript checks frontend assumptions at build time. A type declaration alone does not check an arbitrary JSON response at runtime.

**Why and trade-off.** Python suits data ingestion and future evidence analysis. Next.js gives a path from a simple responsive results page to richer workflows. Node throughout would reduce languages, contracts, and pipeline complexity. The extra runtime earns its place if both the data workflow and richer UX materialize.

**30-second defense.** “I kept the jobs logic in one Python service with a typed FastAPI boundary. The Next.js screen uses that same API. One TypeScript stack is a valid simpler option, and I’d reconsider the split if it slowed delivery. I’d add a generated client when maintaining the contract by hand starts causing bugs.”

## 2026-11-23 · Database guarantees and migrations · ADR 003

**What and how.** A composite key is multiple columns that together identify a record. A transaction commits its changes as a unit. An upsert inserts when a key is new and updates a matching row when the key already exists. A migration is a versioned change to the database structure.

**Why and trade-off.** A retry or overlapping run can otherwise create duplicates or move freshness backward. PostgreSQL provides a uniqueness guarantee alongside structured queries and future relationships. SQLite would be lighter and could enforce the same key. A JSON file would move concurrent-write handling into our code.

**30-second defense.** “I gave each source posting a composite key and let PostgreSQL enforce it. A repeat run updates the existing record, while earliest and latest observations protect our freshness labels. I’d treat cross-board matches separately because a similar title is weak evidence of identity.”

## 2026-11-23 · Official feeds and freshness · ADR 004

**What and how.** An adapter translates a provider’s public response into CareerOS fields. A source timestamp describes what the provider reports. First seen and last seen describe what our system observed. Missing fields stay unknown.

**Why and trade-off.** Official interfaces avoid relying on a career-page layout, though they still have outages and employer-specific coverage. Bounded retries make a temporary failure recoverable. Marking missing rows closed after a failed run would destroy reliable state.

**30-second defense.** “I map Greenhouse’s update time and Ashby’s publication time to different fields. CareerOS observations live in different columns. When upstream data is unavailable, I preserve the last good results and show the failure to the operator.”

## 2026-11-23 · Compose and acceptance evidence · ADR 005

**What and how.** Compose runs a set of local containers together. Liveness answers whether the process can respond. Readiness answers whether it can serve the real workflow, including having the correct database schema. CI runs checks in a clean environment on repository changes.

**Why and trade-off.** A pure unit test quickly proves source parsing. A stack test exercises migrations, PostgreSQL behavior, HTTP, and rendered HTML. A live smoke run covers real provider compatibility. They have different failure modes. Compose costs local setup and image pulls, while a native install costs OS-specific troubleshooting.

**30-second defense.** “I test parsing with fixtures, then use a clean Docker stack to prove that a row survives an upsert and appears in the actual UI. I validate upstream feeds separately because a provider outage should not block unrelated code changes. I’d add orchestration only after measuring a need.”

**Interview exercise.** A job appears on Monday, disappears during Tuesday’s failed Greenhouse run, and returns Wednesday with an updated location. Explain first seen, last seen, source update and closure. Then explain which test catches each failure. A strong answer preserves Monday’s first seen, records Wednesday as last seen and uses only the provider’s update time. The failed run establishes no closure. Unit tests protect parsing, database tests protect the upsert, and a live run tests provider compatibility.
