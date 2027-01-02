#!/usr/bin/env node
// R9 explorer core verification (Node built-ins only, no packages).
// Extracts the embedded data and pure core script from index.html, parses the
// DOM script for syntax, and asserts exact values against the committed data.
import fs from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const here = path.dirname(fileURLToPath(import.meta.url));
const html = fs.readFileSync(path.join(here, "index.html"), "utf8");

function extract(id) {
  const startTag = `<script id="${id}"`;
  const a = html.indexOf(startTag);
  if (a < 0) throw new Error(`missing script ${id}`);
  const open = html.indexOf(">", a);
  const close = html.indexOf("</script>", open);
  if (open < 0 || close < 0) throw new Error(`unterminated script ${id}`);
  return html.slice(open + 1, close);
}

const data = JSON.parse(extract("lab-data"));
const coreCode = extract("lab-core");
new Function(coreCode)();
const core = globalThis.R9Core;
if (!core) throw new Error("R9Core not installed");
// Execute the DOM wiring against a minimal stub to catch missing ids and
// initialisation-time runtime errors (interaction handlers are not invoked).
const ids = [...html.matchAll(/id="([^"]+)"/g)].map(m => m[1]);
function fakeNode(tag) {
  return {
    tag, children: [], attrs: {}, style: {}, textContent: "", className: "",
    hidden: false, value: "", tabIndex: 0, firstChild: null,
    appendChild(c) { this.children.push(c); this.firstChild = this.children[0]; return c; },
    removeChild(c) { this.children = this.children.filter(x => x !== c); this.firstChild = this.children[0] || null; return c; },
    setAttribute(k, v) { this.attrs[k] = String(v); },
    getAttribute(k) { return this.attrs[k] ?? null; },
    addEventListener() {}, focus() {}
  };
}
const byId = {};
for (const id of ids) byId[id] = fakeNode("div");
byId["lab-data"].textContent = extract("lab-data");
const fakeDoc = {
  getElementById(id) { if (!byId[id]) throw new Error("missing id " + id); return byId[id]; },
  createElement(t) { return fakeNode(t); },
  createElementNS(ns, t) { return fakeNode(t); },
  querySelectorAll() { return []; }
};
const fakeWin = { R9Core: core };
new Function("window", "document", extract("lab-app"))(fakeWin, fakeDoc);

let checks = 0;
function eq(actual, expected, label) {
  const a = JSON.stringify(actual), e = JSON.stringify(expected);
  checks++;
  if (a !== e) throw new Error(`${label}: expected ${e}, got ${a}`);
}
function ok(cond, label) { checks++; if (!cond) throw new Error(label); }

// Scene 1: CA spacetime
const ca = data.ca.rule80;
eq(ca.event_count, 117, "rule80 events");
eq(ca.cover_count, 296, "rule80 covers");
eq(ca.label_counts, { "0": 99, "1": 18 }, "rule80 labels");
eq(ca.defect_count, 18, "rule80 defect size");
eq(ca.defect_width, 2, "rule80 defect width");
eq(ca.defect_height, 9, "rule80 defect height");
eq(ca.foliations.F1.slice_count, 9, "F1 slices");
eq(ca.foliations.F1.fiber_sizes, [13, 13, 13, 13, 13, 13, 13, 13, 13], "F1 sizes");
eq(ca.foliations.F2.slice_count, 27, "F2 slices");
eq(Math.min(...ca.foliations.F2.fiber_sizes), 2, "F2 min size");
eq(Math.max(...ca.foliations.F2.fiber_sizes), 7, "F2 max size");
ok(ca.foliations.F1.linked_foliation && ca.foliations.F2.linked_foliation, "both linked");
ok(ca.foliations.F1.linear_extension && ca.foliations.F2.linear_extension, "both linear extensions");
ok(JSON.stringify(ca.foliations.F1.slices) !== JSON.stringify(ca.foliations.F2.slices), "distinct partitions");
eq(core.caEventList(ca).length, 117, "core event list");
eq(core.caEventList(ca).filter(e => e.label === 1).length, 18, "core label-1 count");
eq(data.ca.l1.families.length, 5, "five L1 families");
eq(data.ca.l1.rule90_rule110.identical_template_edge_set, true, "same template edge set");
eq(data.ca.l1.rule90_rule110.template_edges_each, 7320, "template edges");

// Scene 2: foliations
const dia = data.foliations.diamond_retiming;
eq(dia.num_slices_sync, 3, "diamond sync slices");
eq(dia.num_slices_seq, 4, "diamond seq slices");
eq(dia.simultaneous_pairs_sync, 1, "diamond sync simultaneous");
eq(dia.simultaneous_pairs_seq, 0, "diamond seq simultaneous");
eq(dia.linear_extensions_count_unchanged, 2, "diamond linear extensions");
eq(dia.sync_and_seq_induce_same_foliation, false, "sync vs seq differ");
eq(dia.sync_and_reparameterised_induce_same_foliation, true, "retiming same foliation");
eq(data.foliations.n_poset_hidden.cover_preserving_foliations.length, 1, "one cover-preserving foliation");
eq(data.foliations.n_poset_hidden.is_cutset_meets_every_maximal_chain, false, "N strict slice not cutset");
eq(data.foliations.examples.length, 5, "five L2 examples");

// Scene 3: generativity
const g = data.generativity;
eq(g.n_examples, 480, "R1 examples");
eq(g.n_seeds_per_family, 40, "R1 seeds");
eq(g.horizons, [4, 6, 8, 10, 12], "R1 horizons");
eq(g.families.length, 12, "R1 families");
eq(g.families.filter(f => f.role === "positive").length, 3, "R1 positives");
eq(g.families.filter(f => f.role === "sterile").length, 8, "R1 sterile");
eq(g.families.filter(f => f.role === "boundary").length, 1, "R1 boundary");
for (const name of ["POS-C8", "POS-VN", "POS-GENRAF"]) {
  eq(g.families.find(f => f.name === name).composite_accepts, 40, `${name} accepts`);
}
for (const f of g.families.filter(f => f.role === "sterile")) eq(f.composite_accepts, 0, `${f.name} rejects`);
eq(g.families.find(f => f.name === "NEG-TOWER").composite_accepts, 40, "tower boundary accepts");
eq(g.composite.tpr, 1.0, "R1 TPR");
eq(g.composite.tnr, 1.0, "R1 TNR");
eq(g.composite.ba, 1.0, "R1 BA");
eq(g.composite.ba_ci_low, 0.9913, "R1 Wilson lower");
eq(g.composite.boundary_tower_accepts, 40, "R1 tower");
eq(g.verdicts, { "H-GEN-D": "refuted", "H-GEN-F": "supported", "H-GEN-O": "refuted" }, "verdicts");
eq(g.scalars.length, 12, "12 scalars");
eq(g.scalars.filter(s => s.survives_controls_and_gadget).map(s => s.id), ["S8"], "only S8 survives");
eq(g.scalars.find(s => s.id === "S8").gadget_max_abs_delta, 0.0, "S8 gadget delta");
eq(g.scalars.find(s => s.id === "S6").one_sided_separator, true, "S6 separates");
eq(g.scalars.find(s => s.id === "S6").gadget_max_abs_delta, 1.0442, "S6 gadget delta");
eq(g.blinding.balanced_accuracy, 0.9938, "blinding BA");
eq(g.blinding.accepted, false, "blinding rejected");

// Scene 4: conflict / contextuality
const c = data.conflict;
eq(c.parity_triangle.global_count, 0, "triangle global");
eq(c.parity_triangle.per_edge_counts, [4, 4, 4], "triangle edges");
eq(c.parity_triangle.per_pair_counts, { "0+1": 2, "0+2": 2, "1+2": 2 }, "triangle pairs");
eq(c.parity_triangle.assignments.length, 8, "triangle assignments");
eq(c.parity_square.global_count, 2, "square global");
eq(c.parity_square.total_assignments, 16, "square assignments");
eq(c.k4.total_assignments, 81, "K4 assignments");
eq(c.k4.proper_count, 0, "K4 proper");
eq(Object.values(c.k4.edge_deleted_proper_counts), [6, 6, 6, 6, 6, 6], "K4 edge-deleted");
eq(c.join_tree.global_section_count, 24, "join tree sections");
eq(c.parity_tensor.real_rank, 2, "tensor real rank");
eq(c.parity_tensor.boolean_rank, 4, "tensor boolean rank");
const counts = core.triangleCounts(data);
eq(counts.global, 0, "core triangle global");
eq(counts.perEdge, [4, 4, 4], "core triangle edges");
eq(counts.perPair, { "0+1": 2, "0+2": 2, "1+2": 2 }, "core triangle pairs");
eq(core.triangleVerdict([0, 0, 1], data).all, false, "core triangle assignment");
eq(core.triangleVerdict([0, 0, 0], data).sat, [1, 1, 0], "core triangle sat");
ok(!core.k4Proper([0, 1, 2, 0]), "K4 repeated color improper");
ok(!core.k4Proper([0, 1, 2, 2]), "K4 pair equal improper");
ok(!core.k4Proper([0, 1, 2, 1]), "K4 v1=v3 improper");

// Scene 5: observer / covering twins
const o = data.observer;
eq(o.c3c6.C3_active_return_time, 3, "C3 return");
eq(o.c3c6.C6_active_return_time, 6, "C6 return");
eq(o.c3c6.view_depth_2, "((())(()))", "depth-2 view code");
eq(o.c3c6.single_lift_cut.min_depth_that_distinguishes, 3, "cut depth");
eq(o.c3c6.fibre_symmetric_cut.views_equal_all_depths_0_to_8, true, "fibre symmetric equal");
const tw = o.twins;
eq(tw.base.num_events, 4, "base events");
eq(tw.base.num_configurations, 6, "base configs");
eq(tw.sheet2.num_events, 8, "2-sheet events");
eq(tw.sheet2.num_configurations, 11, "2-sheet configs");
eq(tw.sheet2.num_maximal_events, 2, "2-sheet maximal");
eq(tw.sheet2.num_conflict_pairs, 16, "2-sheet conflict pairs");
eq(tw.sheet3.num_events, 12, "3-sheet events");
eq(tw.sheet3.num_configurations, 16, "3-sheet configs");
eq(tw.sheet3.num_maximal_events, 3, "3-sheet maximal");
eq(tw.sheet3.num_conflict_pairs, 48, "3-sheet conflict pairs");
eq(tw.fibres_2, { a: 2, b: 2, c: 2, d: 2 }, "2-sheet fibres");
eq(tw.fibres_3, { a: 3, b: 3, c: 3, d: 3 }, "3-sheet fibres");
eq(tw.same_past_views, true, "same past views");
eq(tw.twisted_control, false, "twisted control rejected");
eq(tw.no_single_history.has_global_configuration_of_all_events, false, "no single history");
eq(tw.conflict_hereditary, false, "oriented conflict caveat");
eq(core.patternAtDepth(0), "()", "pattern depth 0");
eq(core.patternAtDepth(2), "((()))", "pattern depth 2");

// Source integrity + ledger
eq(Object.keys(data.sources).length, 6, "six sources");
for (const [k, s] of Object.entries(data.sources)) {
  ok(/^[0-9a-f]{64}$/.test(s.sha256), `sha256 format ${k}`);
  ok(!s.path.startsWith("/"), `relative source path ${k}`);
}
eq(data.ledger.length, 6, "ledger entries");
eq(data.schema, "computation_as_spacetime_R9_explorer_v1", "schema");

// DOM stub initialisation assertions (all panels rendered once at startup).
ok(byId["fol-diamond-status"].textContent.includes("3 slices"), "foliation panel initialised");
ok(byId["gen-scalar-status"].textContent.includes("S8"), "generativity scalar panel initialised");
ok(byId["con-status"].textContent.includes("Global section: no"), "conflict panel initialised");
ok(byId["obs-status"].textContent.includes("Passive rooted view at depth 2"), "observer panel initialised");
ok(byId["obs-twins-status"].textContent.includes("2-sheet cover"), "twins panel initialised");
ok(byId["ca-svg"].children.length >= 1, "CA SVG rendered into placeholder");
ok(byId["obs-c3c6-svg"].children.length >= 1, "observer SVG rendered");

console.log(`test_core.mjs: ${checks} exact checks passed`);
