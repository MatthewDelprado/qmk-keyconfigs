# Master Keymap page

The artifact https://claude.ai/artifact/H2vvKgg1Ms7CHMRoAPFRFc (slug 81d730f9-92dc-490e-b089-545c84ceda5f).
Layout since 2026-12-19: a sidebar with the master and every board (dots: Symbols layers, mouse layer, anything open);
each board has its own page with status cards, how it differs from the master, the master changes since it was last
changed, and its layers drawn key by key. The master page has the status table, the rules, the change history, the
master's layers (drawn on the Kara) and the open questions.

- `fleet.json`: each board's status, the master's change history, and which boards are drawn from a readback.
- `boards.py`: draws a board from its VIA readback (every key's real legend per layer).
- `shell.css`, `main.js`: the page. Its Edit mode changes the master's keys and saves the page itself.
- `build.py OLD_PAGE.html OUT.html`: takes the state from the live page (read it with the artifact tools first, since
  the page saves itself), adds fleet.json and the drawn boards, writes page content only (the artifact tool adds the
  page skeleton). `page-content.html` is the last build.

When a board changes: update its entry in `fleet.json` (and its `drawn` readback if it has one), add a line to
`changes` if the master itself changed, rebuild, check the live version is still the one you read, then update the artifact.
