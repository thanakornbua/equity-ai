# ADR-005: Use Provider-Neutral LLM Interfaces

Status: accepted  
Date: 2026-06-28

## Context

Equity-AI must run with MLX-LM on Apple Silicon, llama.cpp on Linux, and future compatible providers without rewriting business workflows.

## Decision

All AI access will pass through provider-neutral interfaces. Business code will not call model runtimes directly.

## Rationale

This preserves local-first operation, makes providers replaceable, and keeps model-specific workarounds inside infrastructure adapters.

## Consequences

The team must invest in typed request/response contracts and record model metadata for reproducibility.

## Alternatives Considered

Direct MLX-LM integration was rejected because it would couple business logic to Apple Silicon. Direct OpenAI-compatible calls were rejected because local-first is a primary constraint.

