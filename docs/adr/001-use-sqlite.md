# ADR-001: Use SQLite As The Primary Local Database

Status: accepted  
Date: 2026-06-28

## Context

Equity-AI is local-first and must run on Apple Silicon laptops, Linux servers, and Windows through WSL2. The system needs durable structured knowledge with simple backup and low operational overhead.

## Decision

Use SQLite as the primary database for the initial product architecture.

## Rationale

SQLite matches the local-first requirement, avoids a mandatory server database, supports transactional durability, and keeps backup and restore workflows understandable for individual researchers.

## Consequences

The architecture must manage write concurrency carefully, use short transactions, and design migrations rigorously. Future queue or collaboration needs may require an adapter-backed move to another database for specific deployments.

## Alternatives Considered

PostgreSQL was rejected for v1 because it adds operational complexity to local laptop deployments. DuckDB was rejected as the primary store because the system needs transactional application state, not only analytics.

