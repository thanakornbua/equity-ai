# ADR-007: Store Raw Filings As Immutable File Artifacts

Status: accepted  
Date: 2026-06-28

## Context

Research outputs must be auditable and reprocessable. SEC source documents are large and should remain inspectable outside the database.

## Decision

Store raw filings and large artifacts on disk with content hashes, referenced by relative paths from SQLite.

## Rationale

Files on disk are easy to inspect, back up, and reprocess. SQLite remains focused on structured metadata and knowledge.

## Consequences

The system must maintain path portability, backup both database and artifacts, and avoid mutating raw files.

## Alternatives Considered

Storing raw files as database BLOBs was rejected because it complicates inspection and can bloat the primary database.

