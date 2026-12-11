# Your first Telegram bot

Reusable setup instructions for a new installation. The owner has already completed local bot
setup and confirmed the first digest and votes; do not repeat token creation or reset saved state.
Unfinished work is tracked in [pending.md](pending.md); VPS setup remains unverified.

## 1. Create its Telegram identity

1. Open Telegram and find the verified **@BotFather** account: [t.me/BotFather](https://t.me/BotFather).
2. Send `/newbot`.
3. Give it a display name, such as **My Tech Scout**.
4. Choose an available username ending in `bot`, such as `yourname_techscout_bot`.
5. BotFather gives you a **token**. This is the bot's password. Keep it private; do not paste it
   into this chat, source code, a repository, or a screenshot. If exposed, revoke it with BotFather.

Telegram creates the identity; our Python program does the collecting, choosing, and remembering.
Official guide: [Telegram bots](https://core.telegram.org/bots/tutorial).

## 2. Store the token privately on Windows

Run the commands below separately. Do not paste the token at a normal `PS ...>` prompt:
PowerShell would treat it as a command. Do not add a backslash (`\`) at the end of a line.

**First, run only this line and press Enter:**

```powershell
$scoutSecret = Read-Host 'Paste the bot token (hidden)' -AsSecureString
```

Wait for `Paste the bot token (hidden):`. Paste **only the token** there and press Enter.
It should show stars or hide the characters, then return to the `PS ...>` prompt. The token is
now temporarily in memory. Do not paste other commands while the token prompt is waiting.

**Next, run each command separately, pressing Enter after each:**

```powershell
$env:TELEGRAM_BOT_TOKEN = [System.Net.NetworkCredential]::new('', $scoutSecret).Password
```

```powershell
[Environment]::SetEnvironmentVariable('TELEGRAM_BOT_TOKEN', $env:TELEGRAM_BOT_TOKEN, 'User')
```

```powershell
Remove-Variable scoutSecret
```

```powershell
cd D:\coding\projects\telegramBots\techScout
```

These commands save the token in your Windows user environment, never a token file.
Do not run commands that print your environment. New terminals receive the saved variable;
the commands above also set it in the current terminal.

## 3. Tell the program which Telegram account is yours

```powershell
python -m techscout identify
```

The program prints a temporary command such as `/start ab12cd34`. Open **your new bot's chat**
and send that exact command. The terminal prints your numeric Telegram user ID. No Telegram
message is sent by this command, and no username or message history is stored.

Save the returned ID, replacing the example number below with yours:

```powershell
$env:TECHSCOUT_OWNER_ID = '123456789'
[Environment]::SetEnvironmentVariable('TECHSCOUT_OWNER_ID', $env:TECHSCOUT_OWNER_ID, 'User')
```

The listener only accepts commands and votes from this account in its private chat. A fresh
database is required for a different owner. Do not run `identify` while the listener is running;
both use Telegram's update stream.

## 4. Try commands and delivery

```powershell
python -m techscout listen
```

Send `/start` to your bot. You should receive a short welcome. Leave this terminal running so
the bot can record button taps. In another terminal, from the project directory, run:

```powershell
python -m techscout preview
python -m techscout digest
```

`preview` prints five real picks without sending. `digest` sends today's five cards. Tap their
buttons; Telegram should show a short “Saved” message. Running `digest` again the same day sends
only unfinished cards, not another full digest. If source quotas are exhausted, try later.

Use 👍 Like for more similar picks, 👎 Dislike for fewer, and 😐 Neutral for “okay, no preference.”
Neutral clears an earlier like/dislike on that post; it does not mark its topics as unwanted.
It also keeps the post in no-repeat history. Leave the listener running while tapping buttons.

Tap **🔖 Save** to bookmark a card without rating it. Send `/saved` to list bookmarks, then
`/unsave ID` using the listed ID to remove one. Reply `/save` or `/unsave` to older personal cards.
See [bookmarks](bookmarks.md); only the owner's private bot chat can access this collection.

Your PC is only for this first check. [Move to the VPS](vps.md) for daily delivery while it is off.

If the shared channel is configured, send `/status` for its local state or `/preview` for a private
review of its proposed cards. [Owner controls](owner-controls.md) explains `/publish`, `/pause`
and `/resume`. Publishing remains disabled by default; no command here starts daily scheduling.

## If a send is uncertain

If the listener reports **HTTP 409**, another polling process may be using the same bot, or a
webhook may have been enabled. Keep one listener. A hidden copy started by an agent can conflict
with `python -m techscout listen` in your terminal; stop the extra copy, not both repeatedly.
Current code stops on 409 with a clear message instead of retrying endlessly. Older code retried
after 10 seconds, in addition to the time spent waiting on the long-poll request. Other transient
network failures still retry. See [Telegram update methods](https://core.telegram.org/bots/api#getupdates).

After code updates, press Ctrl+C in the existing listener terminal and run
`python -m techscout listen` again once. Do not open a second listener window.

A timeout can happen after Telegram already accepted a card. The bot stops rather than guessing
and duplicating it. Its error gives the Tehran date and slot, for example `2026-12-07/2`.
Stop the digest process, check that card in Telegram, then choose deliberately:

```powershell
# Card is visible, or you prefer to skip this one rather than risk a repeat:
python -m techscout resolve 2026-12-07 2 skip
# Only if you checked Telegram and the card was NOT delivered:
python -m techscout resolve 2026-12-07 2 retry
python -m techscout digest
```

Use the date/slot from your actual error and the same database. A skipped uncertain card stays
in the no-repeat history, but its buttons cannot record votes because its message ID was not
confirmed. Retrying something already visible can duplicate it. Do not resolve while a send is
still running. Reservations from older days remain excluded instead of being silently resent.
