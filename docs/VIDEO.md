# Walkthrough video: script (about 4 minutes)

The guide asks for "a video demonstration showing the pipeline operating end-to-end". The screen shows real
artefacts; nothing is mocked. Record at 1080p. A screen recorder (Xbox Game Bar: Win+Alt+R, or OBS) is enough.
Upload the video to YouTube as unlisted, or to Google Drive with link sharing on, and put the link on deck
slide 10.

Open these tabs before recording:
1. The GitHub repository, branch `main`, showing the README.
2. Actions → Task factory → the second click `generate` run, run 13 (expanded log).
3. `output/tasks/click-opt-in-abbreviated-group-commands/instruction.md` on GitHub (short, clear ticket).
4. The same task's `CARD.md`.
5. The same task's `validation/harbor.json`.
6. `GALLERY.md`.
7. The deck (for the closing slide).

| Time | Screen | Say |
|---|---|---|
| 0:00–0:20 | README top | "This is NEXKRIT's Coding Task Factory for Track 1. It reads a real repository, pallets/click at release 8.5.1, and produces feature-development tasks in the Harbor format, each validated before it ships." |
| 0:20–0:50 | Deck slide 5 (process flow) | "Separate model roles propose a feature, write the ticket, build a reference solution, and write tests from the ticket alone. The test writer never sees the reference. Every check runs in Docker with the network off." |
| 0:50–1:40 | Actions run log: scroll through one candidate | "Here is a real run on GitHub's servers. The environment is built and the baseline recorded. Then one candidate: proposed, implemented, tested. The three-state check runs per test: the baseline passes, the reference passes, and with the feature removed the new tests fail. Then the wrong-version grid: the tests must catch at least 80% of deliberately wrong implementations, including ones written by a model that read the tests." Point at the ACCEPTED and REJECTED lines. |
| 1:40–2:20 | instruction.md | "This is what a coding agent sees: a ticket with numbered requirements and an interface section. Nothing else." Scroll once. |
| 2:20–2:55 | CARD.md | "Each task carries its evidence: how many tests fail without the feature, how many existing tests keep passing, which wrong versions were caught, the cost, and zero manual edits." |
| 2:55–3:25 | harbor.json, then the Harbor step of the Actions log | "The organisers' own check, with Harbor 0.25: the nop agent leaves the repository untouched and scores 0.0; the oracle applies the reference and scores 1.0. Both ran automatically for every task." |
| 3:25–3:45 | GALLERY.md, then a `review/panel.md` | "The gallery lists every task and the rejected candidates with their reasons. A reviewer panel on a second model family, Gemini, writes an advisory brief for each task." |
| 3:45–4:00 | Deck slide 10 | "Everything is in the public repository: the code, the tasks, the evidence and the technical explanation in SUBMISSION.md. Thank you." |

Tips:
- Zoom the browser to 125% so code is readable.
- If a step runs long, cut it in the editor. Don't speed up the narration.
- Say the numbers that are on screen. Don't quote numbers from memory.
