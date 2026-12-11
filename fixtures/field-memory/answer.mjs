// Offline reader of the revision stream exported by the fixture writer.
import { readFileSync } from "node:fs";

function authorized(profile, source, query) {
  return profile.read.includes(source) &&
    (profile.expires[source] == null || query.now < profile.expires[source]);
}

function visibleLineage(observation, sources, profile, query) {
  if (!observation?.ref.startsWith("observation/")) return false;
  let key = observation.body.source;
  // The writer pins each occurrence in order. Both a missing and an extra
  // ancestor invalidate the observation even if the final root still resolves.
  for (const [ref, revision, locator] of observation.body.lineage) {
    const source = sources[key];
    if (!source || source.project !== query.project || source.ref !== ref ||
        source.locator !== locator || source.revision !== revision || !authorized(profile, key, query)) return false;
    if (query.sendTo && !(profile.send ?? []).some(g =>
      g.project === query.project && g.ref === ref && g.locator === locator && g.revision === revision &&
      g.recipient === query.sendTo && g.purpose === query.purpose && g.field === "assertion" && query.now < g.until)) return false;
    key = source.parent;
  }
  return key == null && observation.body.lineage.length > 0;
}

function project({records, sources, profiles, query}) {
  const profile = profiles[query.reader];
  const empty = {state: "unknown", assertions: []};
  if (!profile || !profile.projects.includes(query.project)) return empty;
  const history = records.filter(r => r.project === query.project && r.seq <= query.known);
  const exact = new Map(history.map(r => [r.ref + "#r" + r.rev, r]));
  const heads = new Map();
  for (const r of history) {
    if (!r.ref.startsWith("claim/")) continue;
    if (query.effective != null && (r.effective == null || r.effective > query.effective)) continue;
    // Resolve the revision before restricting platform. A narrowed revision must not
    // make the superseded, broader assertion reappear outside its new scope.
    if (!heads.has(r.ref) || heads.get(r.ref).rev < r.rev) heads.set(r.ref, r);
  }
  const assertions = [];
  for (const r of heads.values()) {
    const handle = r.ref + "#r" + r.rev;
    if (!profile.claims.includes(handle)) continue;
    if (query.sendTo && !(profile.assertionGrants ?? []).some(g => g.ref === handle && g.project === query.project &&
      g.field === "assertion" && g.recipient === query.sendTo && g.purpose === query.purpose && query.now < g.until)) continue;
    if (r.body.proposition !== query.proposition || ![query.platform, "all"].includes(r.body.platform) ||
        r.body.state === "withdrawn") continue;
    const origins = new Map();
    let visible = true;
    for (const edge of r.body.evidence) {
      const observation = exact.get(edge.ref);
      if (!visibleLineage(observation, sources, profile, query)) {
        visible = false;
        break;
      }
      const pin = observation.body.lineage.at(-1);
      const original = JSON.stringify(pin);
      if (!origins.has(original)) origins.set(original, {pin, relations: new Set()});
      origins.get(original).relations.add(edge.relation);
    }
    if (visible && origins.size > 0) {
      if (query.sendTo) {
        assertions.push({ref:handle, stance:r.body.stance});
      } else {
        const witnesses = [...origins.values()].map(w => ({pin:w.pin, relations:[...w.relations].sort()}))
          .sort((a,b) => a.pin[0] < b.pin[0] ? -1 : a.pin[0] > b.pin[0] ? 1 : 0);
        assertions.push({ref:handle, actor:r.actor, stance:r.body.stance, originals:witnesses.length,
          witnesses, state:r.body.state});
      }
    }
  }
  assertions.sort((a,b) => a.ref < b.ref ? -1 : a.ref > b.ref ? 1 : 0);
  return {state: assertions.length ? "attributed" : "unknown", assertions};
}

const payload = JSON.parse(readFileSync(0, "utf8"));
console.log(JSON.stringify(payload.queries.map(query => project({...payload, query}))));
