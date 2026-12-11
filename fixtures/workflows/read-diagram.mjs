// Independent consumer of the admitted fixture corpus. It never imports a package member as code.
import { createHash } from "node:crypto";
import { lstatSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { deepStrictEqual, ok } from "node:assert";

const sha256 = (bytes) => createHash("sha256").update(bytes).digest("hex");

function pinned(folder, name, expected) {
  ok(/^[a-z][a-z0-9-]{0,47}\.(?:toml|json|js|txt)$/.test(name));
  const path = join(folder, name);
  const info = lstatSync(path);
  ok(info.isFile() && info.size <= 32768);
  const bytes = readFileSync(path);
  deepStrictEqual(sha256(bytes), expected);
  return bytes;
}

export function diagram(folder, pin) {
  const manifest = JSON.parse(pinned(folder, "manifest.json", pin));
  deepStrictEqual(manifest.format, "vapor-workflow/1");
  ok(manifest.dependencies.length <= 4);
  pinned(folder, manifest.examples.path, manifest.examples.sha256);
  for (const member of manifest.dependencies) pinned(folder, member.path, member.sha256);
  const member = manifest.definition;
  const source = new TextDecoder("utf-8", { fatal: true }).decode(pinned(folder, member.path, member.sha256));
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
  const mission = { bindings, task_plan: Object.keys(tasks).length ? {kind: "plan", body: {tasks}} : null };
  return {
    package: manifest.id, revision: pin, adoption: manifest.adoption,
    roles: definition.roles, sources: definition.sources, grants: definition.grants, steps, edges, mission,
  };
}

if (import.meta.main) {
  const [, , directory, pin] = process.argv;
  console.log(JSON.stringify(diagram(directory, pin)));
}
