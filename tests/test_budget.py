"""Pytest suite for Budget Calculator Tool."""

from tools.budget_tool import calculate_trip_budget


def test_budget_within_limit():
    res = calculate_trip_budget(
        origin="Lahore",
        destination="Murree",
        num_days=3,
        num_travelers=2,
        budget_pkr=120000,
        travel_style="Budget",
        accommodation_pref="Budget / Guesthouse",
        transport_pref="Public Bus / Daewoo",
    )
    assert res["estimated_total_pkr"] > 0
    assert res["per_person_pkr"] == res["estimated_total_pkr"] / 2 or abs(res["per_person_pkr"] * 2 - res["estimated_total_pkr"]) <= 20
    assert res["budget_exceeded"] is False
    assert res["budget_remaining_pkr"] > 0
    assert "Transportation" in res["breakdown"]
    assert "Accommodation" in res["breakdown"]
    assert "Food" in res["breakdown"]
    assert "Activities" in res["breakdown"]
    assert "Other" in res["breakdown"]


def test_budget_exceeded_provides_alternatives():
    res = calculate_trip_budget(
        origin="Karachi",
        destination="Hunza",
        num_days=6,
        num_travelers=4,
        budget_pkr=25000,
        travel_style="Luxury",
        accommodation_pref="Luxury Resort",
        transport_pref="Domestic Flight + Local",
    )
    assert res["budget_exceeded"] is True
    assert res["exceeded_by_pkr"] > 0
    assert len(res["cost_saving_suggestions"]) >= 2
