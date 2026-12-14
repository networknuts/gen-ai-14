# version_mcp_full

[How this version works](diagram.md)

Three banking tools + one resource (`banking://guide`) + one prompt (`banking_assistant`).

## Run

Use Python 3.12 and Docker. Run commands from this folder; run one version at a time.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Set OPENAI_API_KEY in .env. Change OPENAI_MODEL if needed.
docker compose up -d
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

Try: `What is the balance of account 1001?`

Read `server.py`, then `client.py`. The client reads the resource, requests the
prompt, and lets the model choose tools. It sends tool results back for an answer.

Stop Python processes with Ctrl-C and containers with `docker compose stop`.
