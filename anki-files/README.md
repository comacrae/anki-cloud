# Voice-study card set (cleaned from Colin's Anki exports)

Generated 2026-12-14 from `All Decks.apkg` and `collection-2026-12-14@10-52-46.colpkg` (originals untouched).
**2619 cards** in 5 top-level decks, built from 2,623 original Anki notes.

## Files
| File | What it is |
|---|---|
| `cards.json` | The card store. Array of card objects (schema below). Load this into the MCP. |
| `cards.csv` | Flat mirror (lists joined with " | "). No written/full-answer columns. |
| `decks.json` | Deck > subdeck > topic tree with counts, review-flag counts, and collection split. |
| `id_map.json` | `new_to_source` (card id to Anki note ids), `source_to_new` (note id to card ids), `removed_source_notes`. |
| `flagged.md` | Cards that need Colin's review, grouped by reason. |
| `voice_cleaned.apkg` | Re-importable Anki deck of the cleaned cards (genanki). All cards import as NEW (no review history, no suspension; see tags below). |
| `pipeline/` | The Python scripts that produced all of this (re-runnable). |

## Card schema (cards.json)
Required fields:
- `id` string, stable within this export, e.g. `c01743`.
- `deck`, `subdeck`, `topic` (nullable), `deck_path` ("Deck / Subdeck / Topic").
- `tags` string[] (original Anki tags minus the structural trimmed tags).
- `question` string: the **spoken** question. Symbols already spelled out ("2 to the power of 30", "O of N", "dash dash volumes", "docker compose up").
- `answer` string: concise spoken answer, at most about 3 sentences (ordered lists are read as "First, ... Second, ...").
- `key_points` string[]: the distinct facts in the answer, for grading partial answers (one per sentence / list item).
- `alt_answers` string[]: alternate acceptable forms. Mostly empty: only filled from "also called / aka" text and short parenthetical variants, never invented.
- `hint` string: topic plus how the answer starts (and how many parts it has for lists).
- `difficulty_signal` object: `label` (new | learning | young | mature | weak), `score` 0..1 (higher = weaker; unreviewed cards are 0.5), `reps`, `lapses`, `interval_days`, `ease_percent`, `again_count`, `hard_count`, `avg_seconds`, `last_rating`. Only 26 of the original cards had any review history, so almost everything is "new".
- `source_note_ids` string[]: original Anki note ids (more than one when duplicates were merged).
- `flags` array of `{code, severity: "review" | "info", message}`.

Extra fields:
- `needs_review` bool: true if any flag has severity "review".
- `answer_full`: the complete spoken answer (use for "tell me more" and for grading; `answer` can be a truncated version of it).
- `question_written`, `answer_written`: the cleaned plain-text originals (no HTML, symbols and code intact) for on-screen display.
- `collection`: `main` | `trimmed` | `cut` (see "Anki status" below). `anki_suspended` bool. `anki_origin_deck` original Anki deck path.

## How this maps to an MCP
Suggested tools:
- `list_decks()` returns `decks.json` (deck, subdeck, topic, counts).
- `get_next_card(deck_path?, tags?, collection?, include_flagged=false, strategy="weak_first"|"random"|"sequential")` returns `{id, question, hint}` only (never the answer). Suggested default: skip `collection="cut"` and skip `needs_review` cards. Order unreviewed cards randomly and weak ones (`difficulty_signal.score`) first.
- `get_hint(id)` returns `hint`; `reveal_answer(id)` returns `answer` (and `answer_full` on request).
- `grade_answer(id, user_answer)` returns the card's `answer`, `key_points` and `alt_answers` so the assistant (the LLM) judges coverage out loud (e.g. "you got 2 of 3 points"), and then records a rating (again/hard/good/easy) as your own spaced-repetition state in the MCP's store. The Anki review history is only a seed.
- `flag_card(id, note)` appends a flag. Keep your own review log keyed by card `id`; use `id_map.json` to get back to Anki note ids.

## Anki status (important context)
In the exports, 2252 of 2619 cards are **suspended** and only 367 are active (all non-suspended ones are Docker Terms, ByteByteGo and a few Default / Docker Curriculum / Protectly cards).
The `collection` field preserves where each card came from:
- `main`: ordinary decks (737 cards).
- `trimmed`: from the `Trimmed::*` decks (339 cards; tagged `trimmed`). These are separate notes, not copies of cards elsewhere.
- `cut`: from `Docker Terms (cut)` (1543 cards; the samples I checked were Docker command and flag reference lookups; tagged `docker-trimmed`).
I did NOT drop any of these. Whether you want the "cut" Docker cards in rotation is your call; I'd default the MCP to exclude them.
In `voice_cleaned.apkg` the same information is carried as tags `src::main|trimmed|cut` and `needs-review`.

## Cleanup decisions
- **Sources:** both exports contain the same 2,623 notes with identical text and decks. The `.colpkg` is the newer one (3 more review log entries, and it has the real note types and tags), so I used it as the base and the `.apkg` only to confirm. Both are zstd-compressed `collection.anki21b` files. There were no media files.
- **Cleaning:** HTML stripped (`<br>`, `<li>`, `<div>` become line breaks); entities decoded; code spans converted to speakable text (`--flag` = "dash dash flag", `compose.yaml` = "compose dot yaml", `/` = "slash"). There are no cloze, image-occlusion, image or audio notes in this collection (every note is Basic front/back), so there was nothing to convert there. No empty or broken notes were found.
- **Spoken symbols:** arrows ("leads to"), approximately, greater/less than or equal, percent, mod, powers ("2 to the power of 30", "N squared"), Big O ("O of N"), time and size units spelled out, e.g. / i.e. / vs. / etc. expanded, dashes become commas.
- **Merging:** 22 duplicates absorbed. The rule is the same normalised question ("docker compose up" vs "docker-compose up", "bridge network driver in Docker" vs "bridge network driver", etc.). Where the two answers said different things, I combined both answers and flagged it (`merged_variant_answers`) for review. Where the answers were equivalent it is `merged_duplicate`.
- **Splitting:** 20 overloaded two-part questions were hand-rewritten into 38 cards (18 net new) using only the original card wording. Two had a question half the answer never addressed; I kept only the answerable half and flagged it (`question_part_unanswered`). Another 241 cards ask two tightly linked things ("what does X do, and what does it cost?"); I left these as single cards and marked them `compound_question` (info) because key_points cover both halves.
- **Deck hierarchy:** 119 original Anki decks (including 48 `Trimmed::*` decks and per-chapter sub-decks) became the 5 decks below. Chapter numbers are dropped; chapter/case-study names become `topic`. Docker Terms, Docker Terms (cut) and Docker Curriculum were merged into one Docker deck using the original `docker::*` tags (Curriculum cards were assigned by chapter plus keywords).
- **Not rewritten:** I did not paraphrase answer content. The `answer` is the original answer, cleaned, spoken-ified and trimmed to about 3 sentences, because I can't verify facts beyond what's on the card. Hints are rule-generated, not hand-written.
- **Flags raised:** code_heavy (long commands or snippets), merged_variant_answers, auto_split, question_part_unanswered (all severity review, listed in `flagged.md`); compound_question, code_long_command, unspoken_symbols, contains_url, weak_in_anki, merged_duplicate, long_list (info only).

## Final deck structure
- **System Design** (627)
  - Back-of-the-Envelope Estimation (56) — 9 topics
  - Designing Data-Intensive Applications (333) — 13 topics
  - Scaling From Zero to Millions (141) — 21 topics
  - System Design Interview Vol 2 Case Studies (97) — 13 topics
- **Data Structures & Algorithms** (142)
  - Common-Sense DSA (142) — 14 topics
- **Backend Engineering** (12)
  - Integrations, Webhooks & AWS Messaging (12)
- **Docker** (1808)
  - CLI, Tooling & CI/CD (290)
  - Compose (119)
  - Containers (136)
  - Core Concepts (87)
  - Dockerfile & Builds (157)
  - Images & Registries (169)
  - Networking (155)
  - Orchestration (230)
  - Security (203)
  - Storage (102)
  - Swarm (160)
- **Protectly Codebase** (30)
  - Backend (7)
  - Cart Widget (23)
