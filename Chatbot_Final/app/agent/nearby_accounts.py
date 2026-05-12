import json
import math
import re
from typing import Dict, Any

from openai import OpenAI
from database import db_query


# ===============================
# ✅ LLM‑based Prompt Parsing
# ===============================
def extract_location_params(prompt: str):
    """
    Uses the LLM to reliably extract city, state, radius, and limit.
    """
    client = OpenAI()

    tool = [
        {
            "type": "function",
            "function": {
                "name": "extract_location",
                "description": "Extract location parameters from a request.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "city": {"type": "string"},
                        "state": {"type": "string"},
                        "radius_miles": {"type": "number"},
                        "limit": {"type": "number"},
                    },
                    "required": ["city", "state"],
                },
            },
        }
    ]

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "user",
                "content": f"Extract the city, state, radius in miles, and number of accounts from this request:\n{prompt}",
            }
        ],
        tools=tool,
        tool_choice={"type": "function", "function": {"name": "extract_location"}},
    )

    args = json.loads(
        response.choices[0].message.tool_calls[0].function.arguments
    )

    return (
        args.get("city"),
        args.get("state"),
        int(args.get("radius_miles", 50)),
        int(args.get("limit", 10)),
    )


# ===============================
# ✅ Distance Math
# ===============================
def haversine(lat1, lon1, lat2, lon2):
    R = 3958.8
    lat1, lon1, lat2, lon2 = map(
        math.radians, [lat1, lon1, lat2, lon2]
    )
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )
    return 2 * math.asin(math.sqrt(a)) * R


# ===============================
# ✅ Agent Tool Handler
# ===============================
def nearby_accounts_handler(args: Dict[str, Any]) -> str:
    user_prompt = args.get("question", "")

    city, state, radius, limit = extract_location_params(user_prompt)

    if not city or not state:
        return "I couldn't determine a city and state from your request."

    # Resolve user coordinates
    geo_client = OpenAI()
    geo_response = geo_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "user",
                "content": f"What are the latitude and longitude of {city}, {state}?",
            }
        ],
        tools=[
            {
                "type": "function",
                "function": {
                    "name": "extract_coordinates",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "latitude": {"type": "number"},
                            "longitude": {"type": "number"},
                        },
                        "required": ["latitude", "longitude"],
                    },
                },
            }
        ],
        tool_choice={"type": "function", "function": {"name": "extract_coordinates"}},
    )

    coords = json.loads(
        geo_response.choices[0].message.tool_calls[0].function.arguments
    )
    user_lat = coords["latitude"]
    user_lon = coords["longitude"]

    # Query accounts
    df = db_query("""
        SELECT
            account,
            sector,
            city,
            state,
            latitude,
            longitude,
            revenue,
            employees
        FROM accounts
        WHERE latitude IS NOT NULL AND longitude IS NOT NULL
    """)

    df["distance_miles"] = df.apply(
        lambda r: haversine(user_lat, user_lon, r.latitude, r.longitude),
        axis=1,
    )

    results = (
        df[df["distance_miles"] <= radius]
        .sort_values("distance_miles")
        .head(limit)
    )

    if results.empty:
        return f"No accounts found within {radius} miles of {city}, {state}."

    lines = [
        f"**Nearby accounts within {radius} miles of {city}, {state}:**"
    ]

    for _, r in results.iterrows():
        lines.append(
            f"- **{r.account}** ({r.city}, {r.state}) — {r.distance_miles:.1f} miles"
        )

    return "\n".join(lines)

# import json
# import math
# import re
# from typing import Dict, Any
#
# from openai import OpenAI
# from database import db_query
#
#
# # ===============================
# # Prompt Parsing
# # ===============================
# def parse_prompt(prompt: str):
#     city = state = None
#     radius = 50
#     limit = 10
#
#     place = re.search(r"in\s+([A-Za-z\s]+),\s*([A-Za-z]+)", prompt)
#     if place:
#         city, state = place.group(1).strip(), place.group(2).strip()
#
#     radius_match = re.search(r"(\d+)\s*mile", prompt, re.IGNORECASE)
#     if radius_match:
#         radius = int(radius_match.group(1))
#
#     limit_match = re.search(r"(\d+)\s*account", prompt, re.IGNORECASE)
#     if limit_match:
#         limit = int(limit_match.group(1))
#
#     return city, state, radius, limit
#
#
# # ===============================
# # LLM Tool: Online Geocoding
# # ===============================
# geo_tool = [
#     {
#         "type": "function",
#         "function": {
#             "name": "extract_coordinates",
#             "description": "Extract latitude and longitude for a city and state.",
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "latitude": {"type": "number"},
#                     "longitude": {"type": "number"},
#                 },
#                 "required": ["latitude", "longitude"],
#             },
#         },
#     }
# ]
#
#
# def get_coordinates_from_llm(city: str, state: str):
#     client = OpenAI()
#
#     response = client.chat.completions.create(
#         model="gpt-4.1-mini",
#         messages=[
#             {
#                 "role": "user",
#                 "content": f"What are the latitude and longitude of {city}, {state}?",
#             }
#         ],
#         tools=geo_tool,
#         tool_choice={
#             "type": "function",
#             "function": {"name": "extract_coordinates"},
#         },
#     )
#
#     tool_args = json.loads(
#         response.choices[0].message.tool_calls[0].function.arguments
#     )
#
#     return float(tool_args["latitude"]), float(tool_args["longitude"])
#
#
# # ===============================
# # Distance Math
# # ===============================
# def haversine(lat1, lon1, lat2, lon2):
#     R = 3958.8
#     lat1, lon1, lat2, lon2 = map(
#         math.radians, [lat1, lon1, lat2, lon2]
#     )
#     dlat = lat2 - lat1
#     dlon = lon2 - lon1
#     a = (
#         math.sin(dlat / 2) ** 2
#         + math.cos(lat1)
#         * math.cos(lat2)
#         * math.sin(dlon / 2) ** 2
#     )
#     return 2 * math.asin(math.sqrt(a)) * R
#
#
# # ===============================
# # ✅ Agent Tool Handler
# # ===============================
# def nearby_accounts_handler(args: Dict[str, Any]) -> str:
#     """
#     Finds nearby accounts based on natural language prompt.
#     Uses online geocoding + DuckDB distance filtering.
#     """
#
#     user_prompt = args.get("question", "")
#     city, state, radius, limit = parse_prompt(user_prompt)
#
#     if not city or not state:
#         return "I couldn't determine a city and state from your request."
#
#     # Resolve user coordinates
#     try:
#         user_lat, user_lon = get_coordinates_from_llm(city, state)
#     except Exception as e:
#         return f"Failed to resolve location: {str(e)}"
#
#     # Query all accounts with coordinates
#     df = db_query("""
#         SELECT
#             account,
#             sector,
#             city,
#             state,
#             latitude,
#             longitude,
#             revenue,
#             employees
#         FROM accounts
#         WHERE latitude IS NOT NULL AND longitude IS NOT NULL
#     """)
#
#     # Compute distances
#     df["distance_miles"] = df.apply(
#         lambda r: haversine(
#             user_lat, user_lon, r.latitude, r.longitude
#         ),
#         axis=1,
#     )
#
#     results = (
#         df[df["distance_miles"] <= radius]
#         .sort_values("distance_miles")
#         .head(limit)
#     )
#
#     if results.empty:
#         return f"No accounts found within {radius} miles of {city}, {state}."
#
#     # Format output
#     lines = [
#         f"**Nearby Accounts within {radius} miles of {city}, {state}:**"
#     ]
#
#     for _, row in results.iterrows():
#         lines.append(
#             f"- **{row.account}** ({row.sector}) — "
#             f"{row.city}, {row.state} "
#             f"({row.distance_miles:.1f} mi)"
#         )
#
#     return "\n".join(lines)