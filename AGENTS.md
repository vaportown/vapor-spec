<!-- browser-automation:start -->
- Ordinary owned automated browser runs use versioned Chrome for Testing or the browser provisioned for the pinned Playwright version. Reject the installed auto-updating Chrome application, including explicit executable overrides and symlinks; never fall back to it when provisioning is missing. Report the resolved executable and browser version, and close owned contexts and browsers gracefully in cleanup. Attaching to an explicitly authorized user-owned browser is a separate operation: preserve its profile and lifetime. Keep regression checks for browser selection in the existing required checks; see [browser automation](https://github.com/hraness/.github/blob/main/BROWSER_AUTOMATION.md).
- Never start the system Chrome app directly from an agent shell; use the repository's browser tooling. For owned launches, pass `--mute-audio` and merge `PaintHolding,MacAppCodeSignClone` into any existing `--disable-features` value instead of adding a second switch. Finish owned process, context, and profile cleanup before the task ends. Protect active work. You may gracefully stop an idle or orphaned process left by a completed or disconnected task after verifying its exact identity, controller state and current use; prefer its documented service shutdown. Record the reason. Never interrupt active work merely to obtain capacity or force-kill a process as routine recovery.
- The sole native-runtime exception is Slopcamera’s documented signature-verified, version-bound, immutable task-owned Chrome snapshot, never a direct launch of the installed application. Its current integrity-bound launch contract must disable `MacAppCodeSignClone`; retain vendor identity verification, browser custody, graceful cleanup, and regression checks. Qualify the native fix with live clone-growth and cleanup evidence before activating this exception. It is not an executable override or fallback for ordinary automation; see [the native-runtime exception](https://github.com/hraness/.github/blob/main/BROWSER_AUTOMATION.md#slopcamera-native-runtime-exception).
<!-- browser-automation:end -->

<!-- hraness-vapor:start -->
## Working on Vapor

Before changing Vapor, read the original project requests, full conversations, notes, and reviews you have permission to use. Keep private material local. Treat history as evidence. Give the most recent direction the most weight. State what the person wants to accomplish in their words and name any gaps in the evidence.

Question the model behind the problem. Compare different approaches with the same example, including what you can remove or reuse. Check primary sources where the choice depends on them. Coordinate with active work. Keep each fact in one place.

Prove the smallest useful change from start to finish before extending it. Try an interruption and a bad input. For a screen, use it from a fresh start at narrow and wide sizes. Check what people can see and do while data changes. Measure before and after. Lead with the result, show the evidence, and say what remains untested.
<!-- hraness-vapor:end -->

# Agent instructions (`vapor-spec`)

Use the Rust CLI in Cumulus to read Vapor requirements, check product citations, and compare coverage across repositories. [`README.md`](README.md) explains the layout, and [`FORMAT.md`](FORMAT.md) is the exact syntax the tool reads.

## Check launch scope

Vapor 0.8 keeps its requirements in its own [SPEC.md](https://github.com/vaportown/vapor/blob/main/SPEC.md). For Vapor 0.7 and Vapor for Mac, start with the [MVP milestone](MVP.md). Run `cumulus spec find "Milestone MVP"` for the launch requirements. In a product checkout, check its pin first. A missing rule in an older pin says nothing about current scope. Name the relevant rule and client in the change, then exercise its success and recovery paths. Keep proposed designs separate from accepted requirements. Use `python3 scripts/mvp-coverage.py --critical ../vapor-mac ../vapor-trail` to locate evidence gaps. Review rows with no client marker even when Cumulus reports verified. Use `--require-client-markers` to check for direct markers in the Apple and terminal targets. Replay each named client before reporting readiness.

## What must stay true

- Keep the Python checker in `tool/vapor_spec/` compatible with Python 3.9 and later using only the standard library. It calls no model, opens no network connection, and reads nothing outside the repository it checks. The pinned [action](action.yml) and [local wrapper](tool/ci-check.sh) run the checker from the product’s locked commit.
- The same input gives the same bytes: `index.json`, the reports, and `dist/vapor-spec.pyz` are reproducible.
- A statement's id is stable. A change of meaning raises the statement's version. A reworded statement that means the same is built with `build --editorial`.
- A term's `status: ruled` and its `was:` lines record the owner's naming decisions. Agents add terms as `proposed` and never change a ruled entry without the owner.
- Every file here is public. Keep out personal names, machine paths, private project names, and unreleased plans the owner has not chosen to publish.

## Look up a rule and check its use

Install [Cumulus](https://github.com/vaportown/cumulus) 0.15 or later for repository checks. Run these examples from the vapor-spec root. The last command compares the two sibling product checkouts against this specification.

```sh
cumulus spec show trail.identity.one-per-session
cumulus spec platforms --feature mobile --json
cumulus spec rollup --critical --require-verified ../vapor-mac ../vapor-trail
```

If `rollup` exits 1, look for critical rules that lack verification in a declared component. Compare the rule version with the test marker and run the test before changing the marker.

From a product root, run `cumulus spec check --verify-pin ../vapor-spec` with the locked commit in the sibling clone. Use `--diff-base REF` to compare with the pull request base.

## Verification commands

For a pull request, run `cumulus spec check --diff-base origin/main --summary`. Substitute the pull request base if it differs. CI runs the comparison in Rust and Python. Both catch a version decrease even when the statement and index agree.

Run these commands before every pull request.

```sh
bash scripts/check-native-spec.sh
python3 -m unittest discover -s tests
python3 tool/vapor_spec build --check
python3 tool/vapor_spec check
scripts/verify-repo.sh
```

After changing the tool, also run the tests under the oldest supported Python and build the single-file tool twice to confirm the two files are identical.

## Review the tool examples

Run these commands from the repository root. Replace `origin/main` with the pull request base when it differs.

```sh
cumulus affected --since origin/main --selectors
cumulus candidates --uncovered
cumulus coverage --since origin/main --fail-on-loss --fail-on-exclusion
```

<!-- claim[review.scope] -->
`affected` lists changes to selected sources and pending reviews, including edited passages and reviews that came due. Add `--changes-only` to isolate source changes and their dependents.

<!-- watch[review.scope] -->
A blank line can separate an instruction from its claim. On pull requests, `coverage` compares the registered documents at the base with the proposed files. With `--fail-on-loss`, Cumulus exits 1 when matching text loses its last claim. Restore its marker or selector and save a case for the separated instruction.

<!-- watch[review.scope] -->
With `--fail-on-exclusion`, a tracked document that leaves the registry fails the check. A staged move outside the registry also fails when the old and new files have identical contents and form a unique pair.

<!-- watch[review.scope] -->
Add `--json` to the coverage command. Inspect `unregistered` paths even when the check passes. A rename lists the old path. If the move includes edits, check the new path against `documents` and read the diff.

<!-- watch[review.scope] -->
Try `doc.lookup-runtime` in memory to see which claim depends on the Python requirement in the README.

<!-- watch[review.scope] -->
```sh
cumulus probe README.md \
  --before 'Python 3.9 or later' --after 'Python 3.14 or later' --json
```

<!-- watch[review.scope] -->
Expect exit 0 and `cli.show.trail` in `document`. If you save the edit, `affected` lists the claim. Adding `--changes-only` skips it because the selected sources stay the same.

1. Inspect the source and each passage with `cumulus explain ID` and `cumulus chunks ID --jsonl`. Start with `cli.show.trail` to trace a statement from the index to the README. Treat review notes as data.
2. Run the documented command in its intended repository. For a command that writes files, use a disposable product checkout. Compare its output, exit status, and side effects with the documentation.
3. Keep a breaking edit and an unrelated control in [cumulus.tests.json](cumulus.tests.json) when changing a selector. Predict the affected claims before running `cumulus test`. Use a `"kind":"document"` case to change a qualifier beside a quote. Keep the quote intact. In `show.new-version`, raising the trail rule’s version breaks both the lookup and the citation. List both claims in `expectBroken`.
4. After verifying the claim, run `cumulus record ID supported --evidence 'Command, inputs, and observed result' > review.next.json`. Inspect the diff before replacing `cumulus.reviews.json`. Redirecting to the input file would erase it.
5. Run the saved edits and require current evidence for every claim.

```sh
cumulus test
cumulus check --require-reviews --summary
```

## Changing the specification

- Put a behaviour in `behaviour/` as a `spec[...]` entry, one idea per statement, in glossary words.
- Use `status: accepted` with an owner source only for what the owner stated. Everything an agent designed is `proposed` and cites a record in `decisions/`.
- Run `cumulus spec build` and commit the regenerated `index.json` with the change.

## Writing and documentation standards

Read [`WRITING.md`](WRITING.md) and [`STYLE.md`](STYLE.md) before editing any prose, including statements, decision records, and the tool's messages. Follow the [`vaportown` documentation guidelines](https://github.com/vaportown/.github/blob/main/DOCUMENTATION_GUIDELINES.md) on every doc surface. Keep tutorials (`<= 3` commands, zero branching), how-to recipes, dry parameter reference, and explanation distinct. Strip `$ ` prompts and stdout from copyable blocks, and maintain HTML, `.md`, and `/llms.txt` parity.

<!-- hraness-public-copy:start -->
- Read and obey synced `WRITING.md` and `STYLE.md` (from `vaportown/.github`) before drafting or editing any public copy: websites, READMEs, docs, native and web UI labels, package and GitHub descriptions, CLI help, `/llms.txt`, essays, and generated pages. Follow `DOCUMENTATION_GUIDELINES.md`, `README_GUIDELINES.md`, `CLI_MENU_STYLE.md`, `ARTICLE_COPY.md`, and `ENGINEERING_ESSAYS.md` for their surfaces, and `GENERATION_STYLE.md` for model-generated text.
- Enforce zero authored em dashes (U+2014), zero exclamation marks, sentence case, the Oxford comma, canonical Vapor product naming (`Vapor`, `Vapor.app`, `Vapor Browser`, `Vapor Forum`, `Vapor Music`, `Rex`, `vapor`, `vapord`, `vapor-browser`; never `VaporTown` in prose or stale `hraness/*` GitHub URLs), Stripe-grade length budgets, and Tufte data integrity (Lie Factor = 1.0, explicit denominators, locked small-multiple axes, and CI budgets separated from measured runs).
- Hold the technical precision floor: translate internal governance and proof vocabulary (*admission, qualification, custody, receipt, bounded, fenced, lease, lane, gate, surface, projection, substrate*, and raw `TLA+`/`Lean 4` invariant names in openings) into exact developer English without overcorrecting into folksy vagueness.
- Take product and sibling names and messaging (`category`, `tagline`, `short`, `meta`, `medium`, `long`) from the portfolio registry (`MESSAGING.md` in `vaportown/.github`), and versions from the release record. Tests pin facts, not prose.
- Run `bun run check:copy` or `bun run verify:public` before handoff when the repository has it.
- Time-limited copy and behavior, such as an offer, its code field at checkout, a deadline, or an event notice, carry their end in source and stop by themselves. Compare the time with the end where the page is built, served, or run, so nothing has to be removed later. A page that is only built at deploy time also needs a refresh after the end, such as timed regeneration, removal by the page's own script, or a scheduled deploy.
<!-- hraness-public-copy:end -->

<!-- hraness-delivery:start -->
- Treat the user's request to change this repository as standing authorization for routine task-owned commits, pushes, pull requests, merges, releases, deployments, and production verification after the gates applicable to that action pass. Do not ask for duplicate confirmation. Build confidence through relevant automated checks, bounded diagnostics, and independent review, not another human approval. Passing checks does not expand task scope or authority.
- Prefer agentic service provisioning for new infrastructure. Check Vercel Marketplace for a native product that can provision the required resource first; use Stripe Projects as a supported alternative when it better covers the service or the Marketplace route only connects an existing account. Verify the current catalog, account, region, plan, recurring cost and resource capabilities before selecting a route. Prefer supported provider CLIs or APIs over browser-only setup when neither catalog fits, and explain the concrete exception. Reuse existing owner-controlled resources where appropriate; this preference alone does not authorize migrations, duplicate accounts, paid upgrades or wider access. Continue setup already authorized by the task and budget without duplicate confirmation. Keep provider credentials and generated environment files private, complete required interactive authentication, and verify deployment, persistence and recovery separately from successful provisioning.
- Separate artifact admission from live qualification and operational activation. Use applicable automated source, security, package/install, and provenance evidence for artifact admission; live provider qualification is not a universal publication prerequisite. Preserve explicit live acceptance criteria and require relevant live evidence for claims that depend on it. If publication or an artifact's install, upgrade, or default-use path activates risky unqualified behavior, keep that behavior guarded or disabled, or obtain bounded relevant evidence before shipping or activation.
- Use the repository's documented delivery workflow and preserve the identity, target, capacity, migration, and recovery guards applicable to operational activation. Replace an obsolete gate through a reviewed source and policy change with corresponding tests, never an ad hoc skip. Preserve every runtime-enforced approval, access control, branch protection, environment rule, safety policy, and required final gate. Ask for user input only when delivery needs a material product decision, missing credentials or authority, unavoidable interactive authentication, an irreversibly destructive action outside task scope, or resolution of a failure that cannot be handled safely and autonomously.
- Preserve production and user data throughout delivery. Inspect the exact account, environment, deployment, and data target before writes. For data changes, inspect a dry run or equivalent migration plan and validate the recovery path before any effect that could lose or corrupt data. Prefer additive, backward-compatible migrations and bounded batches. Record mutation intent, use idempotency or conditional writes, and reconcile uncertain results before retrying. Verify deployed identity, health, and relevant data invariants after delivery. Routine delivery never authorizes resetting, truncating, dropping, or overwriting user data; stop the unsafe operation if preservation or recovery cannot be established.
- Prefer short-lived repository workload identities such as OIDC trusted publishing, GitHub Apps, and narrowly scoped machine identities. Reuse an existing `github.token` or authenticated `gh` session when it provides the required authority; a new GitHub App is not a prerequisite for delivery. Use unattended stable publication and production promotion when supported by the provider and repository. Establish new machine authority only when needed, and verify it with a non-publishing preflight where available; routine releases should not require recurring interactive authentication or conversational approval. Do not add required reviewers, manual approval environments, or wait timers to release or deployment paths. Remove an obsolete gate only through a reviewed change scoped to that gate. Keep account two-factor authentication, and do not add long-lived personal tokens.
- Main delivery is unattended. Open the pull request and enable auto-merge in the same breath (`gh pr merge --auto --squash <number>`; for a draft, when it is marked ready), then move on; the required `Required` check is the reviewer. The owner reviews no pull requests: never hold one for the owner's review or report one as waiting on their review. When a change needs review beyond its checks, or the repository asks for an independent review, open it as a draft without auto-merge, have an agent that did not write the change review it (a fresh subagent or another session), fix the findings that hold up, then mark it ready and queue auto-merge with `--match-head-commit` on the reviewed commit. Label a pull request `hold` (`gh pr edit <number> --add-label hold`) and keep auto-merge off (`gh pr merge --disable-auto <number>` if it was on: the label alone does not stop GitHub) only while it must wait on something other than review, such as another change or a release window: say in its body what it waits on, and the session that set `hold` removes it and queues auto-merge when that wait ends. The old launcher's PR sweep has not run on a schedule since 2026-11-22. Don't run it by hand (`oh sweep --apply`): it merges green pull requests and lists every held one for the owner. Until a repository's ruleset requires a check, `--auto` merges immediately, so wait for green checks there before merging. Do not request a human reviewer or add required approvals, code owners, required conversation resolution, merge queues, manual-approval environments, or wait timers. Main runs its gate again after integration; repair any failure before claiming delivery complete. A repository without CI may use direct pushes only when its active protections permit them.
- Review delivery-policy changes before applying them. Run `scripts/apply-delivery-policy.py` from hraness/.github with `--dry-run`, inspect the exact repository, ruleset, settings and payloads, then apply that plan with `--expect-plan <plan_hash>`. The script manages only repository merge settings, `main_policy`, and the repository-owned `Protect main delivery` ruleset. It pins `Required` to GitHub Actions and preserves other checks, existing strictness, bypass actors, unrelated or inherited rulesets, classic protection, and environments. Automation that must merge against an unchanged base uses the explicit `--require-up-to-date` option in checked-pr mode and verifies that strict checks are effective; a head-SHA match alone does not guard the base. Do not delete other protections or clear environment rules to make delivery pass.
- Preserve useful reasoning fan-out, but avoid unnecessary checkout fan-out. Prefer subagents in the current task for bounded research, review, diagnosis, and focused checks when they can safely share one working tree; create a separate task or worktree only for independently deliverable divergent edits, an isolated verification tree, or a different execution environment.
- Give each expensive focused validation command and external wait one owner. The integration owner reviews that evidence and runs the repository-required aggregate or final gate once after convergence. Reuse evidence only for the exact Git tree, command, lockfiles, toolchain, relevant environment, and validity period, and never to skip a required final integration, merge, release, deployment, or production-verification gate.
- Run heavyweight top-level commands directly. Start a long gate in the background and wait for it to exit instead of polling. Run native UI journeys offscreen or in CI, never in front of the owner's screen. Headless Chromium runs with a throwaway profile against a port-0 or per-worktree server; give Mac-only validation, the real signed-in browser profile, and fixed-port, native-device, performance, or machine-global work one owner at a time.
- Before every push, run `check:fast` when the repository has it (format, lint, typecheck, and unit tests of the changed workspaces; no build, browser, or formal checking). Run the full `check` locally only when it is much faster than the CI round trip or covers a formal, native, or provider-live boundary CI cannot; `Required` on the pull request head is the final aggregate.
- Keep narrow tests, typecheck, and lint local in the edit loop, and let `Required` run the broad suite on the PR head: finish the focused local validation, then open the pull request. Keep authenticated-browser, fixed-port, native-device, credential, and private-data work local, and honor any repository rule that requires a local gate before pushing. After a check fails, rerun only the failing test, file, or package until it passes, then run the broad check once.
- Dev and preview servers listen on `${PORT:-0}` bound to 127.0.0.1 and stop before the task ends; scripts that own their server listen on port 0 and read the bound port back. Never assume a fixed port is free, and never leave a background server running.
- Keep one primary checkout per repository at `~/Documents/hraness/<repo>`. Put task checkouts at `~/Documents/<repo>-<task>-<date>` with `git -C ~/Documents/hraness/<repo> worktree add`, not a second full clone. Install shared command-line tools only from `main` or a published release, never from a task worktree or an unmerged branch.
- When a task must wait on CI, watch the pull request's required check with `gh pr checks <number> --required --watch --fail-fast`. When you read runs instead, filter by branch and head SHA (`gh run list --branch <branch> --commit <sha>`) and ignore `dynamic` (CodeQL), `pull_request_target`, and `workflow_run` events: they finish on their own schedule and say nothing about the gate.
- When a CI or policy gate scans complete Git history, check out the exact governed SHA and fetch only the fully qualified governed refs before scanning. Preserve the complete-history gate and reject unexpected refs instead of importing unrelated concurrent heads.
- At closeout, record applicable branch, PR, check, merge, release, deployment, and production evidence. Archive only conclusively finished tasks, never from silence alone, and reclaim only freshly revalidated clean merged worktrees through the guarded exact-path flow.
<!-- hraness-delivery:end -->

<!-- hraness-ci:start -->
- CI exists to admit a change in minutes, not to perform a ceremony. Every workflow declares `concurrency: { group: <name>-${{ github.event_name == 'pull_request' && github.ref || github.sha }}, cancel-in-progress: ${{ github.event_name == 'pull_request' }} }`, so a new push supersedes a pull request's run but a later run never cancels one on `main` or a release commit (a rerun on `main` cancelled a release commit's gate in ghostget run 36521676149). That per-SHA group is for check and gate workflows only. Release and deploy workflows, and deploy or release jobs inside check workflows, keep a group without the commit SHA, such as `deploy-${{ github.ref }}` or one group per environment, with `cancel-in-progress: false`, so merges deploy one at a time in order and an older deploy never lands after a newer one. Every workflow also declares a `timeout-minutes` on every job, and `permissions: contents: read` at the top with job-level widening only where needed.
- One job named `Required` closes every check workflow: `if: always()`, `needs:` every blocking job, and a single step that fails unless each `needs.<job>.result == 'success'`, or `skipped` because the change filter below reported its inputs unchanged. Branch policy requires only `Required` (plus a provider's own automated admission status when the product depends on it). Never make CodeQL, scheduled, or advisory jobs required.
- Cache by lockfile hash and restore before install. Pull request runs only restore (`actions/cache/restore`); caches are saved only on `main` (`actions/cache/save` under `if: github.ref == 'refs/heads/main'`, `Swatinem/rust-cache@v2` with `save-if: ${{ github.ref == 'refs/heads/main' }}`, `astral-sh/setup-uv` with `save-cache` set the same way). A pull-request-scoped save is readable by no other pull request and evicts shared keys from the repository's 10 GiB cache. A repository whose CI runs only on pull requests adds a warm-cache job on push to `main` or on a schedule that restores and saves the shared keys. Use `oven-sh/setup-bun@v2` plus the restore/save pair on `~/.bun/install/cache` for Bun, and the pair instead of the `cache:` input of `actions/setup-node` or `actions/setup-python`, which also saves on pull requests. Playwright browsers are cached under `~/.cache/ms-playwright` keyed by the Playwright version.
- Keep a pull request's artifacts 1 day, since its next push replaces them: `retention-days: ${{ github.event_name == 'pull_request' && 1 || 7 }}` on every `actions/upload-artifact` step a pull request reaches. On `main`, upload only what a later step, release or report reads, and keep it no longer than that reader needs. Every artifact in a private repository counts against the organization's included Actions storage, and when that runs out every upload fails, which fails every check and release that uploads, until the month turns (30 November 2026). A job whose pull request artifacts a later run reads is marked `# cost-lint: artifact-retention` with the reason, inside the job, such as at the end of its `runs-on:` line.
- Rust: install the pinned toolchain with `dtolnay/rust-toolchain` (`rustup toolchain install` at most once per job, `--profile minimal`), set `CARGO_INCREMENTAL: 0`, `CARGO_TERM_COLOR: always`, `CARGO_NET_RETRY: 10`, `RUSTFLAGS: -D warnings` and `RUST_BACKTRACE: short` at workflow level, use `cargo nextest` or one `cargo test --workspace --locked` after a shared `cargo build --all-targets --locked`, run `clippy` and `fmt` once on Linux only, install tools with `taiki-e/install-action` or `cargo-binstall` instead of `cargo install`, and build release binaries in one job whose artifact every later job reuses. Never build the same crate twice in one workflow.
- Run the matrix Linux-first. A macOS or Windows job exists only when the product ships a native surface for that OS, runs the OS-specific tests only, and is never the only place a generic check runs. Split long serial script lists into parallel jobs that share one build artifact instead of one job that runs for twenty minutes, unless the split bills more job-minutes (see the cost rule below).
- Skip work that cannot change the result inside the workflow: a change-detection job runs `dorny/paths-filter@v4` (it needs job permission `pull-requests: read`, and `predicate-quantifier: some-with-excludes` needs v4), and jobs whose inputs did not change skip through job-level `if:`. Never put `paths`, `paths-ignore`, or `branches-ignore` on the `pull_request` trigger of the workflow that produces `Required`: a skipped workflow never reports `Required`, and the pull request can never merge. Every `uses:` pins a major tag or a SHA with a version comment, and Dependabot keeps `github-actions` current weekly, grouped as in `templates/dependabot.yml` from hraness/.github. Dependabot updates follow the repository's protected delivery workflow. Don't add a workflow that turns on auto-merge with `GITHUB_TOKEN`: merges made with that token start no workflow run on main.
- In private repositories, run compatible Linux jobs, including change filters and `Required`, on `hraness-cf` without a GitHub-hosted fallback; it may run on a shared host. A job that holds deploy, publishing, signing or store secrets (any secret but `GITHUB_TOKEN`), asks for `id-token`, `contents`, `packages` or `attestations` write, or uses an `environment` runs on `hraness-cf-isolated`, which only Cloudflare's per-job VMs serve: on a shared host, root could read a running job's secrets or change a build before it is signed and uploaded (owner decision, 24 November 2026). Public repositories run Linux jobs on GitHub-hosted `ubuntu-24.04`, which costs nothing there, so a stranger's pull request never runs on owned compute (owner decision, 24 November 2026). Private native macOS validation uses `[self-hosted, hraness-mac]`; that persistent pool stays private-only. Preserve every architecture, operating-system, container-image, signing and fresh-machine qualification gate, and qualify an equivalent execution environment before moving those jobs. Count provider compute costs next to wall time; GitHub-hosted private jobs round up to a whole minute and repeat setup. Run no macOS or Windows job without a native surface for that OS (mark it `# cost-lint: native-surface`), gate every job `Required` does not need for the change through the change filter, and order jobs so the cheapest likely failure runs first. Dependabot runs weekly with grouped updates and `open-pull-requests-limit: 1`. `scripts/ci-cost-lint.py` in hraness/.github checks these rules.
- Choose the cheapest way to run the checks a change needs: the fewest billed job-minutes, then the shortest wall time. Sharding, extra jobs and larger runners buy wall time, and are taken only when they bill no more. Measure before and after: a CI change records the previous and new median wall time of the slowest workflow in its pull request body, and in a private repository its billed job-minutes per run. Regressions that add more than a minute to `Required` are reverted forward the same day, unless every faster way to run the same checks bills more; the pull request body then names those ways and their billed job-minutes.
<!-- hraness-ci:end -->
