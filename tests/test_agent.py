"""Pytest suite for PakTripAgent (offline orchestrator, guardrails, and mocked Gemini tool loop)."""

from services.ai_service import AIProvider
from agent.agent import PakTripAgent
from database.db import DatabaseManager


class _DisabledAIProvider(AIProvider):
    def is_available(self) -> bool:
        return False

    def run_tool_loop(self, **kwargs):
        return {"success": False}


class _MockToolCallingAIProvider(AIProvider):
    def is_available(self) -> bool:
        return True

    def run_tool_loop(self, system_prompt, user_message, history, tool_declarations, tool_executor, max_steps=8):
        places = tool_executor("search_tourist_places", {"destination": "Swat", "interests": ["Nature"]})
        budget = tool_executor(
            "calculate_trip_budget",
            {"origin": "Lahore", "destination": "Swat", "num_days": 4, "num_travelers": 3, "budget_pkr": 60000},
        )
        itin = tool_executor(
            "build_day_by_day_itinerary",
            {"origin": "Lahore", "destination": "Swat", "num_days": 4, "num_travelers": 3, "budget_pkr": 60000},
        )
        return {
            "success": True,
            "error": None,
            "text": f"Planned 4-day Swat trip with {len(itin['itinerary_days'])} days; estimated PKR {budget['estimated_total_pkr']}.",
            "tool_trace": [
                {"step": 1, "tool": "search_tourist_places", "arguments": {"destination": "Swat"}, "result": places},
                {"step": 2, "tool": "calculate_trip_budget", "arguments": {"destination": "Swat"}, "result": budget},
                {"step": 3, "tool": "build_day_by_day_itinerary", "arguments": {"destination": "Swat"}, "result": itin},
            ],
            "provider": "MockGeminiProvider",
        }


def test_agent_rejects_international_requests(tmp_path):
    db = DatabaseManager(db_path=tmp_path / "agent_guard.db")
    agent = PakTripAgent(ai_provider=_DisabledAIProvider(), db=db, session_id="t1")
    res = agent.handle_message("Plan a 5 day trip to Dubai from Lahore")
    assert "exclusively for domestic travel inside pakistan" in res["reply"].lower()
    assert res["tool_trace"] == []


def test_agent_offline_orchestrator_runs_real_tools(tmp_path):
    db = DatabaseManager(db_path=tmp_path / "agent_local.db")
    agent = PakTripAgent(ai_provider=_DisabledAIProvider(), db=db, session_id="t2")

    res = agent.handle_message(
        "Plan a 4-day trip to Swat for 3 people with a budget of Rs. 60,000 from Lahore. We like nature and adventure."
    )
    assert "Swat" in res["reply"]
    assert len(res["tool_trace"]) >= 4
    assert res["active_trip"] is not None
    assert res["active_trip"]["destination"] == "Swat"
    assert res["active_trip"]["num_days"] == 4

    # Follow-up modification preserves trip context
    mod = agent.handle_message("Make it more affordable")
    assert mod["active_trip"]["destination"] == "Swat"
    assert mod["active_trip"]["travel_style"] == "Budget"


def test_agent_with_mocked_gemini_tool_loop(tmp_path):
    db = DatabaseManager(db_path=tmp_path / "agent_mock.db")
    agent = PakTripAgent(ai_provider=_MockToolCallingAIProvider(), db=db, session_id="t3")
    res = agent.handle_message("Plan 4 days in Swat from Lahore for 3 people")
    assert res["provider"] == "MockGeminiProvider"
    assert len(res["tool_trace"]) == 3
    assert res["active_trip"]["destination"] == "Swat"
