# ADR-008: Generate Durable Company Profile Snapshots

Status: accepted  
Date: 2026-06-28

## Context

Company profiles must be fast to load, reproducible, and reviewable over time.

## Decision

Generate and persist company profile snapshots from validated facts, financials, and timeline events.

## Rationale

Snapshots support time travel, auditability, and fast dashboard rendering.

## Consequences

Profile refresh becomes a background job and profile data may be eventually consistent with newly ingested filings.

## Alternatives Considered

Live profile synthesis on each page view was rejected because it is slower, less reproducible, and too model-dependent.

