import os

import httpx

from mcp.server import MCPServer

mcp = MCPServer("REST API MCP")

BASE_URL = "https://jsonplaceholder.typicode.com"


@mcp.tool()
async def get_user(user_id: int) -> dict:
    """Get a user from the REST API."""

    async with httpx.AsyncClient() as client:

        response = await client.get(
            f"{BASE_URL}/users/{user_id}"
        )

        response.raise_for_status()

        return response.json()


@mcp.tool()
async def get_posts(user_id: int) -> list[dict]:
    """Get posts belonging to a user."""

    async with httpx.AsyncClient() as client:

        response = await client.get(
            f"{BASE_URL}/posts",
            params={"userId": user_id}
        )

        response.raise_for_status()

        return response.json()


@mcp.tool()
async def get_post(post_id: int) -> dict:
    """Get a specific post."""

    async with httpx.AsyncClient() as client:

        response = await client.get(
            f"{BASE_URL}/posts/{post_id}"
        )

        response.raise_for_status()

        return response.json()

@mcp.tool()
async def get_weather()->dict:
    async with httpx.AsyncClient() as client:
        response= await client.get("https://api.open-meteo.com/v1/forecast?latitude=40.71&longitude=-74.01&current=temperature_2m,relative_humidity_2m&hourly=temperature_2m")
        response.raise_for_status()
        return response.json()


@mcp.tool()
async def get_countries(region: str | None = None) -> list[dict]:
    """Get country names, flags, regions, and population, optionally filtered by region.

    Supported region examples: Africa, Americas, Asia, Europe, Oceania. Set the
    REST_COUNTRIES_API_KEY environment variable for real filtered country data;
    the built-in demo key returns one sample country only.
    """

    return await _fetch_countries(region)


@mcp.tool()
async def get_all_countries() -> list[dict]:
    """Get country records without providing arguments.

    Set REST_COUNTRIES_API_KEY for the full dataset. The built-in demo key
    returns one sample country only.
    """

    return await _fetch_countries(None)


async def _fetch_countries(region: str | None) -> list[dict]:
    url = "https://api.restcountries.com/countries/v5"
    api_key = os.getenv("REST_COUNTRIES_API_KEY", "rc_live_demo")
    headers = {"Authorization": f"Bearer {api_key}"}
    params = {
        "limit": 100,
        "response_fields": (
            "names.common,codes.alpha_2,region,population,"
            "flag.emoji,flag.url_png,flag.url_svg"
        ),
    }
    if region:
        params["region"] = region

    countries: list[dict] = []
    offset = 0

    async with httpx.AsyncClient(timeout=20.0, follow_redirects=True) as client:
        while True:
            response = await client.get(
                url,
                params={**params, "offset": offset},
                headers=headers,
            )
            response.raise_for_status()
            payload = response.json()

            if payload.get("errors"):
                messages = "; ".join(
                    error.get("message", "Unknown REST Countries API error")
                    for error in payload["errors"]
                )
                raise ValueError(messages)

            data = payload.get("data", {})
            objects = data.get("objects", [])
            countries.extend(
                {
                    "name": country.get("names", {}).get("common"),
                    "country_code": country.get("codes", {}).get("alpha_2"),
                    "region": country.get("region"),
                    "population": country.get("population"),
                    "flag": country.get("flag", {}).get("emoji"),
                    "flag_png": country.get("flag", {}).get("url_png"),
                    "flag_svg": country.get("flag", {}).get("url_svg"),
                }
                for country in objects
            )

            # The public demo credential intentionally returns one example record.
            if data.get("_demo"):
                break

            metadata = data.get("meta", {})
            if not metadata.get("more", False) or not objects:
                break
            offset += len(objects)

    return countries


@mcp.tool()
async def get_world_bank_indicator(
    country_code: str = "USA",
    indicator: str = "SP.POP.TOTL",
    start_year: int = 2015,
    end_year: int = 2024,
) -> list[dict]:
    """Get a World Bank indicator time series for a country.

    Defaults to total population for the United States. Common indicators include
    SP.POP.TOTL (population), NY.GDP.MKTP.CD (GDP in current US dollars), and
    SP.DYN.LE00.IN (life expectancy at birth).
    """

    if start_year > end_year:
        raise ValueError("start_year must be less than or equal to end_year")

    url = (
        f"https://api.worldbank.org/v2/country/{country_code}"
        f"/indicator/{indicator}"
    )
    params = {
        "format": "json",
        "date": f"{start_year}:{end_year}",
        "per_page": 100,
    }

    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        payload = response.json()

    if len(payload) < 2 or payload[1] is None:
        return []

    return [
        {
            "country": row["country"]["value"],
            "country_code": row["countryiso3code"],
            "indicator": row["indicator"]["value"],
            "indicator_code": row["indicator"]["id"],
            "year": int(row["date"]),
            "value": row["value"],
        }
        for row in payload[1]
    ]


if __name__ == "__main__":
    mcp.run()

