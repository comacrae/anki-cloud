# Learning log

## Contents
- Issue 2, sub-step 1 — get the collection out of the public repo and into a scratch folder (2026-12-14)
- Issue 2, sub-step 2 — open and close, and what a second process gets (2026-12-14)
- Issue 2, sub-step 3 — next due card from a chosen deck (2026-12-14)
- Issue 2, sub-step 4 — AnkiWeb login and sync status, without syncing (2026-12-14)

## Issue 2, sub-step 1 — get the collection out of the public repo and into a scratch folder (2026-12-14)

### The problem
The repo `comacrae/anki-cloud` is public, and commit `0350c7f` (pushed to `origin/feat/issue-2`) contains your collection twice. Issue 1 says "The collection and the AnkiWeb key never enter git"; issue 2 says "Copy `collection.anki2` from your Mac into a scratch folder **outside this repo**. Never open the live collection."

| Job | Where it lives now |
|---|---|
| Ignore rules | `.gitignore` has `*.anki21`, `*.anki21b`, `*.anki2-wal/-shm/-journal`, `*.apkg`, `*.colpkg`, but no `*.anki2` |
| Scratch copy | `anki-files/collection.anki2`, inside the repo, tracked |
| Backup | `backups/collection.anki2`, inside the repo, tracked |
| Card exports | `anki-files/cards.json`, `id_map.json`, `README.md`, untracked, not ignored |
| Recon script | `anki-files/scratch.py:3` opens the relative path `"anki-files/collection.anki2"` |

What breaks: anyone can download your cards (the export README lists 30 "Protectly Codebase" cards); `git add .` would publish the exports too; opening the tracked collection modifies a tracked file; a backup inside the repo disappears with the repo.

### Where we're trying to end up
```
~/Library/Application Support/Anki2/User 1/collection.anki2   live, never opened by your code
~/anki-scratch/collection.anki2                                you experiment on this
~/anki-backups/<dated file>                                    never touched
~/projects/anki-cloud/                                         code only
origin: no branch contains a collection
```

### The steps
1. **Limit the exposure now.** Make the repo private, or accept that it stays public while you clean up.
2. **Move the files out.** Decide the scratch and backup folders. Move (not delete) both collections and the exports.
3. **Fix `.gitignore`.** One pattern is missing. Which extension does your live collection have?
4. **Get the commit off GitHub.** A new commit that removes a file leaves it in history. Choose how to drop `0350c7f` without force-pushing.

### Per-file guide
Build order:
```
1. GitHub visibility
2. collection + exports  -> outside the repo
3. .gitignore
4. branch history        🛑 check
```

#### `.gitignore`
- Job: stop git from offering to add a collection.
- Where it runs: read by git on every `status`/`add`.
- Contract:

| Path | Result |
|---|---|
| any `collection.anki2`, any folder | ignored |
| `.learning/` | ignored |
| `anki-files/scratch.py` | still trackable |

- Building blocks (toy): `*.log` matches in every folder; `secrets/` ignores a folder.
- Traps: ignore rules do nothing for files already tracked; `*.anki2-wal` does not match `x.anki2`.

#### Branch history
- `0350c7f` (parent `1b0729d` = `main`) also changes `.gitignore`, `.vscode/settings.json` and `scratch.py`, which you may want to keep.
- Building blocks (toy): `git switch -c new-name main` starts a branch from main; `git checkout old-branch -- path/to/file` copies one file from another branch; `git push origin --delete old-name` removes a remote branch (ask yourself first whether you're sure).
- Traps: `git rm` plus a commit keeps the file in history; switching branches can remove tracked files from disk, so move the collections out first; GitHub may still serve the old commit by its SHA until GitHub Support purges it.

🛑 Checkpoint:
```
git check-ignore -v anki-files/collection.anki2
git log --remotes --oneline -- '*.anki2'
```
| Expect | If not |
|---|---|
| first prints a `.gitignore` line | the `*.anki2` pattern is missing |
| second prints nothing | a remote branch still holds the commit |

**Why question:** why does adding a file to `.gitignore` not protect a file you already committed?

### Notes
Decided 2026-12-14: the repo stays public and the collection stays tracked for now. Sub-step 1 is skipped, and `anki-files/collection.anki2` is the scratch copy.

## Issue 2, sub-step 2 — open and close, and what a second process gets (2026-12-14)

### The problem
The server will open the collection once and keep it open. Issue 2 asks: "How a collection is opened and closed. Confirm it stays open for the life of the process, and that only one process may hold it." The adapter (issue 3) needs "A second open fails clearly. Close is the only release."

| Job | Where it lives now |
|---|---|
| Open | `anki-files/scratch.py:3` |
| Close, even on error | `anki-files/scratch.py:7-8` (`finally`), already correct |
| Stays open | not shown: the script exits at once |
| Second opener | not tried |

### Where we're trying to end up
Notes you can paste on the issue:
```
open:           how you open it
close:          how you close it, and what a call after close does
stays open:     yes/no, how you checked
second process: exception type and message
after close:    can the other process open it now?
```

### The steps
1. Hold the collection open in one terminal. Decide how to make the script wait.
2. Try to open the same file from a second terminal and record the exception.
3. Release the first, then try the second again.
4. Call something on a closed collection and record what happens.

### Guide: `anki-files/scratch.py`
- Job: throwaway experiment. Run from the repo root (the path is relative).
- Contract:

| Situation | Output |
|---|---|
| nobody else holds it | opens, waits for you |
| someone else holds it | prints exception type and message |

- Building blocks (toy): `input("waiting...")` pauses until Enter; `except Exception as e: print(type(e).__name__, e)`.
- Traps: the open call is what may fail, so it has to be inside the `try` you catch from; if it fails, `col` was never assigned, so a `finally` that calls `col.close()` raises a second error.
- Check: `uv run python anki-files/scratch.py` in two terminals.
- **Why question:** why does "one process only" force the voice session to live in the server's memory rather than in a second worker?

### Notes
Decided 2026-12-14: single user, so no conflict-handling code. The `anki` library enforces the one-holder rule itself. One user can still have two processes (an old server not yet stopped, a shell opened while the server runs); those fail at open. Phone versus server edits are a sync matter, handled in issue 4.

## Issue 2, sub-step 3 — next due card from a chosen deck (2026-12-14)

**Revised:** rewritten after the hard clean. "Default" is empty now, so the test deck is `Docker::Networking`. Switched from `get_queued_cards` to `select` + `getCard`, the calls the Notion brief and issue 3 use, and the question is read from the Voice Card `Question` field.

### The problem
`start_session(deck, limit)` must serve cards from the deck you name. Issue 2 asks: "How the v3 scheduler returns the next due card from a **chosen deck**." The scheduler (the part of Anki that decides what is due) takes no deck argument: it serves the *current* deck.

| Job | Where it lives now |
|---|---|
| List decks | `anki-files/scratch.py:5-6`, works |
| Name to id | `anki-files/scratch.py:7`, uses `"Default"`, which is empty |
| Choose the deck | `anki-files/scratch.py:8`, `select()` called, but its return value is printed |
| Next card | missing |
| Read the question | missing |

What misleads now: line 9 prints `None` because `select()` changes state and returns nothing; `"Default"` has 0 cards, so even correct code shows nothing; an unknown name gives `None`, and `select(None)` fails.

### Where we're trying to end up
```
deck: Docker::Networking  id: 1797276210899     <- id_for_name
due: new 15, learning 0, review 0               <- col.sched.counts() (15 = new-per-day limit, not the deck's 24)
card 1797264857618                              <- col.sched.getCard()
Q: An image and a container, what is the relationship, and which of the two holds mutable state? <- note["Question"]
hint: Topic: Networking. It starts with: The image is...                                           <- note["Hint"]

deck: Default -> nothing due
deck: No Such Deck -> no deck by that name
```

### Worked trace
| Step | Docker::Networking | Default | No Such Deck |
|---|---|---|---|
| `id_for_name` | 1797276210899 | 1 | `None` -> stop |
| `select` | returns `None`, current deck changes | same | skipped |
| `counts()` | (15, 0, 0) | (0, 0, 0) | |
| `getCard()` | Card 1797264857618 | `None` -> stop | |
| `getCard()` again | 1797264857618 (same) | | |

### Steps
1. Decide what an unknown name does, and check before `select`.
2. Select the deck, then read its effect through `counts()`.
3. Ask for the next card; handle `None`.
4. Read `Question` and `Hint` from the card's note.
5. Ask again and compare ids.

### Library behaviour
| Call | Behaviour |
|---|---|
| `col.decks.id_for_name(name)` | id, or `None`; nested names use `::`; type `&` plainly |
| `col.decks.select(did)` | makes the deck current (deck plus its subdecks); returns `None`; saved in the collection |
| `col.sched.counts()` | tuple (new, learning, review) for the current deck, capped by daily limits |
| `col.sched.getCard()` | next card or `None`; does not consume it |
| `card.note()` | the note; `note["Question"]` reads a field by name; a wrong field name raises `KeyError` |

### Guide: `anki-files/scratch.py`
- Contract:

| Input | Output |
|---|---|
| deck with due cards | id, counts, card id, question, hint |
| deck with nothing due | "nothing due" |
| unknown name | "no deck by that name", no traceback |

- Building blocks (toy): `for size in ["S", "M"]:`; `if found is None: continue`; `new, used = stock.counts()`; `row = order.item(); row["sku"]`.
- Traps: printing what `select` returns; `select(None)`; `getCard()` returning `None`; the scratch copy is changed by `select` (fine); field names are case-sensitive.
- Check: `uv run python anki-files/scratch.py` from the repo root.
- **Why question:** why is it the same card both times?

### Notes
Explain-back (Dec 14): `getCard()` only reads the top of the queue; `answerCard` reschedules the card, so it stops being due (an "Again" card can come back within minutes). `getCard()` takes no deck at all: `select()` stores the current deck inside the collection and every scheduler call reads it. That is shared state, so a mid-session `select()` on another deck would silently switch the session's cards. Adapter rule: `next_card` re-selects the session's deck id before every `getCard()`, and `list_decks` uses `col.sched.deck_due_tree()`, which returns counts for every deck without selecting anything. Restoring the previous selection after counting also works, but relies on every caller remembering.

Grill decisions (Dec 14) are recorded on issues #2, #3, #4, #5, #8, #9 and in the Notion brief under "Decisions from the Dec 14 grill".

## Issue 2, sub-step 4 — AnkiWeb login and sync status, without syncing (2026-12-14)

### The problem
Issue 2 asks: "How AnkiWeb login works: it returns an auth key. The password is not what later gets stored. Also note what a 'full sync' request looks like." Issue 4 builds sync on these calls, and issue 7 stores the key in SSM. This sub-step only logs in and asks for status. It must not sync: the scratch copy has the same identity as your Mac collection, and it now holds a grade made by `scratch.py`. A real sync would push that grade to AnkiWeb and your phone.

### Where we're trying to end up
```
AnkiWeb username: you@example.com
Password: (typed, not echoed)
logged in: hkey is 40 characters        <- auth.hkey, never printed in full
endpoint: <empty or a URL>              <- auth.endpoint
sync status: 1 (NORMAL_SYNC)            <- col.sync_status(auth).required: 0 none, 1 normal, 2 full
```

### Steps
1. Read the username and password without putting them in the file or shell history.
2. Log in and keep only the returned auth object.
3. Prove you have a key without printing it.
4. Ask AnkiWeb for status and translate the number.
5. Optional: save the key to `.env` (gitignored) as `ANKIWEB_HKEY` for issue 4.

### Library behaviour
| Call | Behaviour |
|---|---|
| `col.sync_login(username, password, endpoint=None)` | returns `SyncAuth` (`.hkey`, `.endpoint`); `None` endpoint means AnkiWeb; wrong password raises |
| `col.sync_status(auth)` | asks AnkiWeb what kind of sync is needed; `.required` is 0 no changes, 1 normal, 2 full; does not transfer data |
| `col.sync_collection(auth, sync_media=False)` | a real sync. Do not call in this issue |
| `col.full_upload_or_download(auth=..., server_usn=None, upload=False)` | the full-sync request; `upload=False` downloads. Issue 4 only |
| `getpass.getpass("Password: ")` | reads input without echoing |

### Guide: `anki-files/login_probe.py` (new file)
- Contract:

| Situation | Output |
|---|---|
| right password | key length, endpoint, status number and its meaning |
| wrong password | one-line error, no traceback |

- Building blocks (toy): `pin = getpass.getpass("PIN: ")`; `print(len(token))`; `except Exception as e: print("login failed:", e)`; `{0: "zero", 1: "one"}[n]`.
- Traps: calling `sync_collection`; printing the hkey; hard-coding the password; committing `.env`.
- Check: `uv run python anki-files/login_probe.py` from the repo root; then `git status` shows no `.env`.
- **Why question:** why store the hkey rather than the password, if either one lets the server sync?
