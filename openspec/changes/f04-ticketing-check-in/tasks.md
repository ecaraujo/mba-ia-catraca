# Tasks

## 1. Ticket and purchase contract

- [x] 1.1 Add Ticket fields, status constraints, unique code and purchase-price snapshot; verify PostgreSQL migrations and constraints.
- [x] 1.2 Implement shared purchase use case with event-row lock and pending seat reservation; verify web path creates one pending ticket without waiting for gateway.
- [x] 1.3 Route storefront purchases through the use case and add “Meus ingressos”; verify participant sees only event/status/code for own tickets.
- [x] 1.4 Show exact sold-out storefront message and prevent further purchase action; verify `Ingressos esgotados` at zero availability.

## 2. Inventory consistency

- [x] 2.1 Implement availability/occupancy queries and capacity-edit serialization contract; verify pending/confirmed count and declined release.
- [x] 2.2 Add real-PostgreSQL concurrent HTTP test using independent connections; verify 5×202 and 25×409 `sold_out` in two fresh events and repeat the run.
- [x] 2.3 Add purchase-versus-capacity-edit and duplicate-request tests; verify occupied inventory never exceeds capacity.

## 3. Check-in

- [x] 3.1 Implement exact R10 validation order and strings; verify invalid, cancelled, pending, repeated and successful scenarios.
- [x] 3.2 Keep check-in independent from ticket status and add race-safe duplicate check-in behavior; verify confirmed/check-in counts remain distinct.
- [x] 3.3 Publish stable service contracts for payment and partner consumers and feature documentation; verify `scripts/gates.sh`.
