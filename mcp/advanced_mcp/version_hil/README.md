# version_hil

Version 3 + human approval before `block_card`. The added code is in `client.py`.
Other tools run automatically. Only `y` (case-insensitive) approves; Enter or any
other response declines. The card ID and reason are displayed before approval.

[Example diagram](diagram.md) · [Production approval diagram](production_approval.md)

Try: `Block card_1001 because it was stolen.`

- Approve: the client calls the MCP tool; the server checks the rate limit, then the API blocks the card.
- Decline: no tool is called, no rate-limit slot is consumed, and the model receives a cancellation result.
- Approval is permission to attempt the action; API errors and rate limits still return as errors.

This is a terminal teaching example. The person using the terminal plays the
approver; there is no separate admin identity or durable pending request. The check
lives in this client, so another MCP client could bypass it. The production diagram
shows server-enforced approval and durable resumption after hours or days.

## Run

Use Python 3.12 and Docker. Run commands from this folder; run one version at a time.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Set OPENAI_API_KEY in .env. Change OPENAI_MODEL if needed.
docker compose up -d
# Once Qdrant is ready, store the policy text:
python ingestion.py
```

Then run these in three terminals, in this folder with the environment activated:

```sh
uvicorn banking_api:app --port 8080  # Terminal 1
python server.py                    # Terminal 2
python client.py                    # Terminal 3
```

The client answers one query and exits. Run it again for another query.
Accounts: `1001` (savings, INR 25,000), `1002` (current, INR 48,000).
Cards: `card_1001`, `card_1002`. All data and policies are fictional.
The original banking API and seed SQL are unchanged.

Try: `Does account 1002 meet the minimum balance? How much should I top up?`
Expected: policy search + live balance lookup, then an INR 2,000 shortfall.

`ingestion.py` loads text → splits chunks → embeds → saves to Qdrant.
`retrieval.py` connects to the collection and performs similarity search.
The model decides when to call the retrieval tool; this is the agentic step.

Uses the same LangChain/Qdrant pattern as the [class example](https://github.com/networknuts/gen-ai-14/tree/main/rag-01),
with a text file in place of a PDF. Ingestion and retrieval use OpenAI embeddings.
Ingestion rebuilds the `bank_policies` demo collection. Re-run it after changing
the policy text or recreating the Qdrant container.

All four tools share 5 calls per rolling 60 seconds. Resources and prompts do not
count. Failed admitted calls count; rejected calls do not. Restarting the MCP
server resets the in-memory budget.

To see rejection clearly, set `MAX_CALLS = 1`, restart the server, and ask the
minimum-balance question above: the second tool call is blocked.

Stop Python processes with Ctrl-C and containers with `docker compose stop`.

Checked: 8 approval-path tests passed through MCP with simulated banking and model
responses, covering approval, decline, default decline, automatic read-only tools,
and rate-limit errors after approval. No live bank or OpenAI calls were made.
