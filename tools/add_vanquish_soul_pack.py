"""Build the small Vanquish Soul booster from data/official-card-requests.json."""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK_ID = 'CUSTOM-VANQUISH-SOUL'
PACK_NAME = 'Vanquish Soul'
PACK_ART_ID = 29302858


def read(path, default):
    return json.loads(path.read_text(encoding='utf8')) if path.exists() else default


def write(path, data):
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf8', newline='\n')
    os.replace(temp, path)


def build():
    request = read(ROOT / 'data/official-card-requests.json', {})
    rows = request.get('cards', [])
    if not rows:
        raise SystemExit('No official card IDs are listed in data/official-card-requests.json.')
    common = sorted(int(row['id']) for row in rows if row.get('rarity', 'Common') != 'Rare')
    rare = sorted(int(row['id']) for row in rows if row.get('rarity', 'Common') == 'Rare')
    if len(common) + len(rare) < 9:
        raise SystemExit('A booster needs at least 9 distinct cards.')
    rarities = {str(row['id']): [row.get('rarity', 'Common')] for row in rows}

    pack_path = ROOT / 'data/custom-packs.json'
    packs = read(pack_path, [])
    pack = next((p for p in packs if p['id'] == PACK_ID), None)
    if pack is None:
        pack = {
            'id': PACK_ID,
            'name': PACK_NAME,
            'region': 'CUSTOM',
            'code': 'VANQUISH-SOUL',
            'image': '',
            'common': [],
            'rare': [],
            'rare_display': [],
            'size': 9,
            'rarities': {},
            'rarity_source': 'Private Arabic mod pack',
            'shop_chance': 0.12,
        }
        packs.append(pack)
    pack['common'] = common
    pack['rare'] = rare
    pack['rare_display'] = list(rare)
    pack['rarities'] = rarities
    pack['size'] = 9
    write(pack_path, sorted(packs, key=lambda p: p['id']))

    art_path = ROOT / 'data/custom-pack-art.json'
    art = read(art_path, {'layout': 'Custom pack template', 'packs': []})
    row = next((p for p in art['packs'] if p['id'] == PACK_ID), None)
    details = {
        'id': PACK_ID,
        'name': PACK_NAME,
        'card': PACK_ART_ID,
        'boss': 'Vanquish Soul Razen',
        'tint': '#df5637',
        'theme': 'Fire, Earth, and Dark combat specialists',
        'min_cards': len(common) + len(rare),
    }
    if row is None:
        art['packs'].append(details)
    else:
        row.update(details)
    write(art_path, art)
    print(f'{PACK_ID}: {len(common)} commons, {len(rare)} rares; run tools/complete_custom_pack_references.py --apply next.')


if __name__ == '__main__':
    build()
