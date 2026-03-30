## Summary

Fix `twscrape`'s XClientTxId script manifest parsing for the current X frontend.

`get_scripts_list()` currently assumes an older webpack chunk manifest shape:

```python
text.split('e=>e+"."+')[1].split('[e]+"a.js"')[0]
```

That no longer matches the current HTML/runtime served by X, which now exposes the chunk mapping through a `g.u=e=>...` manifest.

As a result, live requests fail before `twscrape` can fetch the `ondemand.s` script needed to compute `x-client-transaction-id`.

## Bug

### Current behavior

Against the current X frontend, `XClIdGen.create()` fails in `get_scripts_list()` with:

```text
IndexError: list index out of range
```

That failure prevents `twscrape` from generating the transaction id used for signed requests, so API calls fail before authentication/session validity can even be evaluated.

### Why it happens

`get_scripts_list()` only supports the legacy manifest format that looks like:

```text
e=>e+"."+{"chunk":"hash"}[e]+"a.js"
```

The current X frontend uses a different runtime pattern:

```text
g.u=e=>(({20113:"ondemand.s",...}[e]||e)+"."+{20113:"0dbf75d",...}[e]+"a.js")
```

So the existing split-based parser never finds the expected substring and crashes.

## Reproduction

### Environment

- Fresh clone of `main`
- Python 3.11
- Current X frontend as of 2026-03-30

### Steps

1. Install the package from current `main`.
2. Run a live request path that needs `XClIdGen`, for example:

```python
import asyncio
from twscrape.xclid import XClIdGen

asyncio.run(XClIdGen.create())
```

3. Observe the failure:

```text
File ".../twscrape/xclid.py", line ...
  scripts = text.split('e=>e+"."+')[1].split('[e]+"a.js"')[0]
IndexError: list index out of range
```

This also breaks normal API usage that depends on that code path, for example:

```python
from twscrape import API

async def main():
    api = API("accounts.db")
    await api.user_by_login("x")
```

## Fix

This change keeps the legacy parser path intact and adds a fallback parser for the current `g.u=e=>...` manifest format.

### What changed

- Added `_parse_current_manifest()` to parse the current X runtime manifest.
- Kept the old JSON-based parser for the legacy format.
- If the legacy format is not present, `get_scripts_list()` now falls back to the current manifest parser instead of failing with `IndexError`.

### Why this is safe

- The old behavior is preserved for the original manifest shape.
- The new behavior only activates when the old shape is absent.
- Added regression tests for both formats.

## Tests

Added:

- `test_get_scripts_list_parses_legacy_manifest`
- `test_get_scripts_list_parses_current_manifest`

These verify that both manifest shapes produce the expected `abs.twimg.com` script URLs, including the `ondemand.s` chunk needed by `parse_anim_idx()`.
