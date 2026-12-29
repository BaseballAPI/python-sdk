"""Two careers side by side, read at the same time.

Run: BASEBALL_API_KEY=... python examples/compare_async.py "ohtani" "judge aaron"
"""

import asyncio
import sys

from baseballapi import AsyncClient


async def career(baseball, name):
    found = await baseball.players.search(name)
    if not len(found):
        sys.exit(f"Nobody is called {name}.")
    stats = await baseball.players.stats(found[0]["id"], stage="regular", group="batting")
    return found[0]["name"], next((x for x in stats["career"]["batting"] if x["stage"] == "regular"), None)


async def main():
    names = sys.argv[1:3] if len(sys.argv) > 2 else ["ohtani", "judge aaron"]
    async with AsyncClient() as baseball:
        both = await asyncio.gather(*(career(baseball, n) for n in names))
    print(f"{'':<12}" + "".join(f"{name:>22}" for name, _ in both))
    for stat in ("games", "pa", "h", "hr", "rbi", "sb", "avg", "obp", "slg", "ops"):
        print(f"{stat:<12}" + "".join(f"{(line or {}).get(stat, '-')!s:>22}" for _, line in both))


asyncio.run(main())
