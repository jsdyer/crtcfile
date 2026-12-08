import {
  $,
  el,
  link,
  get,
  select,
  query,
  state,
  fail,
  status,
  stamp,
} from "./shared.mjs";
import { matches, events } from "./model.mjs";
async function start() {
  const [s, dates, changes] = await Promise.all(
    ["status", "decisions", "changes"].map((x) => get("./data/" + x + ".json")),
  );
  const rows = (
    await Promise.all(
      Object.keys(s.files)
        .sort()
        .reverse()
        .map((y) => get("./data/" + s.files[y])),
    )
  ).flat();
  status(s);
  $("official").href = s.source;
  $("coverage").textContent =
    s.count +
    " telecom and broadcasting Part 1 applications posted since " +
    s.first +
    ". Decision headings dated so far · " +
    s.dated +
    " of " +
    s.targets +
    " distinct English HTML decision links. Other dates come from register labels. New listings and edits are recorded from our first snapshot onward.";
  const keys = ["q", "sector", "stage", "kind"],
    p = query();
  for (const k of keys) $(k).value = p.get(k) || "";
  let id = p.get("file") || s.featured,
    found = [];
  function show() {
    const r = found.find((x) => x.id === id) || found[0];
    id = r?.id || "";
    state({
      ...Object.fromEntries(keys.map((k) => [k, $(k).value])),
      file: id,
    });
    $("pick").value = id;
    for (const b of $("list").children)
      b.setAttribute("aria-pressed", b.value === id);
    const box = $("detail");
    box.replaceChildren();
    if (!r) {
      box.append(
        el("p", "No matching files. Clear a filter or try a shorter name."),
      );
      return;
    }
    const h = el("div", null, "dark");
    h.append(
      el("div", [r.sector, r.status, r.file].join(" · "), "tag"),
      el("h2", r.subject),
      el("div", r.company),
    );
    box.append(h);
    const decision = r.docs.find((x) => x.url.endsWith("/2026-306.htm"));
    if (id === "202603464" && decision) {
      const a = el(
        "p",
        "TELUS asked for temporary relief from the device unlocking rule. The Commission received eight interventions and denied the interim request. It directed the broader policy question to the Code Harmonization proceeding. ",
      );
      a.append(link("Read Decision 2026-306", decision.url));
      box.append(a);
    }
    box.append(el("h3", "On the record"));
    const time = el("ol"),
      other = el("ul");
    for (const e of events(r, dates)) {
      const li = el("li");
      if (e.date) li.append(el("time", e.date));
      const label =
        e.label +
        (/\.zip$/i.test(e.url) && !e.label.includes("ZIP") ? " (ZIP)" : "");
      li.append(e.url ? link(label, e.url) : label);
      (e.date ? time : other).append(li);
    }
    box.append(time);
    if (other.children.length)
      box.append(el("h3", "More records without a confirmed date"), other);
    for (const c of changes.filter((x) => x.id === id).reverse()) {
      const a = el("p", stamp(c.observed) + " · " + c.fields.join(", ") + " ");
      if (c.previous)
        a.append(link("Previous register extract", "./data/" + c.previous));
      box.append(a);
    }
    box.append(
      link(
        "Download this posting year (JSON)",
        "./data/" + s.files[r.posted.slice(0, 4)],
      ),
      " · ",
      link("Official register", s.source),
    );
  }
  function filter() {
    found = rows.filter((r) => matches(r, ...keys.map((k) => $(k).value)));
    $("count").textContent =
      found.length +
      " of " +
      rows.length +
      " files · newest postings first · register checked " +
      stamp(s.checked_at);
    $("list").replaceChildren();
    select(
      "pick",
      found.map((r) => [
        r.id,
        r.number + " · " + r.company + " · " + r.subject,
      ]),
      id,
    );
    for (const r of found) {
      const b = el("button", r.subject);
      b.value = r.id;
      b.append(
        el("small", r.company),
        el("small", [r.posted, r.number, r.status].join(" · ")),
      );
      b.onclick = () => {
        id = r.id;
        show();
      };
      $("list").append(b);
    }
    show();
    const b = $("list").querySelector("[aria-pressed=true]");
    if (b) $("list").scrollTop = b.offsetTop - $("list").offsetTop;
  }
  $("pick").onchange = (e) => {
    id = e.target.value;
    show();
  };
  $("filters").oninput = filter;
  $("filters").onsubmit = (e) => e.preventDefault();
  $("filters").onreset = () =>
    setTimeout(() => {
      id = s.featured;
      filter();
    }, 0);
  filter();
}
start().catch(fail);
