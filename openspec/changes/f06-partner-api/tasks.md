# Tasks

## 1. Authentication and contract

- [x] 1.1 Implement API key storage/verification and protect all partner routes; verify missing/invalid key returns exact 401 body on each route.
- [x] 1.2 Implement GET events with shared sellable query and serializer; verify exact fields/types, draft/cancelled exclusion, cents and availability.

## 2. Purchases and lookup

- [x] 2.1 Implement POST purchase validation order and exact errors; verify malformed request precedes unavailable event and sold-out checks.
- [x] 2.2 Delegate accepted purchase to F04 service and payment contract; verify HTTP 202 pending, shared availability and no gateway wait.
- [x] 2.3 Implement ticket lookup for both channels with independent `checkedIn`; verify exact 200 and 404 payloads.

## 3. Contract and cross-feature verification

- [x] 3.1 Add contract tests for all routes and auth/errors; verify fields/status/error strings against brief.
- [x] 3.2 Add cross-feature tests showing partner tickets appear in inventory, check-in, cancellation and dashboard; verify `scripts/gates.sh`.
- [x] 3.3 Document the fixed contract and local key location in README map without adding real secrets; verify clone-clean instructions identify only local seed credential.
