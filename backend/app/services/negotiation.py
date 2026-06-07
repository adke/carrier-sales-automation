"""Stateless negotiation policy.

The broker lists ``loadboard_rate`` and is willing to pay up to a ceiling of
``loadboard_rate * (1 + max_markup)``. The calling agent tracks the round
count and passes it in; this function returns a decision for a single round:

* ``accept`` - the carrier's offer is at or below the ceiling.
* ``counter`` - the offer is above the ceiling but rounds remain; we propose a
  value that ramps from the listed rate toward the ceiling as rounds progress.
* ``reject`` - the offer is above the ceiling and no rounds remain.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class NegotiationResult:
    decision: str
    loadboard_rate: float
    carrier_offer: float
    negotiation_round: int
    max_rounds: int
    counter_offer: float | None = None
    agreed_rate: float | None = None
    message: str = ""


def evaluate_offer(
    *,
    loadboard_rate: float,
    carrier_offer: float,
    negotiation_round: int,
    max_markup: float,
    max_rounds: int,
) -> NegotiationResult:
    ceiling = round(loadboard_rate * (1 + max_markup), 2)

    if carrier_offer <= ceiling:
        agreed = round(carrier_offer, 2)
        return NegotiationResult(
            decision="accept",
            loadboard_rate=loadboard_rate,
            carrier_offer=carrier_offer,
            negotiation_round=negotiation_round,
            max_rounds=max_rounds,
            agreed_rate=agreed,
            message=(
                f"Offer of ${carrier_offer:,.2f} accepted. It is within our target "
                f"range (up to ${ceiling:,.2f})."
            ),
        )

    if negotiation_round >= max_rounds:
        return NegotiationResult(
            decision="reject",
            loadboard_rate=loadboard_rate,
            carrier_offer=carrier_offer,
            negotiation_round=negotiation_round,
            max_rounds=max_rounds,
            message=(
                f"We could not reach an agreement after {max_rounds} rounds. "
                f"The most we can pay on this load is ${ceiling:,.2f}."
            ),
        )

    # Ramp our counter from the listed rate toward the ceiling as rounds progress.
    fraction = negotiation_round / max_rounds
    counter = round(loadboard_rate + (ceiling - loadboard_rate) * fraction, 2)
    counter = min(counter, ceiling)
    return NegotiationResult(
        decision="counter",
        loadboard_rate=loadboard_rate,
        carrier_offer=carrier_offer,
        negotiation_round=negotiation_round,
        max_rounds=max_rounds,
        counter_offer=counter,
        message=(
            f"${carrier_offer:,.2f} is above our target. We can offer ${counter:,.2f} "
            f"on this load."
        ),
    )
