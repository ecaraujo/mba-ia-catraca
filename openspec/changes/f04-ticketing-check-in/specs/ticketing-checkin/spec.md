# Spec Delta

## Purpose

Create and track single event tickets while preserving capacity under concurrent sales, and validate entry through an independent check-in marker.

## ADDED Requirements

### Requirement: Purchase creates one pending ticket and reserves a seat
Each accepted purchase SHALL create exactly one pending ticket, snapshot current event price, assign a unique code, and occupy one seat before responding.

#### Scenario: Web purchase accepted
- **WHEN** an authenticated participant purchases a sellable event with a valid request and available seat
- **THEN** one pending ticket is created with event, participant, unique code and purchase-time price and the response does not wait for gateway completion

#### Scenario: Partner-originated buyer
- **WHEN** a partner purchase is accepted
- **THEN** the pending ticket has no participant account association but participates in the same inventory and ticket lifecycle

### Requirement: Occupancy and availability
Occupied seats SHALL equal pending plus confirmed tickets; available seats SHALL equal capacity minus occupied seats and SHALL be zero for a cancelled event.

#### Scenario: Pending ticket occupies a seat
- **WHEN** a pending ticket is created
- **THEN** availability decreases immediately by one

#### Scenario: Declined or cancelled ticket releases seat
- **WHEN** a ticket changes from pending to declined or cancelled
- **THEN** it no longer counts as occupied

### Requirement: Concurrent sales never exceed capacity
The system SHALL serialize or conditionally reserve event inventory in PostgreSQL so simultaneous purchases through every channel cannot create more occupied tickets than event capacity.

#### Scenario: Thirty simultaneous purchases for five seats
- **WHEN** thirty HTTP purchase requests run concurrently against a new event of capacity five
- **THEN** exactly five return HTTP 202 and twenty-five return HTTP 409 with `sold_out`, with no more than five occupied tickets

#### Scenario: Repeat concurrency proof
- **WHEN** the same concurrency scenario is repeated against a second new event
- **THEN** the result remains exactly five HTTP 202 and twenty-five HTTP 409 `sold_out`

### Requirement: Storefront communicates sold-out state
When an event has no available seats, the storefront SHALL display the exact text `Ingressos esgotados` instead of a purchase action or as the result of an attempted purchase.

#### Scenario: Storefront event is sold out
- **WHEN** all seats are occupied or the event is cancelled
- **THEN** the participant sees `Ingressos esgotados` and cannot create another ticket

### Requirement: Capacity edits share inventory serialization
Event capacity changes SHALL use the same database serialization boundary as ticket reservation and SHALL reject capacity below current occupied ticket count.

#### Scenario: Capacity reduction races with purchase
- **WHEN** a capacity reduction and purchase occur concurrently
- **THEN** their serialized outcome preserves occupied seats less than or equal to capacity

### Requirement: Participant ticket list
The system SHALL show each authenticated participant their own tickets with event, status and unique code.

#### Scenario: View own tickets
- **WHEN** a participant opens “Meus ingressos”
- **THEN** only their purchased tickets are shown with event, localized status label and code

### Requirement: Check-in validation order and messages
Check-in SHALL apply the R10 conditions in order and display the exact message for the first matching condition.

#### Scenario: Invalid code or code from another event
- **WHEN** submitted code does not exist or belongs to another event
- **THEN** the message is `Ingresso inválido para este evento`

#### Scenario: Cancelled event
- **WHEN** the code belongs to the event but the event is cancelled
- **THEN** the message is `Evento cancelado`

#### Scenario: Ticket is not confirmed
- **WHEN** a valid same-event ticket is not confirmed and the event is not cancelled
- **THEN** the message is `Ingresso não confirmado`

#### Scenario: Ticket already checked in
- **WHEN** a confirmed ticket has already passed check-in
- **THEN** the message is `Ingresso já utilizado`

#### Scenario: First valid check-in
- **WHEN** a confirmed, unused same-event ticket is checked in
- **THEN** the message is `Entrada liberada` and checked-in becomes true without changing ticket status

### Requirement: Partner ticket has no participant ownership
Partner-created tickets SHALL be queryable through the partner contract and SHALL not appear in any participant's personal ticket list.

#### Scenario: Partner ticket ownership
- **WHEN** a partner-originated ticket is created and participant lists are queried
- **THEN** it affects event operations but is not assigned to a participant account
