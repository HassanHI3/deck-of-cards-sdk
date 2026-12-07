# Prompts and decisions

I used Claude (Anthropic) while building the Deck of Cards SDK and game. I wrote and edited parts of the code myself, shared drafts with Claude when I needed to fix or adjust them, and used it to draft parts of the code, tests and documentation. I made the implementation decisions and verified the behaviour with local tests, live API checks and GitHub Actions.

The prompts are rephrased for clarity. The troubleshooting entries describe the issues I investigated and how I resolved them.

## 1. Define the scope

> Review the Arqiva technical challenge. Identify the SDK and game requirements and map them to the Deck of Cards API endpoints.

I kept API communication in the SDK and game rules in the application. That lets the game call operations such as drawing a card without handling URLs or HTTP responses itself.

## 2. Use Python

> Build the SDK and game in Python. Keep the implementation synchronous and use plain functions and dataclasses.

I chose Python because I use it for DevOps automation. A synchronous flow also makes it easy to trace one draw and discard at a time.

## 3. Build and verify the SDK

> Check the live API’s behaviour for pile ordering, unknown deck IDs, empty draws and attempts to add undrawn cards. Build the client around those responses, with request timeouts and clear exceptions. Add a smoke-check script that runs against the live API.

The API returns pile cards in insertion order, so I treated the last card added as the top. An unknown deck ID returned HTTP 404. When asked to add an undrawn card, the API reported success and left the pile unchanged. The engine checks the count returned after each discard against its own count so it can flag this kind of mismatch.

### Troubleshooting — Drawing from an empty deck

The API returned HTTP 200 with `"success": false` when asked to draw from an empty deck. I made the SDK check the response body as well as the HTTP status and raise `NotEnoughCardsError` when the API reports that there aren’t enough cards. I verified that behaviour against the live API with `scripts/sdk_smoke_check.py`.

## 4. Make game rules easy to change

> Put the game rules in `game/rules.py`. Make it possible to add another rank that starts a new pile by updating the rules and the relevant tests.

I used an ordered list of `Rule(name, when, action)` entries. The engine calls `decide(card, self.rules)` and applies the action from the first matching rule. A Queen rule can return the same action as the King rule, which the engine already knows how to carry out.

## 5. Build the game

> Build the game on top of the SDK. Draw and discard one card at a time. A King starts a new pile unless it’s the first card, in which case it goes into pile 1. Log each move as JSON with a game ID and step number. At the end, report each pile’s top card, bottom card and count, then compare the API’s counts with the engine’s counts.

I used JSON Lines so each event has its own record. I represented face-down discards with `"face_down": true` in the game log. The API still holds the card identities, which the final report reads to show the top and bottom cards. The report compares the API’s pile sizes with the engine’s counts and flags any difference.

### Edge case — A King is drawn first

The first card always goes into pile 1, which avoids an empty opening pile. A King drawn later starts a new pile and becomes its bottom card.

## 6. Test the game and SDK

> Write deterministic tests for the rules and game engine using an in-memory client with a fixed card order. Mock HTTP responses for the SDK tests. Cover a King as the first card, a King later in the deck and an empty-deck response. Include the command to run the tests locally.

I used a fixed card order to make the game scenarios reproducible, and mocked HTTP responses to test how the SDK handles API results and errors. Both sets of tests run offline with `python -m pytest -q`.

## 7. Set up and verify CI

> Configure GitHub Actions to run the offline tests across Python 3.10, 3.12 and 3.14. Run the live API checks on a schedule and allow manual runs. Upload the game log as a workflow artifact.

I put the offline tests and live API checks in separate jobs within the same workflow. Pushes to `main` and pull requests run the offline tests. The live job runs on a schedule or when triggered manually, so a third-party API outage won’t block the push checks.

### Troubleshooting — The live smoke test was skipped

> Check the workflow triggers. Explain why the live smoke test was skipped on push and show how to verify it with a manual run.

I checked the triggers and ran the workflow manually. The uploaded game log showed 52 cards across five piles with no warnings.

### Troubleshooting — GitHub Actions runtime warning

GitHub Actions reported a Node 20 deprecation warning. I updated the affected action versions.

## 8. Package the game with Docker

> Create a Dockerfile based on `python:3.12-slim`. Install dependencies before copying the application code so Docker can reuse the dependency layer. Run the game as a non-root user. Add a CI build check and document the commands to run the container locally, persist its logs and verify the runtime user.

I ran the game in Docker, mounted `logs/` to retain the output and verified that the process ran as `appuser`.