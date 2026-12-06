# click tasks accepted but not shipped

The guide asks for five distinct, substantively different tasks from one repository. Over two runs on 5 Dec
the factory made 14 click candidates: 12 were accepted and 2 rejected (the rejected ones, with their reasons,
are in `output/rejected/`). The five shipped tasks in `output/tasks/` were chosen for spread across click's
code (decision 29 in [docs/DECISIONS.md](../../docs/DECISIONS.md)).

The seven tasks here passed the same gate (three states, at least 80% of wrong versions caught, Harbor nop
0.0 and oracle 1.0), and nobody edited them. They were checked before `less` was added to the environment
(decision 30) and have not been re-checked since; their Harbor files are from the older exporter. They are not shipped because six add a new input format to a
parameter type in `src/click/types.py`, too close to each other and to the shipped *Fraction input for float
parameters*. The seventh, *Explicit prefix selection for choices*, overlaps with the shipped *Opt-in
abbreviated group commands* (prefix matching).

They show the problem that the second run's recipe change fixed: left to itself, the proposer kept returning
to the same file.

| Task | File changed | Wrong versions caught |
|---|---|---|
| Binary literals for integer parameters | types.py | 33 of 33 |
| Decimal quantity suffixes for integers | types.py | 30 of 30 |
| Explicit prefix selection for choices | types.py | 30 of 30 |
| Fractional seconds in default DateTime input | types.py | 29 of 29 |
| Hexadecimal input for integer parameters | types.py | 27 of 27 |
| Unix timestamps for DateTime parameters | types.py | 42 of 44 |
| URL-safe UUID input | types.py | 27 of 29 |
