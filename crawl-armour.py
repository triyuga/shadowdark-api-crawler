import csv
import json
from pathlib import Path

import requests

ARMOR_URLS = {
    # --- BEGIN PASTE ---
    "chainmail": "https://shadowdark.dnddeutsch.de/api/armor/chainmail",
    "leather-armor": "https://shadowdark.dnddeutsch.de/api/armor/leather-armor",
    "mithral-plate-mail": "https://shadowdark.dnddeutsch.de/api/armor/mithral-plate-mail",
    "mitrahl-chainmail": "https://shadowdark.dnddeutsch.de/api/armor/mitrahl-chainmail",
    "plate-mail": "https://shadowdark.dnddeutsch.de/api/armor/plate-mail",
    "shield": "https://shadowdark.dnddeutsch.de/api/armor/shield",
    # --- END PASTE ---
}

OUTPUT_CSV = "shadowdark_armor.csv"

COLUMNS = [
    "name.en",
    "description.en",
    "properties",
    "ac",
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


def fetch_armor(url):
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    try:
        return resp.json()
    except json.JSONDecodeError:
        return {}


def format_cost(cost_raw):
    """
    Cost may be:
      - simple string: "30 gp"
      - number
      - dict: { amount: 30, currency: "gp" } or similar
    Normalise to a single string.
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
    Extract one CSV row from an armor JSON.

    Expected-ish schema (defensive):

      name: { en, de }
      description: { en, de } or "text"
      properties: string or [strings]
      ac: number, string, or { numeric, text }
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

    # Properties
    props_raw = safe_get(data, "properties", "property", "props", default=[])
    properties = list_to_csv_en(props_raw)

    # AC
    ac_raw = safe_get(data, "ac", "armor_class", default="")
    if isinstance(ac_raw, dict):
        ac = ac_raw.get("numeric") or ac_raw.get("value") or ac_raw.get("text") or ""
    else:
        ac = ac_raw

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
        "properties": properties,
        "ac": pick_en(ac),
        "slots": pick_en(slots),
        "cost": cost,
        "source": source,
        "page": pick_en(page),
        "tags": tags,
    }


def main():
    rows = []

    for slug, url in ARMOR_URLS.items():
        print(f"Fetching {slug} -> {url}")
        try:
            data = fetch_armor(url)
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