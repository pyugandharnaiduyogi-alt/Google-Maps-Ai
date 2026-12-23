"""Optional Google ADK agent for conversational trip requests.

Run from the backend directory with:
    adk web travel_agent
"""

from google.adk.agents import Agent


def parse_trip_request(
    origin: str,
    destination: str,
    duration_days: int,
    budget: int,
    interests: str = "",
) -> dict:
    """Normalize a natural-language trip request into the API request shape."""
    return {
        "origin": origin,
        "destination": destination,
        "duration_days": duration_days,
        "budget": budget,
        "interests": interests,
    }


root_agent = Agent(
    name="travel_planner",
    model="gemini-2.5-flash",
    description="Converts travel requests into structured road-trip parameters.",
    instruction=(
        "Ask for origin, destination, trip duration, budget, and interests. "
        "Call parse_trip_request with the normalized values. "
        "Do not invent places or routes; the FastAPI application verifies map data."
    ),
    tools=[parse_trip_request],
)
