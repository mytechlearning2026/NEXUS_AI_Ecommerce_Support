# NEXUS AI -- Intelligent Ecommerce Support System

## Project Overview

NEXUS AI is an AI-powered ecommerce customer support system designed to
help customers with product enquiries, order status, shopping cart
operations, FAQs, complaints, and support escalation.

The application uses a Streamlit frontend connected to a FastAPI
backend. A CrewAI multi-agent system coordinates specialist agents and
tools. The project also includes a FAISS-based knowledge retrieval
component, SQLite customer interaction memory, Excel business records,
MCP tools, Gmail notifications, and a human approval workflow for
sensitive requests.

## Main Features

-   Product lookup using the product catalogue.
-   Order status lookup using order records.
-   Shopping cart operations: add items, view cart, and calculate
    totals.
-   FAQ responses using company knowledge documents.
-   FAISS similarity search with OpenAI embeddings.
-   Customer interaction memory stored in SQLite.
-   Support ticket creation in CSV.
-   Gmail notification to the configured support mailbox when a ticket
    is escalated.
-   Human approval workflow for sensitive requests such as refunds,
    cancellations, and address changes. The workflow records an approval
    decision; it does not execute a real refund, cancellation, or
    address change.
-   Web research through Serper.
-   MCP server tools for product search and order status lookup.
-   API and application logging.

## Technology Stack

  Area                        Technology
  --------------------------- -------------------------------
  Programming language        Python
  Frontend                    Streamlit
  API backend                 FastAPI, Uvicorn
  Multi-agent orchestration   CrewAI
  Language model              OpenAI GPT-4.1-mini
  Embeddings                  OpenAI text-embedding-3-small
  Vector database             FAISS
  Customer memory             SQLite
  Business records            Excel
  Support ticket storage      CSV
  Web search                  Serper
  Tool interoperability       MCP
  Email notifications         Gmail SMTP over SSL
  Data validation             Pydantic
  Environment configuration   python-dotenv

## Multi-Agent Design

NEXUS AI uses six agents:

1.  **Managing Agent** -- coordinates the specialist agents and manages
    the overall customer request.
2.  **Order Agent** -- handles order enquiries and cart-related
    operations using business tools and MCP tools where available.
3.  **Support Agent** -- handles customer support enquiries, complaints,
    support tickets, and escalation.
4.  **Knowledge Agent** -- retrieves company information and product
    information using the FAQ/RAG and product lookup tools.
5.  **Research Agent** -- performs external web research using Serper.
6.  **Quality Assurance Agent** -- reviews the proposed response for
    accuracy and unsupported claims.

## Project Architecture

``` text
Customer
   |
   v
Streamlit Frontend
   |
   v
FastAPI API
   |
   v
Backend Request Router
   |
   +--> Direct business workflows and tools
   |      +--> Product and order Excel records
   |      +--> Shopping cart tool
   |      +--> Support ticket CSV
   |      +--> Gmail notification
   |      +--> Human approval records
   |      +--> SQLite customer memory
   |
   +--> CrewAI Hierarchical Multi-Agent Workflow
          |
          +--> Managing Agent
          +--> Order Agent
          +--> Support Agent
          +--> Knowledge Agent
          +--> Research Agent
          +--> Quality Assurance Agent
          |
          +--> FAISS / OpenAI embeddings
          +--> Serper web search
          +--> MCP server tools
   |
   v
Customer Response
```

## Project Structure

The project is organized into the following main folders:

``` text
NEXUS_AI_Ecommerce_Support/
|
|-- agents/
|-- api/
|-- config/
|-- data/
|-- frontend/
|-- guardrails/
|-- integrations/
|-- knowledge/
|-- logs/
|-- memory/
|-- tasks/
|-- tools/
|
|-- .env
|-- .gitignore
|-- main.py
|-- requirements.txt
```

Important files include:

-   `frontend/app.py` -- Streamlit user interface.
-   `frontend/backend_connection.py` -- backend request routing and
    customer workflow.
-   `api/main.py` -- FastAPI application and API endpoints.
-   `agents/nexus_crew.py` -- CrewAI team and MCP integration.
-   `knowledge/faq_rag.py` -- FAISS retrieval function.
-   `tools/support_escalation_tool.py` -- CSV support ticket creation
    and Gmail notification.
-   `tools/mcp_server.py` -- MCP server exposing product and order
    tools.
-   `memory/customer_memory.py` -- SQLite customer interaction memory.
-   `config/logger.py` -- application logging configuration.

## Setup Instructions

### 1. Open the project

Open the project folder in Visual Studio Code:

``` powershell
cd C:\Users\DELL\Documents\GitHub\NEXUS_AI_Ecommerce_Support
```

### 2. Activate the virtual environment

``` powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

``` powershell
pip install -r requirements.txt
```

If the MCP dependencies are not included in the requirements file,
install the packages used by the project:

``` powershell
pip install "mcp<2" "crewai-tools[mcp]"
```

### 4. Configure environment variables

Create or update `.env` in the project root. Use your own API
credentials locally:

``` env
OPENAI_API_KEY=your_openai_api_key
SERPER_API_KEY=your_serper_api_key
GMAIL_SENDER_EMAIL=your_gmail_address
GMAIL_APP_PASSWORD=your_gmail_app_password
```

Do not commit `.env` to Git and do not share API keys or Gmail App
Passwords.

### 5. Start the FastAPI backend

Open a terminal and run:

``` powershell
uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload
```

Useful endpoints:

-   API home: `http://127.0.0.1:8000/`
-   Health check: `http://127.0.0.1:8000/health`
-   Interactive API documentation: `http://127.0.0.1:8000/docs`

### 6. Start the Streamlit frontend

Open a second terminal, activate the virtual environment, and run:

``` powershell
streamlit run frontend/app.py --server.port 8502
```

Open the local Streamlit URL displayed in the terminal.

## Test Scenarios Verified During Development

The following application behaviours were exercised during development:

  -------------------------------------------------------------------------------
  Feature                 Test performed                  Observed result
  ----------------------- ------------------------------- -----------------------
  Product lookup          Asked for Brass Kumkum Box      Returned ₹99 and 100
                          price and stock                 units

  Order lookup            Asked for order ORD1001         Returned Ravi, Brass
                                                          Kumkum Box, quantity
                                                          10, Shipped

  Cart                    Added 2 Brass Kumkum Boxes      Returned subtotal ₹198

  Cart retrieval          Asked to show cart              Retained quantity 2 and
                                                          subtotal ₹198

  Cart total              Asked to calculate cart total   Returned ₹198

  FAQ                     Asked about return/refund       Returned company FAQ
                          policy                          information

  FAISS retrieval         Ran                             Retrieved FAQ text from
                          `python -m knowledge.faq_rag`   FAISS

  RAG customer query      Asked how customers check order Returned the relevant
                          status according to FAQ         FAQ answer in Streamlit

  SQLite memory           Saved preferred contact method  Confirmed saved
                          as Email                        preference

  SQLite memory retrieval Asked which contact method was  Recalled Email
                          preferred                       

  Human approval          Requested refund for ORD1001    Created pending
                                                          approval request

  Human approval decision Approved the generated approval Recorded decision as
                          ID                              Approved; no real
                                                          refund executed

  Support ticket lookup   Queried ticket TKT-CD39DA5E     Returned issue,
                                                          priority, and status

  Gmail escalation        Created support ticket through  CSV ticket created and
                          standalone tool and application notification email
                                                          received

  Web research            Asked for ecommerce support     Returned a web research
                          trends                          summary with named
                                                          sources

  MCP                     Tested product and order tools, Tools discovered and
                          including through CrewAI        invoked successfully

  API health              Opened `/health`                Returned Healthy

  Logging                 Inspected `logs/nexus_ai.log`   Customer requests,
                                                          responses, and health
                                                          checks recorded
  -------------------------------------------------------------------------------

These are development test observations, not a claim of production
readiness or independent certification. External services, credentials,
network access, and provider availability can affect results.

## Important Implementation Notes and Limitations

-   The SQLite memory implementation currently uses a shared
    `demo_customer` identifier in the demonstrated application flow. It
    should be extended with authenticated customer IDs before
    multi-customer production use.
-   The human approval workflow records approval or rejection. It does
    not perform real refunds, cancellations, or address changes.
-   Gmail notifications use SMTP and a Gmail App Password stored in
    `.env`.
-   The FAISS index must be present at the configured
    `knowledge/faiss_index` path.
-   Product and order data are sample Excel records used for project
    demonstration.
-   Cart state is held in the current application process; persistence
    across application restarts or separate users should not be assumed.
-   Confirm that the current `.gitignore` excludes `.env`, virtual
    environments, logs, and generated local data before publishing the
    repository.

## Security Checklist

-   Keep `.env` out of Git.
-   Never place API keys or Gmail App Passwords in source code.
-   Use test data for demonstrations.
-   Restrict access to customer records and logs.
-   Add authentication and authorization before exposing the API
    publicly.
-   Validate and authorize sensitive operations before connecting them
    to real payment, order, or customer systems.

## Project Purpose

The purpose of NEXUS AI is to demonstrate how a multi-agent AI system
can combine business data, retrieval-augmented generation, external
research, customer memory, human approval, and communication tools to
support common ecommerce customer service workflows.
