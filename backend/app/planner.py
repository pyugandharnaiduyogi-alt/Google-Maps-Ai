import json
from typing import Any

from google import genai

from app.config import get_settings
from app.maps_mcp import search_places
from app.schemas import TripPlan, TripRequest


def demo_plan(request: TripRequest) -> TripPlan:
    interests = request.interests or "sightseeing"
    days = []
    day_costs = allocate_demo_costs(request.budget, request.duration_days)

    day_templates = [
        {
            "theme": f"Departure and {interests.title()}",
            "route": f"{request.origin} -> {request.destination}",
            "stops": [
                {"name": "Departure breakfast", "type": "food", "duration": "1 hour"},
                {"name": "Mid-route scenic break", "type": "activity", "duration": "2 hours"},
                {"name": "Arrival dinner", "type": "food", "duration": "1 hour"},
            ],
        },
        {
            "theme": f"Explore {request.destination}",
            "route": f"{request.destination} local circuit",
            "stops": [
                {"name": f"{request.destination} breakfast", "type": "food", "duration": "1 hour"},
                {"name": f"{interests.title()} highlights", "type": "activity", "duration": "3 hours"},
                {"name": "Local evening dining", "type": "food", "duration": "2 hours"},
            ],
        },
        {
            "theme": f"Discover around {request.destination}",
            "route": f"{request.destination} -> nearby excursion",
            "stops": [
                {"name": "Local breakfast", "type": "food", "duration": "1 hour"},
                {"name": "Nearby attraction or nature break", "type": "activity", "duration": "3 hours"},
                {"name": "Trip wrap-up meal", "type": "food", "duration": "1 hour"},
            ],
        },
    ]

    for day in range(1, request.duration_days + 1):
        template = day_templates[min(day - 1, 2)]
        if day > 3:
            template = {
                "theme": f"{request.destination} day {day}",
                "route": f"{request.destination} day {day} exploration",
                "stops": [
                    {"name": f"Day {day} breakfast", "type": "food", "duration": "1 hour"},
                    {"name": f"Day {day} {interests.title()} activity", "type": "activity", "duration": "3 hours"},
                    {"name": f"Day {day} dinner", "type": "food", "duration": "1 hour"},
                ],
            }
        days.append(
            {
                "day": day,
                "theme": template["theme"],
                "route": template["route"],
                "stops": template["stops"],
                "estimated_cost": day_costs[day - 1],
            }
        )
    return TripPlan(
        title=f"{request.origin} to {request.destination}",
        summary=f"A {request.duration_days}-day demo itinerary focused on {interests}.",
        source="demo",
        warnings=[
            "Demo recommendations are illustrative.",
            "Verify opening hours, routes, prices, and road conditions before departure.",
        ],
        days=days,
        estimated_cost=request.budget,
    )


def allocate_demo_costs(budget: int, duration_days: int) -> list[int]:
    """Allocate a trip budget into visibly different day costs."""
    if duration_days == 1:
        return [budget]

    if duration_days == 2:
        weights = [55, 45]
    else:
        weights = [40, 35, 25]
        for day_index in range(3, duration_days):
            weights.append(max(1, 20 - (day_index - 3) * 2))

    weight_total = sum(weights)
    raw_costs = [budget * weight / weight_total for weight in weights]
    costs = [int(cost) for cost in raw_costs]
    remainder = budget - sum(costs)

    remainder_order = sorted(
        range(duration_days),
        key=lambda index: raw_costs[index] - costs[index],
        reverse=True,
    )
    for index in remainder_order[:remainder]:
        costs[index] += 1

    return costs


def parse_generated_plan(raw: str, request: TripRequest) -> TripPlan:
    data: Any = json.loads(raw)
    data.setdefault("source", "gemini")
    data.setdefault("warnings", [])
    data.setdefault("estimated_cost", request.budget)
    return TripPlan.model_validate(data)


async def generate_plan(request: TripRequest) -> TripPlan:
    settings = get_settings()
    if settings.demo_mode or not settings.gemini_api_key:
        return demo_plan(request)

    places = await search_places(f"{request.origin} to {request.destination} {request.interests}")
    prompt = (
        "Create a verified, structured road-trip itinerary as JSON only. "
        "Use the supplied place results when useful and never invent a place. "
        f"Request: {request.model_dump_json()}. "
        f"Place results: {json.dumps(places)}. "
        "Return title, summary, source, warnings, estimated_cost, and days "
        "(day, theme, route, stops, estimated_cost)."
    )
    client = genai.Client(api_key=settings.gemini_api_key)
    response = client.models.generate_content(model=settings.gemini_model, contents=prompt)
    return parse_generated_plan(response.text, request)

