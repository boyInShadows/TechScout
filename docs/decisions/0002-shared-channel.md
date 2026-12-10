# ADR 0002: Separate shared channel feed

Status: accepted owner choice, 2026-12-10.

## Decision

Publish a shared feed to @techScoutt with a separate SQLite database and bound numeric channel ID.
Reuse the existing card renderer and durable delivery implementation. Default channel selection
uses the original core interests, never private like/dislike weights. Keep private feedback owner-only.
Channel reactions are Telegram community feedback, not personal preference data stored by TechScout.

## Reasons and alternatives

The owner wants new subscribers to browse earlier channel posts and explicitly chose a separate
shared feed over publishing their personal five picks. Separate files reuse the current schema
without migrating private data or redesigning every delivery key for multiple destinations.
Role/destination guards reject accidental private-file reuse and retargeting. Existing private
messages/history remain private; selected historical backfill is a separate optional action.

## Consequences

Channel and private source pools may overlap, but preference weights and no-repeat histories are
independent. Each database needs backup and recovery. Public publication checks current posting
rights and validates response destination. Anonymous channel reactions cannot reliably identify
individual tastes; subscriber profiles, community learning and admin extras are future choices.
The channel archives posts on Telegram; collection/posting still needs a running PC or VPS.

Owner follow-up 2026-12-11: retain the separate shared picks, and publish them in the same run
as private digest when TECHSCOUT_CHANNEL_WITH_DIGEST=1. This resumes public publication, preserves
independent preference/history state and channel pause, and does not resume VPS/timer setup.
