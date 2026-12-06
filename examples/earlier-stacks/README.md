# Earlier stacks: evidence that the pipeline is not fitted to one repository

**These are not the submission's sample tasks.** The organisers' participant guide (5 Dec) allows only three
starter repositories, and the submission uses `pallets/click` (`output/tasks/click-*`). The packages here were
made between 21 and 30 Nov, before the guide arrived, by the same code with a different recipe file:

| Repository | Stack | Accepted | Rejected |
|---|---|---|---|
| django-oscar | Python, Django, pytest | 2 | 1 |
| Spring PetClinic | Java, Spring Boot, Maven | 2 | 0 |
| Express | JavaScript, Node.js, mocha | 3 | 0 |
| Flask tutorial app (flaskr) | Python, Flask, pytest | 1 | 2 |

All model spend up to 30 Nov, including smoke tests and re-checks as well as these eleven candidates: $1.14.

These packages were made before the Harbor export existed, so they use the factory's own layout (evidence in
`validation/evidence.json`, card in `CARD.md`) and have no Harbor files. To check one again, run:

```bash
task-factory validate examples/earlier-stacks/tasks/<id> --recipe recipes/<repository>.toml
```

[GALLERY.md](GALLERY.md) lists them with the funnel. On 5 Dec a Claude Code panel reviewed all eight, using the
persona files in `.claude/agents/`. No reviewer recommended dropping a task. Three of its lessons are now in the click recipe's
instructions to the model roles:
- Tests must not depend on the clock.
- When two errors can apply, the ticket must say which one wins.
- Tests should not target made-up special cases.

The first lesson was in the recipe from the start. The other two were added on 5 Dec, after the first click
batch had started, so they apply to later batches only.
