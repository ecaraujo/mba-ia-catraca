# F03 implementation notes

F03 implements the frozen Event contract in `docs/architecture/contracts.md`.
The `events.Event` model uses `evt_` identifiers, an owner FK to `accounts.User`,
`draft`/`published`/`cancelled` states, integer-cent pricing and positive capacity.

`EventForm` accepts reais as a decimal value and converts to cents without float
arithmetic. Create and edit reject a start time that is not in the future. Every
new event is saved as a draft. `sellable_events()` is the shared public query for
the storefront and partner listing integration.

Event updates and publication lock the Event row. Capacity reduction counts only
`ticketing.Ticket` rows in `pending` or `confirmed`, using the canonical F04
model when integrated. This keeps the lock order aligned with F04 reservations.
Price changes update only the event's current price; F04 snapshots that value
when it creates each ticket.

Organizer management views require F02's `organizer_required` decorator and
scope every event lookup through `organizer_owned` before accessing the object.
The organizer list at `/organizer/events/` uses the same owner-scoped queryset;
it links to event management and creation without disclosing other organizers'
events.
Cancellation transitions remain owned by F07; the event service prevents edits
to terminal cancelled events.
