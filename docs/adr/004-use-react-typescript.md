# ADR-004: Use React And TypeScript For The Web Interface

Status: accepted  
Date: 2026-06-28

## Context

The product requires a modern research workspace with company dashboards, filing browsers, financial charts, timelines, and report editing.

## Decision

Use React with TypeScript, delivered through Next.js.

## Rationale

React and TypeScript provide a mature ecosystem for complex local application interfaces. Next.js gives a stable project structure and production build path.

## Consequences

Frontend business rules must remain minimal. Shared semantics should come from generated API contracts rather than duplicated client logic.

## Alternatives Considered

Vue and Svelte were viable but less aligned with the requested stack and likely hiring pool for a long-lived investment research platform.

