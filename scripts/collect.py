"""Keep the Commission's explicit file relationships. Never join on a company name."""

from archive import *
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlsplit, quote
from collections import defaultdict
import re, sys, html

CONFIG = read(ROOT / "config.json")


def clean(s):
    return " ".join(s.split())


def parse(s):
    return BeautifulSoup(s or "", "html.parser")


def text(s):
    return clean(parse(s).get_text(" ", strip=True))


def safe(url):
    full = urljoin(CONFIG["public"], url.strip())
    p = urlsplit(full)
    if p.scheme == "https" and p.netloc.lower() in (
        "applications.crtc.gc.ca",
        "crtc.gc.ca",
        "www.crtc.gc.ca",
        "web.crtc.gc.ca",
    ):
        return quote(full, safe=":/?%=+#&;,-._()")


def date_in(s):
    m = re.search(r"\b20\d\d-\d\d-\d\d\b", s)
    return m[0] if m else ""


def docdate(s):
    m = re.search(r"\b(\d{1,2} [A-Za-z]+ 20\d\d)\b", clean(s))
    if m:
        try:
            return datetime.strptime(m[1], "%d %B %Y").date().isoformat()
        except ValueError:
            pass
    return date_in(s)


def normalize(r):
    key = str(r["Search"]).strip()
    if not re.fullmatch(r"\d{9}", key):
        raise ValueError("Unrecognised Part 1 number " + key[:20])
    body = parse(r["Subject"])
    parts = [clean(v) for v in body.stripped_strings if clean(v)]
    telecom = r["PT"] == "Telecom"
    if not parts:
        raise ValueError("Missing application")
    number = key[:4] + "-" + key[4:8] + "-" + key[-1]
    file = parts[0] if telecom and key in parts[0] else number
    subject = parts[1] if len(parts) > 1 else parts[0]
    company = (
        parts[-1] if telecom and len(parts) > 2 else (parts[0] if not telecom else "")
    )
    docs = []
    for a in parse(r["Doc"]).select("a[href]"):
        url = safe(a["href"])
        label = clean(a.get_text(" ", strip=True))
        if not url or not label:
            continue
        kind = (
            "decision"
            if re.fullmatch(r"D\s*\d{4}-[\d-]+", label, re.I)
            else ("intervention" if "intervention" in label.lower() else "record")
        )
        if "submit" in label.lower():
            continue
        item = dict(label=label, url=url, kind=kind, date=docdate(label))
        # This register URL is malformed. The corrected ruling explicitly
        # names application 2022-0102-8. Preserve the supplied href for audit.
        if (
            key == "202201028"
            and url == "https://crtc.gc.ca/fengarchive/2022/2022-131.htm"
        ):
            item.update(
                register_url=url, url="https://crtc.gc.ca/eng/archive/2022/2022-131.htm"
            )
        if item not in docs:
            docs.append(item)
    links = [
        safe(a["href"])
        for a in body.select("a[href]")
        if "transfertoweb" in a["href"].lower()
    ]
    return dict(
        id=key,
        number=number,
        file=file,
        sector=r["PT"],
        company=company,
        subject=subject,
        french=text(r.get("SubjectFr")).split("Click on")[0][:450],
        posted=date_in(r["PostedDt"]),
        deadline=date_in(text(r["IntrDt"])),
        status=text(r["Status"]),
        application=next((x for x in links if x), ""),
        docs=docs,
    )


def ruling(raw):
    soup = parse(raw.decode("utf-8-sig", errors="replace"))
    heading = soup.select_one("main h1") or soup.h1 or soup.title
    title = clean(heading.get_text(" ") if heading else "").split("|")[0].strip()
    if not re.search(r"\b(Decision|Order|Notice of Consultation)\b", title):
        raise ValueError("No ruling heading")
    # Some Commission pages abbreviate the year. Accept it only when the
    # explicit four-digit ruling year agrees. Never use a cited case date.
    date = ""
    for p in soup.select("p"):
        for br in p.find_all("br"):
            br.replace_with("\n")
        line = "\n".join(clean(part) for part in p.get_text(" ").splitlines())
        dateline = re.search(
            r"(?m)^(?:Ottawa|Gatineau),?\s+\d{1,2} [A-Za-z]+ (?:20)?\d{2}\b", line
        )
        if not dateline:
            continue
        line = dateline[0]
        date = docdate(line)
        short = re.search(r"\b(\d{1,2} [A-Za-z]+) (\d\d)\b", line)
        if not date and short and "20" + short[2] + "-" in title:
            date = docdate(short[1] + " 20" + short[2])
        if date:
            break
    if not date:
        raise ValueError("No dated ruling heading")
    return dict(title=title, date=date)


def collect(cache=None):
    raw = (cache / "pro2").read_bytes() if cache else get(CONFIG["register"])
    rows = {}
    for r in json.loads(raw)["data"]:
        if (
            r["PT"] not in CONFIG["sectors"]
            or r["ET"] not in CONFIG["types"]
            or r["PostedDt"][:4] < str(CONFIG["first_year"])
        ):
            continue
        row = normalize(r)
        if not row["posted"] or row["id"] in rows:
            raise ValueError("Ambiguous register entry")
        rows[row["id"]] = row
    prior = read(DATA / "status.json", {})
    if not rows or len(rows) < prior.get("count", 0) * 0.8:
        raise ValueError("Register unexpectedly short")
    dates = read(DATA / "decisions.json", {})
    targets = sorted(
        {
            d["url"]
            for r in rows.values()
            for d in r["docs"]
            if d["kind"] == "decision"
            and "/eng/archive/" in d["url"]
            and d["url"].endswith(".htm")
        },
        reverse=True,
    )
    pending = [url for url in targets if url not in dates]
    if not cache:
        # Rotate failures so one unavailable document cannot block the remaining files.
        offset = prior.get("offset", 0) % max(1, len(pending))
        pending = (pending[offset:] + pending[:offset])[
            : CONFIG["decision_checks_per_run"]
        ]
    for url in pending:
        try:
            b = (
                (cache / ("ruling" + url.split("/")[-1])).read_bytes()
                if cache
                else get(url)
            )
            dates[url] = ruling(b)
        except (ValueError, OSError) as exc:
            if not cache:
                print("Decision date remains unverified", url, type(exc).__name__)
    save(DATA / "decisions.json", dates)
    files = {}
    events = read(DATA / "changes.json", [])
    old = {x["id"]: x for f in prior.get("files", {}).values() for x in read(DATA / f)}
    stamp = now()
    if prior:
        for k in sorted(set(old) | set(rows)):
            a, b = old.get(k), rows.get(k)
            if a == b:
                continue
            changes = (
                [
                    (
                        "historical import"
                        if int(b["posted"][:4]) < prior.get("first", 0)
                        else "new listing"
                    )
                ]
                if not a
                else (
                    ["absent from this register capture"]
                    if not b
                    else [field for field in b if a.get(field) != b[field]]
                )
            )
            events.append(
                dict(
                    id=k,
                    observed=stamp,
                    fields=changes,
                    previous=prior["files"].get((a or b)["posted"][:4]),
                )
            )
    groups = defaultdict(list)
    for row in sorted(
        rows.values(), key=lambda x: (x["posted"], x["id"]), reverse=True
    ):
        groups[row["posted"][:4]].append(row)
    for y, items in groups.items():
        path = f"years/{y}-{sha(dump(items))[:16]}.json"
        save(DATA / path, items)
        files[y] = path
    history = read(DATA / "editions.json", [])
    if not history or history[-1]["files"] != files:
        history.append(dict(observed=stamp, files=files, source_sha256=sha(raw)))
    save(DATA / "editions.json", history)
    save(DATA / "changes.json", events)
    finish(
        dict(
            count=len(rows),
            files=files,
            source=CONFIG["public"],
            feed=CONFIG["register"],
            featured=CONFIG["featured"],
            first=CONFIG["first_year"],
            dated=len(set(targets) & set(dates)),
            targets=len(targets),
            offset=prior.get("offset", 0) + len(pending),
            editions=len(history),
        ),
        [],
    )


if __name__ == "__main__":
    collect(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
