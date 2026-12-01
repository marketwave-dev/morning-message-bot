# Morning Message Bot (Market Wave)

Posts to Discord every **Monday–Friday** (Central time):

| Time | Message |
|---|---|
| 7:00 AM | Trading Chat Rules & Community Guidelines |
| 7:00 AM | 🚨 Scam Warning – Stay Safe |
| 7:00 AM | Welcome to Market Wave! 🌊 (onboarding checklist) |
| 8:05 AM | ⚡ Gameplan Update: Shifting Gears for Chop |

To pause a message, set `"enabled": false` in `messages.json`.

**Clickable channels / @mentions:** fill in the IDs in the `mentions` section of `messages.json`
(Discord → Settings → Advanced → turn on Developer Mode, then right-click a channel or user → *Copy ID*).
Left blank, they show as plain text.

**Adding a new time:** add the message with its `time`, then add a matching cron line in
`.github/workflows/morning-message.yml` (and map it in the `SLOT` line) — or ask Claude to do it.

Runs on **GitHub Actions** (free) instead of Replit. Nothing runs 24/7 — GitHub starts it, it posts, it exits.

## Setup (≈10 minutes)

1. **Create a private GitHub repo** and upload everything in this folder (including the `.github` folder).
2. **Get your Discord credentials** — pick one:
   - **Webhook (easiest):** Discord → channel ⚙️ *Edit Channel* → *Integrations* → *Webhooks* → *New Webhook*. Name it `Morning Message Bot`, upload the Market Wave logo, *Copy Webhook URL*.
   - **Existing bot:** copy your bot token from Replit's Secrets (or Discord Developer Portal) and the channel ID (Discord → right-click channel → *Copy Channel ID*, needs Developer Mode on).
3. **Add secrets:** GitHub repo → *Settings* → *Secrets and variables* → *Actions* → *New repository secret*:
   - `DISCORD_WEBHOOK_URL`  **or**  `DISCORD_BOT_TOKEN` + `DISCORD_CHANNEL_ID`
4. **Test:** repo → *Actions* → *Morning Message* → *Run workflow*. Choose "all" to post every message immediately.
5. **Shut down Replit** once the test works (stop the Repl / cancel the deployment so it stops billing and doesn't double-post).

## Editing messages
Edit `messages.json` in GitHub. `color` is a decimal color (yellow = 15844367, red = 15158332).

## Notes
- GitHub's scheduler can start a few minutes late at busy times (usually 7:00–7:15 AM).
- Daylight saving time is handled automatically.
- GitHub disables scheduled workflows in repos with no activity for 60 days; if you get that email, click *Enable workflow*.
