# ADR-003: Use FastAPI For The Backend API

Status: accepted  
Date: 2026-06-28

## Context

The backend needs typed request validation, OpenAPI generation, dependency injection hooks, and efficient local/server operation.

## Decision

Use FastAPI for the backend API.

## Rationale

FastAPI provides strong Pydantic integration, automatic OpenAPI generation, and a productive path for typed Python 3.13 services.

## Consequences

Business logic must stay out of routers. DTOs remain separate from database models, and services receive dependencies through a composition root.

## Alternatives Considered

Django was rejected because its batteries-included model would add framework coupling beyond current needs. Flask was rejected because OpenAPI and validation would require more assembly.

