import csv
import json
import textwrap
from pathlib import Path

import requests

ITEM_URLS = {
    "alabaster-destrier": "https://shadowdark.dnddeutsch.de/api/magic-item/alabaster-destrier",
    "amulet-of-secrecy": "https://shadowdark.dnddeutsch.de/api/magic-item/amulet-of-secrecy",
    "amulet-of-vitality": "https://shadowdark.dnddeutsch.de/api/magic-item/amulet-of-vitality",
    "armor-of-saint-terragnis": "https://shadowdark.dnddeutsch.de/api/magic-item/armor-of-saint-terragnis",
    "armor-of-the-oni": "https://shadowdark.dnddeutsch.de/api/magic-item/armor-of-the-oni",
    "bag-of-badgers": "https://shadowdark.dnddeutsch.de/api/magic-item/bag-of-badgers",
    "bag-of-devouring": "https://shadowdark.dnddeutsch.de/api/magic-item/bag-of-devouring",
    "bag-of-holding": "https://shadowdark.dnddeutsch.de/api/magic-item/bag-of-holding",
    "bead-of-force": "https://shadowdark.dnddeutsch.de/api/magic-item/bead-of-force",
    "blade-of-vengeance": "https://shadowdark.dnddeutsch.de/api/magic-item/blade-of-vengeance",
    "boots-of-dancing": "https://shadowdark.dnddeutsch.de/api/magic-item/boots-of-dancing",
    "boots-of-hovering": "https://shadowdark.dnddeutsch.de/api/magic-item/boots-of-hovering",
    "boots-of-the-cat": "https://shadowdark.dnddeutsch.de/api/magic-item/boots-of-the-cat",
    "bracers-of-archery": "https://shadowdark.dnddeutsch.de/api/magic-item/bracers-of-archery",
    "bracers-of-defense": "https://shadowdark.dnddeutsch.de/api/magic-item/bracers-of-defense",
    "braks-book-of-misspells": "https://shadowdark.dnddeutsch.de/api/magic-item/braks-book-of-misspells",
    "braks-cube-of-perfection": "https://shadowdark.dnddeutsch.de/api/magic-item/braks-cube-of-perfection",
    "circlet-of-wisdom": "https://shadowdark.dnddeutsch.de/api/magic-item/circlet-of-wisdom",
    "cloak-of-elvenkind": "https://shadowdark.dnddeutsch.de/api/magic-item/cloak-of-elvenkind",
    "cloak-of-the-bat": "https://shadowdark.dnddeutsch.de/api/magic-item/cloak-of-the-bat",
    "crystal-ball": "https://shadowdark.dnddeutsch.de/api/magic-item/crystal-ball",
    "dagger-of-the-goblin-hero": "https://shadowdark.dnddeutsch.de/api/magic-item/dagger-of-the-goblin-hero",
    "egg-of-the-cockatrice": "https://shadowdark.dnddeutsch.de/api/magic-item/egg-of-the-cockatrice",
    "flying-carpet": "https://shadowdark.dnddeutsch.de/api/magic-item/flying-carpet",
    "gauntlets-of-might": "https://shadowdark.dnddeutsch.de/api/magic-item/gauntlets-of-might",
    "genie-lamp": "https://shadowdark.dnddeutsch.de/api/magic-item/genie-lamp",
    "gloves-of-agility": "https://shadowdark.dnddeutsch.de/api/magic-item/gloves-of-agility",
    "goblin-bomb": "https://shadowdark.dnddeutsch.de/api/magic-item/goblin-bomb",
    "greataxe-of-the-horde": "https://shadowdark.dnddeutsch.de/api/magic-item/greataxe-of-the-horde",
    "hat-of-intellect": "https://shadowdark.dnddeutsch.de/api/magic-item/hat-of-intellect",
    "hat-of-the-hound": "https://shadowdark.dnddeutsch.de/api/magic-item/hat-of-the-hound",
    "helm-of-mind-reading": "https://shadowdark.dnddeutsch.de/api/magic-item/helm-of-mind-reading",
    "horned-helm-of-ramlaat": "https://shadowdark.dnddeutsch.de/api/magic-item/horned-helm-of-ramlaat",
    "hourglass-of-the-black-sands": "https://shadowdark.dnddeutsch.de/api/magic-item/hourglass-of-the-black-sands",
    "immovable-rod": "https://shadowdark.dnddeutsch.de/api/magic-item/immovable-rod",
    "jewel-of-barbalt": "https://shadowdark.dnddeutsch.de/api/magic-item/jewel-of-barbalt",
    "kytherian-cog": "https://shadowdark.dnddeutsch.de/api/magic-item/kytherian-cog",
    "longbow-of-the-elven-kings": "https://shadowdark.dnddeutsch.de/api/magic-item/longbow-of-the-elven-kings",
    "magic-ink": "https://shadowdark.dnddeutsch.de/api/magic-item/magic-ink",
    "memnons-blazing-javelin": "https://shadowdark.dnddeutsch.de/api/magic-item/memnons-blazing-javelin",
    "memnons-discordant-blade": "https://shadowdark.dnddeutsch.de/api/magic-item/memnons-discordant-blade",
    "memnons-entropic-armor": "https://shadowdark.dnddeutsch.de/api/magic-item/memnons-entropic-armor",
    "mirror-of-mischief": "https://shadowdark.dnddeutsch.de/api/magic-item/mirror-of-mischief",
    "moonwrought-chainmail": "https://shadowdark.dnddeutsch.de/api/magic-item/moonwrought-chainmail",
    "necklace-of-charm": "https://shadowdark.dnddeutsch.de/api/magic-item/necklace-of-charm",
    "necrotic-mace-of-withering": "https://shadowdark.dnddeutsch.de/api/magic-item/necrotic-mace-of-withering",
    "nightcloak-armor": "https://shadowdark.dnddeutsch.de/api/magic-item/nightcloak-armor",
    "obsidian-witchknife": "https://shadowdark.dnddeutsch.de/api/magic-item/obsidian-witchknife",
    "onyx-destrier": "https://shadowdark.dnddeutsch.de/api/magic-item/onyx-destrier",
    "ophidian-armor": "https://shadowdark.dnddeutsch.de/api/magic-item/ophidian-armor",
    "pearl-of-power": "https://shadowdark.dnddeutsch.de/api/magic-item/pearl-of-power",
    "pipe-of-the-rolling-hills": "https://shadowdark.dnddeutsch.de/api/magic-item/pipe-of-the-rolling-hills",
    "pipes-of-the-sewers": "https://shadowdark.dnddeutsch.de/api/magic-item/pipes-of-the-sewers",
    "portable-hole": "https://shadowdark.dnddeutsch.de/api/magic-item/portable-hole",
    "potion-of-extirpation": "https://shadowdark.dnddeutsch.de/api/magic-item/potion-of-extirpation",
    "potion-of-flying": "https://shadowdark.dnddeutsch.de/api/magic-item/potion-of-flying",
    "potion-of-forgetfulness": "https://shadowdark.dnddeutsch.de/api/magic-item/potion-of-forgetfulness",
    "potion-of-giant-strength": "https://shadowdark.dnddeutsch.de/api/magic-item/potion-of-giant-strength",
    "potion-of-healing": "https://shadowdark.dnddeutsch.de/api/magic-item/potion-of-healing",
    "potion-of-invisibility": "https://shadowdark.dnddeutsch.de/api/magic-item/potion-of-invisibility",
    "potion-of-legendary-deeds": "https://shadowdark.dnddeutsch.de/api/magic-item/potion-of-legendary-deeds",
    "potion-of-polymorph": "https://shadowdark.dnddeutsch.de/api/magic-item/potion-of-polymorph",
    "potion-of-vitality": "https://shadowdark.dnddeutsch.de/api/magic-item/potion-of-vitality",
    "ring-of-feather-falling": "https://shadowdark.dnddeutsch.de/api/magic-item/ring-of-feather-falling",
    "ring-of-fireballs": "https://shadowdark.dnddeutsch.de/api/magic-item/ring-of-fireballs",
    "ring-of-invisibility": "https://shadowdark.dnddeutsch.de/api/magic-item/ring-of-invisibility",
    "ring-of-ramlaat": "https://shadowdark.dnddeutsch.de/api/magic-item/ring-of-ramlaat",
    "robe-of-the-archmage": "https://shadowdark.dnddeutsch.de/api/magic-item/robe-of-the-archmage",
    "robe-of-the-druid": "https://shadowdark.dnddeutsch.de/api/magic-item/robe-of-the-druid",
    "robe-of-the-sorcerer": "https://shadowdark.dnddeutsch.de/api/magic-item/robe-of-the-sorcerer",
    "scarab-of-protection": "https://shadowdark.dnddeutsch.de/api/magic-item/scarab-of-protection",
    "scimitar-of-the-ash-moon": "https://shadowdark.dnddeutsch.de/api/magic-item/scimitar-of-the-ash-moon",
    "shield-of-the-crusader": "https://shadowdark.dnddeutsch.de/api/magic-item/shield-of-the-crusader",
    "shield-of-the-lion": "https://shadowdark.dnddeutsch.de/api/magic-item/shield-of-the-lion",
    "shield-of-the-witch-king": "https://shadowdark.dnddeutsch.de/api/magic-item/shield-of-the-witch-king",
    "shortsword-of-the-thief": "https://shadowdark.dnddeutsch.de/api/magic-item/shortsword-of-the-thief",
    "silver-mace-of-wrath": "https://shadowdark.dnddeutsch.de/api/magic-item/silver-mace-of-wrath",
    "sphere-of-annihilation": "https://shadowdark.dnddeutsch.de/api/magic-item/sphere-of-annihilation",
    "spyglass-of-true-sight": "https://shadowdark.dnddeutsch.de/api/magic-item/spyglass-of-true-sight",
    "staff-of-healing": "https://shadowdark.dnddeutsch.de/api/magic-item/staff-of-healing",
    "staff-of-ord": "https://shadowdark.dnddeutsch.de/api/magic-item/staff-of-ord",
    "staff-of-the-cobra": "https://shadowdark.dnddeutsch.de/api/magic-item/staff-of-the-cobra",
    "sword-of-the-ancients": "https://shadowdark.dnddeutsch.de/api/magic-item/sword-of-the-ancients",
    "the-kytherian-mechanism": "https://shadowdark.dnddeutsch.de/api/magic-item/the-kytherian-mechanism",
    "the-malediction-infernal": "https://shadowdark.dnddeutsch.de/api/magic-item/the-malediction-infernal",
    "thrice-blessed-sword": "https://shadowdark.dnddeutsch.de/api/magic-item/thrice-blessed-sword",
    "tome-mordanticus": "https://shadowdark.dnddeutsch.de/api/magic-item/tome-mordanticus",
    "tome-of-gehemna": "https://shadowdark.dnddeutsch.de/api/magic-item/tome-of-gehemna",
    "tome-of-hadebe": "https://shadowdark.dnddeutsch.de/api/magic-item/tome-of-hadebe",
    "trident-of-the-seas": "https://shadowdark.dnddeutsch.de/api/magic-item/trident-of-the-seas",
    "true-name": "https://shadowdark.dnddeutsch.de/api/magic-item/true-name",
    "wand-of-unlife": "https://shadowdark.dnddeutsch.de/api/magic-item/wand-of-unlife",
    "wand-of-warding": "https://shadowdark.dnddeutsch.de/api/magic-item/wand-of-warding",
    "war-horn-of-the-angels": "https://shadowdark.dnddeutsch.de/api/magic-item/war-horn-of-the-angels",
    "warhammer-of-the-dwarf-lords": "https://shadowdark.dnddeutsch.de/api/magic-item/warhammer-of-the-dwarf-lords",
}

COLUMNS = [
    "name",
    "description",
    "bonus",
    "benefit",
    "curse",
    "personality",
    "source",
    "tags",
]


def normalize_text(value):
    if value is None:
        return ""
    if isinstance(value, (list, dict)):
        return json.dumps(value, ensure_ascii=False)
    return str(value).replace("\n", " ").strip()


def list_to_csv_cell(items):
    if not items:
        return ""
    if isinstance(items, str):
        return items
    return ", ".join(map(str, items))


def fetch_item(url):
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    return resp.json()

def pick_en(value):
    if isinstance(value, dict):
        return value.get("en") or ""
    return value or ""

def extract_row(data):
    """
    This assumes the JSON has keys like:
    - "name"
    - "description"
    - "bonus"
    - "benefit"
    - "curse"
    - "personality"
    - "source"  (string or list)
    - "tags"    (string or list)

    If the actual keys differ, tweak the mappings below.
    """
    name = pick_en(data.get("name")) or pick_en(data.get("title")) or ""
    description = pick_en(data.get("description")) or pick_en(data.get("text")) or ""
    bonus = data.get("bonus") or ""
    benefit = data.get("benefit") or ""
    curse = data.get("curse") or ""
    personality = data.get("personality") or ""

    raw_source = data.get("source") or data.get("sources") or []
    raw_tags = data.get("tags") or data.get("tag") or []

    source = list_to_csv_cell(raw_source if isinstance(raw_source, (list, tuple)) else [raw_source] if raw_source else [])
    tags = list_to_csv_cell(raw_tags if isinstance(raw_tags, (list, tuple)) else [raw_tags] if raw_tags else [])

    return {
        "name": normalize_text(name),
        "description": normalize_text(description),
        "bonus": normalize_text(bonus),
        "benefit": normalize_text(benefit),
        "curse": normalize_text(curse),
        "personality": normalize_text(personality),
        "source": normalize_text(source),
        "tags": normalize_text(tags),
    }


def main():
    rows = []

    for slug, url in ITEM_URLS.items():
        print(f"Fetching {slug} …")
        try:
            data = fetch_item(url)
        except Exception as e:
            print(f"  ERROR fetching {url}: {e}")
            data = {"name": slug}

        row = extract_row(data)
        if not row["name"]:
            row["name"] = slug.replace("-", " ").title()
        rows.append(row)

    # Write CSV
    out_path = Path("shadowdark_magic_items.csv")
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)
    print(f"\nWrote {out_path.resolve()}")

    # Also print a Markdown table you can paste into Notion
    print("\nMarkdown table:\n")
    header = "| " + " | ".join(COLUMNS) + " |"
    sep = "| " + " | ".join("---" for _ in COLUMNS) + " |"
    print(header)
    print(sep)
    for r in rows:
        cells = []
        for c in COLUMNS:
            txt = r[c]
            if len(txt) > 120:
                txt = textwrap.shorten(txt, width=120, placeholder="…")
            txt = txt.replace("|", "\\|")
            cells.append(txt)
        print("| " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()