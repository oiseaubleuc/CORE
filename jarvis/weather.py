"""
Weather module for HOHO CORE.
V1 uses simulated weather data (no external API dependency).
"""


def get_weather_summary() -> str:
    """Return a simulated weather response."""
    return "It is 12 degrees with clouds."
