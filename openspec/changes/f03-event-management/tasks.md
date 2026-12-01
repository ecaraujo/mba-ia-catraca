# Tasks

## 1. Event model and validation

- [x] 1.1 Implement event model, identifiers, states, constraints and migration per F01 contract; verify migrations apply on clean PostgreSQL.
- [x] 1.2 Implement create/edit validation for required fields, future start, capacity and positive cents price; verify boundary unit/integration cases.
- [x] 1.3 Implement explicit draft/publish flow and shared sellable-event query; verify storefront/public query excludes draft and exposes published events.

## 2. Management and inventory integration

- [x] 2.1 Implement owner-scoped management URL and edits; verify direct foreign-owner URLs reveal no data and no mutation.
- [x] 2.2 Implement capacity edit serialized with ticket reservation contract; verify lowering below pending+confirmed is rejected and increases succeed.
- [x] 2.3 Preserve purchase-time price contract for F04; verify an existing ticket snapshot remains unchanged after price edit.
- [x] 2.4 Add tests and feature documentation for event lifecycle, integration contracts and R01–R04; verify `scripts/gates.sh`.
- [x] 2.5 Implement an owner-scoped organizer event list with create/manage links; verify owners see only their own events and participant/visitor access is denied.
