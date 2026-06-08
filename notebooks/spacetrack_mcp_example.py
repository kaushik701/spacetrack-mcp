"""
spacetrack_mcp_example.py

Standalone demo showing all three spacetrack-mcp tools.
Requires: SPACETRACK_USERNAME and SPACETRACK_PASSWORD env vars.

Run:
    python notebooks/spacetrack_mcp_example.py
"""
import os
import json
from spacetrack import SpaceTrackClient


def get_client() -> SpaceTrackClient:
    username = os.environ.get("SPACETRACK_USERNAME")
    password = os.environ.get("SPACETRACK_PASSWORD")
    if not username or not password:
        raise EnvironmentError(
            "Set SPACETRACK_USERNAME and SPACETRACK_PASSWORD env vars.\n"
            "Register free at https://www.space-track.org"
        )
    return SpaceTrackClient(identity=username, password=password)


# ---------------------------------------------------------------------------
# Tool 1 — tle_lookup
# ---------------------------------------------------------------------------
def tle_lookup(norad_id: int) -> str:
    """Fetch latest TLE for a satellite by NORAD ID."""
    client = get_client()
    result = client.tle_latest(norad_cat_id=norad_id, ordinal=1, format="tle")
    return result


# ---------------------------------------------------------------------------
# Tool 2 — conjunction_query
# ---------------------------------------------------------------------------
def conjunction_query(limit: int = 5, min_pc: float = 0.0) -> list[dict]:
    """Fetch recent Conjunction Data Messages (CDMs)."""
    client = get_client()
    results = client.cdm(limit=limit, format="json")
    if min_pc > 0.0:
        results = [
            r for r in results
            if float(r.get("COLLISION_PROBABILITY", 0) or 0) >= min_pc
        ]
    return results


# ---------------------------------------------------------------------------
# Tool 3 — satcat_search
# ---------------------------------------------------------------------------
def satcat_search(name: str) -> list[dict]:
    """Search satellite catalog by partial name."""
    client = get_client()
    results = client.satcat(satname=f"~~{name}", format="json")
    return results


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------
def main():
    print("=" * 60)
    print("spacetrack-mcp — tool demo")
    print("=" * 60)

    # Tool 1: TLE lookup for ISS (NORAD 25544)
    print("\n[1] tle_lookup — ISS (NORAD 25544)")
    print("-" * 40)
    try:
        tle = tle_lookup(norad_id=25544)
        print(tle)
    except Exception as e:
        print(f"Error: {e}")

    # Tool 2: Conjunction query — 3 most recent CDMs
    print("\n[2] conjunction_query — 3 recent CDMs")
    print("-" * 40)
    try:
        cdms = conjunction_query(limit=3)
        for cdm in cdms:
            sat1 = cdm.get("SAT_1_NAME", "?")
            sat2 = cdm.get("SAT_2_NAME", "?")
            pc = cdm.get("COLLISION_PROBABILITY", "N/A")
            tca = cdm.get("TCA", "N/A")
            print(f"  {sat1} / {sat2}  |  PC={pc}  |  TCA={tca}")
        if not cdms:
            print("  (no CDMs returned — CDM access may require separate approval)")
    except Exception as e:
        print(f"Error: {e}")

    # Tool 3: SATCAT search for Starlink satellites
    print("\n[3] satcat_search — 'STARLINK' (first 5)")
    print("-" * 40)
    try:
        sats = satcat_search(name="STARLINK")
        for sat in sats[:5]:
            norad = sat.get("NORAD_CAT_ID", "?")
            satname = sat.get("SATNAME", "?")
            country = sat.get("COUNTRY", "?")
            launch = sat.get("LAUNCH", "?")
            print(f"  [{norad}] {satname}  |  {country}  |  launched {launch}")
        if not sats:
            print("  (no results)")
    except Exception as e:
        print(f"Error: {e}")

    print("\n" + "=" * 60)
    print("Done.")


if __name__ == "__main__":
    main()
