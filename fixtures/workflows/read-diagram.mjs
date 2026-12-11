// Independent consumer of the admitted fixture corpus. It never imports a package member as code.
import { createHash } from "node:crypto";
import { closeSync, constants, fstatSync, lstatSync, openSync, readSync } from "node:fs";
import { join } from "node:path";
import { deepStrictEqual, ok } from "node:assert";

const sha256 = (bytes) => createHash("sha256").update(bytes).digest("hex");

function pinned(folder, name, expected) {
  ok(/^[a-z][a-z0-9-]{0,47}\.(?:toml|json|js|txt)$/.test(name));
  const path = join(folder, name);
  const fd = openSync(path, constants.O_RDONLY | constants.O_NOFOLLOW | constants.O_NONBLOCK);
  try {
    const info = fstatSync(fd);
    ok(info.isFile() && info.size <= 32768);
    const buffer = Buffer.alloc(32769);
    let offset = 0;
    while (offset < buffer.length) {
      const count = readSync(fd, buffer, offset, buffer.length - offset, null);
      if (count === 0) break;
      offset += count;
    }
    ok(offset <= 32768);
    const bytes = buffer.subarray(0, offset);
    deepStrictEqual(sha256(bytes), expected);
    return bytes;
  } finally {
    closeSync(fd);
  }
}

export function diagram(folder, pin) {
  ok(lstatSync(folder).isDirectory());
  const rawManifest = pinned(folder, "manifest.json", pin);
  const manifest = JSON.parse(rawManifest);
  let totalBytes = rawManifest.length;
  const memberBytes = (entry) => {
    const bytes = pinned(folder, entry.path, entry.sha256);
    totalBytes += bytes.length;
    ok(totalBytes <= 98304);
    return bytes;
  };
  deepStrictEqual(manifest.format, "vapor-workflow/1");
  ok(manifest.dependencies.length <= 4);
  memberBytes(manifest.examples);
  for (const member of manifest.dependencies) memberBytes(member);
  const member = manifest.definition;
  const source = new TextDecoder("utf-8", { fatal: true }).decode(memberBytes(member));
  const definition = member.path.endsWith(".toml") ? Bun.TOML.parse(source) : JSON.parse(source);
  ok(definition.steps.length <= 64);
  const edges = [];
  const steps = definition.steps.map((step) => {
    const effects = [];
    for (const [effectId, operation] of Object.entries(step.effects).sort(([a], [b]) => a < b ? -1 : a > b ? 1 : 0)) {
      effects.push({ operation, reference: [manifest.id, pin, step.id, effectId] });
    }
    for (const prerequisite of step.after) {
      edges.push({ from: prerequisite.step, to: step.id, guard: prerequisite.guard });
    }
    return {
      id: step.id, label: step.label, role: step.role, primitive: step.primitive,
      inputs: step.inputs, outputs: step.outputs, join: "all", on_failure: step.on_failure,
      wait: step.wait, grants: step.grants, effects,
    };
  });
  const tasks = {};
  const bindings = {};
  for (const step of steps) {
    const key = step.id;
    if (step.primitive === "program.task") {
      tasks[key] = edges.filter(edge => edge.to === key).map(edge => edge.from);
      bindings[key] = { entry: "task.done", body_name: key };
    } else if (step.primitive === "mission.checkpoint") {
      const question = step.effects.find(e => e.operation === "forum.ask");
      const next = step.wait.kind === "event"
        ? { kind: "event", key: step.wait.key }
        : { kind: "question", question_id_from: question.reference };
      bindings[key] = { next_wake: next };
    } else if (step.primitive === "mailbox.entry") {
      bindings[key] = { entry: step.wait.key };
    } else if (step.primitive === "mission.decision") {
      bindings[key] = { command: "decision.ask@1", answer_entry: "decision.answered", role: step.role };
    } else if (step.primitive === "mission.pass") {
      bindings[key] = { requires: "mission_pass_admission" };
    } else {
      bindings[key] = { unknown: "discovered_during_run" };
    }
  }
  const hasPlan = Object.keys(tasks).length > 0;
  const program = hasPlan ? {
    sha256: "5eae506887137aa127ca0b7782d86da5f83d2d9d48e795f881310355d29036ac",
    concurrency: 2,
    possible_effects: {ready_task: "session.start@1", all_tasks_terminal: "notify@1", cyclic_input: "decision.ask@1"},
  } : null;
  const mission = { bindings, task_plan: hasPlan ? {kind: "plan", body: {tasks}} : null, program };
  return {
    package: manifest.id, revision: pin, adoption: manifest.adoption,
    roles: definition.roles, sources: definition.sources, grants: definition.grants, steps, edges, mission,
  };
}

if (import.meta.main) {
  const [, , directory, pin] = process.argv;
  console.log(JSON.stringify(diagram(directory, pin)));
}
