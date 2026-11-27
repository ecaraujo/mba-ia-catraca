# Spec Delta

## Purpose

Identify participants and seed-provisioned organizers, and enforce their permitted actions on every protected route and object.

## ADDED Requirements

### Requirement: Participant account lifecycle
The system SHALL let a participant create an account with name, email, and password, authenticate, and end their session.

#### Scenario: Participant registration and login
- **WHEN** a visitor submits valid name, unique email, and password, then logs in with the account
- **THEN** the system creates a participant identity and grants an authenticated participant session

#### Scenario: Invalid or duplicate registration
- **WHEN** registration data is invalid or the email is already registered
- **THEN** the account is not duplicated and a safe validation error is shown

### Requirement: Organizer accounts are provisioned
The system SHALL provision organizer accounts through the idempotent local seed and SHALL NOT provide public organizer registration.

#### Scenario: Organizer registration attempt
- **WHEN** a visitor attempts to create an organizer account through the product
- **THEN** no organizer identity is created and organizer creation remains restricted to seed administration

### Requirement: Role-gated areas
The system SHALL deny access by default and allow only the applicable participant or organizer role to use protected areas.

#### Scenario: Visitor or participant opens organizer area
- **WHEN** an unauthenticated visitor or participant requests an organizer route
- **THEN** the backend denies access without returning organizer event data

### Requirement: Organizer ownership authorization
Every organizer event query and mutation SHALL be scoped to the authenticated organizer's ownership on the backend.

#### Scenario: Cross-organizer direct URL
- **WHEN** organizer B requests the management URL or mutating action for organizer A's event ID
- **THEN** the response reveals no event name, metrics, or tickets and performs no mutation

#### Scenario: Organizer list
- **WHEN** an organizer views their management list
- **THEN** only events owned by that organizer are returned

### Requirement: Participant ticket privacy
The system SHALL return a participant's ticket history only to that participant.

#### Scenario: Access another participant's ticket list
- **WHEN** a participant requests another participant's tickets by direct URL or altered identifier
- **THEN** the system denies access and does not disclose ticket data
