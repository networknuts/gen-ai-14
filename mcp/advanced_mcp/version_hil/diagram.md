# Version 4 · Human approval before card blocking

![Illustrated steps: Human approval](diagram.png)

[Open full-size PNG](diagram.png) · [Editable SVG](diagram.svg)

Keeps version 3's resource, prompt, Qdrant retrieval, and rate limit. The new check
is in the client, immediately before calling `block_card` through MCP.


A declined action never reaches the MCP server and consumes no tool-call slot.
Approval authorizes an attempt; it does not guarantee success. This terminal demo
does not persist requests or enforce approval for other clients.

For delayed admin approval, see the [production diagram](production_approval.md).
