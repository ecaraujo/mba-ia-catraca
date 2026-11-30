# Tasks

## 1. Identity lifecycle

- [x] 1.1 Implement participant registration with normalized unique email and safe password handling; verify valid and duplicate/invalid cases in containerized tests.
- [x] 1.2 Implement login/logout and session/CSRF behavior; verify browser flows with Playwright and reject invalid credentials.
- [x] 1.3 Ensure organizers are seed-only; verify public registration cannot create organizer privileges.

## 2. Authorization and privacy

- [x] 2.1 Apply role checks to organizer routes and queries; verify anonymous/participant access is denied.
- [x] 2.2 Scope event management reads and writes to owner; verify organizer B cannot see or mutate organizer A's event via list or direct URL.
- [x] 2.3 Define participant ticket query boundary for F04; verify one participant cannot retrieve another's ticket list.
- [x] 2.4 Document auth and ownership contracts and add focused regression tests; verify through `scripts/gates.sh`.
