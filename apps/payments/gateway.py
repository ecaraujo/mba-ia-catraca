from dataclasses import dataclass

from django.conf import settings


@dataclass(frozen=True)
class GatewayDecision:
    approved: bool
    delay_seconds: int


def gateway_decision(card_number: str, *, test_mode=None):
    """Return the simulated result and its persisted delay; never retain the PAN."""
    if (
        not isinstance(card_number, str)
        or len(card_number) != 16
        or not card_number.isascii()
        or not card_number.isdigit()
    ):
        raise ValueError("A simulated card must contain exactly 16 ASCII digits.")

    final = card_number[-4:]
    approved = final in {"0001", "0003"}
    minimum, maximum = (30, 40) if final in {"0003", "0004"} else (2, 5)
    is_test = settings.PAYMENT_TEST_MODE if test_mode is None else test_mode
    delay = 0 if is_test else (minimum + maximum) // 2
    return GatewayDecision(approved=approved, delay_seconds=delay)
