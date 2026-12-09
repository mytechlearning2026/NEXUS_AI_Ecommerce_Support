# NEXUS AI -- Buildathon Demo and Submission Checklist

## A. Before the Demo

-   [ ] Confirm `.env` contains valid OpenAI, Serper, and Gmail
    settings.
-   [ ] Confirm `.env` is excluded from Git.
-   [ ] Confirm the FAISS index exists in `knowledge/faiss_index`.
-   [ ] Confirm product and order Excel files are present.
-   [ ] Confirm the support ticket CSV is available or can be created.
-   [ ] Activate the project's virtual environment.
-   [ ] Start FastAPI on port 8000.
-   [ ] Start Streamlit on port 8502.
-   [ ] Open the Streamlit application.
-   [ ] Check `http://127.0.0.1:8000/health`.

## B. Demo Flow

1.  **Product lookup**
    -   Ask:
        `What is the price and available stock of Brass Kumkum Box?`
    -   Demonstration data returned: ₹99 and 100 units.
2.  **Order lookup**
    -   Ask: `What is the status of order ORD1001?`
    -   Demonstration data returned: Ravi, Brass Kumkum Box, quantity
        10, Shipped.
3.  **Cart management**
    -   Ask: `Add 2 Brass Kumkum Box to my cart.`
    -   Ask: `Show my cart.`
    -   Ask: `Calculate my cart total.`
    -   Demonstration total returned: ₹198.
4.  **FAQ and RAG**
    -   Ask: `What is your return and refund policy?`
    -   Ask:
        `How can customers check their order status according to the company FAQ?`
    -   Show the direct FAISS retrieval test if technical evidence is
        requested.
5.  **Customer memory**
    -   Ask: `My preferred contact method is email.`
    -   Then ask: `What contact method did I say I prefer?`
    -   Demonstrate that the preference is recalled.
6.  **Human approval**
    -   Ask: `I want a refund for order ORD1001.`
    -   Show the pending approval ID.
    -   Approve or reject the request using the generated ID.
    -   Explain that the system records the decision but does not
        execute a real refund.
7.  **Support escalation and Gmail**
    -   Submit a complaint.
    -   Show the generated ticket in the CSV.
    -   Show the email notification received by the configured support
        mailbox.
8.  **Ticket lookup**
    -   Ask for details using a ticket ID created during the demo.
9.  **Web research**
    -   Ask for current ecommerce support trends.
    -   Demonstrate the Research Agent and Serper integration.
    -   Show source URLs if the current UI exposes them; otherwise
        explain that source-link presentation remains an improvement.
10. **MCP**
    -   Explain that the MCP server exposes product and order lookup
        tools.
    -   Show the recorded successful MCP tool discovery and invocation
        test.
11. **API and logging**
    -   Open `/health`.
    -   Show recent entries in `logs/nexus_ai.log`.

## C. Evidence to Capture

-   [ ] Streamlit application home screen.
-   [ ] Product lookup result.
-   [ ] Order lookup result.
-   [ ] Cart add/view/total results.
-   [ ] FAQ or RAG result.
-   [ ] SQLite memory save and recall.
-   [ ] Pending human approval and recorded decision.
-   [ ] Support ticket CSV record.
-   [ ] Received Gmail escalation email (hide private account details if
    necessary).
-   [ ] Support ticket lookup result.
-   [ ] Serper research response.
-   [ ] MCP tool test output.
-   [ ] FastAPI health response.
-   [ ] Application log entries.

## D. Technical Notes to Disclose

-   Customer memory currently uses a shared demo customer identifier in
    the demonstrated workflow; it is not yet isolated for multiple
    authenticated customers.
-   Human approval records a decision only; it does not execute real
    refunds, cancellations, or address changes.
-   Cart state is in-process and should not be described as durable
    across restarts or isolated between users unless separately
    implemented.
-   Demo product and order records are sample Excel data.
-   Gmail integration sends an email notification after a support ticket
    is saved.
-   FAISS retrieval was tested directly and through a customer-facing
    FAQ query.
-   The Research Agent returns source names in the demonstrated UI;
    confirm URL display before claiming clickable citations.

## E. Final Repository Hygiene

-   [ ] `.env` is not committed.
-   [ ] API keys and App Passwords are not present in screenshots or
    documentation.
-   [ ] Virtual environment folders are excluded from Git.
-   [ ] Logs and private customer data are excluded or sanitized.
-   [ ] README installation and run commands match the current project.
-   [ ] Requirements file contains all required dependencies.
-   [ ] Remove unnecessary test tickets and test customer data if
    appropriate.
-   [ ] Keep a backup of the working project before submission.

## F. Submission Readiness

The development tests documented here passed in the local Windows/VS
Code environment. This checklist does not certify that every original
Buildathon rubric item is satisfied. Compare this project against the
official assignment prompt before final submission, and add any
rubric-specific deliverables that are not covered here.
