"""Deck parsing and deterministic checks. No strategy judgments here."""
import re
from collections import Counter
from math import comb

SECTIONS = {"main", "extra", "side"}

def parse_deck(text, catalog):
    by_name = {card["name"].casefold(): card for card in catalog.values()}
    entries = Counter()
    section = "main"
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        heading = line.lstrip("#!").rstrip(":").strip().casefold()
        if heading in SECTIONS:
            section = heading
            continue
        if line.startswith("#"):
            continue
        if line.startswith("!"):
            raise ValueError(f"Line {number}: unknown section {line}")
        match = re.fullmatch(r"(\d+)\s*(?:x\s+|\s+)(.+)", line, re.I)
        quantity, identifier = (int(match[1]), match[2].strip()) if match else (1, line)
        if not 1 <= quantity <= 60:
            raise ValueError(f"Line {number}: quantity must be between 1 and 60")
        card = catalog.get(str(int(identifier))) if identifier.isdigit() else by_name.get(identifier.casefold())
        if card is None:
            raise ValueError(f"Line {number}: unknown card '{identifier}'. Refresh the card catalog or check spelling.")
        entries[(section, str(card["id"]))] += quantity
    if not entries:
        raise ValueError("Enter at least one card")
    return [{"section": section, "quantity": quantity, "card": catalog[identifier]}
            for (section, identifier), quantity in entries.items()]

def validate_deck(entries):
    issues = []
    counts = Counter()
    totals = Counter()
    for entry in entries:
        card = entry["card"]
        counts[card["name"]] += entry["quantity"]
        totals[entry["section"]] += entry["quantity"]
        extra_type = any(word in card.get("type", "") for word in ("Fusion", "Synchro", "Xyz", "Link"))
        if entry["section"] == "extra" and not extra_type:
            issues.append(f"{card['name']} cannot be placed in the Extra Deck.")
        if entry["section"] == "main" and extra_type:
            issues.append(f"{card['name']} belongs in the Extra Deck or Side Deck.")
    if not 40 <= totals["main"] <= 60:
        issues.append("Main Deck must contain 40–60 cards for the supported standard constructed rules.")
    for section in ("extra", "side"):
        if totals[section] > 15:
            issues.append(f"{section.title()} Deck exceeds 15 cards.")
    for name, count in counts.items():
        if count > 3:
            issues.append(f"{name}: {count} copies across all sections exceeds the basic three-copy limit.")
    return {"totals": dict(totals), "issues": issues,
            "legality_status": "Basic structure only. Current banlist, shared-name limits, and event-specific rules are not checked."}

def opening_probability(deck_size, targets, hand_size, minimum):
    if not 0 <= targets <= deck_size or not 1 <= hand_size <= deck_size or minimum < 1:
        raise ValueError("Invalid probability inputs")
    favorable = sum(comb(targets, hits) * comb(deck_size-targets, hand_size-hits)
                    for hits in range(minimum, min(targets, hand_size)+1)
                    if 0 <= hand_size-hits <= deck_size-targets)
    return favorable / comb(deck_size, hand_size)
