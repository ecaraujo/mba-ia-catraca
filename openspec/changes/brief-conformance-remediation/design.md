# Design

## Context

See `proposal.md` for the review findings. Existing feature specs live under their original OpenSpec changes; the repository has no synchronized `openspec/specs/` capabilities. The product already has a shared templates directory, role-aware `User`, PostgreSQL row locking for ticket creation, one canonical ticket query in F04, Celery/Redis payments, and a Docker test harness.

## Goals / Non-Goals

**Goals:** make evaluator flows discoverable from the UI; preserve persisted values on rejected edits; normalize check-in codes; make API input/timezone handling match the brief; remove duplicate inventory definitions; complete traceability/documentation; refresh independent evidence and project state.

**Non-Goals:** changing the brief's routes, response fields/statuses/error precedence, gateway delays, authorization rules, capacity locking, real payment integration, deployment, or other out-of-scope behavior. Do not archive existing OpenSpec changes or edit any committed evaluation report.

## Decisions

- Use one `templates/base.html` with navigation selected by `request.user.role`; make account, storefront, ticket and organizer templates extend it. Keep logout as an existing CSRF-protected POST. Override login success URL by role and use Django's validated redirect target only when it is safe for the current host.
- Keep authorization checks in views and services. Navigation is discoverability only and does not substitute for R13 backend authorization.
- For rejected event updates, reload the event from PostgreSQL after the service rejects the mutation; retain the bound form errors while rendering the persisted event object.
- Normalize check-in input with trim plus uppercase before lookup. Do not reorder the existing `R10` checks or alter any message.
- Partner purchase parsing requires the two documented fields, validates them as before, ignores extra keys, and preserves 401 → 422 → 404 → 409 ordering. Format `startsAt` with Django's configured local timezone; preserve its ISO 8601 instant and response shape.
- Make `apps.ticketing.services.occupied_ticket_count` the only inventory count. `apps.events` imports it lazily at use sites to avoid the current F03/F04 module cycle; remove unused capacity helper code. Continue using PostgreSQL row locks for purchase, payment and cancellation.
- Update the existing feature contracts and PRD mapping without inventing evaluation results. New PRD-X13/X14/X15 map to existing F05/F06/F07 contract checks, and their criteria must be supported by the historical evidence; otherwise the independent evaluator records a failure and a new contract item is planned before state completion.
- Fix the README API root and list PR history by implementation versus follow-up/evaluation, based on actual GitHub PR files and titles. Document the one-worker setting and local `DEBUG`/HTTPS coupling as current decisions; do not increase workers in this change.
- Mark all features `in_progress` while new reports are pending. A fresh evaluator context per feature creates a new dated report on the final implementation commit. After reports merge, update report pointers; set `completed` only after a separate post-commit reconciliation and the full clean-clone evaluator flow.

## Risks / Trade-offs

- [Navigation template refactor can alter form or message rendering] → keep existing content and add browser/client tests for each role and account page.
- [A login `next` parameter can become an open redirect] → rely on Django's host/scheme validation and test external URLs.
- [Changing API parsing may unintentionally alter validation precedence] → add request cases for missing fields plus extra fields and retain the authorization-first view flow.
- [Lazy inventory imports can create initialization regressions] → exercise models, migrations, event edits, cancellation, and API list in full Docker gates.
- [New evaluation can reveal findings or fail due to evidence gaps] → do not fabricate reports or mark state complete; correct the issue and request another fresh evaluation.
- [README PR history can misattribute shared PRs] → label implementation and follow-up PRs separately and link to actual merged PRs.

## Migration Plan

No database migration is expected. Land implementation and documentation through reviewed PRs, run Docker gates for each change group, then request independent feature evaluations. Integrate new immutable reports, reconcile state, and finally run the public up/down/gates harness plus the clean-clone evaluator flow and two PostgreSQL R07 rounds. Roll back a code-only PR by reverting that PR; never delete or rewrite reports.
