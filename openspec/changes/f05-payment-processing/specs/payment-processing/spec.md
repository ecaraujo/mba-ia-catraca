# Spec Delta

## Purpose

Process simulated gateway decisions asynchronously and recoverably while preserving ticket state, seat occupancy and cancellation invariants.

## ADDED Requirements

### Requirement: Validate simulated card before creating a ticket
The system SHALL accept only a 16-digit simulated card number and SHALL reject invalid lengths before creating a ticket or payment attempt.

#### Scenario: Invalid card length
- **WHEN** a purchase submits a card number other than 16 digits
- **THEN** the purchase is rejected before ticket creation and no card number is stored or logged

### Requirement: Simulated gateway response and standard timing
The default gateway SHALL approve or decline and delay its response according to the exact card-final mapping and timing in the brief.

#### Scenario: Fast approval and decline
- **WHEN** the final digits are 0001 or 0002 in standard mode
- **THEN** 0001 approves and 0002 declines with response after 2–5 seconds

#### Scenario: Slow approval and decline
- **WHEN** the final digits are 0003 or 0004 in standard mode
- **THEN** 0003 approves and 0004 declines with response after 30–40 seconds

#### Scenario: Other card final
- **WHEN** any other valid 16-digit final is submitted
- **THEN** the gateway declines after 2–5 seconds

### Requirement: Payment is asynchronous
Purchase endpoints SHALL return after pending ticket creation without waiting for the gateway; the pending ticket SHALL occupy a seat until a valid result changes its state.

#### Scenario: Slow card purchase response
- **WHEN** a buyer submits a valid slow card while seats remain
- **THEN** the purchase responds with pending before the 30–40 second gateway result and inventory decreases immediately

### Requirement: Gateway outcomes transition tickets idempotently
An approval SHALL change an eligible pending ticket to confirmed; a refusal SHALL change it to declined and release its seat. Duplicate deliveries SHALL NOT create duplicate effects.

#### Scenario: Gateway approval
- **WHEN** an eligible pending ticket receives an approval
- **THEN** it becomes confirmed exactly once and remains occupied

#### Scenario: Gateway refusal
- **WHEN** an eligible pending ticket receives a refusal
- **THEN** it becomes declined exactly once and its seat becomes available

### Requirement: Recover payment dispatch and processing
The system SHALL preserve payment work across the database commit/queue publication boundary and SHALL recover stranded work after worker or broker interruption.

#### Scenario: Queue unavailable after purchase commit
- **WHEN** a pending purchase commits while task publication is unavailable
- **THEN** durable dispatch intent remains discoverable and is later processed without losing or duplicating the purchase

#### Scenario: Duplicate task delivery
- **WHEN** the same payment attempt is delivered more than once
- **THEN** the ticket has only one valid terminal transition and no duplicate charge effect is recorded

### Requirement: Late payment does not reverse terminal cancellation states
Gateway responses SHALL NOT change a ticket already cancelled or refunded by event cancellation.

#### Scenario: Slow approval arrives after cancellation
- **WHEN** a gateway approval arrives after a pending ticket was cancelled by event cancellation
- **THEN** ticket remains cancelled and does not become confirmed

#### Scenario: Slow refusal arrives after cancellation
- **WHEN** a gateway refusal arrives after a ticket was cancelled or refunded
- **THEN** its cancellation/refund state remains unchanged

### Requirement: Payment data minimization
The system SHALL use simulated cards only and SHALL NOT persist or log full card numbers in database records, queue payloads, or logs.

#### Scenario: Inspect payment artifacts
- **WHEN** logs, persisted payment work and database records are inspected after a purchase
- **THEN** no full card number is present
