"""Add CDB-backed official cards to the local game pool.

The generated records live in data/official-additions.json, separate from the
upstream era pool. They are then available to the deck editor and Free Duel.
Arabic names, effect text, and card faces are imported separately with
tools/import_arab_duelists.py.

Example:
  python tools/add_official_cards.py --ids 29302858 92895501 --set-name "Vanquish Soul"
"""
import argparse
import json
import os
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
RACES = {
    1: 'Warrior', 2: 'Spellcaster', 4: 'Fairy', 8: 'Fiend', 16: 'Zombie',
    32: 'Machine', 64: 'Aqua', 128: 'Pyro', 256: 'Rock', 512: 'Winged Beast',
    1024: 'Plant', 2048: 'Insect', 4096: 'Thunder', 8192: 'Dragon',
    16384: 'Beast', 32768: 'Beast-Warrior', 65536: 'Dinosaur', 131072: 'Fish',
    262144: 'Sea Serpent', 524288: 'Reptile', 1048576: 'Psychic',
    2097152: 'Divine-Beast', 4194304: 'Creator God', 8388608: 'Wyrm',
    16777216: 'Cyberse',
}
ATTRIBUTES = {1: 'EARTH', 2: 'WATER', 4: 'FIRE', 8: 'WIND', 16: 'LIGHT', 32: 'DARK', 64: 'DIVINE'}


def card_kind(card_type):
    if not card_type & 1:
        return 'Spell Card' if card_type & 2 else 'Trap Card'
    if card_type & 0x800000:
        return 'Xyz Monster'
    if card_type & 0x40:
        return 'Fusion Monster'
    if card_type & 0x2000:
        return 'Synchro Monster'
    if card_type & 0x80:
        return 'Ritual Monster'
    if card_type & 0x4000000:
        return 'Link Monster'
    if card_type & 32:
        return 'Effect Monster'
    return 'Normal Monster'


def spell_kind(card_type):
    for bit, name in (
        (0x10000, 'Quick-Play'), (0x20000, 'Continuous'), (0x40000, 'Equip'),
        (0x80000, 'Field'), (0x80, 'Ritual'), (0x100000, 'Counter'),
    ):
        if card_type & bit:
            return name
    return 'Normal'


def card_record(db, card_id, set_name, rarity, date, extra_setcodes=()):
    data_row = db.execute('select * from datas where id=?', (card_id,)).fetchone()
    text_row = db.execute('select * from texts where id=?', (card_id,)).fetchone()
    if not data_row or not text_row:
        return None
    _, _ot, alias, setcode, card_type, atk, defense, level, race, attribute, _category = data_row
    setcodes = [(setcode >> shift) & 65535 for shift in (0, 16, 32, 48) if (setcode >> shift) & 65535]
    for code in extra_setcodes:
        value = int(str(code), 0)
        if value and value not in setcodes:
            setcodes.append(value)
    monster = bool(card_type & 1)
    if monster:
        race_name = RACES.get(race, 'Normal')
    else:
        race_name = spell_kind(card_type)
    strings = [value or '' for value in text_row[3:19]]
    while strings and not strings[-1]:
        strings.pop()
    sets = [{'name': set_name, 'rarity': rarity}] if set_name else []
    return {
        'id': card_id,
        'name': text_row[1],
        'desc': (text_row[2] or '').replace('\r\n', '\n'),
        'type': card_kind(card_type),
        'race': race_name,
        'attribute': ATTRIBUTES.get(attribute, ''),
        'level': level & 255,
        'atk': atk if monster else 0,
        'defense': defense if monster else 0,
        'date': date,
        'sets': sets,
        'image': f'https://arab-duelists.com/media/cards/{card_id}.jpg',
        'data': {
            'code': card_id,
            'alias': alias,
            'setcodes': setcodes,
            'type': card_type,
            'level': level & 255,
            'attribute': attribute,
            'race': str(race),
            'attack': atk if monster else 0,
            'defense': defense if monster else 0,
            'lscale': 0,
            'rscale': 0,
            'link_marker': 0,
        },
        'strings': strings,
    }


def atomic_json(path, value):
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf8', newline='\n')
    os.replace(temp, path)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--manifest', default='data/official-card-requests.json', help='JSON list of CDB card IDs to add')
    parser.add_argument('--ids', nargs='+', type=int, help='explicit card IDs; overrides IDs in the manifest')
    parser.add_argument('--set-name', help='optional display grouping, e.g. Vanquish Soul')
    parser.add_argument('--rarity', default='Common', help='default display rarity')
    parser.add_argument('--date', default='', help='default release date (YYYY-MM-DD); left blank if unknown')
    parser.add_argument('--overwrite', action='store_true', help='regenerate records already present in the manifest')
    args = parser.parse_args()
    request_path = ROOT / args.manifest
    request = json.loads(request_path.read_text(encoding='utf8')) if request_path.exists() else {}
    requested = request.get('cards', []) if isinstance(request, dict) else request
    by_id = {int(row['id']): row for row in requested}
    if args.ids:
        by_id = {card_id: by_id.get(card_id, {'id': card_id}) for card_id in args.ids}
    if not by_id:
        raise SystemExit(f'No card IDs to add; provide --ids or populate {request_path}.')
    ids = sorted(by_id)
    set_name = args.set_name if args.set_name is not None else request.get('set_name', '')
    path = ROOT / 'data/official-additions.json'
    existing = json.loads(path.read_text(encoding='utf8')) if path.exists() else []
    existing_ids = {int(card['id']) for card in existing}
    era_ids = {int(card['id']) for card in json.loads((ROOT / 'data/era-cards.json').read_text(encoding='utf8'))}
    conflicts = sorted(set(ids) & era_ids)
    if conflicts:
        raise SystemExit(f'Already in the base card pool: {conflicts}')

    database = ROOT / 'runtime/expansions/cards.cdb'
    db = sqlite3.connect(f'file:{database.as_posix()}?mode=ro', uri=True)
    try:
        new_cards = []
        missing = []
        for card_id in ids:
            if card_id in existing_ids and not args.overwrite:
                continue
            metadata = by_id[card_id]
            row = card_record(db, card_id, set_name, metadata.get('rarity', args.rarity),
                              metadata.get('date', args.date), metadata.get('setcodes', []))
            if row is None:
                missing.append(card_id)
            else:
                new_cards.append(row)
    finally:
        db.close()
    if missing:
        raise SystemExit(f'Not found in the bundled CDB (add as a custom card with its own data/script): {missing}')
    replacement_ids = {card['id'] for card in new_cards}
    combined = sorted([*(card for card in existing if card['id'] not in replacement_ids), *new_cards],
                      key=lambda card: int(card['id']))
    atomic_json(path, combined)
    print(f'Added {len(new_cards)} CDB-backed official cards to {path.relative_to(ROOT)}; total {len(combined)}.')


if __name__ == '__main__':
    main()
