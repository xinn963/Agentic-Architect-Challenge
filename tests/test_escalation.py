import pytest

from part1_customer_support.escalation import route_email


@pytest.mark.parametrize(
    "count, loss, outage, breach, expected",
    [
        (1, False, False, False, "ai_processing"),
        (3, False, False, False, "ai_processing"),
        (4, False, False, False, "human"),
        (1, True, False, False, "human"),
        (1, False, True, False, "human"),
        (1, False, False, True, "human"),
        (4, True, True, True, "human"),
    ]
)
def test_routing(count, loss, outage, breach, expected):

    result = route_email(count, loss, outage, breach)

    assert result["route"] == expected


def test_uncertain_risk():

    result = route_email(
        1, False, False, False,
        risk_uncertain=True
    )

    assert result["route"] == "human"
    