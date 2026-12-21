# [CRTC File](https://coolcode.ca/crtcfile/)

Follow a CRTC application from its posting to the intervention deadline, public submissions and any linked decisions. Search by company, subject or file number.

<!-- coolcode:guide -->
Open the TELUS device unlocking file, follow the intervention links and read the decision. Open the annual chart to compare posting years for a company and select a bar to see its files.
<!-- /coolcode:guide -->

Sort files by newest or oldest posting, or by the latest listed deadline.
Undated deadlines fall last. Confirm current deadlines on the official register.
Use Previous and Next to step through the filtered records. Sharing retains
the order and selected application, including when browsing from a phone.

By Jeffrey Dyer. Free access without an account. The public interface reads saved files. Searches stay in the browser. Shared URLs can contain the selection.

## Expand or customize

Edit config.json to change the register scope. This collection follows the CRTC English public proceedings list, telecom and broadcasting Part 1 entries posted from 2011. French subject text is searchable when supplied. The Commission retains rights to its records. We retain factual index fields and point directly to public filings without copying submissions or contact lists.

scripts/collect.py uses the nine-digit application key, validates uniqueness and refuses unexpectedly short registers. It saves content-addressed annual files, records changed fields and links the preceding snapshot. The December 2026 backfill labels pre-2022 records as historical imports. The chart counts distinct applications by posting year within the other active filters. The earliest and latest years can be partial. Absence means only absence from the capture. On December 8, 2026 we corrected the broken register link for 2022-0102-8 after checking the application number in Broadcasting Decision 2022-131. Its original link remains in register_url. The resulting docs change records our correction. The separate decision index progressively checks dated English HTML headings (including an occasional consultation notice under a decision code) in bounded batches. Unverified dates stay blank. The TELUS annotation is a manual reading of Decision 2026-306. Recheck that ruling when editing it.

## Collection and publication

The GitHub Actions schedule is `19 13 * * *` in UTC. Manual runs use the same writer lock. A push builds the saved archive offline. Pull requests cannot update the archive. The workflow checks out current main after acquiring the lock, validates the files, tests the site, then pushes the archive without force. A conflicting push fails safely and the recovery artifact preserves the attempted files. Review and merge only missing observations against the current archive. A skipped or delayed run cannot establish what happened during a gap.

Install Python 3.12, Node 24 and the dependencies in `requirements.txt`. Run `python scripts/collect.py` for an online update. Review changes in `web/data`. Run `python -m unittest discover -s tests`, `node --test tests/*.test.mjs`, then `python scripts/build.py`. Install `tests/browser-requirements.txt` and Playwright Chromium and run `python tests/browser_smoke.py`. Serve `dist/` locally with `python -m http.server -d dist`. GitHub Pages publishes the validated main build. Keep Pages set to GitHub Actions and grant the existing CoolCode watchdog App repository access if its installation is selective.

Source records retain their publishers’ terms. CoolCode is independent of the publishers. Status times describe the checks. The dates shown beside individual records describe the evidence.
