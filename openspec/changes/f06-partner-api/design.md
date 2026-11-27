# Design

## Context

The brief defines three CLI-tested routes and exact response shapes. F03 provides sellable event queries; F04 provides one purchase service, inventory and ticket lookup; F05 supplies asynchronous payment dispatch.

## Goals / Non-Goals

**Goals:** exact compatibility, key protection, stable validation precedence and behavior parity with storefront.

**Non-Goals:** API versioning changes, OAuth, public user auth, new partner endpoints, bulk orders or a separate business-rule implementation.

## Decisions

- Use Django REST Framework serializers/views for transport validation, but explicitly control observable ordering: authenticate API key first; validate body and email/card shape next; then resolve sellable event; then reserve seat via F04 service.
- Keep paths/methods/fields/status/error strings exactly as in the brief. Event IDs/ticket IDs are opaque strings. Return `startsAt` as ISO-8601, `priceCents` integer, `availableSeats` integer.
- Store only a hash of the partner key; the seed provisions a documented local-only key, and production-like secret configuration comes from environment. Do not log key or card number.
- GET event list delegates to F03 sellable query and F04 inventory calculator. POST delegates to F04 purchase service; GET ticket delegates to shared ticket lookup. API does no direct model mutations.
- Partner ticket has `buyer_email`, not participant FK, so it enters shared lifecycle but never appears in participant “Meus ingressos”.
- Contract tests assert response schema, status, error body and validation order. Integration tests verify same availability and metrics as web.

## Risks / Trade-offs

- [Framework validation runs before auth unexpectedly] -> test missing/invalid key with malformed body and configure auth gate first.
- [Changing serializer output breaks CLI evaluator] -> golden contract tests compare field names/types and errors to the brief.
- [Parallel API feature duplicates purchase service] -> depend on frozen F04 API and reject route-level inventory mutations in review.

## Migration Plan

Implement after F03/F04 shared services are integrated; seed local partner key via F01 command. No external partner migration is needed.
# Shared integration contracts

Consume `docs/architecture/contracts.md` as the canonical source for F01 event/ticket fields, identifiers, statuses, cents, purchase result, and the fixed partner HTTP contract. Do not redefine these shared interfaces.
