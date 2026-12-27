---
name: "memento-flashcards"
description: "Create and review spaced-repetition flashcards from explicitly selected educational material in a user-authorized deck or local file. Use for card design, review scheduling, import/export and learner-directed practice; never treat general memory requests as deck mutations."
license: "MIT"
compatibility: "Open Agent Skills format for Codex, Claude Code, Gemini CLI, Cursor, OpenCode, GitHub Copilot, and compatible hosts. Runtime tools are listed in Prerequisites."
metadata:
  author: "Broville"
  version: "2.0.1"
  platforms: "[\"linux\"]"
  triggers: "[\"User requests flashcards, a deck or spaced repetition study\",\"User explicitly asks to add, review, rate, import or export cards in an identified deck\",\"User requests study questions from supplied course notes or permitted source material\"]"
  inputs: "[{\"name\":\"study_scope\",\"description\":\"Explicit study source, learner goal and authorized deck\",\"required\":true}]"
  outputs: "[{\"name\":\"study_deck\",\"description\":\"Source-grounded flashcards and approved review/export state\"}]"
  tags: "[\"flashcards\",\"study\",\"spaced-repetition\"]"
  related-skills: "[\"concise-planning\",\"verification-before-completion\"]"
---

# Memento Flashcards

## Description

Build and maintain small study decks with clear questions, concise answers, source references and spaced retrieval. Prefer an existing authorized deck/flashcard app. This skill supplies a portable deck contract and review method; no bundled CLI or installed mutable card database is present.

## Prerequisites

- Explicit study goal, selected source material, chosen deck/location and allowed write actions. Use only authorized notes and permitted transcripts; don't fetch a protected recording or invent missing content.
- Local project-owned data store or existing approved study app, never the installed skill directory.

## Steps

1. Read selected material; extract distinct concepts as questions requiring recall rather than recognition. Write one concept per card; concise correct answer, source locator and optional hint. Verify answer key against source.
2. If saving is requested, load the exact authorized deck, preserve IDs and existing progress. Use explicit unique IDs and a simple portable CSV/JSON shape: id, collection, question, answer, source, due_at, last_reviewed_at, review_state. Do not mutate or overwrite a different deck.
3. For study, show due cards in small batches; collect the learner's actual rating. Use the deck app's existing scheduling algorithm where available. Otherwise agree an explicit simple policy (e.g. new/incorrect sooner, successful recalls at progressively longer intervals), record review time and chosen interval. Never invent ratings or reset progress.
4. For import/export, validate field shape, encoding, duplicate IDs and expected count; show a preview before any destructive replacement. Save to a new file or merge approved changes by stable ID.
5. If a video lesson source is explicitly requested, use permitted supplied text or allowed caption access; questions require source evidence and learner review. No transcript access means report the limitation, not reconstruct.

## Pitfalls

- Never confuse a general “remember this” request with study-deck enrollment.
- Avoid multi-fact cards, ambiguous answers, hidden answer hints and unsupported invented scheduling scores.
- Do not store student identity or sensitive study records in public artifacts.
- Deletion, replacing a deck, resetting history or syncing externally require explicit scope.

## Verification

Use a disposable three-card fixture: two distinct cards and one duplicate. Verify duplicate handling, due-date filtering using an explicit test clock, review state changes only for rated card, CSV/JSON round trip and existing deck untouched. For actual app delivery verify persisted IDs/count and read back new state.

## Cross-References

`retrieval-practice-generator`, `spaced-practice-scheduler`, `quiz-generator`, `youtube-transcript`.
