# Production · Approval that can take hours or days

![Production approval: request, wait and resume](production_approval.png)

[Open full-size PNG](production_approval.png) · [Editable SVG](production_approval.svg)

Conceptual architecture only; this is not implemented by the terminal demo.


The workflow waits as **saved state**, so no Python process, browser session, LLM
call, or MCP connection has to remain open during the approval delay.

- **Bind approval to the exact action.** Persist the tool, arguments, requester,
  workflow checkpoint, approver, expiry, and decision history. Changed arguments
  require fresh approval; the model cannot rewrite an approved operation.
- **Enforce approval on the server.** The approval service authenticates the admin.
  Execution checks the approval again, including current permissions and business
  preconditions. A model message saying “approved” has no authority.
- **Make dispatch recoverable.** Write the approval and an outbox event in one
  database transaction. A dispatcher delivers the event to the durable queue, with
  retries. Notifications use the same reliable pattern.
- **Make execution repeatable without duplicate effects.** Workers claim requests
  atomically. Queue messages may be delivered more than once; the banking service
  must honor the same idempotency key on every retry. An unknown outcome is checked
  before retrying. Duplicate approval clicks cannot create a second operation.
- **Handle time explicitly.** A durable timer expires unanswered requests. Approval
  and expiry compete through conditional status updates, so only one transition
  wins. Reminders or escalation can also be scheduled without keeping a process open.

Approval resumes the saved workflow at the execution step. The AI can summarize the
verified result afterward; it does not need to regenerate the approved action.
