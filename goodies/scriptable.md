# scriptable.js

iOS home screen widget for [Scriptable](https://scriptable.app) that displays mailcheck status.

Fetches a JSON endpoint and shows a color-coded status:

- **Green** `✓ OK` — mail check passed and result is fresh
- **Orange** `⚠ STALE` — last check is older than 24 hours
- **Red** `✗ FAIL` — mail check reported failure
- **Grey** `⚠ ERROR` — could not fetch the JSON

Also displays time since last check and uptime.

## Setup

1. Install [Scriptable](https://scriptable.app) on iOS
2. Copy `scriptable.js` into Scriptable
3. Set `URL` at the top of the script to your `mailcheck.json` endpoint
4. Add a Scriptable widget to your home screen and select this script
