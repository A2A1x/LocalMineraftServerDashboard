# Local Minecraft Server Dashboard

![Minecraft Server Dashboard: the Overview and Players tabs](docs/splash.png)

A native Windows desktop app to run and monitor your local Minecraft servers, plus the companion
[Discord bot](https://github.com/A2A1x/MinecraftServerDiscordBot) and a [playit.gg](https://playit.gg)
tunnel — all from one window. It's a Flask UI in a `pywebview` (Edge WebView2) window, packaged as a
single `.exe`.

**[Tour](#tour)** · **[Requirements](#requirements)** · **[Run](#run)** · **[Config](#config-configjson)** · **[Notes](#notes)**

## Tour

### Overview

![Overview tab](docs/overview.png)

Everything at a glance.

- **TPS, players, CPU and memory**, each with its current value over ~40 minutes of history (sampled
  every 10 s). Charts start at zero, and pointing at one reads out the value and time. TPS says when
  the server is running slow or lagging badly.
- **Console**: the live server log, with a jump to the full console.
- **Online**: who's on. Click a name to open them on the Players tab.
- **Services**: the Discord bot and playit tunnel, each with a Start / Stop.
- **Alerts**: low TPS, low disk space, crashes and idle-shutdown warnings (optionally also posted to
  Discord).

### Server

![Server tab](docs/server.png)

- **Servers**: every folder under your servers folder that has a `server.properties`, with its
  port and start script (pick one if there are several). Only one runs at a time, so while one is
  running the others offer **Switch**, which stops it first.
- **Details**: version, local address, CPU, memory, JVM threads, disk I/O, tick time and the
  5 s to 15 min TPS series from spark.
- **Online**: kick or ban anyone who's on, or click a name for everything else.
- **World backups**: one-click backup (save-off → zip → save-on, keeps the last N) and the list of
  existing zips.
- **Console**: level-coloured live log (streamed for servers the app started, tailed from
  `logs/latest.log` for ones it reconnected to), filter, pause, download `latest.log`, and a command
  box with ↑ / ↓ history. Below it are buttons for save world, clear weather, day and night.
  Reconnected servers take commands over **RCON**, and the reply shows under the log.

### Players

![Players tab](docs/players.png)

- **Roster** of everyone the server knows (usercache, ops, whitelist, bans) with search and
  All / Online / Whitelist / Ops / Banned filters. Online players sort to the top.
- **Player detail** — XP level, hearts and hunger drawn with the game's own sprites, gamemode,
  position and dimension, plus **kill / heal / feed / starve**, gamemode switch and **teleport**.
- **Inventory and ender chest** laid out like the in-game screen, with armour, offhand, stack
  counts, an enchantment shimmer and Minecraft-style hover tooltips (item name + enchantments).
  Modded items get rendered icons too, downloaded the first time you see them.
- **Op / whitelist / kick / ban** (and their undo) right from the header.
- Online players are read live over RCON; offline players come from their saved
  `playerdata/*.dat`, with the live-only actions greyed out.

### Discord Bot

![Discord Bot tab](docs/bot.png)

Start / stop the [companion bot](https://github.com/A2A1x/MinecraftServerDiscordBot), edit its
`.env` settings (channel, guild, the server it polls, poll interval) and watch its output. Your
`DISCORD_TOKEN` is kept in the `.env` and never shown.

The bot follows whichever server is running: its log path, port and RCON login come from that
server's folder, and it restarts when you switch servers. To show a modpack link, put the URL
in a `modpack.txt` in the server's folder; servers without one show no link.

### Tunnel

![Tunnel tab](docs/tunnel.png)

The playit.gg join address with a copy button, the tunnel's state, uptime and version, manual start /
stop and the agent log. The tunnel **follows the server**: it comes up when a server starts and goes
down when it stops.

### Config

![Config tab](docs/config.png)

- Pick the **servers folder** (native folder picker).
- Edit a server's **`server.properties`** — MOTD, difficulty, gamemode, player cap, view / simulation
  distance, spawn protection and toggles for PvP, hardcore, whitelist, the Nether, flight and
  command blocks. Only the values you edit are written, and unsaved edits are kept when you switch tabs.
- Set the JVM **memory** (`-Xmx` / `-Xms`) in its start script / `user_jvm_args.txt`.
- Browse and filter the installed **mods**.

### Around the app

- **Sidebar** with live status for the server, bot and tunnel, and an online-player count. It
  collapses to icons on narrow windows.
- **Top bar** with the running server, the join address (click to copy) and the power buttons that
  apply right now: **Start** the last server, **Start everything**, **Stop server** (the tunnel closes
  with it, the bot keeps running) and **Stop everything**.
- **Stopping** asks first, and can count players down in chat for 30 seconds. It is always a clean
  `stop` (world save) before any force-kill, except for a reconnected server without RCON, which can
  only be force-closed; the prompt says so.
- **Runs itself**: a scheduled daily restart, auto-restart on crash, and idle auto-shutdown when
  nobody's on. It can keep the PC awake while open (`keep_awake`).
- **Reconnects on reopen** — adopts a server or bot that's already running when you launch it again.
- **Keys:** <kbd>1</kbd>–<kbd>6</kbd> switch tabs and <kbd>/</kbd> jumps to the console command box.
  The last-open tab is remembered.

## Requirements

Windows (uses the built-in Edge WebView2 runtime), Python via the `py` launcher, and Java on
PATH for the servers. [playit.gg](https://playit.gg) is optional (tunnel controls); the
**spark** mod is optional (TPS). Some features need per-server settings in `server.properties`:
`enable-query=true` for the full player list, `enable-rcon=true` + `rcon.password` for commands
to adopted servers and TPS.

## Run

Build the app once (and again after pulling changes):

```bash
build.bat
```

This produces **`MinecraftDashboard.exe`** in the project folder — a single-file Windows app with
no console window. Double-click it, or right-click it → **Pin to Start** / **Pin to taskbar**. It
reads `config.json` / `state.json` from the folder it sits in, so keep them next to it if you move
it. Opening it while it's already running just opens another window onto the running instance.

If Windows **Smart App Control** blocks the unsigned `.exe`, run `shortcut.bat` instead: it adds a
**Minecraft Dashboard** Start Menu shortcut that launches `app.py` through the signed `pyw.exe`
(same window, no console, pinnable).

To run from source instead (development), `run.bat` installs deps and opens the app window.
Flask is bound to `127.0.0.1` only (not network-reachable). To open in a browser instead (debugging):

```bash
py app.py --web
```

## Config (`config.json`)

Copy the template and edit it (`config.json` is gitignored — it holds your machine paths):

```bash
copy config.example.json config.json
```

| Key | Meaning |
| --- | --- |
| `servers_root` | Folder holding your server folders (each with a `server.properties` + start `.bat`) |
| `bot_dir` | The Discord bot repo (used to launch `bot.py` and edit its `.env`) |
| `playit_address` | Address players join (shown in the UI), if you use playit |
| `backup_keep` | How many world backups to retain |
| `restart_time` / `auto_restart` | Daily restart `HH:MM` (blank = off); relaunch on crash |
| `tps_alert` / `disk_alert_gb` / `discord_alerts` | Alert thresholds; also post alerts to Discord |
| `idle_shutdown_min` / `idle_grace_min` | Stop the server after N min with no players (0 = off); ignore the first `idle_grace_min` after startup |
| `keep_awake` | Keep the PC awake (prevents system sleep, not the display) while the dashboard is open so the server/tunnel stay reachable; sleeps normally once closed. Windows-only |
| `playit_exe` / `playit_log` | Paths to the playit CLI and its log (defaults are the standard install) |
| `hosted_icons` | Download modded item icons from `assets.rendermite.dev` (see [Notes](#notes)) |
| `host` / `port` | Where the dashboard listens |

## Notes

- The **playit tunnel follows the server**: it comes up when a server starts and goes down
  when the server stops (so the machine isn't tunnelling to a dead origin).
- Only one server runs at a time (they default to port 25565). Starting one stops any other.
- Bot settings are written to the bot's `.env`; your `DISCORD_TOKEN` is preserved and never shown.
- Editing a **running** server's `server.properties` only takes effect on restart and may be
  overwritten when it stops — edit while stopped.
- The player-panel heart / hunger icons in `static/mc/` and the item / block icons in
  `static/items/` are Minecraft textures © Mojang / Microsoft, included for the player detail
  view. The item icons were rendered by [Rendermite](https://github.com/nodecraft/rendermite) and
  come from Nodecraft's CDN; update them for a new version with `py tools/fetch_icons.py <version>`.
- Modded item icons aren't shipped. They're downloaded from the same CDN when first viewed and kept in
  `icon-cache/`, falling back to the texture in the mod's jar. The CDN sees which modded items you
  look at (nothing about players or servers); set `hosted_icons` to `false` to use only the jars.

## Test

```bash
py test_app.py
```
