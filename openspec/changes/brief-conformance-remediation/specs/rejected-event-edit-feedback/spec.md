# Spec Delta

## Purpose

Keep the organizer's event page aligned with persisted event data when a submitted edit is rejected.

## ADDED Requirements

### Requirement: Rejected edits retain persisted event values
When an organizer submits an invalid or forbidden event edit, the system SHALL render the event's persisted values and preserve the validation feedback.

#### Scenario: Capacity reduction below occupancy is rejected
- **WHEN** an organizer submits a capacity lower than occupied seats
- **THEN** the edit is rejected, the displayed event values remain those stored before the request, and the capacity error is shown

#### Scenario: Other invalid event edit is rejected
- **WHEN** an organizer submits an invalid event change
- **THEN** the event remains unchanged and the response displays the persisted values with the form errors
