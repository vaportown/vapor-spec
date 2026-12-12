# Portable workflow package fixtures

Open a pinned workflow to see who does each step, which inputs they need, and what can happen next. The release guide can wait for another release or for the answer to its Forum question. This fixture reader prints both branches without opening a Mission. From this directory, using Python 3.11 or later, run the following command.

```sh
python3 preview.py release-guide 1cad9c42b556bca1b446eb54de8f2602ef2a7e3412d56d906942e0023d375626
```

Review the declared files and their digests before sharing a workflow. The reader takes each file from the pinned manifest and rejects linked members. It leaves local data, permissions, and run output beside the package alone.

    python3 preview.py release-guide 1cad9c42b556bca1b446eb54de8f2602ef2a7e3412d56d906942e0023d375626 --contents

Review the source and examples for personal material before sharing them. The file list cannot tell whether a person pasted private text into an example.

| Package | What the fixture qualifies | Source |
| --- | --- | --- |
| Check a guide after each release | Two named next wakes, including a question whose ID is unknown until the host creates it. The published guide has a separate release-binary replay with stand-ins. | [Guide definition and replay](https://github.com/vaportown/vapor-diagrams/tree/fc2dfebcc6308a9178d0d678798b729f803c483b/examples/systems#check-a-guide-after-each-release) |
| Review an editorial pitch | A synthetic pitch goes to two roles using different fields. The editor can decide after both reviews. An unavailable reviewer pauses the decision. | [Editable TOML](editorial-pitch/definition.toml) |
| Hand off a software change | Test and review follow the build. Both must pass before the summary. A failed test skips the summary, and the review can still run. | [Pinned scheduler and engine fixtures](https://github.com/vaportown/vapor/blob/95c5588dc48d8db1c47018914e1b52029649c55a/crates/vapor-program/tests/engine/tasks.rs) |

## Package identity

The package consists of a UTF-8 JSON manifest, an editable definition, synthetic examples, and up to four locked dependencies. A caller supplies the expected lowercase SHA-256 of the exact manifest bytes. Each member has a unique flat filename and the SHA-256 of its exact bytes. The reader verifies every member before returning a projection. An origin records the source repository, full commit ID, and path of a vendored dependency. Opening the package reads local, regular files. The reader never resolves an origin over the network.

`format` is `vapor-workflow/1`. The `id` has a publisher namespace and package name. A reference to a step is the tuple `[id, manifest SHA-256, step ID]`. A reference to a proposed effect adds its stable effect ID. A registry, directory name, translated title, or diagram asset can change independently. A person or a trusted index must establish the expected digest and publisher. The self-declared namespace alone supplies neither.

The `adoption` field describes the intended use. A `case` applies to one item. A `seed` proposes project changes. A `standing` workflow can be activated under a separately approved event or cadence. Previewing or copying any of them has no effects. The three packages in this directory exercise a case or a standing workflow. Project binding and activation belong to the host.

The packaged license notices accompany the original sources. The diagrams use the upstream MIT license. The vendored T12 scheduler retains its upstream FSL-1.1-MIT notice.

## Definition and projection

JSON and TOML definitions describe the same records. Source order in `steps` is the presentation order. Each prerequisite precedes its dependent. Roles, sources, fields, grants, steps, and effects use lowercase ASCII identifiers beginning with a letter. Digits and hyphens may follow. An identifier has at most 48 characters.

| Key | Portable meaning |
| --- | --- |
| `roles` | A role declares `host`, `person`, or `agent`. Bind its identity when a person adopts a package. |
| `sources`, `inputs`, `outputs` | A source or step declares typed `text`, `boolean`, or `integer` fields. Inputs refer to `source.ID.FIELD` or an ancestor's `step.ID.FIELD`. |
| `grants` | Each requirement binds a `read`, `disclose`, or `effect` operation to one subject and role. Sending a field to an agent requires a separate disclosure for that field and role. The package contains requests for permission. Actual grants and resolved recipients stay on the host. |
| `after` | Every named prerequisite must satisfy its guard. A guard requires success, or compares one successful prerequisite's typed output with a literal. All prerequisite IDs must be distinct. A failed prerequisite pauses or skips its dependent according to `on_failure`. |
| `wait` | Show the named event, linked Forum answer, Decision, or program entry that permits progress. A dependent with an unmet prerequisite stays pending. |
| `effects` | The effect ID identifies a proposed operation within the step. `mission.checkpoint` and `forum.ask` name host operations in this preview. The versioned Program commands retain their existing spellings. |

Both consumers project the nodes, directed edges, guards, joins, waits, roles, grants, and effect references. The `mission` member shows how each supported step maps to existing primitives. An event checkpoint supplies `next_wake.kind=event` and its key. A question checkpoint takes its future `question_id` from the identified question effect. Only the host can substitute the resulting question ID. A Decision waits for `decision.answered`. A Mission pass requires admission.

The software fixture lowers to the scheduler's existing `plan` entry with `body.tasks` and its `task.done` input. That adapter recognizes the exact pinned T12 program. The projection includes its two-task concurrency cap and every operation the pinned program can propose. It can notify on terminal status or ask about a cyclic input. The package describes the sample's acyclic task handoff. Importing its diagram or previewing its task plan grants no right to run the program or emit an unlisted effect. [Scheduler source](https://github.com/vaportown/vapor/blob/95c5588dc48d8db1c47018914e1b52029649c55a/crates/vapor-program/tests/programs/tasks/t12_scheduler.js)

The host attaches a journal receipt only after recording the actual Mission run, pinned definition, entry, and effect. A preview reference locates a proposed effect across surfaces. It cannot establish delivery, authorize a recipient, or stand in for a run receipt. During a fork, retain the step ID for a localized label and save the edited source and manifest as a new revision. A link to the previous revision still denotes its original bytes. [Work Systems](../../behaviour/work-systems.md) · [Definitions](../../behaviour/definitions.md) · [Mission effect journal](../../behaviour/mission-actors.md#the-journal-of-effects)

## Limits and unsupported programs

The reference admits at most 32 KiB per member and 96 KiB for all listed bytes, including the manifest. One definition can have 16 roles, 16 sources, 16 fields per source or step, 64 grants, and 64 steps. A step can have 16 prerequisite edges, 16 selected inputs, 16 required grants, and eight proposed effects. Field comparisons use a primitive of the declared type. Integers are within the exact JavaScript range. A reader can display the finite graph without unrolling repetitions or running publisher code.

A `dynamic` leaf marks work whose next steps can be discovered only during a run. It displays no proposed effects or outgoing paths. An unknown operation, a cyclic or forward edge, a changed dependency, or another invalid input yields a diagnostic with a filename and a JSON Pointer where available. Missing members, oversized documents, duplicate keys, and malformed syntax fail at the member. The command exits with status 2 before returning a partial graph. The visible projection is bounded independently of an external program's behavior.

## Conformance

To rehearse the release guide’s `check` step, run `python3 -B -m fixtures.workflows.rehearsal` from the repository root. The reader verifies the existing package pin. The example uses a synthetic recipient, source passage, model profile and host budget from `rehearsal-case.json`. The compact view retains the failed check and its original line number. The proposed Fuel reservation and the eventual measured charge have separate fields. No recipient receives the passage.

The rehearsal accepts the release guide’s checker step with exactly its two declared sources. Each exercise record contains only a kind and text. The reader numbers records in source order before selecting which ones to show. Both Fuel counts must be nonnegative integers, including zero.

Run `python3 -B -m unittest discover -s tests -p 'test_workflow_rehearsal.py'` to exercise a different step or input set, changed grants and recipients, an unavailable route, invalid or insufficient Fuel, an old pin, malformed evidence and a failure that cannot fit. These checks cover the reference calculation on fixed inputs. The delivered host must separately qualify current grants, reservations, route evidence and delivery receipts.

Python 3.11 or later runs the validating reader. Bun runs a separate diagram consumer for the admitted local corpus, including TOML. Run this comparison in a caller-owned directory whose path and parent directories remain stable. The consumer opens each regular file once, rejects symlinks, and bounds its descriptor read. Neither imports the vendored scheduler. From the repository root, run the fixture tests.

```sh
python3 -B -m unittest discover -s fixtures/workflows -v
```

The standard repository test discovery includes this suite on Python 3.11 or later. The protected Python 3.14 job provisions Bun 1.3.14. The tests compare both complete outputs and all six pinned example traces. They check a localized source edit, a stale reference, a missing disclosure, a changed digest, malformed input, an oversized graph, an opaque branch, and a symlinked member. These are reference fixtures for package authors and renderer implementers. Host isolation, authenticating a publisher, registry discovery, installing a project seed, and running an adopted Mission have separate product qualification.
