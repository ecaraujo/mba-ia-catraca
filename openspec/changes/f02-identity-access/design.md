# Design

## Context

F01 defines the custom user model, roles, session settings and seed identities. This change owns authentication and authorization behavior, not event or ticket business rules.

## Goals / Non-Goals

**Goals:** secure participant account lifecycle, role separation, owner-scoped event access and private participant ticket views.

**Non-Goals:** public organizer registration, partner API key authentication, password recovery workflows not in the brief, or an independent identity service.

## Decisions

- Use Django's custom user model chosen in F01, built-in password hashing and server-side sessions. Require CSRF protection for browser mutations; do not expose passwords or session secrets in logs.
- Keep authorization checks in querysets/services and mutation paths, not only in templates. Resolve management event through `owner_id = request.user.id`; return a non-disclosing not-found response for foreign IDs.
- Model participant and organizer role explicitly; organizer accounts are seed-only. Participant ownership for tickets is enforced in the ticket queries that F04 consumes.
- Keep application modules in one Django process/database; avoid separate auth service or object-permission library for this MVP.

## Risks / Trade-offs

- [A UI-only guard leaves direct URL/IDOR paths open] -> test backend list, read, and mutation paths with two organizer accounts.
- [Role flags can drift from seeded identities] -> make the seed idempotent and assert role assignment in seed tests.
- [Email case/normalization may permit duplicate identities] -> define normalized unique email behavior and cover it in registration tests.

## Migration Plan

Create the custom user model and initial migration in F01; F02 adds role and auth behavior before other features depend on live accounts. No legacy account migration exists.
# Shared integration contracts

Consume `docs/architecture/contracts.md` as the canonical source for the F01 principal, roles, ownership, and shared identity fields. This feature may define authentication behavior, but must not redefine those shared values.
