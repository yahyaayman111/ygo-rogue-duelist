# Arabic mod

This branch builds a separate, Arabic-localized APK from the public
`Thronior/ygo-rogue-duelist` source (the game itself is Thronior's work; see
[ATTRIBUTION.md](../ATTRIBUTION.md)). The mod gets its own application id and
signing key, so it installs beside the original app and does not touch the
original APK or its saves.

## What the mod does

- Adds an `ar` interface language, right-to-left page layout and Arabic fonts
  (`android/web/i18n.js`, `android/web/arabic.css`).
- Imports Arabic card names, effect text and card faces from Arab-Duelists for
  the cards already in the game. Card art is overlaid only in the generated
  build; files under `assets/` are untouched.
- Adds CDB-backed official cards without putting them in the 2005 era pool:
  Vanquish Soul lives in `data/official-additions.json`, is reachable in the
  deck editor / Free Duel, and has its own `CUSTOM-VANQUISH-SOUL` booster.
- Changes the Android application ID to `com.shadowrun.game.arabic` and renames
  the app "Yu-Gi-Oh: Rogue Duelist العربية", so the mod installs beside the
  original. It is signed with this project's private key, not the upstream key.

## Files that matter

| Purpose | File |
| --- | --- |
| Language list, RTL toggle | `android/web/i18n.js` |
| Arabic UI translations | `data/i18n/ui/ar.json` |
| Curated UI terms (always win) | `data/i18n/ui/ar.overrides.json` |
| Post-translation wording fixes | `data/i18n/ui/ar.replacements.json` |
| Arabic card text | `data/i18n/cards/ar.json` |
| Arabic set/archetype names | `data/i18n/system/ar.json` |
| Downloaded Arabic card faces | `local/arabic-mod/cards/<id>.jpg` (git-ignored) |
| Import provenance | `local/arabic-mod/import-manifest.json` |
| Official cards outside the era pool | `data/official-additions.json` |
| IDs to add / corrections | `data/official-card-requests.json` |
| Custom boosters | `data/custom-packs.json`, `data/custom-pack-art.json` |
| Build overlay and card injection | `tools/build_android.py` |

`local/` and `temp/` are git-ignored. Back up `local/arabic-mod/` separately if
you move the project to another machine.

## Import Arabic text and art

Import only the cards the game already ships:

```powershell
python tools/import_arab_duelists.py --all-current --delay 0.75
```

Import or refresh specific cards, including newly added ones:

```powershell
python tools/import_arab_duelists.py --ids 29302858 92895501 --delay 1.0
```

The importer uses only public `/cards/<id>` pages and `/media/cards/<id>.jpg`
images (never the site's `/api/`). Existing translations and images are kept
unless `--overwrite` is given. When `/cards/<passcode>` answers 404, it searches
the public card search by the card's English name and uses the matching page
(the site sometimes numbers a page one above the passcode: Monster Reborn is
`83764719` there). A card the site does not list at all keeps its English art;
its name and text are filled by `tools/i18n/translate_ar_missing_cards.py`.

After an import, rebuild the language bundle (the APK build does this too):

```powershell
python tools/i18n/bootstrap_ar.py
python tools/i18n/build_bundles.py
node android/test_i18n.mjs
```

## Translate the interface and the duel options

Card names, card text and card faces come from Arab-Duelists. The interface and
the engine's option strings are translated separately:

```powershell
python tools/i18n/translate_ar.py              # UI catalog + booster names
python tools/i18n/translate_ar_card_strings.py # card option strings (c .strings)
python tools/i18n/translate_ar_missing_cards.py # cards the site has no page for
```

- `data/i18n/ui/ar.overrides.json` holds curated terms and always wins.
- `data/i18n/ui/ar.replacements.json` fixes recurring machine-translation
  mistakes (`surface of the ship` for Deck, `Lebanese pounds` for LP, and so on).
- Card and archetype names found inside a translated sentence are replaced with
  their Arabic names.
- Translations are cached under `local/i18n/`, so a rerun only asks the service
  for new strings. `--force` is not needed; delete the cache file to redo one.
- `translate_ar.py` also translates the booster names from `data/packs.json` and
  `data/custom-packs.json`, so the shop and pack screens are Arabic too.

## Add a card that is already in the bundled CDB

1. Put the passcode in `data/official-card-requests.json`:

   ```json
   {"id": 29302858, "rarity": "Rare"}
   ```

   Add `"setcodes": [406]` when the bundled CDB omits an archetype setcode
   (the two Vanquish Soul cards that need it are annotated there).
2. Generate the records:

   ```powershell
   python tools/add_official_cards.py
   ```

   Use `--overwrite` after changing a request. Use `--ids ...` for a one-off.
3. Import its Arabic text and face:

   ```powershell
   python tools/import_arab_duelists.py --ids 29302858
   ```
4. Make sure a duel script exists at
   `runtime/script/official/c<id>.lua` (or `runtime/script/custom/`). The build
   refuses to ship a Spell/Trap or Effect Monster without one.

CDB-backed cards are engine-ready: their stats, strings and scripts are injected
by `tools/build_android.py`. They are not added to `data/era-cards.json`, so they
do not change the 2005 campaign pool. They are still listed in the four
"every card" packs by `content.py`.

## Add a custom booster

The Vanquish Soul pack is the smallest example. To build another one:

1. Create the pack entry in `data/custom-packs.json` with `common`, `rare`,
   `rarities`, `size: 9`, a unique `CUSTOM-...` id, and `shop_chance`.
2. Add its cover metadata to `data/custom-pack-art.json`:
   `id`, `name`, `card` (a card id used for the cover art), `tint`, `theme`,
   and `min_cards`.
3. Run the reference/archetype completion check:

   ```powershell
   python tools/complete_custom_pack_references.py --apply
   ```

   If the pack introduces an archetype, add it to `PACK_ARCHETYPES` in that
   script and to `data/archetypes.json`.
4. Generate only that cover (Playwright with the system Chrome):

   ```powershell
   $env:PLAYWRIGHT_MODULE='C:\path\to\node_modules\playwright-core'
   node tools/generate_custom_pack_art.cjs CUSTOM-MY-PACK
   ```
5. Run the pack checks:

   ```powershell
   python tools/test_custom_packs.py
   python tools/test_expansion.py
   ```

## Add a custom card or mechanic

- Put the card record in `data/custom-cards.json` (see existing entries), its
  script in `runtime/script/custom/c<id>.lua`, and its art in
  `assets/cards/<id>.jpg` or `local/arabic-mod/cards/<id>.jpg`.
- Keep custom IDs out of the official/era ranges; the build asserts that custom,
  official and era IDs do not overlap.
- New mechanics normally live in the Lua script. If a rule must exist outside
  the duel, add it to the relevant Python module and cover it with a
  `tools/test_*.py` test, following the existing patterns.
- Add the card to a pack in `data/custom-packs.json`, then repeat the booster
  steps above. Otherwise it is only reachable through the deck editor.

## Build and install

```powershell
$env:ANDROID_APK_OUTPUT='D:\Projects\ygo-rogue-arabic\releases\YGO-Rogue-Arabic.apk'
python tools/build_android.py
```

The build:

1. regenerates `android/web/content.json`, `engine-data.json`, `scripts.json`,
   the Arabic bundle and card assets;
2. applies `local/arabic-mod/cards/*.jpg` over the copied card faces;
3. packages and signs the APK with `android/signing/private-experiment.jks`;
4. writes `releases/build.json` and the APK.

Copy the APK to the phone and install it. Because the application ID and signing
key differ from the original app, it installs as a second app. The original
app's saves are not shared; back them up before switching if you care about them.
To carry progress over, open the original app's **Settings › Saved Data** and use
its save code in the mod's same screen (or copy `profile.json` / run saves while
the original app is installed and the phone is rooted). Keep the original APK
installed until the new app is confirmed working.

## Tests used for this mod

```powershell
node android/test_i18n.mjs
python tools/test_custom_packs.py
python tools/test_expansion.py
```

`test_i18n.mjs` checks all nine language bundles (including Arabic and RTL),
the catalog, lookups and option/hover coverage. `test_custom_packs.py` checks
pack legality, completeness, archetype coverage, art and openings.
`test_expansion.py` exercises every character draft, the nine-duel campaign,
shops, curses and save recovery.

## Visual verification

`tools/capture_all.ps1` extracts `assets/web` from the built APK, serves it on
localhost and runs `tools/ar_shots_all.cjs` in Chrome. The run switches the
game to Arabic, dismisses the first-run dialogs, and captures the menu, the
release notes, the Collection, a card's details (name, Type, Attribute, stats
and effect text), Settings and character select into `temp/ar-final/`.

The reviewed screenshots are committed under `docs/screenshots/` and linked
from the README. Re-run the script after changing translations; if a screen
shows English, add the string to `data/i18n/ui/ar.overrides.json`, rebuild the
bundles and the APK, and capture again.

## Current limitations

- The interface is machine-translated (all 5,100+ catalog strings) with curated
  terms in `data/i18n/ui/ar.overrides.json`; some wording can be improved.
  Edit `data/i18n/ui/ar.json` and rebuild. The app starts in Arabic unless the
  player saved another language.
- The importer finds a page by name when `/cards/<passcode>` answers 404 (the
  site sometimes numbers a page one above the passcode). Cards with no page at
  all, and this project's custom cards, get a machine-translated name/text and
  keep their English art; `tools/i18n/translate_ar_missing_cards.py` fills them.
- Duel option strings (`c.strings`) are machine-translated by
  `tools/i18n/translate_ar_card_strings.py`; card names and effect text stay
  from Arab-Duelists.
- The build is a private, self-signed APK. It cannot update the upstream app and
  the upstream app cannot update it.
