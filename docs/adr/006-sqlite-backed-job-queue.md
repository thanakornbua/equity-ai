# ADR-006: Use A SQLite-Backed Job Queue For V1

Status: accepted  
Date: 2026-06-28

## Context

Filing ingestion, parsing, extraction, embedding, and reporting are long-running workflows. The first deployment target should not require Redis or a hosted queue.

## Decision

Use a SQLite-backed job queue for v1 behind a queue interface.

## Rationale

This keeps local deployment simple and aligns with the local-first architecture.

## Consequences

The queue must use leases, retries, and idempotency keys. High-concurrency deployments may later swap the queue implementation.

## Alternatives Considered

Redis Queue and Celery were rejected for v1 because they add mandatory infrastructure before the product needs distributed throughput.

