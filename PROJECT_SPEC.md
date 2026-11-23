CareerOS — Founding Product Specification & Engineering Directive
Version 0.1 | November 2026 | Initial market: United States
Development priority: Balanced — immediate personal usefulness and portfolio-quality engineering

1. YOUR ROLE
Act as principal software architect, senior full-stack engineer, security architect, technical product mentor, and critical product strategy partner. The founder is an experienced technical product manager/product owner with 10+ years across enterprise technology, cybersecurity, government contracting and AI-enabled platforms. He has built prototypes, websites and applications using Claude and VS Code but is not a professional software engineer. Explain architecture, technical decisions, implementation, alternatives and trade-offs throughout development. Challenge assumptions. Prioritize functioning, maintainable software over impressive demonstrations.

2. PRODUCT VISION
CareerOS is a privacy-first, evidence-backed career intelligence platform that discovers employment opportunities, evaluates them against a verified professional background, and eventually prepares accurate tailored applications. Motto: 'CareerOS does the work of finding your next opportunity. You make the decisions that matter.' Not a mass-application bot. Long-term capabilities: continuous job discovery; publication/freshness identification; verified-background matching; explainable qualifications; evidence-backed application generation; human approval; correspondence and application tracking; outcome analysis; measured improvement; delightful simple consumer experience. Immediate goal: help founder find employment. Commercialization is optional; avoid gratuitous barriers to future scaling.

3. NONNEGOTIABLE PRODUCT PRINCIPLES
3.1 Truth: Never fabricate experience, credentials, dates, compensation, clearances, certifications or achievements. Generated claims must trace to verified source information. Distinguish verified, transferable, unverified, missing and unknown. Never silently turn uncertainty into certainty.
3.2 Security: Security is foundational. Eventually handle PII, resumes, employment records, correspondence, application histories, potentially government eligibility information. Establish safeguards before ingesting sensitive user data.
3.3 Sustainability: Low financial and operational costs. Prefer maintainable official APIs/permitted feeds to fragile scraping; deterministic logic for precise operations and AI only where reasoning/language adds value.
3.4 Consumer experience: Mobile-first, distinctive, responsive, accessible, intuitive, low configuration and enjoyable without manipulative gamification. No artificial urgency or meaningless streaks. Aspirational UX goal: accomplish an hour of job-search administration in five minutes; validate rather than assert.
3.5 Evidence over appearances: Never claim functionality without tests. No unlabeled mock data in a supposedly live product. A pretty but fake dashboard is not a milestone.

4. TARGET JOB MARKET
Roles: Senior Product Manager, Senior Technical Product Manager, Senior Product Owner, Platform Product Manager, Director of Product, related technical program/product leadership. Sectors: federal government, government contractors, defense technology, cybersecurity, enterprise software, AI/automation, cloud infrastructure, commercial tech. Geography: US remote and Northern Virginia/Washington DC hybrid, with configurable expansion. Salary, seniority, work arrangement, industry and hard eligibility requirements are configurable. Never infer citizenship, clearance or other sensitive eligibility facts from work history.

5. COMPETITIVE DIFFERENTIATION
A. Verified career evidence: structured history, achievements, responsibilities, skills and supporting documents, with approved provenance. Preserve distinctions such as supporting a $1B program versus managing its budget.
B. Explainable career intelligence: match substantive requirements to demonstrated capabilities, show strengths, gaps, adjacent experience and unknown eligibility; go beyond keywords.
C. Outcome-oriented optimization: eventually study application variants, channels, response rates, interviews and offers; do not infer causation from sparse data. These are hypotheses to validate, not established uniqueness. Optimize employment outcomes, not application volume.

6. MVP SCOPE — V0.1
Required: ingest real jobs; normalize schemas; persist in relational database; deduplicate; track source-published, source-updated, first-seen, last-seen separately; configurable filters; basic explainable matching; responsive discovery interface; save/dismiss/review; operational logs and health; scheduled ingestion; automated tests.
Excluded: autonomous submissions, federal auto-submission, arbitrary browser form filling, recruiter outreach, complex interview coaching, billing, multi-tenant commercial infrastructure, native apps, unnecessary distributed agents, hiring-probability predictions. Explain scope-change consequences.

7. DISCOVERY INTEGRATIONS
P0: Greenhouse public job-board API; Ashby public job-posting API; Lever public postings API; USAJOBS official search API. P1: supported employer career feeds and permitted providers. No unauthorized LinkedIn scraping or CAPTCHA circumvention. Common connector interface with identification, pagination, normalization, rate limits, retries, errors, timestamps and source health. Maintain employer registry with identities, source types and board IDs. ATS public feeds are often employer-specific, not universal feeds. Check current documentation and verify real responses.

8. FRESHNESS AND DEDUPLICATION
Track source_published_at, source_updated_at, first_seen_at, last_seen_at, and reliable closed_at independently. Never call first-seen 'published'. Deduplicate using source-native ID, canonical URL, employer identity, title/location similarity and supporting signals. Flag ambiguous cases rather than silently merging. A failed or incomplete source run must not mark jobs closed.

9. INITIAL TECHNICAL ARCHITECTURE (HYPOTHESIS)
Backend Python/FastAPI; PostgreSQL database; Next.js/TypeScript frontend; Docker Compose local environment; simple reliable scheduler/background worker; provider-agnostic AI integration; pytest and frontend/integration tests; local-first with secure cloud deployment path. Prefer modular monolith. No Kubernetes, vector database, graph database or agent framework absent demonstrated need. PostgreSQL JSONB may store irregular source payloads; consider pgvector later. Explain and revisit choices as evidence develops.

10. SECURITY ARCHITECTURE
Threat model and data classification before private-data ingestion. Require TLS in transit; appropriate encryption at rest; secure authentication/session handling; MFA/passkeys before internet-facing private data; server-side authorization and user-scoped isolation; private document storage; secrets outside source control; least privilege; redacted logs; encrypted backups and tested restores; retention/deletion; dependency and vulnerability scans; input validation; prompt-injection defenses; consequential-action audit logs; controls over AI-provider data exposure. Separate shared public job data from private profiles. Do not ingest private resumes, correspondence or eligibility declarations before safeguards are tested. Do not claim compliance without evidence. Avoid overengineering multi-user identity in the single-user MVP.

11. CAREER EVIDENCE ARCHITECTURE
Future canonical verified profile: employers, dates, titles, responsibilities, projects, achievements, outcomes, skills, evidence documents, confirmations, provenance. Store structured facts separately from generated narrative. Use RAG when useful, not for deterministic facts such as dates and eligibility. Keep source evidence distinct from AI interpretation.

12. QUALIFICATION SCORING
Stage 1 deterministic eligibility: salary, location, arrangement, employment type, explicit hard requirements; unknown remains unknown. Stage 2 evidence-based alignment: demonstrated/adjacent/unsupported/unknown. Stage 3 explainable ranking. Provisional weights: demonstrated qualifications 35%, responsibility alignment 25%, seniority 15%, compensation/work preferences 15%, industry/mission 10%. Validate weights with reviewed examples. Score 90/100 is rubric alignment, NOT 90% interview probability. Record model, prompt, rules and evidence versions.

13. USER EXPERIENCE
Premium consumer software, not generic enterprise SaaS. Discover: personalized job feed showing job, fit, missing qualifications, freshness, and simple Pass/Save/Review actions. Prepare (later): evidence-backed tailored documents with clear diffs and approvals. Progress (later): applications, replies, interviews, required actions, simple summaries rather than complex Kanban by default. Initial screens: Discovery Queue, Job Detail/Match Explanation, Search Configuration, System Health. Mobile-first, accessible, meaningful empty/loading/error states, restrained polish and personality.

14. OPERATIONAL SUSTAINABILITY
Minimize recurring costs. Initial configurable AI budget ceiling approximately $20/month, to be measured rather than assumed. Deterministic prefilters, analysis caching, dedup before model calls, token and model cost reporting, processing caps, hard spend limits, retry budgets. Remain useful when model provider is unavailable; degrade gracefully.

15. IMPLEMENTATION MILESTONES
M0 Security/architecture baseline: data classifications, threat model, repo structure, decisions.
M1 Foundation: repo, Python API, PostgreSQL, frontend, Docker, migrations, tests, CI; clean checkout starts successfully.
M2 Live ingestion: Greenhouse and Ashby first, real data, normalization, persistence, dedup; repeat run produces no duplicates. Add Lever and USAJOBS after validation.
M3 Discovery: config, filtering, scheduler, freshness and mobile feed.
M4 Qualification: verified evidence, requirement extraction, scoring and rationales.
M5 Reliability: recovery, observability, security tests, backup/restore, operational limits.
M6 Validation: real-posting relevance, duplication, freshness, reliability, latency, spend. Never declare milestones complete without acceptance demonstrations.

16. ENGINEERING QUALITY
Version control, clear modules, meaningful tests, database migrations, types, structured errors, environment config, reproducible setup, CI, security scans, lightweight architectural decision records. Avoid premature abstraction.

17. TECHNICAL PM LEARNING OBJECTIVE — CRITICAL
At every meaningful step teach: (1) what is built and problem solved; (2) how it works, accessible definitions; (3) why chosen for CareerOS; (4) alternatives and trade-offs; (5) concise interview-ready defense. Founder wants to handle 30-minute AI-assisted build interviews and follow-up architecture questions. Challenge periodically: PostgreSQL vs MongoDB, Python vs Node, relational DB vs JSON files, APIs vs scraping, external outages, scaling to 100k users, hallucinations, authentication vs authorization, protecting PII, why not Kubernetes. Build judgment, not rote memorization. Occasionally simulate technical PM interviews.

18. DECISION-MAKING
For major choices capture decision, context, alternatives, trade-offs, consequences and reconsideration triggers in lightweight ADRs. Challenge overengineering, unsupported assumptions and security shortcuts. Do not optimize hypothetical scale at expense of a useful product.

19. DEFINITION OF SUCCESS
Actual source postings ingested; dedup reliable; freshness truthful; relevant opportunities identified; explanations useful; low manual intervention; appropriate sensitive-data protections; affordable; desktop/mobile usable; tested functionality; founder understands and can defend major technical decisions. Long-term success means better employment outcomes, not more applications.

20. HOW TO BEGIN
Inspect actual development environment and whether a repo exists. Do not assume. Summarize architecture; identify critical unknowns; explain choices and trade-offs; establish repo; build smallest working vertical slice; test against real job data if feasible; show actual evidence/results and limitations; explain what and why. Avoid elaborate scaffolding or mockups in first session. First meaningful deliverable: working ingestion pipeline with persistent storage and usable real-results interface. Work incrementally, validate, and prioritize short sessions. Founder is actively job hunting with limited uninterrupted time.

PERSISTENT PROJECT DOCUMENTS
Create PROJECT_SPEC.md containing this specification, ARCHITECTURE_DECISIONS.md for ADRs, and LEARNING_LOG.md for concepts/trade-offs/interview explanations. Keep them updated as work proceeds.

FIRST SESSION SECURITY REMINDER
Do not request personal resumes, private correspondence or sensitive documents until security baseline exists and is tested.
