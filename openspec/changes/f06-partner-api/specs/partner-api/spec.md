# Spec Delta

## Purpose

Expose the fixed partner event and ticket purchase contract while using the same domain rules as storefront sales.

## ADDED Requirements

### Requirement: API key protects all partner routes
Every partner API route SHALL require a valid `X-Api-Key`; a missing or invalid key SHALL return HTTP 401 with `{"error":"unauthorized"}`.

#### Scenario: Missing API key
- **WHEN** any of the three partner routes is called without `X-Api-Key`
- **THEN** it returns HTTP 401 and exactly the unauthorized error object

#### Scenario: Invalid API key
- **WHEN** any partner route is called with an invalid key
- **THEN** it returns HTTP 401 and exactly the unauthorized error object

### Requirement: List sellable partner events
`GET /api/partner/events` SHALL return only published, non-cancelled events with `id`, `name`, `startsAt`, `priceCents`, and `availableSeats`.

#### Scenario: List published events
- **WHEN** a request with a valid API key lists partner events
- **THEN** the response is HTTP 200 JSON array and each item has the exact contract fields with availability from shared inventory rules

#### Scenario: Draft and cancelled events hidden
- **WHEN** draft or cancelled events exist
- **THEN** they are absent from the response

### Requirement: Partner purchase route and success response
`POST /api/partner/events/{eventId}/purchases` SHALL accept `buyerEmail` and `cardNumber` JSON and create one pending ticket through the shared purchase use case.

#### Scenario: Accepted partner purchase
- **WHEN** authenticated request has valid body, sellable event and available seat
- **THEN** response is HTTP 202 JSON `{ "ticketId": "...", "code": "...", "status": "pending" }`

### Requirement: Partner purchase validation order and errors
After API-key authentication, purchase validation SHALL occur in this order: invalid body returns 422 `invalid_request`; missing, draft or cancelled event returns 404 `event_not_available`; no available seat returns 409 `sold_out`.

#### Scenario: Invalid body precedes event lookup
- **WHEN** body is missing a field, email malformed or card number not 16 digits, even if event ID is unavailable
- **THEN** response is HTTP 422 with `{"error":"invalid_request"}`

#### Scenario: Event unavailable
- **WHEN** body is valid but event is missing, draft or cancelled
- **THEN** response is HTTP 404 with `{"error":"event_not_available"}`

#### Scenario: Sold out event
- **WHEN** body and event are valid but no seat is available
- **THEN** response is HTTP 409 with `{"error":"sold_out"}`

### Requirement: Query any ticket
`GET /api/partner/tickets/{ticketId}` SHALL return a ticket from either sales channel with `ticketId`, `code`, `eventId`, `status` and independent boolean `checkedIn`.

#### Scenario: Existing ticket lookup
- **WHEN** a valid API-key request queries an existing web or partner ticket ID
- **THEN** response is HTTP 200 with the exact fields and current status/check-in value

#### Scenario: Ticket not found
- **WHEN** a valid API-key request queries an unknown ticket ID
- **THEN** response is HTTP 404 with `{"error":"ticket_not_found"}`

### Requirement: Partner and storefront sales share domain behavior
Partner purchases SHALL share inventory, payment, cancellation and reporting behavior with storefront purchases and SHALL NOT duplicate purchase rules.

#### Scenario: Partner purchase participates in product lifecycle
- **WHEN** a ticket is created through partner API
- **THEN** it reduces availability immediately and can be queried, checked in, cancelled/refunded, and included in panel metrics under the same rules as a web ticket
