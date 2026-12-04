# Spec Delta

## Purpose

Allow organizers to enter a ticket code without case or surrounding-whitespace sensitivity while preserving the check-in contract.

## ADDED Requirements

### Requirement: Check-in normalizes the submitted ticket code
The system SHALL trim surrounding whitespace and compare ticket codes without case sensitivity; it SHALL preserve R10 validation order and exact result messages.

#### Scenario: Lowercase code for a valid ticket
- **WHEN** an organizer submits a valid confirmed ticket code in lowercase with surrounding whitespace
- **THEN** the system accepts the code and returns `Entrada liberada`

#### Scenario: Normalized code still follows R10 precedence
- **WHEN** the normalized code belongs to the event but the event or ticket state is invalid
- **THEN** the system returns the first applicable R10 message in its existing order
