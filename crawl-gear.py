import csv
import json
from pathlib import Path

import requests

GEAR_URLS = {
    # --- BEGIN PASTE ---
    "acid-vial": "https://shadowdark.dnddeutsch.de/api/gear/acid-vial",
    "alchemists-fire": "https://shadowdark.dnddeutsch.de/api/gear/alchemists-fire",
    "antidote": "https://shadowdark.dnddeutsch.de/api/gear/antidote",
    "arrows": "https://shadowdark.dnddeutsch.de/api/gear/arrows",
    "backpack": "https://shadowdark.dnddeutsch.de/api/gear/backpack",
    "ball-bearings": "https://shadowdark.dnddeutsch.de/api/gear/ball-bearings",
    "block-and-tackle": "https://shadowdark.dnddeutsch.de/api/gear/block-and-tackle",
    "bottle": "https://shadowdark.dnddeutsch.de/api/gear/bottle",
    "caltrops": "https://shadowdark.dnddeutsch.de/api/gear/caltrops",
    "carriage": "https://shadowdark.dnddeutsch.de/api/gear/carriage",
    "cart": "https://shadowdark.dnddeutsch.de/api/gear/cart",
    "chalk": "https://shadowdark.dnddeutsch.de/api/gear/chalk",
    "charcoal": "https://shadowdark.dnddeutsch.de/api/gear/charcoal",
    "climbing-gloves": "https://shadowdark.dnddeutsch.de/api/gear/climbing-gloves",
    "coin": "https://shadowdark.dnddeutsch.de/api/gear/coin",
    "cold-weather-clothes": "https://shadowdark.dnddeutsch.de/api/gear/cold-weather-clothes",
    "crossbow-bolts": "https://shadowdark.dnddeutsch.de/api/gear/crossbow-bolts",
    "crowbar": "https://shadowdark.dnddeutsch.de/api/gear/crowbar",
    "disguise-kit": "https://shadowdark.dnddeutsch.de/api/gear/disguise-kit",
    "draft-horse": "https://shadowdark.dnddeutsch.de/api/gear/draft-horse",
    "flask": "https://shadowdark.dnddeutsch.de/api/gear/flask",
    "flint-and-steel": "https://shadowdark.dnddeutsch.de/api/gear/flint-and-steel",
    "gem": "https://shadowdark.dnddeutsch.de/api/gear/gem",
    "grappling-hook": "https://shadowdark.dnddeutsch.de/api/gear/grappling-hook",
    "holy-water-flask": "https://shadowdark.dnddeutsch.de/api/gear/holy-water-flask",
    "hunting-trap": "https://shadowdark.dnddeutsch.de/api/gear/hunting-trap",
    "iron-spikes": "https://shadowdark.dnddeutsch.de/api/gear/iron-spikes",
    "lantern": "https://shadowdark.dnddeutsch.de/api/gear/lantern",
    "lock": "https://shadowdark.dnddeutsch.de/api/gear/lock",
    "magnifying-glass": "https://shadowdark.dnddeutsch.de/api/gear/magnifying-glass",
    "manacles": "https://shadowdark.dnddeutsch.de/api/gear/manacles",
    "mining-helmet": "https://shadowdark.dnddeutsch.de/api/gear/mining-helmet",
    "mining-pick": "https://shadowdark.dnddeutsch.de/api/gear/mining-pick",
    "mirror": "https://shadowdark.dnddeutsch.de/api/gear/mirror",
    "oil-flask": "https://shadowdark.dnddeutsch.de/api/gear/oil-flask",
    "perfume": "https://shadowdark.dnddeutsch.de/api/gear/perfume",
    "pole": "https://shadowdark.dnddeutsch.de/api/gear/pole",
    "ram-portable": "https://shadowdark.dnddeutsch.de/api/gear/ram-portable",
    "rations": "https://shadowdark.dnddeutsch.de/api/gear/rations",
    "riding-horse": "https://shadowdark.dnddeutsch.de/api/gear/riding-horse",
    "rope": "https://shadowdark.dnddeutsch.de/api/gear/rope",
    "shovel": "https://shadowdark.dnddeutsch.de/api/gear/shovel",
    "steel-mirror": "https://shadowdark.dnddeutsch.de/api/gear/steel-mirror",
    "torch": "https://shadowdark.dnddeutsch.de/api/gear/torch",
    "warhorse": "https://shadowdark.dnddeutsch.de/api/gear/warhorse",
    # --- END PASTE ---
}

OUTPUT_CSV = "shadowdark_gear.csv"

COLUMNS = [
    "name.en",
    "description.en",
    "quantity",
    "free-to-carry",
    "slots",
    "cost",
    "source",
    "page",
    "tags",
]


# ---------- Helpers ----------

def pick_en(value):
    """
    If value is a localization dict like { "en": "...", "de": "..." },
    return the English string. Otherwise return string(value).
    """
    if isinstance(value, dict):
        return str(value.get("en") or "")
    if value is None:
        return ""
    return str(value)


def list_to_csv_en(value):
    """
    Turn a list of localized or primitive values into a comma-separated string.
    """
    if value is None:
        return ""
    if isinstance(value, (str, int, float)):
        return pick_en(value)
    if isinstance(value, list):
        return ", ".join(pick_en(v) for v in value)
    return pick_en(value)


def safe_get(d, *keys, default=""):
    """
    Try multiple keys on a dict and return the first existing key's value.
    """
    for k in keys:
        if isinstance(d, dict) and k in d:
            return d[k]
    return default


def fetch_gear(url):
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    try:
        return resp.json()
    except json.JSONDecodeError:
        return {}


def format_cost(cost_raw):
    """
    Cost may be:
      - simple string: "5 gp"
      - number
      - dict: { amount: 5, currency: "gp" } or similar
    This normalises to a single string.
    """
    if cost_raw is None:
        return ""
    if isinstance(cost_raw, (str, int, float)):
        return str(cost_raw)
    if isinstance(cost_raw, dict):
        amount = cost_raw.get("amount") or cost_raw.get("value") or ""
        currency = cost_raw.get("currency") or cost_raw.get("unit") or ""
        if amount and currency:
            return f"{amount} {currency}"
        if amount:
            return str(amount)
        if currency:
            return str(currency)
    return str(cost_raw)


def extract_row(slug, data):
    """
    Extract one CSV row from a gear JSON.

    Expected-ish schema (we’re defensive):

      name: { en, de }
      description: { en, de } or "text"
      quantity / qty / per: "20", etc.
      free-to-carry: "freeToCarry" / "free_to_carry" / "free"
      slots: number of gear slots
      cost: string or { amount, currency }
      source / sources: string or [strings]
      page: number or string
      tags / tag: [strings] or string
    """

    # Name & description
    name_val = safe_get(data, "name", default="")
    desc_val = safe_get(data, "description", "text", "effect", default="")

    name_en = pick_en(name_val)
    if not name_en:
        name_en = slug.replace("-", " ").title()

    description_en = pick_en(desc_val)

    # Quantity
    quantity = safe_get(data, "quantity", "qty", "per", default="")

    # Free to carry
    free_to_carry = safe_get(
        data,
        "freeToCarry",
        "free_to_carry",
        "free",
        "free-carry",
        default="",
    )

    # Slots
    slots = safe_get(data, "slots", "gear_slots", "slot", default="")

    # Cost
    cost_raw = safe_get(data, "cost", "price", default="")
    cost = format_cost(cost_raw)

    # Source & page
    source_raw = safe_get(data, "source", "sources", default=[])
    if isinstance(source_raw, list):
        source = ", ".join(pick_en(s) for s in source_raw)
    else:
        source = pick_en(source_raw)

    page = safe_get(data, "page", "pg", default="")

    # Tags
    tags_raw = safe_get(data, "tags", "tag", default=[])
    tags = list_to_csv_en(tags_raw)

    return {
        "name.en": name_en,
        "description.en": description_en,
        "quantity": pick_en(quantity),
        "free-to-carry": pick_en(free_to_carry),
        "slots": pick_en(slots),
        "cost": cost,
        "source": source,
        "page": pick_en(page),
        "tags": tags,
    }


def main():
    rows = []

    for slug, url in GEAR_URLS.items():
        print(f"Fetching {slug} -> {url}")
        try:
            data = fetch_gear(url)
        except Exception as e:
            print(f"  ERROR: {e}")
            data = {}
        row = extract_row(slug, data)
        rows.append(row)

    out_path = Path(OUTPUT_CSV)
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)

    print(f"\nWrote {out_path.resolve()}")


if __name__ == "__main__":
    main()