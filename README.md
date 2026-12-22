# Quiet Words

A calm word puzzle for iPad. Swipe or tap letters to fill in a small crossword. No ads, no outside links, no timer, free hints.

## Files

| File | What it is |
| --- | --- |
| `index.src.html` | The whole game: layout, play, sound and scenery. Edit this one. |
| `levels.json` | The 1,000 puzzles, one per line: `letters;answers with position and direction;extra words accepted`. |
| `build.py` | Puts the puzzles into the page and writes `dist/`. |
| `dist/` | The finished site. This is the only folder that is hosted. |
| `make_levels.py` | Generates `levels.json`, including the list of words never used as answers. |
| `icon.html` | Drawing for the Home Screen icon. The tests turn it into `dist/icon.png`. |
| `test.js` | Plays the game in a browser at iPad sizes. |

## Change something

1. Edit `index.src.html`.
2. Run `npm run build` (needs Python 3).
3. To test: `npm install`, `npx playwright install chromium`, then `npm test`.
4. Commit, including `dist/`.

## Take care with

- **Saved progress** lives on the iPad under the key `quiet-words-v1`, tied to the web address. Renaming the key or moving the site loses the player's place.
- **Puzzle order**: progress is stored as a puzzle number. Rerunning `make_levels.py` replaces the puzzles, so a half-finished one would change.

## Making new puzzles

`python3 -I make_levels.py <wordlist-english folder> <folder with wordfreq installed> levels.json`

Word lists come from the npm package `wordlist-english` (based on SCOWL). Word familiarity comes from the Python package `wordfreq`.
