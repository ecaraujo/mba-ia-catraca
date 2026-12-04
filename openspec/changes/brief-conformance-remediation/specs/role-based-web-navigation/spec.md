# Spec Delta

## Purpose

Define os caminhos de navegação visíveis para visitantes, participantes e organizadores sem substituir as regras de autorização no servidor.

## ADDED Requirements

### Requirement: Navigation follows the authenticated role
The web interface SHALL expose navigation appropriate to the current role on storefront, account, ticket, and organizer pages.

#### Scenario: Visitor finds account entry points
- **WHEN** a visitor opens the storefront or an account page
- **THEN** the page provides links to the storefront, sign-in, and participant registration

#### Scenario: Participant finds ticket and session actions
- **WHEN** an authenticated participant opens a web page
- **THEN** the page provides links to the storefront and own tickets and a CSRF-protected POST action to sign out

#### Scenario: Organizer finds event operations and session action
- **WHEN** an authenticated organizer opens a web page
- **THEN** the page provides links to the storefront, own events, event creation, and a CSRF-protected POST action to sign out

### Requirement: Login redirects by role and honors safe next targets
After successful login, the system SHALL send an organizer to event management and a participant to the storefront unless a safe same-host `next` target was supplied.

#### Scenario: Default organizer destination
- **WHEN** an organizer signs in without a `next` target
- **THEN** the response redirects to `/organizer/events/`

#### Scenario: Default participant destination
- **WHEN** a participant signs in without a `next` target
- **THEN** the response redirects to the storefront

#### Scenario: Unsafe next target
- **WHEN** an authenticated user submits a login form with an external `next` target
- **THEN** the system ignores that target and redirects to the user's role destination
