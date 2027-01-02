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
    listeners: {},
    addEventListener(t, fn) { (this.listeners[t] = this.listeners[t] || []).push(fn); },
    focus() {}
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
function trigger(node, type, extra) {
  const ev = Object.assign({ target: node, preventDefault() {}, key: "" }, extra || {});
  (node.listeners[type] || []).forEach(fn => fn(ev));
}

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

// Scene 7: tensor factorization / star-of-corners / parity tensor
const tf = data.tensor_factorization;
eq(tf.m_values, [2, 3, 4, 5], "star m values");
const starExpected = [[2, 7, 2, 3, 2], [3, 10, 3, 4, 6], [4, 13, 4, 5, 12], [5, 16, 5, 6, 20]];
const allocCount = { 2: 3, 3: 6, 4: 11, 5: 17 };
for (const [m, size, beta, bp, L1] of starExpected) {
  const c = tf.cases[String(m)];
  eq(c.relation_size, size, `E_${m} size`);
  eq(c.beta, beta, `beta E_${m}`);
  eq(c.bp, bp, `bp E_${m}`);
  eq(c.L1_unstratified, L1, `L1 E_${m}`);
  eq(c.unrestricted.L1_cov, m - 1, `unrestricted L1cov ${m}`);
  eq(c.unrestricted.peak, m + 1, `unrestricted peak ${m}`);
  eq(c.unrestricted.total, 2 * m + 2, `unrestricted total ${m}`);
  eq(c.unrestricted.nerve.components, 1, `unrestricted nerve c ${m}`);
  eq(c.unrestricted.nerve.H1_gf2, 0, `unrestricted nerve H1 ${m}`);
  eq(c.lossless_min.peak, m + Math.ceil(Math.sqrt(m)), `min peak ${m}`);
  eq(c.lossless_min.total, 2 * m + Math.min(...[1, 2, 3, 4, 5].map(r => r + Math.ceil(m / r))), `min total ${m}`);
  eq(c.valid_allocations.length, allocCount[m], `alloc count ${m}`);
  for (const a of c.valid_allocations) {
    eq(a.L1_cov, 0, `alloc L1cov ${m}`);
    eq(a.nerve_components, m, `alloc nerve c ${m}`);
    eq(a.nerve_H1_gf2, 0, `alloc H1 ${m}`);
  }
  eq(core.starRelation(m).length, size, `core starRelation ${m}`);
  eq(core.starBeta(m), beta, `core starBeta ${m}`);
  eq(core.starBp(m), bp, `core starBp ${m}`);
  const u = core.starAllocation(m, 1, 1);
  eq([u.peak, u.total, u.L1_cov, u.nerve.components, u.nerve.H1_gf2],
     [c.unrestricted.peak, c.unrestricted.total, c.unrestricted.L1_cov, c.unrestricted.nerve.components, c.unrestricted.nerve.H1_gf2],
     `core unrestricted allocation ${m}`);
  const opt = c.optimal_allocation;
  const a = core.starAllocation(m, opt.r, opt.s);
  ok(a.valid_lossless, `core lossless valid ${m}`);
  eq([a.peak, a.total, a.L1_cov, a.nerve.components, a.nerve.H1_gf2],
     [c.lossless_min.peak, c.lossless_min.total, 0, m, 0], `core lossless allocation ${m}`);
}
const invAlloc = core.starAllocation(5, 1, 2);
eq([invAlloc.valid_lossless, invAlloc.L1_cov, invAlloc.distinct_centre_pairs, invAlloc.nerve.components, invAlloc.nerve.H1_gf2],
   [false, 3, 2, 2, 0], "invalid allocation m=5 r=1 s=2");
const pt = tf.parity_tensor;
eq([pt.real_rank, pt.boolean_rank, pt.flatten_rank, pt.boolean_box_count, pt.boolean_max_box_size], [2, 4, 2, 4, 1], "parity tensor embedded");
const cpt = core.parityTensorRanks();
eq([cpt.real_rank, cpt.boolean_rank, cpt.flatten_rank, cpt.boolean_box_count, cpt.real_decomposition_verified], [2, 4, 2, 4, true], "core parity tensor ranks");
eq(tf.r8_cross_check.recomputed_box_closure, 4, "R8 corner closure");
eq(tf.r8_cross_check.recomputed_join_loss, 1, "R8 corner loss");
eq(tf.r8_cross_check.recomputed_ord, 2, "R8 corner ord");
eq(tf.r8_cross_check.recomputed_missing_corner, [[2, 2]], "R8 corner missing");
eq(tf.r8_cross_check.parity_E3_unstratified_join_loss, 4, "R8 parity loss");
const r12 = tf.r12_operational_anchor;
eq([r12.round34_positive_premium.min_peak_unrestricted, r12.round34_positive_premium.min_peak_lossless, r12.round34_positive_premium.peak_premium], [3, 6, 3], "R12 peak premium anchor");
eq([r12.round34_positive_premium.min_total_unrestricted, r12.round34_positive_premium.min_total_lossless, r12.round34_positive_premium.total_premium], [6, 9, 3], "R12 total premium anchor");
eq(r12.exhaustive_R3_A1.premium_peak_distribution, { "0": 72 }, "R12 R3 zero premium");
eq(r12.exhaustive_R4_grid_A1.premium_peak_distribution, { "0": 24 }, "R12 R4 zero premium");
eq(r12.witness_replay.raw_join_loss, 1, "R12 witness join loss");
eq(r12.witness_replay.conflict_order_rho, 3, "R12 witness rho");
eq(r12.witness_replay.box_nerve_H1_gf2, 0, "R12 witness nerve H1");

// Scene 8: reconstructed geometry carriers
const geo = data.geometry;
eq(geo.carrier_ids, ["torus_6x6", "rewired_torus_6x6", "cycle_36", "path_36", "binary_tree_heap_36", "random_4regular_36"], "carrier ids");
eq(geo.carrier_ids.map(id => geo.carriers[id].n), [36, 36, 36, 36, 36, 36], "carrier N");
eq(geo.carrier_ids.map(id => geo.carriers[id].edges), [72, 72, 36, 35, 35, 72], "carrier edges");
eq(geo.carrier_ids.map(id => geo.carriers[id].diameter), [6, 5, 18, 35, 9, 4], "carrier diameters");
const tor = geo.carriers.torus_6x6, rew = geo.carriers.rewired_torus_6x6;
eq(tor.degree_sequence, "4".repeat(36), "torus degree sequence");
eq(rew.degree_sequence, "4".repeat(36), "rewired degree sequence");
eq(tor.diameter, 6, "torus diameter");
eq(rew.diameter, 5, "rewired diameter");
eq(tor.ball_mean_by_radius[2], 13.0, "torus ball r2 mean");
eq(Math.round(rew.ball_mean_by_radius[2] * 10000) / 10000, 15.7222, "rewired ball r2 mean");
eq(tor.doubling_r14.r1.cover_greedy_max, 4, "torus doubling r1 max");
eq(rew.doubling_r14.r1.cover_greedy_max, 7, "rewired doubling r1 max");
eq([tor.separator_r14.lower_bound, tor.separator_r14.upper_bound_bfs_cut], [4, 8], "torus separator");
eq([rew.separator_r14.lower_bound, rew.separator_r14.upper_bound_bfs_cut], [4, 8], "rewired separator");
eq(geo.carriers.cycle_36.separator_r14.value, 2, "cycle separator");
eq(geo.carriers.path_36.separator_r14.value, 1, "path separator");
eq(geo.carriers.binary_tree_heap_36.separator_r14.value, 1, "tree separator");
eq(geo.carriers.random_4regular_36.separator_r14.upper_bound_bfs_cut, 9, "random separator upper");
eq(geo.carrier_ids.map(id => geo.carriers[id].repair.pass), [true, true, true, true, true, true], "all carrier repair pass");
eq(geo.carrier_ids.map(id => geo.carriers[id].repair.max_heal_time), [3, 3, 3, 3, 3, 3], "all carrier max heal 3");
eq(geo.carrier_ids.map(id => geo.carriers[id].code.exact_min_distance), [4, 4, 4, 4, 4, 4], "all carrier min distance 4");
eq(geo.carrier_ids.map(id => geo.carriers[id].accumulation.n_blocks_capacity), [2, 2, 6, 6, 3, 2], "accumulation capacities");
eq(geo.carrier_ids.map(id => geo.carriers[id].effective_dependence.mean_local_effective_slots), [1, 1, 1, 1, 1, 1], "local effective slots");
eq(geo.carrier_ids.map(id => geo.carriers[id].effective_dependence.syntactic_cone_radius3.mean), [23, 31.5, 7, 6.5, 9, 29], "syntactic cone means");
eq(tor.r3_reconstruction.edge_f1, 0.666667, "torus R3 F1");
eq(geo.carriers.cycle_36.r3_reconstruction.edge_f1, 1.0, "cycle R3 F1");
eq(geo.carriers.path_36.r3_reconstruction.predicted_class, "1d_ordered", "path R3 class");
eq(geo.carriers.binary_tree_heap_36.r3_reconstruction.predicted_class, "tree", "tree R3 class");
eq(tor.r3_reconstruction.exact_same_graph, true, "torus R3 same graph");
eq(geo.carriers.random_4regular_36.r3_reconstruction.exact_same_graph, false, "random R3 different seed");
eq(geo.r3_reference.length, 6, "R3 reference rows");
eq(geo.r3_reference[4].edge_f1, 0.911392, "R3 random F1");
eq(geo.r3_reference[5].edge_f1, 0.86747, "R3 rewired F1");
eq(geo.r3_boundary_controls.c4_torus_equals_q4.bijection, true, "Q4 bijection");
eq(geo.r3_boundary_controls.c4_torus_equals_q4.edges_preserved, true, "Q4 edges preserved");
eq(geo.r3_boundary_controls.grid_4x4_torus_observer.predicted_class, "low_diameter", "Q4 boundary miss");
eq(geo.r3_boundary_controls.grid_4x4_torus_observer.edge_f1, 0.571429, "Q4 boundary F1");
eq(geo.non_forcing.same_rule_hash_all_carriers, true, "same rule hash");
eq(geo.non_forcing.local_effective_slots, [1], "nonforcing local slots");
eq(geo.non_forcing.max_heal_times, [3], "nonforcing max heal times");
eq(geo.non_forcing.n_carriers, 6, "nonforcing carrier count");
eq(geo.torus_vs_rewired.degree_sequence_shared, "4".repeat(36), "torus/rewired shared degree seq");
eq([geo.torus_vs_rewired.torus_diameter, geo.torus_vs_rewired.rewired_diameter], [6, 5], "torus/rewired diameters");
eq(geo.rule.symmetric_in_neighbour_slots, true, "R14 symmetric rule");
eq(geo.rule.truth_table_entries, 1024, "R14 truth table entries");
for (const cid of geo.carrier_ids) {
  const c = geo.carriers[cid];
  const D = core.allDistances(c.adj);
  const diam = Math.max(...D.map(r => Math.max(...r)));
  eq(diam, c.diameter, `core diameter ${cid}`);
  const info = core.ballInfo(c.adj, D, 0, 2);
  const spot = c.spot_checks_center0[2];
  eq([info.ball.length, info.shell.length, info.doubling.packing_lower, info.doubling.greedy_upper, info.doubling.exact, info.doubling.half_radius],
     [spot.ball_size, spot.shell_size, spot.packing_lower, spot.greedy_upper, spot.exact, spot.half_radius],
     `core live ball/doubling ${cid}`);
}
eq(core.ballMembers(core.allDistances(tor.adj)[0], 2).length, 13, "core torus ball size r2");
eq(core.ballInfo(tor.adj, core.allDistances(tor.adj), 0, 1).ball.length, 5, "core torus ball size r1");

// Source integrity + ledger
eq(Object.keys(data.sources).length, 10, "ten sources");
eq(Object.keys(data.sources).sort(), ["wave2_L1", "wave2_L2", "wave2_L4", "wave2_L6", "wave3_R1", "wave3_R3", "wave3_R6", "wave4_R8", "wave5_R12", "wave5_R14"], "source keys");
for (const [k, s] of Object.entries(data.sources)) {
  ok(/^[0-9a-f]{64}$/.test(s.sha256), `sha256 format ${k}`);
  ok(!s.path.startsWith("/"), `relative source path ${k}`);
}
eq(data.ledger.length, 8, "ledger entries");
eq(data.schema, "computation_as_spacetime_R9_explorer_v2", "schema");

// DOM stub initialisation assertions (all panels rendered once at startup).
ok(byId["fol-diamond-status"].textContent.includes("3 slices"), "foliation panel initialised");
ok(byId["gen-scalar-status"].textContent.includes("S8"), "generativity scalar panel initialised");
ok(byId["con-status"].textContent.includes("Global section: no"), "conflict panel initialised");
ok(byId["obs-status"].textContent.includes("Passive rooted view at depth 2"), "observer panel initialised");
ok(byId["obs-twins-status"].textContent.includes("2-sheet cover"), "twins panel initialised");
ok(byId["ca-svg"].children.length >= 1, "CA SVG rendered into placeholder");
ok(byId["obs-c3c6-svg"].children.length >= 1, "observer SVG rendered");
ok(byId["tensor-status"].textContent.includes("m = 2"), "tensor panel initialised for m=2");
ok(byId["tensor-status"].textContent.includes("NOT lossless"), "tensor panel unrestricted initial state");
ok(byId["tensor-readouts"].children.length >= 8, "tensor readouts rendered");
ok(byId["tensor-svg"].children.length >= 1, "tensor matrix SVG rendered");
ok(byId["tensor-allocations"].children.length >= 2, "tensor allocation table rendered");
ok(byId["tensor-charts"].children.length >= 2, "tensor chart table rendered");
ok(byId["geo-status"].textContent.includes("Supplied carrier"), "geometry panel initialised");
ok(byId["geo-status"].textContent.includes("reachable ball |B(c,R)| = 13"), "geometry initial ball size torus r2");
ok(byId["geo-readouts"].children.length >= 8, "geometry readouts rendered");
ok(byId["geo-svg"].children.length >= 1, "geometry SVG rendered");
ok(byId["geo-carriers"].children.length === 6, "six carrier buttons rendered");
ok(byId["geo-growth"].children.length >= 2, "geometry growth table rendered");
ok(byId["geo-r3"].children.length >= 2, "geometry R3 cross-check table rendered");

// Interaction handler checks (invoke wired listeners on the stub).
const msel = byId["tensor-m"];
msel.value = "5"; trigger(msel, "change");
ok(byId["tensor-status"].textContent.includes("m = 5"), "tensor m change updates status");
ok(byId["tensor-status"].textContent.includes("NOT lossless"), "tensor unrestricted m=5 flagged not lossless");
trigger(byId["tensor-mode-lossless"], "click");
ok(byId["tensor-status"].textContent.includes("valid lossless allocation"), "tensor lossless toggle valid");
ok(byId["tensor-status"].textContent.includes("r·s = 6"), "tensor m=5 optimal r=2 s=3 rs=6");
const rsel2 = byId["tensor-r"], ssel2 = byId["tensor-s"];
rsel2.value = "1"; trigger(rsel2, "change");
ssel2.value = "2"; trigger(ssel2, "change");
ok(byId["tensor-status"].textContent.includes("NOT lossless"), "tensor invalid rs<m flagged");
ok(byId["tensor-status"].textContent.includes("L1^cov = 3"), "tensor invalid m=5 r=1 s=2 loss 3");
const geoButtons = byId["geo-carriers"].children;
eq(geoButtons.length, 6, "six live carrier buttons");
trigger(geoButtons[3], "click");
ok(byId["geo-status"].textContent.includes("path P36"), "carrier switch updates status");
ok(byId["geo-status"].textContent.includes("reachable ball |B(c,R)| = 3"), "path centre 0 R=2 ball size 3");
const rad2 = byId["geo-radius"]; rad2.value = "5"; trigger(rad2, "input");
ok(byId["geo-status"].textContent.includes("radius R=5"), "radius slider updates status");
ok(byId["geo-status"].textContent.includes("reachable ball |B(c,R)| = 6"), "path centre 0 R=5 ball size 6");
const csel2 = byId["geo-center"]; csel2.value = "18"; trigger(csel2, "change");
ok(byId["geo-status"].textContent.includes("centre v=18"), "centre select updates status");
ok(byId["geo-status"].textContent.includes("reachable ball |B(c,R)| = 11"), "path centre 18 R=5 ball size 11");
trigger(geoButtons[5], "click");
ok(byId["geo-status"].textContent.includes("random 4-regular"), "carrier switch to random 4-regular");
ok(byId["geo-status"].textContent.includes("reachable ball |B(c,R)| = 14"), "random 4-regular centre 0 R=2 ball size 14");

console.log(`test_core.mjs: ${checks} exact checks passed`);
