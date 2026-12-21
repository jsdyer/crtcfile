import test from "node:test";
import assert from "node:assert/strict";
import { matches, events, orderFiles } from "../web/model.mjs";
const r = {
  id: "202603464",
  company: "Société",
  sector: "Telecom",
  posted: "2026-07-08",
  docs: [
    { kind: "decision", url: "d" },
    { kind: "intervention", date: "" },
  ],
};
test("bilingual names, numbers and explicit links", () => {
  assert(matches(r, "societe 2026-0346-4", "Telecom", "", "decision"));
  assert(!matches(r, "", "Broadcasting"));
});
test("unknown dates stay separate", () =>
  assert.deepEqual(
    events(r, { d: { date: "2026-11-27" } }).map((x) => x.date),
    [r.posted, "2026-11-27", ""],
  ));
test("order retains ties and puts missing deadlines last", () => {
  const a = { posted: "2025-11-01" }, b = { posted: "2025-07-20", deadline: "2025-08-01" };
  const c = { posted: "2025-07-19", deadline: b.deadline };
  const rows = [a, b, c];
  assert.deepEqual(orderFiles(rows, "oldest"), [c, b, a]);
  assert.deepEqual(orderFiles(rows, "deadline"), [b, c, a]);
  assert.deepEqual(orderFiles(rows, ""), [a, b, c]);
});
