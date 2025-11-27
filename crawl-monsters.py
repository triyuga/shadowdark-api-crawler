import csv
import json
from pathlib import Path
import requests


# --- Input Data: Dictionary of Monster Slugs and their API URLs ---
MONSTER_URLS = {
  "aboleth": "https://shadowdark.dnddeutsch.de/api/monster/aboleth",
  "acolyte": "https://shadowdark.dnddeutsch.de/api/monster/acolyte",
  "angel-archangel": "https://shadowdark.dnddeutsch.de/api/monster/angel-archangel",
  "angel-domini": "https://shadowdark.dnddeutsch.de/api/monster/angel-domini",
  "angel-principi": "https://shadowdark.dnddeutsch.de/api/monster/angel-principi",
  "angel-seraph": "https://shadowdark.dnddeutsch.de/api/monster/angel-seraph",
  "animated-armor": "https://shadowdark.dnddeutsch.de/api/monster/animated-armor",
  "ankheg": "https://shadowdark.dnddeutsch.de/api/monster/ankheg",
  "ape": "https://shadowdark.dnddeutsch.de/api/monster/ape",
  "ape-snow": "https://shadowdark.dnddeutsch.de/api/monster/ape-snow",
  "apprentice": "https://shadowdark.dnddeutsch.de/api/monster/apprentice",
  "archmage": "https://shadowdark.dnddeutsch.de/api/monster/archmage",
  "assassin": "https://shadowdark.dnddeutsch.de/api/monster/assassin",
  "azer": "https://shadowdark.dnddeutsch.de/api/monster/azer",
  "badger": "https://shadowdark.dnddeutsch.de/api/monster/badger",
  "bandit": "https://shadowdark.dnddeutsch.de/api/monster/bandit",
  "basilisk": "https://shadowdark.dnddeutsch.de/api/monster/basilisk",
  "bat-giant": "https://shadowdark.dnddeutsch.de/api/monster/bat-giant",
  "bat-swarm": "https://shadowdark.dnddeutsch.de/api/monster/bat-swarm",
  "bear-brown": "https://shadowdark.dnddeutsch.de/api/monster/bear-brown",
  "bear-polar": "https://shadowdark.dnddeutsch.de/api/monster/bear-polar",
  "beastman": "https://shadowdark.dnddeutsch.de/api/monster/beastman",
  "berserker": "https://shadowdark.dnddeutsch.de/api/monster/berserker",
  "black-pudding": "https://shadowdark.dnddeutsch.de/api/monster/black-pudding",
  "boar": "https://shadowdark.dnddeutsch.de/api/monster/boar",
  "brain-eater": "https://shadowdark.dnddeutsch.de/api/monster/brain-eater",
  "bugbear": "https://shadowdark.dnddeutsch.de/api/monster/bugbear",
  "bulette": "https://shadowdark.dnddeutsch.de/api/monster/bulette",
  "camel": "https://shadowdark.dnddeutsch.de/api/monster/camel",
  "cave-brute": "https://shadowdark.dnddeutsch.de/api/monster/cave-brute",
  "cave-creeper": "https://shadowdark.dnddeutsch.de/api/monster/cave-creeper",
  "centaur": "https://shadowdark.dnddeutsch.de/api/monster/centaur",
  "centipede-giant": "https://shadowdark.dnddeutsch.de/api/monster/centipede-giant",
  "centipede-swarm": "https://shadowdark.dnddeutsch.de/api/monster/centipede-swarm",
  "chimera": "https://shadowdark.dnddeutsch.de/api/monster/chimera",
  "chuul": "https://shadowdark.dnddeutsch.de/api/monster/chuul",
  "cloaker": "https://shadowdark.dnddeutsch.de/api/monster/cloaker",
  "cockatrice": "https://shadowdark.dnddeutsch.de/api/monster/cockatrice",
  "couatl": "https://shadowdark.dnddeutsch.de/api/monster/couatl",
  "crab-giant": "https://shadowdark.dnddeutsch.de/api/monster/crab-giant",
  "crocodile": "https://shadowdark.dnddeutsch.de/api/monster/crocodile",
  "cultist": "https://shadowdark.dnddeutsch.de/api/monster/cultist",
  "cyclops": "https://shadowdark.dnddeutsch.de/api/monster/cyclops",
  "darkmantle": "https://shadowdark.dnddeutsch.de/api/monster/darkmantle",
  "deep-one": "https://shadowdark.dnddeutsch.de/api/monster/deep-one",
  "demon-balor": "https://shadowdark.dnddeutsch.de/api/monster/demon-balor",
  "demon-dretch": "https://shadowdark.dnddeutsch.de/api/monster/demon-dretch",
  "demon-glabrezu": "https://shadowdark.dnddeutsch.de/api/monster/demon-glabrezu",
  "demon-marilith": "https://shadowdark.dnddeutsch.de/api/monster/demon-marilith",
  "demon-vrock": "https://shadowdark.dnddeutsch.de/api/monster/demon-vrock",
  "devil-archdevil": "https://shadowdark.dnddeutsch.de/api/monster/devil-archdevil",
  "devil-barbed": "https://shadowdark.dnddeutsch.de/api/monster/devil-barbed",
  "devil-cubi": "https://shadowdark.dnddeutsch.de/api/monster/devil-cubi",
  "devil-erinyes": "https://shadowdark.dnddeutsch.de/api/monster/devil-erinyes",
  "devil-horned": "https://shadowdark.dnddeutsch.de/api/monster/devil-horned",
  "devil-imp": "https://shadowdark.dnddeutsch.de/api/monster/devil-imp",
  "dinosaur-brachiosaurus": "https://shadowdark.dnddeutsch.de/api/monster/dinosaur-brachiosaurus",
  "dinosaur-plesiosaurus": "https://shadowdark.dnddeutsch.de/api/monster/dinosaur-plesiosaurus",
  "dinosaur-pterodactyl": "https://shadowdark.dnddeutsch.de/api/monster/dinosaur-pterodactyl",
  "dinosaur-triceratops": "https://shadowdark.dnddeutsch.de/api/monster/dinosaur-triceratops",
  "dinosaur-tyrannosaurus": "https://shadowdark.dnddeutsch.de/api/monster/dinosaur-tyrannosaurus",
  "dinosaur-velociraptor": "https://shadowdark.dnddeutsch.de/api/monster/dinosaur-velociraptor",
  "djinni": "https://shadowdark.dnddeutsch.de/api/monster/djinni",
  "doppelganger": "https://shadowdark.dnddeutsch.de/api/monster/doppelganger",
  "dragon-desert": "https://shadowdark.dnddeutsch.de/api/monster/dragon-desert",
  "dragon-fire": "https://shadowdark.dnddeutsch.de/api/monster/dragon-fire",
  "dragon-forest": "https://shadowdark.dnddeutsch.de/api/monster/dragon-forest",
  "dragon-frost": "https://shadowdark.dnddeutsch.de/api/monster/dragon-frost",
  "dragon-sea": "https://shadowdark.dnddeutsch.de/api/monster/dragon-sea",
  "dragon-swamp": "https://shadowdark.dnddeutsch.de/api/monster/dragon-swamp",
  "drow": "https://shadowdark.dnddeutsch.de/api/monster/drow",
  "drow-drider": "https://shadowdark.dnddeutsch.de/api/monster/drow-drider",
  "drow-priestess": "https://shadowdark.dnddeutsch.de/api/monster/drow-priestess",
  "druid": "https://shadowdark.dnddeutsch.de/api/monster/druid",
  "dryad": "https://shadowdark.dnddeutsch.de/api/monster/dryad",
  "duergar": "https://shadowdark.dnddeutsch.de/api/monster/duergar",
  "dung-beetle-giant": "https://shadowdark.dnddeutsch.de/api/monster/dung-beetle-giant",
  "efreeti": "https://shadowdark.dnddeutsch.de/api/monster/efreeti",
  "elemental-air": "https://shadowdark.dnddeutsch.de/api/monster/elemental-air",
  "elemental-earth": "https://shadowdark.dnddeutsch.de/api/monster/elemental-earth",
  "elemental-fire": "https://shadowdark.dnddeutsch.de/api/monster/elemental-fire",
  "elemental-water": "https://shadowdark.dnddeutsch.de/api/monster/elemental-water",
  "elephant": "https://shadowdark.dnddeutsch.de/api/monster/elephant",
  "elf": "https://shadowdark.dnddeutsch.de/api/monster/elf",
  "ettercap": "https://shadowdark.dnddeutsch.de/api/monster/ettercap",
  "fairy": "https://shadowdark.dnddeutsch.de/api/monster/fairy",
  "frog-giant": "https://shadowdark.dnddeutsch.de/api/monster/frog-giant",
  "gargoyle": "https://shadowdark.dnddeutsch.de/api/monster/gargoyle",
  "gelatinous-cube": "https://shadowdark.dnddeutsch.de/api/monster/gelatinous-cube",
  "ghast": "https://shadowdark.dnddeutsch.de/api/monster/ghast",
  "ghost": "https://shadowdark.dnddeutsch.de/api/monster/ghost",
  "ghoul": "https://shadowdark.dnddeutsch.de/api/monster/ghoul",
  "giant-cloud": "https://shadowdark.dnddeutsch.de/api/monster/giant-cloud",
  "giant-fire": "https://shadowdark.dnddeutsch.de/api/monster/giant-fire",
  "giant-frost": "https://shadowdark.dnddeutsch.de/api/monster/giant-frost",
  "giant-goat": "https://shadowdark.dnddeutsch.de/api/monster/giant-goat",
  "giant-hill": "https://shadowdark.dnddeutsch.de/api/monster/giant-hill",
  "giant-stone": "https://shadowdark.dnddeutsch.de/api/monster/giant-stone",
  "giant-storm": "https://shadowdark.dnddeutsch.de/api/monster/giant-storm",
  "gibbering-mouther": "https://shadowdark.dnddeutsch.de/api/monster/gibbering-mouther",
  "gladiator": "https://shadowdark.dnddeutsch.de/api/monster/gladiator",
  "gnoll": "https://shadowdark.dnddeutsch.de/api/monster/gnoll",
  "gnome-deep": "https://shadowdark.dnddeutsch.de/api/monster/gnome-deep",
  "goblin": "https://shadowdark.dnddeutsch.de/api/monster/goblin",
  "goblin-boss": "https://shadowdark.dnddeutsch.de/api/monster/goblin-boss",
  "goblin-shaman": "https://shadowdark.dnddeutsch.de/api/monster/goblin-shaman",
  "golem-clay": "https://shadowdark.dnddeutsch.de/api/monster/golem-clay",
  "golem-flesh": "https://shadowdark.dnddeutsch.de/api/monster/golem-flesh",
  "golem-iron": "https://shadowdark.dnddeutsch.de/api/monster/golem-iron",
  "golem-stone": "https://shadowdark.dnddeutsch.de/api/monster/golem-stone",
  "gorgon": "https://shadowdark.dnddeutsch.de/api/monster/gorgon",
  "gorilla": "https://shadowdark.dnddeutsch.de/api/monster/gorilla",
  "gray-ooze": "https://shadowdark.dnddeutsch.de/api/monster/gray-ooze",
  "grick": "https://shadowdark.dnddeutsch.de/api/monster/grick",
  "griffon": "https://shadowdark.dnddeutsch.de/api/monster/griffon",
  "grimlow": "https://shadowdark.dnddeutsch.de/api/monster/grimlow",
  "guard": "https://shadowdark.dnddeutsch.de/api/monster/guard",
  "hag-night": "https://shadowdark.dnddeutsch.de/api/monster/hag-night",
  "hag-sea": "https://shadowdark.dnddeutsch.de/api/monster/hag-sea",
  "hag-weald": "https://shadowdark.dnddeutsch.de/api/monster/hag-weald",
  "harpy": "https://shadowdark.dnddeutsch.de/api/monster/harpy",
  "hell-hound": "https://shadowdark.dnddeutsch.de/api/monster/hell-hound",
  "hippogriff": "https://shadowdark.dnddeutsch.de/api/monster/hippogriff",
  "hippopotamus": "https://shadowdark.dnddeutsch.de/api/monster/hippopotamus",
  "hobgoblin": "https://shadowdark.dnddeutsch.de/api/monster/hobgoblin",
  "horse": "https://shadowdark.dnddeutsch.de/api/monster/horse",
  "hydra": "https://shadowdark.dnddeutsch.de/api/monster/hydra",
  "invisible-stalker": "https://shadowdark.dnddeutsch.de/api/monster/invisible-stalker",
  "jellyfish": "https://shadowdark.dnddeutsch.de/api/monster/jellyfish",
  "knight": "https://shadowdark.dnddeutsch.de/api/monster/knight",
  "kobold": "https://shadowdark.dnddeutsch.de/api/monster/kobold",
  "kobold-sorcerer": "https://shadowdark.dnddeutsch.de/api/monster/kobold-sorcerer",
  "kraken": "https://shadowdark.dnddeutsch.de/api/monster/kraken",
  "leech-giant": "https://shadowdark.dnddeutsch.de/api/monster/leech-giant",
  "leprechaun": "https://shadowdark.dnddeutsch.de/api/monster/leprechaun",
  "lich": "https://shadowdark.dnddeutsch.de/api/monster/lich",
  "lion": "https://shadowdark.dnddeutsch.de/api/monster/lion",
  "lizardfolk": "https://shadowdark.dnddeutsch.de/api/monster/lizardfolk",
  "mage": "https://shadowdark.dnddeutsch.de/api/monster/mage",
  "mammoth": "https://shadowdark.dnddeutsch.de/api/monster/mammoth",
  "manta-ray-giant": "https://shadowdark.dnddeutsch.de/api/monster/manta-ray-giant",
  "manticore": "https://shadowdark.dnddeutsch.de/api/monster/manticore",
  "mastiff": "https://shadowdark.dnddeutsch.de/api/monster/mastiff",
  "medusa": "https://shadowdark.dnddeutsch.de/api/monster/medusa",
  "merfolk": "https://shadowdark.dnddeutsch.de/api/monster/merfolk",
  "mimic": "https://shadowdark.dnddeutsch.de/api/monster/mimic",
  "minotaur": "https://shadowdark.dnddeutsch.de/api/monster/minotaur",
  "moose": "https://shadowdark.dnddeutsch.de/api/monster/moose",
  "mordanticus-the-flayed": "https://shadowdark.dnddeutsch.de/api/monster/mordanticus-the-flayed",
  "mummy": "https://shadowdark.dnddeutsch.de/api/monster/mummy",
  "mushroomfolk": "https://shadowdark.dnddeutsch.de/api/monster/mushroomfolk",
  "naga": "https://shadowdark.dnddeutsch.de/api/monster/naga",
  "naga-bone": "https://shadowdark.dnddeutsch.de/api/monster/naga-bone",
  "nightmare": "https://shadowdark.dnddeutsch.de/api/monster/nightmare",
  "obe-ixx-of-azarumme": "https://shadowdark.dnddeutsch.de/api/monster/obe-ixx-of-azarumme",
  "ochre-jelly": "https://shadowdark.dnddeutsch.de/api/monster/ochre-jelly",
  "octopus-giant": "https://shadowdark.dnddeutsch.de/api/monster/octopus-giant",
  "ogre": "https://shadowdark.dnddeutsch.de/api/monster/ogre",
  "oni": "https://shadowdark.dnddeutsch.de/api/monster/oni",
  "orc": "https://shadowdark.dnddeutsch.de/api/monster/orc",
  "orc-chieftain": "https://shadowdark.dnddeutsch.de/api/monster/orc-chieftain",
  "otyugh": "https://shadowdark.dnddeutsch.de/api/monster/otyugh",
  "outsider-primordial-slime": "https://shadowdark.dnddeutsch.de/api/monster/outsider-primordial-slime",
  "outsider-rime-walker": "https://shadowdark.dnddeutsch.de/api/monster/outsider-rime-walker",
  "outsider-void-spawn": "https://shadowdark.dnddeutsch.de/api/monster/outsider-void-spawn",
  "outsider-void-spider": "https://shadowdark.dnddeutsch.de/api/monster/outsider-void-spider",
  "owlbear": "https://shadowdark.dnddeutsch.de/api/monster/owlbear",
  "panther": "https://shadowdark.dnddeutsch.de/api/monster/panther",
  "peasant": "https://shadowdark.dnddeutsch.de/api/monster/peasant",
  "pegasus": "https://shadowdark.dnddeutsch.de/api/monster/pegasus",
  "phoenix": "https://shadowdark.dnddeutsch.de/api/monster/phoenix",
  "piranha-swarm": "https://shadowdark.dnddeutsch.de/api/monster/piranha-swarm",
  "pirate": "https://shadowdark.dnddeutsch.de/api/monster/pirate",
  "priest": "https://shadowdark.dnddeutsch.de/api/monster/priest",
  "purple-worm": "https://shadowdark.dnddeutsch.de/api/monster/purple-worm",
  "rakshasa": "https://shadowdark.dnddeutsch.de/api/monster/rakshasa",
  "rat": "https://shadowdark.dnddeutsch.de/api/monster/rat",
  "rat-dire": "https://shadowdark.dnddeutsch.de/api/monster/rat-dire",
  "rat-giant": "https://shadowdark.dnddeutsch.de/api/monster/rat-giant",
  "rat-swarm": "https://shadowdark.dnddeutsch.de/api/monster/rat-swarm",
  "rathgamnon": "https://shadowdark.dnddeutsch.de/api/monster/rathgamnon",
  "reaver": "https://shadowdark.dnddeutsch.de/api/monster/reaver",
  "remorhaz": "https://shadowdark.dnddeutsch.de/api/monster/remorhaz",
  "rhinoceros": "https://shadowdark.dnddeutsch.de/api/monster/rhinoceros",
  "roc": "https://shadowdark.dnddeutsch.de/api/monster/roc",
  "roper": "https://shadowdark.dnddeutsch.de/api/monster/roper",
  "rot-flower": "https://shadowdark.dnddeutsch.de/api/monster/rot-flower",
  "rust-monster": "https://shadowdark.dnddeutsch.de/api/monster/rust-monster",
  "sahuagin": "https://shadowdark.dnddeutsch.de/api/monster/sahuagin",
  "salamander": "https://shadowdark.dnddeutsch.de/api/monster/salamander",
  "scarab-swarm": "https://shadowdark.dnddeutsch.de/api/monster/scarab-swarm",
  "scarecrow": "https://shadowdark.dnddeutsch.de/api/monster/scarecrow",
  "scorpion": "https://shadowdark.dnddeutsch.de/api/monster/scorpion",
  "scorpion-giant": "https://shadowdark.dnddeutsch.de/api/monster/scorpion-giant",
  "shadow": "https://shadowdark.dnddeutsch.de/api/monster/shadow",
  "shambling-mound": "https://shadowdark.dnddeutsch.de/api/monster/shambling-mound",
  "shark": "https://shadowdark.dnddeutsch.de/api/monster/shark",
  "shark-megalodon": "https://shadowdark.dnddeutsch.de/api/monster/shark-megalodon",
  "siren": "https://shadowdark.dnddeutsch.de/api/monster/siren",
  "skeleton": "https://shadowdark.dnddeutsch.de/api/monster/skeleton",
  "smilodon": "https://shadowdark.dnddeutsch.de/api/monster/smilodon",
  "snake-cobra": "https://shadowdark.dnddeutsch.de/api/monster/snake-cobra",
  "snake-giant": "https://shadowdark.dnddeutsch.de/api/monster/snake-giant",
  "snake-swarm": "https://shadowdark.dnddeutsch.de/api/monster/snake-swarm",
  "soldier": "https://shadowdark.dnddeutsch.de/api/monster/soldier",
  "sphinx": "https://shadowdark.dnddeutsch.de/api/monster/sphinx",
  "spider": "https://shadowdark.dnddeutsch.de/api/monster/spider",
  "spider-giant": "https://shadowdark.dnddeutsch.de/api/monster/spider-giant",
  "spider-swarm": "https://shadowdark.dnddeutsch.de/api/monster/spider-swarm",
  "stingbat": "https://shadowdark.dnddeutsch.de/api/monster/stingbat",
  "strangler": "https://shadowdark.dnddeutsch.de/api/monster/strangler",
  "the-tarrasque": "https://shadowdark.dnddeutsch.de/api/monster/the-tarrasque",
  "the-ten-eyed-oracle": "https://shadowdark.dnddeutsch.de/api/monster/the-ten-eyed-oracle",
  "the-wandering-merchant": "https://shadowdark.dnddeutsch.de/api/monster/the-wandering-merchant",
  "thief": "https://shadowdark.dnddeutsch.de/api/monster/thief",
  "thug": "https://shadowdark.dnddeutsch.de/api/monster/thug",
  "treant": "https://shadowdark.dnddeutsch.de/api/monster/treant",
  "troll": "https://shadowdark.dnddeutsch.de/api/monster/troll",
  "troll-frost": "https://shadowdark.dnddeutsch.de/api/monster/troll-frost",
  "unicorn": "https://shadowdark.dnddeutsch.de/api/monster/unicorn",
  "vampire": "https://shadowdark.dnddeutsch.de/api/monster/vampire",
  "vampire-spawn": "https://shadowdark.dnddeutsch.de/api/monster/vampire-spawn",
  "violet-fungus": "https://shadowdark.dnddeutsch.de/api/monster/violet-fungus",
  "viperian": "https://shadowdark.dnddeutsch.de/api/monster/viperian",
  "viperian-ophid": "https://shadowdark.dnddeutsch.de/api/monster/viperian-ophid",
  "viperian-wizard": "https://shadowdark.dnddeutsch.de/api/monster/viperian-wizard",
  "vulture": "https://shadowdark.dnddeutsch.de/api/monster/vulture",
  "wasp-giant": "https://shadowdark.dnddeutsch.de/api/monster/wasp-giant",
  "weald-hag": "https://shadowdark.dnddeutsch.de/api/monster/weald-hag",
  "wererat": "https://shadowdark.dnddeutsch.de/api/monster/wererat",
  "werewolf": "https://shadowdark.dnddeutsch.de/api/monster/werewolf",
  "wight": "https://shadowdark.dnddeutsch.de/api/monster/wight",
  "will-o-wisp": "https://shadowdark.dnddeutsch.de/api/monster/will-o-wisp",
  "wolf": "https://shadowdark.dnddeutsch.de/api/monster/wolf",
  "wolf-dire": "https://shadowdark.dnddeutsch.de/api/monster/wolf-dire",
  "wolf-winter": "https://shadowdark.dnddeutsch.de/api/monster/wolf-winter",
  "worg": "https://shadowdark.dnddeutsch.de/api/monster/worg",
  "wraith": "https://shadowdark.dnddeutsch.de/api/monster/wraith",
  "wyvern": "https://shadowdark.dnddeutsch.de/api/monster/wyvern",
  "zombie": "https://shadowdark.dnddeutsch.de/api/monster/zombie"
}

OUTPUT_CSV = "shadowdark_monsters.csv"

COLUMNS = [
    "name.en",
    "description.en",
    "type",
    "s",
    "d",
    "c",
    "i",
    "w",
    "ch",
    "ac.numeric",
    "hp",
    "atk",
    "mv.range",
    "mv.modes",
    "al",
    "lv",
    "talents",
    "source",
    "page",
    "tags",
]


# ---------- Helpers ----------

def pick_en(value):
    """
    If `value` is a { "en": "...", "de": "..." } dict, return the English string.
    Otherwise, just return the value as string.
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
    # Fallback for weird structures
    return pick_en(value)


def safe_get(d, *keys, default=""):
    """
    Try multiple keys on a dict and return the first found (as-is).
    """
    for k in keys:
        if isinstance(d, dict) and k in d:
            return d[k]
    return default


def fetch_monster(url):
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    try:
        return resp.json()
    except json.JSONDecodeError:
        # Some error / HTML or something unexpected
        return {}


def extract_row(slug, data):
    """
    Extract one CSV row from a monster JSON.
    This assumes a schema roughly like:

      name: { en, de }
      description: { en, de } or maybe 'lore'/'text'
      type: string
      s,d,c,i,w,ch: numbers
      ac: { numeric, text }
      hp: string or { text, numeric, roll }
      atk: string
      mv: { range, modes: [] } or similar
      al: alignment
      lv: level
      talents: [] (may be localized)
      source: string or list
      page: number
      tags: [] (may be localized)

    It’s defensive, so if a key is missing, that cell is just empty.
    """

    # name.en and description.en
    name_val = safe_get(data, "name")
    desc_val = safe_get(data, "description", "lore", "text")

    name_en = pick_en(name_val)
    if not name_en:
        # fallback: derive from slug
        name_en = slug.replace("-", " ").title()

    description_en = pick_en(desc_val)

    # basic type / stats
    mtype = safe_get(data, "type", "category", default="")
    s = safe_get(data, "s", "str", default="")
    d = safe_get(data, "d", "dex", default="")
    c = safe_get(data, "c", "con", default="")
    i = safe_get(data, "i", "int", default="")
    w = safe_get(data, "w", "wis", default="")
    ch = safe_get(data, "ch", "cha", default="")

    # AC
    ac = safe_get(data, "ac", default={})
    if isinstance(ac, dict):
        ac_numeric = ac.get("numeric") or ac.get("value") or ac.get("score") or ""
    else:
        # might already be numeric or text
        ac_numeric = ac

    # HP
    hp_raw = safe_get(data, "hp", default="")
    if isinstance(hp_raw, dict):
        hp = hp_raw.get("text") or hp_raw.get("roll") or hp_raw.get("numeric") or ""
    else:
        hp = hp_raw

    # ATK (maybe multiple attacks; we just store whatever the API gives)
    atk = safe_get(data, "atk", "attacks", default="")
    if isinstance(atk, list):
        # join list of attack strings
        atk = "; ".join(pick_en(a) for a in atk)

    # Movement
    mv = safe_get(data, "mv", "move", "movement", default={})
    mv_range = ""
    mv_modes = ""
    if isinstance(mv, dict):
        mv_range = str(mv.get("range") or mv.get("speed") or "")
        modes_raw = mv.get("modes") or mv.get("types") or mv.get("mode") or []
        mv_modes = list_to_csv_en(modes_raw)
    else:
        # simple string / number
        mv_range = str(mv or "")

    # Alignment, level
    al = safe_get(data, "al", "alignment", default="")
    lv = safe_get(data, "lv", "level", "hd", default="")

    # Talents / abilities
    talents_raw = safe_get(data, "talents", "special", "abilities", default=[])
    talents = list_to_csv_en(talents_raw)

    # Source, page
    source_raw = safe_get(data, "source", "sources", default=[])
    if isinstance(source_raw, list):
        source = ", ".join(pick_en(s) for s in source_raw)
    else:
        source = pick_en(source_raw)

    page = safe_get(data, "page", "pg", default="")

    # Tags
    tags_raw = safe_get(data, "tags", "tag", default=[])
    tags = list_to_csv_en(tags_raw)

    row = {
        "name.en": name_en,
        "description.en": description_en,
        "type": mtype,
        "s": s,
        "d": d,
        "c": c,
        "i": i,
        "w": w,
        "ch": ch,
        "ac.numeric": ac_numeric,
        "hp": hp,
        "atk": atk,
        "mv.range": mv_range,
        "mv.modes": mv_modes,
        "al": al,
        "lv": lv,
        "talents": talents,
        "source": source,
        "page": page,
        "tags": tags,
    }
    return row


def main():
    rows = []

    for slug, url in MONSTER_URLS.items():
        print(f"Fetching {slug} -> {url}")
        try:
            data = fetch_monster(url)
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
