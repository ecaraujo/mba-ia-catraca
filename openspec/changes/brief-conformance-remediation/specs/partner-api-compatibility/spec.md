# Spec Delta

## Purpose

Keep partner API input validation aligned with the required fields and return event timestamps in the configured local timezone.

## ADDED Requirements

### Requirement: Valid purchase bodies may contain additional fields
The purchase endpoint SHALL require valid `buyerEmail` and `cardNumber` fields and SHALL ignore additional JSON fields without changing the documented validation order or response contract.

#### Scenario: Valid required fields with an extra field
- **WHEN** an authorized partner submits a valid purchase body containing an additional JSON property
- **THEN** the purchase follows the normal event and inventory validation and returns the documented pending response

#### Scenario: Required field is missing despite additional fields
- **WHEN** an authorized partner submits a body missing `buyerEmail` or `cardNumber`
- **THEN** the endpoint returns HTTP 422 with `{"error":"invalid_request"}`

### Requirement: Partner event timestamps use the configured timezone
The event list SHALL serialize `startsAt` as an ISO 8601 timestamp with the offset of the configured local timezone.

#### Scenario: Event start is listed in the configured timezone
- **WHEN** an authorized partner lists a sellable event
- **THEN** `startsAt` identifies the same instant using the configured timezone offset
