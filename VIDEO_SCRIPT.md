# 5–7 minute recording guide
0:00–1:30: Show README architecture. Explain producer, durable RabbitMQ, worker and SQLite. Show auto_ack=False and ACK after commit. Explain why auto-ACK is unsafe; describe actual audit findings, not invented corrections.
1:30–3:15: Open dashboard and Network tab. Submit an order. Show 202 and job ID, then 200 polling and completed after four seconds. Run README curl timing command and report actual latency.
3:15–5:15: Click submit five times; show RabbitMQ queue counts and worker logs. Submit another job, kill worker, submit two more, restart worker. Verify all IDs complete and show ACK logs. Allow enough time for queue to drain.
5:15–6:30: Explain burst buffering, failure isolation, eventual consistency, at-least-once delivery and idempotency. Discuss non-atomic publish/status writes and retry limits as production improvements. Keep webcam visible throughout.
