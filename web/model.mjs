import { fold } from "./shared.mjs";
export function matches(r, q, sector, stage, kind) {
  const hay = fold(
    [
      r.number,
      r.id,
      r.file,
      r.company,
      r.subject,
      r.french,
      ...r.docs.map((x) => x.label),
    ].join(" "),
  );
  return (
    (!sector || sector === r.sector) &&
    (!stage || stage === r.status) &&
    (!kind || r.docs.some((d) => d.kind === kind)) &&
    fold(q)
      .trim()
      .split(/\s+/)
      .every(
        (w) =>
          hay.includes(w) ||
          (/^\d[-\d]+$/.test(w) && r.id.includes(w.replaceAll("-", ""))),
      )
  );
}
export function events(r, dates) {
  return [
    {
      date: r.posted,
      label:
        "Application posted" + (r.application ? " · Open filing (ZIP)" : ""),
      url: r.application,
    },
    ...(r.deadline
      ? [{ date: r.deadline, label: "Listed intervention deadline" }]
      : []),
    ...r.docs.map((d) => ({
      ...d,
      date: dates[d.url]?.date || d.date,
      label: dates[d.url]?.title || d.label,
    })),
  ].sort((a, b) => (a.date || "9999").localeCompare(b.date || "9999"));
}

export function orderFiles(rows, order) {
  // The register arrives newest first. Preserve source order for tied dates.
  if (order === "oldest") return [...rows].sort((a, b) => a.posted.localeCompare(b.posted));
  if (order === "deadline")
    return [...rows].sort((a, b) => (b.deadline || "").localeCompare(a.deadline || ""));
  return rows;
}
