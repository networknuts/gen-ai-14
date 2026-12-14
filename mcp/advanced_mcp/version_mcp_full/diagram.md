# Version 1 · Tools, resource, and prompt

![Illustrated steps: Tools, resource and prompt](diagram.png)

[Open full-size PNG](diagram.png) · [Editable SVG](diagram.svg)

The client reads the resource and prompt. The model selects a tool; the client
executes it through MCP and sends the result back to the model.


Resources and prompts supply context; they do not execute banking operations.
