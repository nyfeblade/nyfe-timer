# nyfe timer

A stopwatch that files your time under the date you worked it. Single HTML file, no build,
no network, no account. Everything lives in your browser's localStorage.

## Run it

```bash
./serve.sh          # http://localhost:8787
./serve.sh 9000     # different port
```

Serve it rather than opening the file directly — `localStorage` is keyed to the origin, so
`http://localhost:8787` gives your data one stable home. Bookmark that URL.

## Use it

- Type what you're working on (optional), hit Start. Pause and resume as often as you like —
  paused time is not counted.
- Save writes the session to today. Discard throws it away.
- Click any day on the calendar to see or edit that day's entries.
- Add time by hand with the bottom row: `1h 30m`, `90m`, `1:30`, `0:45:30`, or plain `45` (minutes).
- Edit (✎) renames an entry or corrects its duration; ✕ deletes it.

Keyboard: `Space` start/pause, `S` save, `Esc` discard.

## Details worth knowing

- A session running past midnight is split at the day boundary, so each date gets the time it
  actually earned.
- A running timer survives a reload, a browser restart, or a crash — it keeps counting from when
  you started it.
- Export writes both a CSV (for spreadsheets) and a JSON backup. Import merges a JSON backup
  without duplicating entries it already has.
- Data is per-browser and per-origin. It is not synced. Export now and then if it matters.

## Tests

```bash
./tests/run.sh
```

Drives the real page in headless Chrome against a stubbed clock, so a 45-minute session across
midnight or an hour-long pause takes milliseconds to test. Covers midnight splitting, pause
accounting, reload resume, duration parsing, and per-day attribution.
