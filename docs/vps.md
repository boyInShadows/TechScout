# Run on the existing VPS

Templates assume **Linux, Python 3.11+, systemd, and a regular non-root SSH account**. We have not
checked your VPS yet. First check `python3 --version`, `systemctl --version`, and
`systemctl --user status`. Do not replace existing Python installations or other hosted apps.

The optional shared-channel publisher has a separate database and service/timer; see
[channel setup](channel.md). Owner resumed local publication on 2026-12-11, keeping separate picks.
VPS work still waits for restored access. On future setup, configure channel/user environment,
including TECHSCOUT_CHANNEL_WITH_DIGEST=1, and use the private digest timer for both stages. Do not
also enable the standalone channel timer for the same feed. No timer is installed by local activation.
Keep the server's clock synchronized and confirm outgoing access to Telegram, GitHub, and hnrss.org.

## Copy and check the project

After choosing the correct server/account, copy this project to `~/techScout`. Do not copy `.git`,
local `data/`, logs, or any secret as part of this source copy. Preserve the existing local state:
votes and delivery history need a separate consistent backup, isolated restore check and deliberate
migration before starting the VPS listener (see [pending tasks](pending.md)). Starting with an empty
database loses those preferences and no-repeat history. No GitHub publication is required.
Then, on the VPS:

```bash
cd ~/techScout
python3 -m unittest discover -s tests -v
python3 -m techscout demo
python3 -m techscout preview
```

Linux timezone data must include Asia/Tehran. The timer uses this IANA timezone; it does not depend
on the server's chosen local timezone. On Windows only, the preview falls back to Iran's current
UTC+03:30 offset if Python has no IANA database. If Iran changes its clock rules, install current
timezone data before relying on that fallback.

## Supply the password without a secret file

Run in an interactive **Bash** SSH session; input stays hidden and the token is not in shell history:

```bash
read -rsp 'Telegram bot token: ' TELEGRAM_BOT_TOKEN; printf '\n'
export TELEGRAM_BOT_TOKEN
read -rp 'Your numeric Telegram owner ID: ' TECHSCOUT_OWNER_ID
export TECHSCOUT_OWNER_ID
export TECHSCOUT_DB="$HOME/.local/share/techscout/techscout.sqlite3"
mkdir -p "$HOME/.local/share/techscout"
chmod 700 "$HOME/.local/share/techscout"
systemctl --user import-environment TELEGRAM_BOT_TOKEN TECHSCOUT_OWNER_ID
```

This uses environment variables only, including the user service manager's in-memory environment.
Do not put the token in `.env`, a unit file, `EnvironmentFile`, a command argument, or a repository.
Do not run `systemctl --user show-environment`, which would display it. Environment variables are
visible to sufficiently privileged processes; use a trusted VPS account.

**Reboots reset that in-memory environment.** Re-enter/import the token and owner ID after a reboot,
then restart the listener and, if needed, start today's digest service. Unattended recovery across
reboots needs a separate approved secret-injection arrangement; these templates do not write
credentials to disk. SQLite votes/history survive because their state file is on disk.

## Enable the listener and daily timer

Review the three files under `deploy/systemd/` before installing them. These commands install
only this project's user services, without changing other apps:

```bash
mkdir -p "$HOME/.config/systemd/user"
cp deploy/systemd/techscout-listener.service "$HOME/.config/systemd/user/"
cp deploy/systemd/techscout-digest.service "$HOME/.config/systemd/user/"
cp deploy/systemd/techscout-digest.timer "$HOME/.config/systemd/user/"
systemctl --user daemon-reload
systemd-analyze --user verify "$HOME/.config/systemd/user/techscout-listener.service" \
  "$HOME/.config/systemd/user/techscout-digest.service" \
  "$HOME/.config/systemd/user/techscout-digest.timer"
systemd-analyze calendar '*-*-* 09:00:00 Asia/Tehran'
systemctl --user enable --now techscout-listener.service techscout-digest.timer
systemctl --user list-timers techscout-digest.timer
```

To keep user services running after SSH logout, an administrator must enable lingering **for
this service account**, using `sudo loginctl enable-linger "$(id -un)"`. Review this with the
server owner first. No additional application port, domain, web server, or inbound rule is needed;
Telegram long polling is an outgoing connection. Do not run a second listener elsewhere.

Send `/start` in Telegram, then perform one deliberate live test:

```bash
systemctl --user start techscout-digest.service
journalctl --user -u techscout-listener.service -u techscout-digest.service -n 40 --no-pager
```

Check five cards, the 3+2 labels, source links, and all three feedback buttons. The digest starts at 09:00;
source collection takes additional seconds. `Persistent=true` catches one missed timer run when
the timer becomes available again. Outages can delay or prevent delivery; a failed digest needs
review/retry, and an ambiguous send needs the documented manual resolution.

## Updates, backup, and stopping

Keep `~/.local/share/techscout/` out of GitHub. It holds the owner ID, votes, source metadata, update
cursor, and no-repeat history; it holds no bot token. Prefer Python's
[SQLite backup API](https://docs.python.org/3/library/sqlite3.html#sqlite3.Connection.backup)
to create a consistent standalone snapshot, including committed WAL content. Do not copy only
the live database file. Stop the listener, timer and digest before the final migration snapshot
so feedback and delivery state cannot change during the move. Protect backups like the state directory.
Removing state or reverting to an old backup can cause repeats and lose recent votes.

```bash
systemctl --user disable --now techscout-listener.service techscout-digest.timer
systemctl --user stop techscout-digest.service
```

Before transferring state, restore the snapshot to a separate database, require `PRAGMA integrity_check`
to return `ok`, require no `PRAGMA foreign_key_check` rows, and compare the complete logical contents
with the snapshot. Verify the owner binding, saved votes and delivery history without printing IDs
or rows. The target state directory must have mode 700 and its files mode 600 under the service
account. Keep any existing target state until recovery is proven; never overwrite it with an empty
database. Do not run local and VPS listeners at the same time.

For rollback, stop the units first and prefer reverting code while retaining the current database
when its format is compatible. Before a format change, keep a verified snapshot and its compatible
code revision. Restore an older state only deliberately after checking subsequent deliveries and
votes: it can lose new feedback and cause repeats. Test recovery in isolation before touching the
active database. Actual VPS transfer/rollback has not been exercised yet.

Local checkpoint 2026-12-10: a protected snapshot and separate restore passed integrity, foreign-key
and complete logical comparisons. Both are under ignored `data/backups/20261210-185208/` with
current-Windows-user-only access. The live database was opened read-only for backup. This is a
local recovery checkpoint, not a transfer; take a fresh one if votes or deliveries change. Retain
it through migration acceptance; it is not automatically rotated, uploaded or deleted.

Stopping leaves state intact. To resume, restore the environment and enable the units again.
To remove the bot's stored personal data, stop it, remove only its verified state database and
WAL/SHM companions and your own backups, then unset its two service-manager environment variables
with `systemctl --user unset-environment TELEGRAM_BOT_TOKEN TECHSCOUT_OWNER_ID`. Revoke the token
in BotFather if retiring the bot; remove the corresponding Windows user variables separately.
