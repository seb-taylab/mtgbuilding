# Game night

A small app for the phone: which deck can I play tonight, which card has to move from another deck, did the order arrive, and who won.

Plain pages in `public`, one server in `lib`, no build step. Vercel serves it, Neon (Postgres, Singapore) holds the box, the sleeved decks and the games.

- **One person, one password.** Nothing is shown before signing in. The set-up link works once. Forgot the password: put a new `SETUP_TOKEN` in Vercel and open the link again. The data stays, every phone is signed out.
- **Undo** takes back the last change. It refuses when the same thing changed again since.
- **No signal:** a game waits on the phone and is sent later. A save sent twice counts once.
- **What is right where:** the app is right about cards in hand and games. The repo is right about the lists and the simulator's numbers.

## Decks into the app

    python tools/app_data.py

writes `lib/decks.json` from `decks/` and `results/baseline_numbers.json`, and stops when a list is not legal. Deploy after that.

## Games and cards back into the repo

Games > Files and sign out: download both files, then

    python tools/app_import.py <folder> --write
    python tools/calibrate.py

A card that is on order in the repo and not in the app is listed and stays on order. Cancelled those orders in the app? Add `--orders-app`.

## Try it here

    npm install
    npm run dev        # a throwaway Postgres; open the link it prints
    npm test
    PLAYWRIGHT=<folder> node tests/browser-check.js

## Going online

Settings in Vercel: `DATABASE_URL` (added by connecting Neon) and `SETUP_TOKEN` (at least 16 characters). Root folder: `web`. Until a password is chosen, the first page asks for the set-up word. To choose a new password later, save a new word, deploy, and open `https://<address>/#setup=<SETUP_TOKEN>`.

Card pictures come from Scryfall and belong to Wizards of the Coast and the named artists. This is an unofficial fan project.
