# ADR-010: Use Docker Compose For Local Deployment

Status: accepted  
Date: 2026-06-28

## Context

Equity-AI needs repeatable local and server deployment without requiring Kubernetes or cloud infrastructure.

## Decision

Use Docker Compose as the primary deployment mechanism for the web, API, worker, data volume, and optional model runtime.

## Rationale

Compose gives enough orchestration for a local-first single-tenant system while remaining approachable for researchers and developers.

## Consequences

Production hardening must document reverse proxy, TLS, backups, and platform-specific model runtime differences.

## Alternatives Considered

Kubernetes was rejected for v1 because it is too operationally heavy. Bare-process scripts were rejected because they drift across platforms.

