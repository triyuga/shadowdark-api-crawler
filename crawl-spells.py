import csv
import json
from pathlib import Path

import requests

# Paste your mapping here:
SPELL_URLS = {
    # --- BEGIN PASTE ---
    "acid-arrow": "https://shadowdark.dnddeutsch.de/api/spell/acid-arrow",
    "alarm": "https://shadowdark.dnddeutsch.de/api/spell/alarm",
    "alter-self": "https://shadowdark.dnddeutsch.de/api/spell/alter-self",
    "animate-dead": "https://shadowdark.dnddeutsch.de/api/spell/animate-dead",
    "antimagic-shell": "https://shadowdark.dnddeutsch.de/api/spell/antimagic-shell",
    "arcane-eye": "https://shadowdark.dnddeutsch.de/api/spell/arcane-eye",
    "augury": "https://shadowdark.dnddeutsch.de/api/spell/augury",
    "bless": "https://shadowdark.dnddeutsch.de/api/spell/bless",
    "blind-deafen": "https://shadowdark.dnddeutsch.de/api/spell/blind-deafen",
    "burning-hands": "https://shadowdark.dnddeutsch.de/api/spell/burning-hands",
    "charm-person": "https://shadowdark.dnddeutsch.de/api/spell/charm-person",
    "cleansing-weapon": "https://shadowdark.dnddeutsch.de/api/spell/cleansing-weapon",
    "cloudkill": "https://shadowdark.dnddeutsch.de/api/spell/cloudkill",
    "command": "https://shadowdark.dnddeutsch.de/api/spell/command",
    "commune": "https://shadowdark.dnddeutsch.de/api/spell/commune",
    "confusion": "https://shadowdark.dnddeutsch.de/api/spell/confusion",
    "control-water": "https://shadowdark.dnddeutsch.de/api/spell/control-water",
    "create-undead": "https://shadowdark.dnddeutsch.de/api/spell/create-undead",
    "cure-wounds": "https://shadowdark.dnddeutsch.de/api/spell/cure-wounds",
    "detect-magic": "https://shadowdark.dnddeutsch.de/api/spell/detect-magic",
    "detect-thoughts": "https://shadowdark.dnddeutsch.de/api/spell/detect-thoughts",
    "dimension-door": "https://shadowdark.dnddeutsch.de/api/spell/dimension-door",
    "disintegrate": "https://shadowdark.dnddeutsch.de/api/spell/disintegrate",
    "dispel-magic": "https://shadowdark.dnddeutsch.de/api/spell/dispel-magic",
    "divination": "https://shadowdark.dnddeutsch.de/api/spell/divination",
    "divine-vengeance": "https://shadowdark.dnddeutsch.de/api/spell/divine-vengeance",
    "dominion": "https://shadowdark.dnddeutsch.de/api/spell/dominion",
    "fabricate": "https://shadowdark.dnddeutsch.de/api/spell/fabricate",
    "feather-fall": "https://shadowdark.dnddeutsch.de/api/spell/feather-fall",
    "fireball": "https://shadowdark.dnddeutsch.de/api/spell/fireball",
    "fixed-object": "https://shadowdark.dnddeutsch.de/api/spell/fixed-object",
    "flame-strike": "https://shadowdark.dnddeutsch.de/api/spell/flame-strike",
    "floating-disk": "https://shadowdark.dnddeutsch.de/api/spell/floating-disk",
    "fly": "https://shadowdark.dnddeutsch.de/api/spell/fly",
    "gaseous-form": "https://shadowdark.dnddeutsch.de/api/spell/gaseous-form",
    "heal": "https://shadowdark.dnddeutsch.de/api/spell/heal",
    "hold-monster": "https://shadowdark.dnddeutsch.de/api/spell/hold-monster",
    "hold-person": "https://shadowdark.dnddeutsch.de/api/spell/hold-person",
    "hold-portal": "https://shadowdark.dnddeutsch.de/api/spell/hold-portal",
    "holy-weapon": "https://shadowdark.dnddeutsch.de/api/spell/holy-weapon",
    "illusion": "https://shadowdark.dnddeutsch.de/api/spell/illusion",
    "invisibility": "https://shadowdark.dnddeutsch.de/api/spell/invisibility",
    "judgment": "https://shadowdark.dnddeutsch.de/api/spell/judgment",
    "knock": "https://shadowdark.dnddeutsch.de/api/spell/knock",
    "lay-to-rest": "https://shadowdark.dnddeutsch.de/api/spell/lay-to-rest",
    "levitate": "https://shadowdark.dnddeutsch.de/api/spell/levitate",
    "light": "https://shadowdark.dnddeutsch.de/api/spell/light",
    "lightning-bolt": "https://shadowdark.dnddeutsch.de/api/spell/lightning-bolt",
    "mage-armor": "https://shadowdark.dnddeutsch.de/api/spell/mage-armor",
    "magic-circle": "https://shadowdark.dnddeutsch.de/api/spell/magic-circle",
    "magic-missile": "https://shadowdark.dnddeutsch.de/api/spell/magic-missile",
    "mass-cure": "https://shadowdark.dnddeutsch.de/api/spell/mass-cure",
    "mirror-image": "https://shadowdark.dnddeutsch.de/api/spell/mirror-image",
    "misty-step": "https://shadowdark.dnddeutsch.de/api/spell/misty-step",
    "monster-abjure": "https://shadowdark.dnddeutsch.de/api/spell/monster-abjure",
    "monster-abolish": "https://shadowdark.dnddeutsch.de/api/spell/monster-abolish",
    "monster-absorb": "https://shadowdark.dnddeutsch.de/api/spell/monster-absorb",
    "monster-agony": "https://shadowdark.dnddeutsch.de/api/spell/monster-agony",
    "monster-anchor": "https://shadowdark.dnddeutsch.de/api/spell/monster-anchor",
    "monster-anoint": "https://shadowdark.dnddeutsch.de/api/spell/monster-anoint",
    "monster-arcane-armor": "https://shadowdark.dnddeutsch.de/api/spell/monster-arcane-armor",
    "monster-banish": "https://shadowdark.dnddeutsch.de/api/spell/monster-banish",
    "monster-barkskin": "https://shadowdark.dnddeutsch.de/api/spell/monster-barkskin",
    "monster-beguile": "https://shadowdark.dnddeutsch.de/api/spell/monster-beguile",
    "monster-bind": "https://shadowdark.dnddeutsch.de/api/spell/monster-bind",
    "monster-blast": "https://shadowdark.dnddeutsch.de/api/spell/monster-blast",
    "monster-bug-brain": "https://shadowdark.dnddeutsch.de/api/spell/monster-bug-brain",
    "monster-cancel": "https://shadowdark.dnddeutsch.de/api/spell/monster-cancel",
    "monster-conjure-flames": "https://shadowdark.dnddeutsch.de/api/spell/monster-conjure-flames",
    "monster-death-bolt": "https://shadowdark.dnddeutsch.de/api/spell/monster-death-bolt",
    "monster-deathtouch": "https://shadowdark.dnddeutsch.de/api/spell/monster-deathtouch",
    "monster-enervate": "https://shadowdark.dnddeutsch.de/api/spell/monster-enervate",
    "monster-fade": "https://shadowdark.dnddeutsch.de/api/spell/monster-fade",
    "monster-fireblast": "https://shadowdark.dnddeutsch.de/api/spell/monster-fireblast",
    "monster-flight": "https://shadowdark.dnddeutsch.de/api/spell/monster-flight",
    "monster-float": "https://shadowdark.dnddeutsch.de/api/spell/monster-float",
    "monster-fools-gold": "https://shadowdark.dnddeutsch.de/api/spell/monster-fools-gold",
    "monster-gate": "https://shadowdark.dnddeutsch.de/api/spell/monster-gate",
    "monster-healing-touch": "https://shadowdark.dnddeutsch.de/api/spell/monster-healing-touch",
    "monster-hellfrost": "https://shadowdark.dnddeutsch.de/api/spell/monster-hellfrost",
    "monster-hiss": "https://shadowdark.dnddeutsch.de/api/spell/monster-hiss",
    "monster-holy-flame": "https://shadowdark.dnddeutsch.de/api/spell/monster-holy-flame",
    "monster-hypnotize": "https://shadowdark.dnddeutsch.de/api/spell/monster-hypnotize",
    "monster-illusion": "https://shadowdark.dnddeutsch.de/api/spell/monster-illusion",
    "monster-imbue": "https://shadowdark.dnddeutsch.de/api/spell/monster-imbue",
    "monster-invisibility": "https://shadowdark.dnddeutsch.de/api/spell/monster-invisibility",
    "monster-levitate": "https://shadowdark.dnddeutsch.de/api/spell/monster-levitate",
    "monster-magic-bolt": "https://shadowdark.dnddeutsch.de/api/spell/monster-magic-bolt",
    "monster-mist": "https://shadowdark.dnddeutsch.de/api/spell/monster-mist",
    "monster-mithralskin": "https://shadowdark.dnddeutsch.de/api/spell/monster-mithralskin",
    "monster-null": "https://shadowdark.dnddeutsch.de/api/spell/monster-null",
    "monster-omens": "https://shadowdark.dnddeutsch.de/api/spell/monster-omens",
    "monster-phase": "https://shadowdark.dnddeutsch.de/api/spell/monster-phase",
    "monster-portent": "https://shadowdark.dnddeutsch.de/api/spell/monster-portent",
    "monster-rebuke": "https://shadowdark.dnddeutsch.de/api/spell/monster-rebuke",
    "monster-riddle": "https://shadowdark.dnddeutsch.de/api/spell/monster-riddle",
    "monster-scorpion-sting": "https://shadowdark.dnddeutsch.de/api/spell/monster-scorpion-sting",
    "monster-shadow-leap": "https://shadowdark.dnddeutsch.de/api/spell/monster-shadow-leap",
    "monster-sigil-of-doom": "https://shadowdark.dnddeutsch.de/api/spell/monster-sigil-of-doom",
    "monster-skitter": "https://shadowdark.dnddeutsch.de/api/spell/monster-skitter",
    "monster-snare": "https://shadowdark.dnddeutsch.de/api/spell/monster-snare",
    "monster-snuff": "https://shadowdark.dnddeutsch.de/api/spell/monster-snuff",
    "monster-spider-swarm": "https://shadowdark.dnddeutsch.de/api/spell/monster-spider-swarm",
    "monster-stink-bomb": "https://shadowdark.dnddeutsch.de/api/spell/monster-stink-bomb",
    "monster-summon-bear": "https://shadowdark.dnddeutsch.de/api/spell/monster-summon-bear",
    "monster-summon-cobra": "https://shadowdark.dnddeutsch.de/api/spell/monster-summon-cobra",
    "monster-summon-spiders": "https://shadowdark.dnddeutsch.de/api/spell/monster-summon-spiders",
    "monster-thunderclap": "https://shadowdark.dnddeutsch.de/api/spell/monster-thunderclap",
    "monster-time-bend": "https://shadowdark.dnddeutsch.de/api/spell/monster-time-bend",
    "monster-time-stop": "https://shadowdark.dnddeutsch.de/api/spell/monster-time-stop",
    "monster-unmake": "https://shadowdark.dnddeutsch.de/api/spell/monster-unmake",
    "monster-venom": "https://shadowdark.dnddeutsch.de/api/spell/monster-venom",
    "monster-void-step": "https://shadowdark.dnddeutsch.de/api/spell/monster-void-step",
    "monster-web": "https://shadowdark.dnddeutsch.de/api/spell/monster-web",
    "monster-whispers": "https://shadowdark.dnddeutsch.de/api/spell/monster-whispers",
    "monster-wither": "https://shadowdark.dnddeutsch.de/api/spell/monster-wither",
    "passwall": "https://shadowdark.dnddeutsch.de/api/spell/passwall",
    "pillar-of-salt": "https://shadowdark.dnddeutsch.de/api/spell/pillar-of-salt",
    "plane-shift": "https://shadowdark.dnddeutsch.de/api/spell/plane-shift",
    "polymorph": "https://shadowdark.dnddeutsch.de/api/spell/polymorph",
    "power-word-kill": "https://shadowdark.dnddeutsch.de/api/spell/power-word-kill",
    "prismatic-orb": "https://shadowdark.dnddeutsch.de/api/spell/prismatic-orb",
    "prophecy": "https://shadowdark.dnddeutsch.de/api/spell/prophecy",
    "protection-from-energy": "https://shadowdark.dnddeutsch.de/api/spell/protection-from-energy",
    "protection-from-evil": "https://shadowdark.dnddeutsch.de/api/spell/protection-from-evil",
    "rebuke-unholy": "https://shadowdark.dnddeutsch.de/api/spell/rebuke-unholy",
    "regenerate": "https://shadowdark.dnddeutsch.de/api/spell/regenerate",
    "resilient-sphere": "https://shadowdark.dnddeutsch.de/api/spell/resilient-sphere",
    "restoration": "https://shadowdark.dnddeutsch.de/api/spell/restoration",
    "scrying": "https://shadowdark.dnddeutsch.de/api/spell/scrying",
    "sending": "https://shadowdark.dnddeutsch.de/api/spell/sending",
    "shapechange": "https://shadowdark.dnddeutsch.de/api/spell/shapechange",
    "shield-of-faith": "https://shadowdark.dnddeutsch.de/api/spell/shield-of-faith",
    "silence": "https://shadowdark.dnddeutsch.de/api/spell/silence",
    "sleep": "https://shadowdark.dnddeutsch.de/api/spell/sleep",
    "smite": "https://shadowdark.dnddeutsch.de/api/spell/smite",
    "speak-with-dead": "https://shadowdark.dnddeutsch.de/api/spell/speak-with-dead",
    "stoneskin": "https://shadowdark.dnddeutsch.de/api/spell/stoneskin",
    "summon-extraplanar": "https://shadowdark.dnddeutsch.de/api/spell/summon-extraplanar",
    "telekinesis": "https://shadowdark.dnddeutsch.de/api/spell/telekinesis",
    "teleport": "https://shadowdark.dnddeutsch.de/api/spell/teleport",
    "turn-undead": "https://shadowdark.dnddeutsch.de/api/spell/turn-undead",
    "wall-of-force": "https://shadowdark.dnddeutsch.de/api/spell/wall-of-force",
    "web": "https://shadowdark.dnddeutsch.de/api/spell/web",
    "wish": "https://shadowdark.dnddeutsch.de/api/spell/wish",
    "wrath": "https://shadowdark.dnddeutsch.de/api/spell/wrath",
    "zone-of-truth": "https://shadowdark.dnddeutsch.de/api/spell/zone-of-truth",
    # --- END PASTE ---
}

OUTPUT_CSV = "shadowdark_spells.csv"

COLUMNS = [
    "name.en",
    "description.en",
    "type",
    "range",
    "duration",
    "tier",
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


def fetch_spell(url):
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    try:
        return resp.json()
    except json.JSONDecodeError:
        return {}


def extract_row(slug, data):
    """
    Extract one CSV row from a spell JSON.

    Expected-ish schema (defensive to variations):

      name: { en, de }
      description: { en, de } or "text"
      type / types: string or [strings]
      range: string
      duration: string
      tier: number/int or string
      source / sources: string or [strings]
      page: number or string
      tags / tag: [strings] or string
    """

    # Name & description
    name_val = safe_get(data, "name")
    desc_val = safe_get(data, "description", "text", "effect")

    name_en = pick_en(name_val)
    if not name_en:
        name_en = slug.replace("-", " ").title()

    description_en = pick_en(desc_val)

    # Type (comma sep)
    # Could be "type", "types", maybe "schools" etc.
    type_raw = safe_get(data, "type", "types", "school", "schools", default=[])
    spell_type = list_to_csv_en(type_raw)

    # Range, duration, tier
    spell_range = safe_get(data, "range", default="")
    duration = safe_get(data, "duration", default="")
    tier = safe_get(data, "tier", "level", default="")

    # Source & page
    source_raw = safe_get(data, "source", "sources", default=[])
    if isinstance(source_raw, list):
        source = ", ".join(pick_en(s) for s in source_raw)
    else:
        source = pick_en(source_raw)

    page = safe_get(data, "page", "pg", default="")

    # Tags (comma sep)
    tags_raw = safe_get(data, "tags", "tag", default=[])
    tags = list_to_csv_en(tags_raw)

    return {
        "name.en": name_en,
        "description.en": description_en,
        "type": spell_type,
        "range": pick_en(spell_range),
        "duration": pick_en(duration),
        "tier": pick_en(tier),
        "source": source,
        "page": pick_en(page),
        "tags": tags,
    }


def main():
    rows = []

    for slug, url in SPELL_URLS.items():
        print(f"Fetching {slug} -> {url}")
        try:
            data = fetch_spell(url)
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