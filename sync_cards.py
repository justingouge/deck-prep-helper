"""Explicit catalog download; no runtime per-card API requests."""
import json
from datetime import datetime, timezone
from pathlib import Path
import httpx

if __name__ == "__main__":
    destination = Path(__file__).parent / "data/cards.json"
    response = httpx.get("https://db.ygoprodeck.com/api/v7/cardinfo.php", timeout=120)
    response.raise_for_status()
    data = response.json()
    if not isinstance(data.get("data"), list) or not data["data"]:
        raise ValueError("Invalid catalog response; existing catalog preserved")
    fields = ("id", "name", "type", "desc", "race", "attribute", "archetype")
    result = {"source": "https://ygoprodeck.com/api-guide/", "downloaded_at": datetime.now(timezone.utc).isoformat(),
              "data": [{key: card[key] for key in fields if key in card} for card in data["data"]]}
    temporary = destination.with_suffix(".tmp")
    temporary.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    temporary.replace(destination)
    print(f"Saved {len(result['data'])} cards to {destination}")
