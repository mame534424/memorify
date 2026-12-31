# Read Saved Messages with Telethon (user session), not the Bot API

Telegram bots cannot see a user's Saved Messages, so Memorify logs in as the user through Telegram's MTProto API using Telethon, read-only and limited to the Saved Messages chat. The user's session is stored encrypted and can be revoked from the app or from Telegram's Devices settings. A BotFather bot is still used for verifying Telegram login and for sending notifications and questions.

## Considered Options

- **Forward posts to a bot**: official and safe, but gives no way to scan existing Saved Messages or detect new ones automatically.
- **Upload a Telegram Desktop export (JSON)**: safe and good for a one-time backlog, but not live. Kept as a possible fallback for users who won't connect a session.

## Consequences

- The server holds a credential that can access a user's whole Telegram account, so encryption, minimal scope, and a clear revoke path are required before opening to the public.
- Telegram may throttle reads (FloodWait), so scanning must be paced and resumable.
- Rollout is invite-only testers first, then public.
