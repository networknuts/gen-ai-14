# Version 3 · Shared tool-call budget

![Illustrated steps: Rate limiting](diagram.png)

[Open full-size PNG](diagram.png) · [Editable SVG](diagram.svg)

Keeps version 2, including Qdrant. All four tools share 5 calls per rolling 60 seconds.


Admitted calls consume a slot even if execution fails. Rejected calls do not.
The budget is shared across clients in one server process and resets on restart.
