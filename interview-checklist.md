# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. My project has chatpage which is the user interface for chatting , the server which takes the request to gemini and fetches the ans from it. Next we have the handler which handles the errors occured.In Module 3a, we introduced an MCP server which connects the chatbot to external tools. The mcp_runtime.py file handles the communication between the chatbot and the MCP server.In Module 3b, I built an agent using LangGraph, which allows Gemini to select and call the required MCP tool.GitHub Actions automatically runs tests and evals whenever new code is pushed, ensuring changes do not break existing functionality.

2.Evals compare the system's responses against expected outcomes. Module 6 contains 14 evaluation cases to check correctness and security.

3.The agent is not allowed to access expense claims of other employees. This is enforced by the get_my_expense_claims() tool, which takes the employee ID from the system metadata rather than from the AI model or the user's message.The guard.py prevents requests for other employees' claims before any AI call. The agent is also limited to 4 AI calls per request.Gemini is only responsible for reading the receipt, not approving claims. The decision is made by decide_claim() in Python using three predefined finance rules.

4.When the number of requests exceeds 3, the system starts a waiting timer to prevent bottle neck. Also when wifi is turned off, or the model limits u, a error message is generated. 

5.The data which is in the .env file, which are the keys do not go in the model as they are confidential.Only the expense claims belonging to the employee who is asking can be returned by the tool. The employee ID is obtained from trusted system metadata to prevent unauthorised access to other employees' data.

6.LangGraph uses a graph of nodes and edges to control the flow between the AI model and tools. The guard uses pattern matching to detect other employee IDs.A decision table is used to check finance rules. A set of (vendor, date) pairs is used to detect duplicate claims efficiently with O(1) average lookup time.The AI cannot approve claims that require manual review. Only the manager can decide using secure, signed approval or rejection links.

7. Each request costs u around a 100 tokens for gemini.A request involving a tool normally requires 2 or 3 AI calls, increasing the cost and response time.Python makes the claim decision without additional AI calls, reducing token usage, cost and response time.HMAC-SHA256 is used to prevent link tampering, and hmac.compare_digest() reduces timing attacks. A conditional SQL UPDATE ensures that only the first decision is recorded.The evals measure task success, hallucination rate, cost and latency. Replay mode uses previously recorded Gemini responses, so testing requires no additional API calls or credits.

8.In module one i have built the gemini function call using the gemini api key.In Module 3a, I have built the expense claims tool in finnacle_mcp_server/server.py, which filters the employee's claims from a CSV file and returns them in JSON format, sorted by expense date.In Module 3b, I built the guard and agent in guard.py and agent.py, enabling automatic tool selection and enforcing security restrictions.In Module 4, I built decide_claim() in claim_rules.py, which checks meal limits, the 30-day submission deadline and duplicate claims before deciding their status.In Module 5, I built four functions in links.py for generating signatures, creating tokens, validating tokens and recording the manager's decision.In Module 6, I added two evaluation cases in evals/scenarios.yaml to verify normal receipt approval and ensure receipts containing misleading instructions are sent for manager review.
