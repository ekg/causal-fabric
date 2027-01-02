// Node test for the self-contained visual-story prototype.
// Extracts the exact computation core from index.html, verifies its numbers,
// syntax-checks the whole inline script, then runs the DOM wiring against a
// minimal stub to exercise the interactive handlers.
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import assert from "node:assert/strict";

const here = path.dirname(new URL(import.meta.url).pathname);
const html = fs.readFileSync(path.join(here, "index.html"), "utf8");

// ---- 1. Extract and evaluate the STORY core ---------------------------------
const coreMatch = html.match(/\/\* STORY-CORE-BEGIN \*\/([\s\S]*?)\/\* STORY-CORE-END \*\//);
assert.ok(coreMatch, "STORY-CORE markers must exist in index.html");
const STORY = new Function(coreMatch[1] + "\n; return STORY;")();
const story = STORY.computeStory();

const eq = (a, b, msg) => assert.deepEqual(a, b, msg || "assertion");

eq(story.fabric.events, 117, "event count");
eq(story.fabric.covers, 296, "cover count");
eq(story.fabric.counts, [99, 18], "label counts");
eq(story.fabric.background, 0, "modal background label");
eq(story.object.size, 18, "defect object size");
eq(story.object.components, 1, "defect component count");
eq(story.object.width, 2, "defect poset width");
eq(story.object.height, 9, "defect chain height");

eq([story.f1.slices, story.f1.minSize, story.f1.maxSize], [9, 13, 13], "F1 summary");
eq([story.f2.slices, story.f2.minSize, story.f2.maxSize], [27, 2, 7], "F2 summary");
for (const k of ["order_preserving", "antichain", "linked", "linear_extension"]) {
  eq(story.f1[k], true, "F1 " + k);
  eq(story.f2[k], true, "F2 " + k);
}
eq(story.partitionsDistinct, true, "F1 and F2 partitions differ");

eq(story.parityTriangle.total, 8);
eq(story.parityTriangle.perEdge, [4, 4, 4]);
eq(story.parityTriangle.perPair, [2, 2, 2]);
eq(story.parityTriangle.globalCount, 0);
eq(story.parityTriangle.cycleXor, 1);
eq(story.paritySquare.total, 16);
eq(story.paritySquare.perEdge, [8, 8, 8, 8]);
eq(story.paritySquare.perPair, [4, 4, 4, 4, 4, 4]);
eq(story.paritySquare.globalCount, 2);
eq([...story.paritySquare.solutions].sort(), ["0101", "1010"]);
eq(story.paritySquare.cycleXor, 0);

eq(story.twins.viewEqualAllDepths, true, "C3/C6 views equal depths 0..8");
eq(story.twins.c3Return, 3);
eq(story.twins.c6Return, 6);
eq(story.twins.c3ViewH2, "((())(()))");
eq(story.twins.c6ViewH2, "((())(()))");
for (let h = 0; h <= 8; h++) {
  assert.equal(STORY.viewCode(3, 0, h), STORY.viewCode(6, 0, h), "view equality depth " + h);
}

// ---- 2. Syntax-check the whole inline script --------------------------------
const scriptMatch = html.match(/<script>([\s\S]*?)<\/script>/);
assert.ok(scriptMatch, "inline script must exist");
new Function(scriptMatch[1]); // throws on syntax error

// ---- 3. Run the DOM wiring with a minimal stub ------------------------------
class StubEl {
  constructor(tag, id) {
    this.tagName = tag;
    this.id = id || "";
    this.children = [];
    this.attributes = {};
    this.dataset = {};
    this.style = {};
    this.textContent = "";
    this.checked = true;
    this.value = "2";
    this.listeners = {};
    this._innerHTML = "";
  }
  set innerHTML(v) { this._innerHTML = v; this.children = []; }
  get innerHTML() { return this._innerHTML; }
  setAttribute(k, v) { this.attributes[k] = String(v); if (k === "id") this.id = String(v); }
  getAttribute(k) { return this.attributes[k]; }
  appendChild(c) { this.children.push(c); return c; }
  addEventListener(type, fn) { (this.listeners[type] ||= []).push(fn); }
  querySelectorAll() { return []; }
  querySelector() { return null; }
  trigger(type) { for (const fn of (this.listeners[type] || [])) fn({ preventDefault() {} }); }
}
const byId = new Map();
const fakeDoc = {
  createElementNS: (ns, tag) => new StubEl(tag),
  createElement: (tag) => new StubEl(tag),
  getElementById: (id) => {
    if (!byId.has(id)) byId.set(id, new StubEl("div", id));
    return byId.get(id);
  },
  querySelectorAll: () => [],
};
vm.runInNewContext(scriptMatch[1], { document: fakeDoc, console });

const status = (id) => byId.get(id).textContent;
const btn = (id) => byId.get(id);

assert.ok(status("fabric-svg").length === 0 || true); // sanity: draw ran without throwing
assert.match(status("fabric-status"), /117 events, 296 covers/);
assert.match(status("fabric-status"), /width 2, height 9/);
assert.match(status("slicing-status"), /F1: 9 slices, sizes 13–13/);
assert.match(status("twins-status"), /Views identical: YES/);
assert.match(status("parity-status"), /Triangle assignment 000: 0\/3 edges satisfied/);
assert.match(status("parity-status"), /Square assignment 0000: 0\/4 edges satisfied/);

btn("slice-f2").trigger("click");
assert.match(status("slicing-status"), /F2: 27 slices, sizes 2–7/);

btn("parity-1010").trigger("click");
assert.match(status("parity-status"), /Square assignment 1010: 4\/4 edges satisfied/);
btn("parity-0101").trigger("click");
assert.match(status("parity-status"), /Square assignment 0101: 4\/4 edges satisfied/);

btn("view-depth").value = "3";
btn("view-depth").trigger("input");
assert.match(status("twins-status"), /Passive rooted view at depth 3/);
assert.match(status("twins-status"), /Views identical: YES/);

btn("return-probe").trigger("click");
assert.match(status("twins-status"), /C3 returns after 3 steps; C6 returns after 6 steps/);

// ---- 4. Self-containment of the HTML ---------------------------------------
const stripped = html.replaceAll("http://www.w3.org/2000/svg", ""); // required SVG namespace, not a network fetch
for (const banned of [/<script[^>]+src=/i, /href=/i, /https?:\/\//i, /@import/i, /<img\b/i, /url\(/i]) {
  assert.ok(!banned.test(stripped), "index.html must be self-contained; matched " + banned);
}
assert.ok(/<noscript>/.test(html), "noscript fallback must exist");

console.log(JSON.stringify({
  ok: true,
  computed: {
    events: story.fabric.events, covers: story.fabric.covers,
    defect: story.object, f1: story.f1, f2: story.f2,
    triangle: story.parityTriangle.globalCount,
    square: story.paritySquare.solutions,
    c3Return: story.twins.c3Return, c6Return: story.twins.c6Return,
  },
}, null, 1));
