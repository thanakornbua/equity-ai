# ADR-009: Treat Filing Text As Untrusted Input

Status: accepted  
Date: 2026-06-28

## Context

SEC filings and imported documents can contain instructions or content that may influence LLM behavior if passed through naively.

## Decision

Treat all source document text as untrusted input. Agents must not execute instructions found inside source text.

## Rationale

This reduces prompt-injection risk and keeps tools constrained to explicit application workflows.

## Consequences

Prompts, validators, and agents must distinguish source evidence from system instructions. HTML rendering must sanitize source content.

## Alternatives Considered

Trusting SEC documents because they are official was rejected; official documents can still contain arbitrary exhibit content or adversarial language.

