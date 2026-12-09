# NEXUS AI -- Architecture and Workflow Documentation

## 1. System Overview

NEXUS AI is structured as a customer-facing Streamlit application, a
FastAPI service layer, a backend request router, and a CrewAI
multi-agent workflow supported by specialized tools and data stores.

                 CUSTOMER
                    |
                    v
             STREAMLIT UI
                    |
                    v
              FASTAPI API
                    |
                    v
          BACKEND REQUEST ROUTER
                    |
          +---------+---------+
          |                   |
          v                   v
    DIRECT WORKFLOWS     CREWAI WORKFLOW
          |                   |
          |             MANAGING AGENT
          |                   |
          |          +--------+--------+
          |          |        |        |
          |       ORDER    SUPPORT  KNOWLEDGE
          |       AGENT     AGENT     AGENT
          |          |        |        |
          |       RESEARCH AGENT       |
          |          |                 |
          |       QA AGENT             |
          |          |                 |
          +----------+-----------------+
                     |
              TOOLS AND DATA
                     |
          +----------+----------+
          |          |          |
        EXCEL      FAISS      SQLITE
          |
       CSV / GMAIL / MCP
                     |
                     v
              CUSTOMER RESPONSE

## 2. Request Lifecycle

1.  A customer enters a question in the Streamlit interface.
2.  Streamlit sends the request to the FastAPI `/chat` endpoint.
3.  FastAPI validates the request using a Pydantic model.
4.  The backend connection layer routes supported requests to direct
    workflows or the CrewAI workflow.
5.  The relevant tool or specialist agent retrieves information or
    performs the permitted operation.
6.  Guardrails check evidence and sensitive-action requirements.
7.  FastAPI returns the response to Streamlit.
8.  The application logger records request and response events.

## 3. Agents and Responsibilities

  -----------------------------------------------------------------------
  Agent                               Responsibility
  ----------------------------------- -----------------------------------
  Managing Agent                      Coordinates specialist agents in a
                                      hierarchical CrewAI workflow

  Order Agent                         Order status, cart and
                                      order-related tool use

  Support Agent                       Customer complaints, support ticket
                                      workflows and escalation

  Knowledge Agent                     Product catalogue and company FAQ
                                      knowledge retrieval

  Research Agent                      External web research through
                                      Serper

  Quality Assurance Agent             Reviews answers for accuracy and
                                      unsupported information
  -----------------------------------------------------------------------

## 4. Tools and Integrations

### Business tools

-   Product lookup reads product details from the Excel catalogue.
-   Order lookup reads order records from Excel.
-   Cart management supports adding products, viewing cart items, and
    calculating totals.
-   Support escalation creates a unique ticket and appends it to the
    support ticket CSV.
-   Ticket lookup retrieves an existing support ticket.

### Gmail integration

When a support escalation is created, the support escalation tool:

1.  Validates customer name, issue, and priority.
2.  Generates a ticket ID.
3.  Saves the ticket to `data/support_tickets.csv`.
4.  Attempts to send an email using Gmail SMTP over SSL.
5.  Returns the ticket details and email delivery status.

The recipient configured and tested during development was
`testingmailforstudy@gmail.com`. Credentials are loaded from local
environment variables and must not be committed to source control.

### FAISS and RAG

The RAG retrieval module:

1.  Loads OpenAI embeddings using `text-embedding-3-small`.
2.  Loads the local FAISS index from `knowledge/faiss_index`.
3.  Runs similarity search against the customer's question.
4.  Returns retrieved document text to the calling tool or workflow.

The direct retrieval test and a customer-facing order-status FAQ
retrieval test were successful during development.

### SQLite customer memory

The customer memory module stores customer messages, assistant
responses, and timestamps in SQLite. The tested flow saved the preferred
contact method as Email and retrieved it in a later question.

The demonstrated backend uses a shared demo customer identifier. A
production deployment should use authenticated customer identifiers and
enforce tenant/customer data isolation.

### MCP integration

The MCP server exposes tools for:

-   Product search.
-   Order status lookup.

The MCP server was tested independently, and its tools were discovered
and invoked through the CrewAI workflow.

### Serper research

The Research Agent uses Serper to retrieve external web search
information and produce a summary. For production-quality citations, the
application should preserve and display the returned source URLs, not
only source names.

## 5. Sensitive Actions and Human Approval

Refunds, cancellations, and address changes are routed through a human
approval process.

The demonstrated flow:

1.  Detects a sensitive request.
2.  Creates a pending approval record with an approval ID.
3.  Waits for an explicit approve or reject command.
4.  Saves the human decision.
5.  Does not execute a real refund, cancellation, or address change.

This separation prevents the demo workflow from claiming to perform
external transactions.

## 6. Data Stores

  -----------------------------------------------------------------------
  Store                               Data
  ----------------------------------- -----------------------------------
  `data/products.xlsx`                Product names, prices and stock
                                      quantities

  `data/orders.xlsx`                  Sample order and status records

  `data/support_tickets.csv`          Support ticket details

  SQLite database                     Customer interaction history

  `knowledge/faiss_index`             FAISS vector index and associated
                                      document store

  `logs/nexus_ai.log`                 Application activity and
                                      operational events
  -----------------------------------------------------------------------

## 7. API Endpoints

  Method   Endpoint    Purpose
  -------- ----------- --------------------------------
  GET      `/`         API welcome and running status
  GET      `/health`   Health check
  POST     `/chat`     Submit a customer request

The interactive API documentation is available at `/docs` while the
local FastAPI server is running.

## 8. Deployment Considerations

Before public or production deployment:

-   Add customer authentication and authorization.
-   Replace demo data with secure business-system integrations.
-   Scope memory by authenticated customer ID.
-   Add persistent, user-isolated cart storage.
-   Protect ticket, approval, and customer records.
-   Configure secrets through a secure secret manager.
-   Add monitoring, rate limits, backups, and error alerts.
-   Validate Serper source URLs and display them to customers.
-   Add tests for concurrent requests and failure conditions.
-   Review dependency versions and update deprecated packages.
