# Programs

A definition may carry a program: JavaScript that defines one step function from the mission's state and one entry to a new state and a list of effects. A program is given no files, network, clock, or credentials and reaches nothing outside itself except by returning effects; what enforces that is the operating system's confinement of the separate worker process it runs in, and programs run only where that confinement is available. Its limits count the engine's own work, so the same program, input, and engine build give the same outcome on any machine of the same build. They are not a time limit: CPU and wall time are bounded from outside the engine by ending the worker.

## The language and the contract

The engine build is part of the language a definition names, and changing the code Vapor runs before a program changes that name.

spec[program.language.engine]
A mission's program MUST be JavaScript run by the engine build its definition names, with no global that reads time, randomness, locale, the host, or the process.
- status: proposed
- source: decisions/1700-javascript-programs-on-a-pinned-engine.md
- applies: core
- evidence: test

spec[program.shape.step]
A program MUST define `step(state, entry, context)` returning JSON `{state, effects}`, and MUST reach anything outside itself only by returning effects.
- status: proposed
- source: decisions/1701-programs-act-only-through-effects.md
- applies: core
- evidence: test

spec[program.no-host-calls]
Vapor MUST NOT give a program any function that performs input, output, or a call into the host.
- status: proposed
- source: decisions/1701-programs-act-only-through-effects.md
- applies: core
- evidence: test

spec[program.commands.declared]
Vapor MUST refuse an effect from a program whose command name does not appear as a literal in the program's source.
- status: proposed
- source: decisions/1701-programs-act-only-through-effects.md
- applies: core
- evidence: test

spec[program.globals.allowlist]
Everything a program can reach from its globals and its syntax MUST equal a reviewed snapshot, and a test MUST fail when an engine change alters it.
- status: proposed
- source: decisions/1700-javascript-programs-on-a-pinned-engine.md
- applies: core
- evidence: test

spec[program.prelude.pinned]
A change to the code Vapor runs before a program MUST come with a new language id.
- status: proposed
- source: decisions/1700-javascript-programs-on-a-pinned-engine.md
- applies: core
- evidence: test

## Limits

The limits that decide an outcome are deterministic. Time limits are only a backstop. The stack limit is not exact across builds: a program can observe how deep it can recurse on its build, and that depth may differ between builds and kinds of computer. After a limit, program code may run until the engine's next check, but it cannot change the outcome or the output.

spec[program.limits.deterministic]
The limits that decide a program step's outcome MUST count the engine's own work and requested memory, so the same program, input, and engine build give the same outcome on a busy or idle machine; time limits MUST only be a backstop, reported as their own kind. Vapor MUST state that the stack limit, and how deep a program can recurse, may differ between builds and kinds of computer.
- status: proposed
- source: decisions/1702-deterministic-limits-and-outside-backstops.md
- applies: core
- evidence: test

spec[program.cpu.outside]
Vapor MUST bound a program's CPU and wall time from outside the engine, by ending its worker process at a deadline and by an operating-system CPU limit on that process, and MUST count each such end with the program's crashes.
- status: proposed
- source: decisions/1702-deterministic-limits-and-outside-backstops.md
- applies: core
- evidence: test

spec[program.after-limit]
Once a program reaches any limit, Vapor MUST decide that run's outcome from the limit, and no code of the program MUST be able to change that outcome or the run's output.
- status: proposed
- source: decisions/1702-deterministic-limits-and-outside-backstops.md
- applies: core
- evidence: test

spec[program.charge.operand-length]
The program language MUST charge each built-in whose work grows with an operand's length for that work, so that a call too long for what a step has left ends at the step limit before the built-in does the work, or, where only its result shows the work, just after it.
- status: proposed
- source: decisions/1706-charge-built-ins-by-operand-length.md
- applies: core
- evidence: test
- critical: yes

spec[program.no-big-integers]
The program language's globals MUST hold no constructor for arbitrary-precision integers and no typed array of them.
- status: proposed
- source: decisions/1706-charge-built-ins-by-operand-length.md
- applies: core
- evidence: test

spec[program.save.big-integer-refused]
A program MUST NOT use arbitrary-precision integers: Vapor MUST refuse to save a program whose source holds such a literal.
- status: proposed
- source: decisions/1706-charge-built-ins-by-operand-length.md
- applies: core
- evidence: test

spec[program.json.replacer-names-refused]
The program language MUST refuse an array of property names as the replacer of its JSON writer.
- status: proposed
- source: decisions/1706-charge-built-ins-by-operand-length.md
- applies: core
- evidence: test

spec[program.language.one-id+2]
Vapor MUST accept only the current program language id when saving a new or edited program, while mapping persisted legacy `js2/*` language ids onto the current QuickJS-NG engine during load and replay so existing missions can validate and cut over without bricking.
- status: proposed
- source: decisions/1706-charge-built-ins-by-operand-length.md
- applies: core
- evidence: test
- critical: yes

spec[program.backstop.retried]
A step that the worker's wall-clock bound ends MUST be recorded as ended by that bound, MUST be retried at most a fixed number of times, and then its mission MUST pause with a Decision for the person.
- status: proposed
- source: decisions/1706-charge-built-ins-by-operand-length.md
- applies: core
- evidence: test, model
- critical: yes

spec[program.output.refused]
Vapor MUST refuse a program's output that plain JSON cannot carry exactly, and MUST NOT silently convert, drop, or rewrite any part of it.
- status: proposed
- source: decisions/1703-output-refused-never-rewritten.md
- applies: core
- evidence: test

spec[program.errors.entries]
A program's error or limit breach MUST abort its step without committing state or effects, and MUST be shown with its kind, location, and a fix sentence.
- status: proposed
- source: decisions/1705-run-twice-and-replay.md
- applies: core
- evidence: test

## Confinement

Confinement is the boundary. Where it cannot be applied in full, no program runs.

spec[program.worker.confined]
Vapor MUST run programs only in a separate worker process that the operating system confines to computing, and MUST verify that confinement from outside the worker before giving it any input.
- status: proposed
- source: decisions/1704-one-confined-worker-per-mission.md
- applies: core
- evidence: test

spec[program.engine.confined-only]
Vapor MUST run the program engine on a person's programs only inside the confined worker.
- status: proposed
- source: decisions/1704-one-confined-worker-per-mission.md
- applies: core
- evidence: test

spec[program.unconfined.never]
Where confinement cannot be applied in full, Vapor MUST NOT run any program, and no setting, definition, or change a mission makes MUST be able to alter this.
- status: proposed
- source: decisions/1704-one-confined-worker-per-mission.md
- applies: core
- evidence: test

spec[program.worker.one-mission]
A program worker MUST serve exactly one mission and one purpose for its whole life; checks, dry runs, fixtures, and replays MUST NOT use the worker that runs a mission's steps.
- status: proposed
- source: decisions/1704-one-confined-worker-per-mission.md
- applies: core
- evidence: test

spec[program.crash.charged]
When one program crashes its worker or reaches a backstop three times within an hour in one mission, Vapor MUST pause that mission and disable the program for that mission only, with a Decision, and MUST NOT affect other missions.
- status: proposed
- source: decisions/1704-one-confined-worker-per-mission.md
- applies: core
- evidence: test

spec[program.windows.off]
Vapor MUST say that programs are unavailable on Windows and on Linux kernels older than 6.2.
- status: proposed
- source: decisions/1704-one-confined-worker-per-mission.md
- applies: core
- evidence: test

spec[program.hostile-corpus]
Each release MUST pass a corpus of hostile programs under the shipped confinement on every platform where programs run.
- status: proposed
- source: decisions/1704-one-confined-worker-per-mission.md
- applies: core
- evidence: test

spec[program.worker.compute-only-verified]
A compute-only program worker MUST deny all post-startup filesystem reads and writes, all network sockets, and all process spawning, and the parent daemon MUST verify that confinement from outside the worker and pass a forbidden-operation startup probe before sending the first input.
- status: proposed
- source: decisions/1708-compute-only-worker-confinement.md
- applies: core
- evidence: test
- critical: yes

spec[program.realm.no-bigint-or-eval]
Vapor MUST remove BigInt, eval, and dynamic Function construction from its QuickJS execution realms in addition to static save-time rejection so neither mission programs nor lens scripts can bypass deterministic metering at runtime.
- status: proposed
- source: decisions/1708-compute-only-worker-confinement.md
- applies: core, plugins
- evidence: test
- critical: yes

spec[program.honest-limit]
Vapor's public text MUST say that a program's limits do not cover flaws in the program engine itself; that the operating system's confinement of the worker process is the boundary, so a flaw could let a program take over its worker and make its own mission issue any command that mission's grants allow, but not reach another mission or read files itself; that those commands include starting and prompting the mission's sessions, which have files, network, and credentials, so the mission's grants and the Decision stages, not the engine, bound what a taken-over program can cause; that running each step twice does not detect a worker that was taken over; and that a program's purity is enforced only by that confinement, so where the confined worker does not exist no program runs.
- status: proposed
- source: decisions/1704-one-confined-worker-per-mission.md
- applies: core
- evidence: none

## Determinism and engine changes

Each step runs twice, and stored steps can be replayed. A new engine build reaches a mission only after its stored steps replay the same, or the person approves.

spec[program.step.twice]
Vapor MUST run each program step twice and MUST NOT commit a step whose two completed runs differ.
- status: proposed
- source: decisions/1705-run-twice-and-replay.md
- applies: core
- evidence: test

spec[program.bytes.pinned]
Vapor MUST run only program bytes whose hash matches the mission's pinned definition.
- status: proposed
- source: decisions/1705-run-twice-and-replay.md
- applies: core
- evidence: test

spec[program.engine.cut-over+2]
After an engine change, Vapor MUST step a mission's program under the new engine once its retained stored steps replay with the same results, when the mission has zero prior executed program steps, or when the person approves.
- status: proposed
- source: decisions/1705-run-twice-and-replay.md
- applies: core
- evidence: test

spec[program.replay]
Vapor MUST let a person or agent replay a mission's stored program steps and see which steps differ and which inputs are not stored.
- status: proposed
- source: decisions/1705-run-twice-and-replay.md
- applies: core
- evidence: test

spec[program.dry-run]
Vapor MUST let a program be checked and run on given inputs without committing anything or carrying out any effect.
- status: proposed
- source: decisions/1705-run-twice-and-replay.md
- applies: core
- evidence: test

spec[program.self-change.language]
A mission's own change MUST NOT add a program, change its language, or raise its outside-command rate; such a change MUST be a Decision for the person.
- status: proposed
- source: decisions/1705-run-twice-and-replay.md
- applies: core
- evidence: test
