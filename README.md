# Week 06 — Asynchronous Order Processing
Client → Flask API → durable RabbitMQ jobs queue → single worker → SQLite status store. API reads SQLite for polling. Invalid messages route to dead queue.
## Run
`docker compose up --build -d`
Open http://localhost:8080 and http://localhost:15672 (guest/guest).
Submit: `curl -i -w '\nTime: %{time_total}s\n' -H 'Content-Type: application/json' -d '{"order":"demo"}' http://localhost:8080/api/jobs`
Poll: `curl http://localhost:8080/api/jobs/JOB_ID` (replace JOB_ID).
## AI disclosure and audit
Tool: ChatGPT. User prompt: “do it ?” with the attached Week 06 assignment (including its sample prompt and rubric). AI generated this implementation. Audit checks: real external broker, publisher confirmation, durable queue and persistent messages, manual ACK after committed completion, NACK with requeue for transient failures, dead-letter routing for invalid messages, and completed-job deduplication. A hypothetical auto-ACK implementation would lose work on a crash; this implementation explicitly disables auto-ACK. No actual earlier faulty draft or manual student correction is claimed. Review the code yourself and document any real corrections.
## QA — pending local execution
- [ ] Submit job: HTTP 202, unique ID, measure response under 100ms, poll until completed.
- [ ] Click submit five times quickly; observe RabbitMQ ready/unacked counts.
- [ ] Submit job and immediately run `docker compose kill worker`; submit two more jobs; run `docker compose up -d worker`; verify every ID completes.
- [ ] Inspect browser Network tab (202/200) and `docker compose logs -f api worker` (PUBLISH, PROCESS, ACK).
## Limitations
Local teaching demo, single worker, simulated work, no authentication. SQLite and RabbitMQ writes are not atomic; production requires a transactional outbox and bounded retry policy. A crash after simulated work but before status commit can repeat work; no external side effects are performed. Latency and recovery must be measured locally.
