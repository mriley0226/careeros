# CareerOS

CareerOS discovers public employment opportunities. This foundation offers manual employer-board sync and a read-only discovery page backed by PostgreSQL.

- [Founding specification](PROJECT_SPEC.md)
- [Architecture decisions and threat model](ARCHITECTURE_DECISIONS.md)
- [Learning log and interview answers](LEARNING_LOG.md)

## Run the local stack

Requirements include Docker Engine 28 or newer with Docker Compose v2, and network access for dependencies and the public employer feeds.

```sh
docker compose up --build --wait
docker compose exec api python -m careeros.ingest greenhouse
docker compose exec api python -m careeros.ingest ashby
```

Open [CareerOS](http://127.0.0.1:3000). Try searching for a title or employer. A new database starts empty, and only the sync commands populate it. The registered boards are Anthropic via Greenhouse and OpenAI via Ashby. PostgreSQL uses a named volume. `docker compose down` preserves it. Use the local stack for public job data only.

## Test a clean stack

Use a fresh Compose project name for each clean acceptance run.

```sh
docker compose -p careeros-check up --build --wait
docker compose -p careeros-check -f compose.yaml -f compose.test.yaml run --build --rm --no-deps test
docker compose -p careeros-check -f compose.yaml -f compose.test.yaml down --volumes
```

The final command removes the isolated test project's data. CI runs the same stack check. To run the connector checks without containers or third-party Python packages, run this command from `backend/`.

```sh
python -m unittest discover -s tests -p test_sources.py -v
```

## Acceptance status

| Milestone | Current evidence | Remaining acceptance |
| --- | --- | --- |
| M0 security and architecture baseline | Data classification, threat model, bounded local exposure design, and decision records | Verify runtime network exposure and test private-data safeguards before adding any private data |
| M1 foundation | App, migration, Docker configuration, source unit tests, stack test, and GitHub workflow implemented | Observe a successful clean Docker build, stack test, and CI run. Lock transitive dependencies and run dependency scans |
| First M2 slice | Greenhouse and Ashby adapters, manual ingestion command, and results page implemented | Run real feeds twice and verify database counts, timestamps, and rendered results. Add normalized fields, cross-source review, closure policy, and remaining P0 feeds in later work |

The Windows development shell lacks Docker and PostgreSQL and could not reach package registries or live feeds. The live smoke procedure starts by syncing both boards, checking that results appear, then repeating the sync and comparing source-key counts and first/last-seen fields. Expect provider board counts to change when the source itself adds postings, so verify identity and timestamps for a sample of repeated IDs.
