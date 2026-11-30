from dataclasses import dataclass


@dataclass(frozen=True)
class PurchaseCommand:
    event_id: str
    buyer_email: str
    participant_id: int | None
    card_number: str


@dataclass(frozen=True)
class PurchaseResult:
    ticket_id: str
    code: str
    status: str
