# ADR 0001: Single-owner Python and SQLite runtime

Status: accepted existing approach, recorded 2026-12-10.

## Context and decision

The owner wants a free personal Telegram digest that learns from thumbs and runs while the PC
is off. Use Python 3.11+ standard library, local SQLite, Telegram long polling, and separate
systemd user listener/digest units on the owner's existing VPS. Store credentials in environment
variables, never project files. The [specification](../spec.md) defines the scope and data flow.

## Reasons and alternatives

This keeps a small runtime, durable preferences and no package/model subscription. A server
database adds administration without a multi-user requirement. A webhook needs an inbound endpoint
and hosting configuration that polling avoids. Paid language-model summaries add credentials,
cost and another failure mode; source excerpts plus a curated glossary meet the current free scope.
Running only on the owner's PC cannot deliver when that PC is off.

## Trade-offs

Learning uses topic/keyword weights, descriptions use heuristics, and glossary coverage is finite.
SQLite state needs protected backup and restore checks; only one listener should run. In-memory
systemd credentials disappear on reboot, so unattended recovery remains an unresolved deployment
task. This record documents the existing choice, not a claim that the VPS has been deployed.
