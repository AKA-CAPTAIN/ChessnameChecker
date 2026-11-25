import asyncio
import random
import string
from pathlib import Path
import aiohttp

BASE_URL = "https://api.chess.com/pub/player/{}"
OUTPUT_FILE = Path("available_chess_names.txt")
HEADERS = {
    "User-Agent": "ChessnameChecker/1.0 (contact: local-cli)"
}

BANNER = r"""
  ____ _                      _    _                      ____ _               _
 / ___| |__   ___  ___ ___   / \  | | ___  ___  ___    / ___| |__   ___  ___| | _____ _ __
| |   | '_ \ / _ \/ __/ __| / _ \ | |/ _ \/ __|/ __|  | |   | '_ \ / _ \/ __| |/ / _ \ '__|
| |___| | | |  __/\__ \__ \/ ___ \| |  __/\__ \__ \  | |___| | | |  __/ (__|   <  __/ |
 \____|_| |_|\___||___/___/_/   \_\_|\___||___/___/   \____|_| |_|\___|\___|_|\_\___|_|
"""


def generate_names(length: int, count: int) -> list[str]:
    alphabet = string.ascii_lowercase + string.digits
    names = set()
    while len(names) < count:
        candidate = "".join(random.choices(alphabet, k=length))
        if candidate[0].isalpha():
            names.add(candidate)
    return list(names)


async def check_username(
    session: aiohttp.ClientSession,
    semaphore: asyncio.Semaphore,
    username: str,
) -> tuple[str, str]:
    url = BASE_URL.format(username.lower())
    backoff = 1.5

    async with semaphore:
        while True:
            try:
                async with session.get(url, headers=HEADERS, timeout=10) as resp:
                    if resp.status == 404:
                        return username, "available"
                    if resp.status == 200:
                        return username, "taken"
                    if resp.status == 429:
                        await asyncio.sleep(backoff)
                        backoff = min(backoff * 2, 15.0)
                        continue
                    return username, f"status_{resp.status}"
            except asyncio.TimeoutError:
                return username, "timeout"
            except aiohttp.ClientError:
                return username, "error"


async def run_checker(usernames: list[str], concurrency: int = 5) -> list[str]:
    available = []
    semaphore = asyncio.Semaphore(concurrency)
    connector = aiohttp.TCPConnector(limit=concurrency)

    async with aiohttp.ClientSession(connector=connector) as session:
        tasks = [check_username(session, semaphore, u) for u in usernames]
        for coro in asyncio.as_completed(tasks):
            name, state = await coro
            if state == "available":
                available.append(name)
                print(f"[FREE?] {name}")
            elif state == "taken":
                print(f"[TAKEN] {name}")
            else:
                print(f"[{state.upper()}] {name}")

    return available


def save_results(names: list[str]) -> None:
    if not names:
        return
    with OUTPUT_FILE.open("a", encoding="utf-8") as f:
        for name in names:
            f.write(f"{name}\n")


def menu() -> None:
    while True:
        print(BANNER)
        print("1. Generate & check random usernames")
        print("2. Check custom username list")
        print("3. Exit")
        choice = input("Select option: ").strip()

        if choice == "1":
            try:
                length = int(input("Length (3-15): ").strip())
                count = int(input("How many names to generate: ").strip())
                if length < 3 or length > 15 or count < 1:
                    print("Invalid range.")
                    continue
            except ValueError:
                print("Enter valid numbers.")
                continue

            names = generate_names(length, count)
            found = asyncio.run(run_checker(names, concurrency=5))
            save_results(found)
            print(f"Found {len(found)} candidate names.")

        elif choice == "2":
            raw = input("Enter usernames separated by comma: ").strip()
            names = [x.strip() for x in raw.split(",") if x.strip()]
            if not names:
                print("No usernames provided.")
                continue

            found = asyncio.run(run_checker(names, concurrency=5))
            save_results(found)
            print(f"Found {len(found)} candidate names.")

        elif choice == "3":
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    menu()
