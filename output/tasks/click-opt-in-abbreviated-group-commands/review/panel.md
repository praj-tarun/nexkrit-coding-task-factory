# Reviewer panel brief: click-opt-in-abbreviated-group-commands

**Reviewed:** 2026-12-05, by four reviewer personas (`.claude/agents/`) running on `gemini-3.8-flash`, a different model family from the generator. Model cost $0.134. Advisory only: the owner decides. Nothing in the package was changed by the panel.

| Reviewer | Verdict |
|---|---|
| Product owner | no concerns |
| Test engineer | minor concerns |
| Repository maintainer | cannot judge |
| Benchmark auditor | no concerns |

## Product owner: no concerns

No findings.

*Not checked:* task.toml, tests/ and solution/ diffs, and test execution were not checked per instructions.

## Test engineer: minor concerns

1. **The test suite failed to catch targeted wrong-version mutant targeted-01, where a token surrounded by tabs resolves as an abbreviation instead of remaining untrimmed.** (observed) Where: validation/evidence.json: survivor targeted-01. Why: An implementation that trims tabs or whitespace during token matching can pass the test suite despite violating Requirement 3. Fix: Directly test Group.resolve_command or runner.invoke with tab-padded tokens asserting that no command is resolved and the literal token is preserved.

*Not checked:* Repository existing tests outside the provided files, execution in a container, performance and memory characteristics.

## Repository maintainer: cannot judge

No findings.

*Not checked:* the reviewer gave no structured report

*Unstructured reply:* ` whose `Group.get_command(ctx, name)` returns a non-hidden command and whose name starts with the token. Ignore names whose lookup returns `None`. Different names count separately even if they refer to the same command, because the user must choose a name."

Let's check the code in the diff:
```python
            candidates = {}
            for name in set(self.list_commands(ctx)):
                if name.startswith(cmd_name):
                    candidate = self.get_command(ctx, name)
                    if candidate is not None and not candidate.hidden:
                        candidates[name] = candidate
```
Wait!
What if two different names in `candidates` point to the SAME `candidate` command object?
E.g., `cmd1` and `cmd2` are aliases pointing to the same Command instance.
In `candidates`, the keys are `name` (`"cmd1"`, `"cmd2"`).
`candidates[name] = candidate`.
`len(candidates)` would be 2!
And requirement 4 says:
"Different names count separately even if they refer to the same command, because the user must choose a name."
So `len(candidates)` is indeed 2 (counting names, not command objects)!

Wait! What if `self.list_commands(ctx)` returns duplicates?
`set(self.list_commands(ctx))` deduplicates names.

Wait! What if `self.get
[reply cut off: MAX_TOKENS]

## Benchmark auditor: no concerns

1. **Targeted mutant targeted-01 (stripping tabs before matching) survived test grading.** (observed) Where: validation/evidence.json: survivor targeted-01. Why: The test suite includes a tab-prefix test in test_command_abbreviations_regressions.py, but because it is a guard test (passes when the feature is absent), targeted mutant evaluation solely against fail-to-pass tests allowed the mutant to survive. Fix: Include a positive test or ensure guard regression tests are evaluated during mutant grading so untrimmed token constraints are enforced.

*Not checked:* Execution of tests or scratch container verification outside the provided message text.
