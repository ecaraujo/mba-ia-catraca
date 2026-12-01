# Design

## Context

F01 defines shared event identifiers, lifecycle values, money units and app contracts. F02 provides organizer identity and ownership authorization. F03 owns event creation and ordinary publication/editing; F07 owns irreversible cancellation.

## Goals / Non-Goals

**Goals:** enforce R01–R04 consistently in web and internal consumers, expose only sellable events, and preserve historical ticket pricing.

**Non-Goals:** payment, ticket creation, partner HTTP contract, check-in, cancellation transition processing, or dashboard aggregation.

## Decisions

- Store price as integer `price_cents`; convert validated form input from decimal currency without binary floating-point arithmetic.
- Store event start as timezone-aware datetime; accept the brief's flexible timezone policy and validate strictly that it is later than current time on create/edit.
- Store capacity as a positive integer and lifecycle as explicit draft/published/cancelled state. Cancellation is irreversible and owned by F07; ordinary event edits must consult that state contract.
- Keep public listing query centralized and parameterized by sellable state; partner API consumes it rather than reimplementing visibility.
- Event management URL uses opaque string IDs from F01 and backend owner scope from F02. Templates never provide the sole authorization boundary.
- Organizer event list is available at `/organizer/events/` and is built from `organizer_owned(Event.objects.all(), request.user)`; it exposes only that principal's events and links to the existing create/manage pages. Participant access is denied and visitors are redirected to login.
- Capacity edit must serialize with purchase reservation using the event row locking/conditional update contract from F04; do not perform an unprotected count-then-save.

## Risks / Trade-offs

- [Concurrent capacity reduction races with purchase] -> share the same PostgreSQL event-level serialization boundary as F04 and integration-test both operations.
- [Money conversion rounds unexpectedly] -> validate decimal input and convert exactly to cents; test fractional and invalid cases.
- [Lifecycle rules duplicate in partner list] -> expose one domain query for published/non-cancelled events.

## Migration Plan

Create the event model and migration after F01 custom user model; existing data is absent. Follow-up cancellation migration/behavior belongs to F07.
# Shared integration contracts

Consume `docs/architecture/contracts.md` as the canonical source for F01 event identifiers, lifecycle states, monetary units, and ownership fields. This feature may implement event behavior, but must not redefine those shared values.
