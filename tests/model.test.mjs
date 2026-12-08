import test from "node:test";
import assert from "node:assert/strict";
import { matches, events } from "../web/model.mjs";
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
