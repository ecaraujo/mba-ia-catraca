# Spec Delta

## Purpose

Manage event data and publication so organizers control their own sales offerings and buyers see only valid published events.

## ADDED Requirements

### Requirement: Event data validation
An event SHALL have a name, future start date/time, location, integer capacity of at least one, and a price greater than zero represented in cents internally.

#### Scenario: Create event with past date
- **WHEN** an organizer creates an event whose start is in the past
- **THEN** creation is rejected with a validation message and no event is persisted

#### Scenario: Invalid capacity or price
- **WHEN** event input has capacity below one, non-integer capacity, or non-positive price
- **THEN** the event is rejected without persistence

#### Scenario: Edit event date
- **WHEN** an organizer edits an event to a start time that is not in the future
- **THEN** the edit is rejected and stored event data remains unchanged

### Requirement: Draft and publication lifecycle
Every newly created event SHALL be draft until its organizer publishes it; only published, non-cancelled events SHALL appear in public listings and accept purchases.

#### Scenario: Draft visibility
- **WHEN** a draft event exists
- **THEN** it is absent from the storefront and public partner listing

#### Scenario: Published visibility
- **WHEN** the owner publishes a valid draft event
- **THEN** it appears in the storefront and public partner listing unless cancelled

### Requirement: Capacity changes preserve occupied inventory
The system SHALL reject any capacity reduction below pending plus confirmed tickets and SHALL allow safe increases.

#### Scenario: Reduce below occupied seats
- **WHEN** an organizer sets capacity below pending plus confirmed ticket count
- **THEN** the change is rejected and capacity remains unchanged

#### Scenario: Increase capacity
- **WHEN** an organizer increases capacity
- **THEN** the new capacity is saved and available seats increase by the same amount

### Requirement: Price changes preserve prior purchase price
Changing event price SHALL affect only purchases created after the change; existing tickets retain their purchase-time price.

#### Scenario: Change price after sale
- **WHEN** an organizer changes price after a ticket has been purchased
- **THEN** the existing ticket's price remains unchanged and a later purchase snapshots the new price

### Requirement: Event management page
Each event SHALL have a unique management URL available only to its owning organizer.

#### Scenario: Owner opens event management
- **WHEN** the owning organizer requests the event's management URL
- **THEN** the page displays controls for event management and integration slots for ticketing, check-in and reporting

#### Scenario: Non-owner opens event management
- **WHEN** another organizer, participant, or visitor requests that URL
- **THEN** backend authorization exposes no event details

### Requirement: Organizer-owned event listing
The organizer area SHALL provide a list containing only events owned by the authenticated organizer, with a link to each event's management page and a way to create an event.

#### Scenario: Organizer lists own events
- **WHEN** an organizer requests the organizer event list
- **THEN** the list shows that organizer's events and omits events belonging to other organizers

#### Scenario: Non-organizer requests organizer event list
- **WHEN** a participant or visitor requests the organizer event list
- **THEN** access is denied or redirected to authentication without exposing event data
