# Spec Delta

## Purpose

Cancel published events irreversibly and present ticket, capacity, check-in and revenue indicators that agree with all sales channels.

## ADDED Requirements

### Requirement: F07 evaluation reconciliation avoids self-reference
The F07 acceptance process SHALL audit the already integrated F01–F06 records before issuing the F07 independent verdict, and SHALL perform a separate read-only reconciliation over F01–F07 after committing the F07 report and updating project state. The current F07 report SHALL NOT be a prerequisite to its own evaluation. This process clarification SHALL NOT waive any F07 acceptance criterion or the final requirement that every feature's latest independent evaluation passes.

#### Scenario: Re-evaluate F07 after a prior failure
- **WHEN** F01–F06 satisfy the pre-evaluation audit and F07 has a prior FAIL or in_progress state
- **THEN** the independent evaluator can execute all F07 criteria and record a new immutable report without treating the prior F07 result as a prerequisite

#### Scenario: Reconcile after a passing F07 report
- **WHEN** the F07 evaluator report is committed and project state points to its actual result
- **THEN** the integrator performs read-only reconciliation of F01–F07 and permits completed only if all latest independent reports pass, report paths/commits/state are coherent, commits are integrated in main, and report immutability passes

#### Scenario: F07 evaluation fails
- **WHEN** any F07 criterion fails
- **THEN** project state records the actual FAIL/in_progress result, no completed status is set, and correction/re-evaluation uses a new report without modifying prior reports

### Requirement: Organizer cancellation is irreversible
The owning organizer SHALL be able to cancel a published event once; cancellation SHALL remove it from public listings and purchases and prevent future edits or republication.

#### Scenario: Cancel published event
- **WHEN** the owner cancels a published event
- **THEN** event enters terminal cancelled state, disappears from storefront/API listing, and new purchases are unavailable

#### Scenario: Edit or republish cancelled event
- **WHEN** any organizer attempts to edit or republish a cancelled event
- **THEN** the operation is rejected and cancelled state remains unchanged

#### Scenario: Cancel an unauthorized event
- **WHEN** another organizer attempts cancellation
- **THEN** backend ownership authorization denies it without exposing or changing the event

### Requirement: Cancellation resolves ticket states within ten seconds
After cancellation, every pending ticket SHALL become cancelled and every confirmed ticket SHALL become refunded within 10 seconds.

#### Scenario: Cancel with pending and confirmed tickets
- **WHEN** an event with pending and confirmed tickets is cancelled
- **THEN** pending tickets become cancelled and confirmed tickets become refunded no later than 10 seconds after cancellation

### Requirement: Late gateway results preserve terminal ticket state
Payment results arriving after cancellation SHALL NOT change cancelled or refunded ticket states.

#### Scenario: Slow approval arrives late
- **WHEN** a slow card was pending at cancellation and its approval arrives later
- **THEN** the ticket remains cancelled and is not counted as confirmed or revenue

#### Scenario: Slow refusal arrives late
- **WHEN** a gateway refusal arrives after event cancellation processed the pending ticket
- **THEN** the ticket remains cancelled

### Requirement: Cancelled event has no available inventory
Available seats for a cancelled event SHALL be zero, and the event SHALL be unavailable for all purchase channels.

#### Scenario: Query cancelled inventory
- **WHEN** a cancelled event is queried in management or purchase availability
- **THEN** available seats are zero and attempts to buy are rejected

### Requirement: Dashboard counts follow brief definitions
The event dashboard SHALL show confirmed, pending, checked-in, available seats, revenue and refunded counts using the exact definitions in R12 and data from web and partner sales.

#### Scenario: Dashboard combines web and partner tickets
- **WHEN** tickets are sold through both channels and dashboard is opened
- **THEN** both sources contribute to the same counts and values

#### Scenario: Confirmed and pending counts
- **WHEN** dashboard metrics are calculated
- **THEN** Confirmados counts confirmed tickets including checked-in; Pendentes counts pending tickets

#### Scenario: Check-ins and available seats
- **WHEN** dashboard metrics are calculated
- **THEN** Check-ins counts confirmed tickets checked in, and Vagas disponíveis follows R05 with cancelled events at zero

#### Scenario: Revenue and refunds
- **WHEN** dashboard revenue is calculated
- **THEN** Receita sums purchase-time price only for confirmed tickets; Estornados counts refunded tickets; pending/refunded amounts are excluded from revenue

### Requirement: Dashboard respects organizer ownership
Dashboard queries SHALL be scoped to the event owner's authorization.

#### Scenario: Foreign organizer opens dashboard
- **WHEN** an organizer requests another organizer's management/dashboard URL
- **THEN** no event metrics or ticket data are returned
