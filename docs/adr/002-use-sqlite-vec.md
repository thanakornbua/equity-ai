# ADR-002: Use sqlite-vec For Local Semantic Retrieval

Status: accepted  
Date: 2026-06-28

## Context

The knowledge base requires semantic search while keeping company data local and portable.

## Decision

Use `sqlite-vec` for vector retrieval in the SQLite database boundary.

## Rationale

This keeps semantic retrieval local, avoids introducing a separate vector database, and aligns with the EDD requirement that SQLite remains the local system of record.

## Consequences

The team must track sqlite-vec compatibility across target platforms and keep provider-neutral embedding metadata so embeddings can be rebuilt when models change.

## Alternatives Considered

Dedicated vector databases were rejected for Sprint 1 because they increase deployment complexity. In-memory vector search was rejected because embeddings must persist.

