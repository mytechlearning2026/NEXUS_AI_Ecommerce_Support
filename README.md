# NEXUS AI – Intelligent Ecommerce Support System

## Project Overview

NEXUS AI is an AI-powered ecommerce customer support system designed to assist customers with product enquiries, order status, shopping cart operations, FAQs, complaints, and support escalation.

The application uses a **Streamlit frontend** connected to a **FastAPI backend**. A **CrewAI hierarchical multi-agent system** coordinates specialist agents and tools.

The project integrates FAISS-based knowledge retrieval, SQLite customer interaction memory, Excel business records, MCP tools, Gmail notifications, web research, and a human approval workflow for sensitive requests.

## Main Features

- Product lookup using the product catalogue.
- Order status lookup using order records.
- Shopping cart operations: add items, view cart, and calculate totals.
- FAQ responses using company knowledge documents.
- FAISS similarity search with OpenAI embeddings.
- Customer interaction memory stored in SQLite.
- Support ticket creation and storage in CSV.
- Gmail email notifications for escalated support tickets.
- Human approval workflow for sensitive requests such as refunds, cancellations, and address changes.
- External web research through Serper.
- MCP server tools for product search and order status lookup.
- API and application logging.

**Important:** The human approval workflow records approval or rejection decisions. It does not execute real refunds, cancellations, or address changes.

## Technology Stack

| Area | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| API Backend | FastAPI, Uvicorn |
| Multi-Agent Orchestration | CrewAI |
| Language Model | OpenAI GPT-4.1-mini |
| Embeddings | OpenAI text-embedding-3-small |
| Vector Database | FAISS |
| Customer Memory | SQLite |
| Business Records | Excel |
| Support Ticket Storage | CSV |
| Web Search | Serper |
| Tool Interoperability | MCP |
| Email Notifications | Gmail SMTP over SSL |
| Data Validation | Pydantic |
| Environment Configuration | python-dotenv |

## Multi-Agent Design

NEXUS AI uses six specialist agents:

1. **Managing Agent** – Coordinates specialist agents and manages the overall customer request.
2. **Order Agent** – Handles order enquiries and cart-related operations using business tools and MCP tools where available.
3. **Support Agent** – Handles customer support enquiries, complaints, support tickets, and escalation.
4. **Knowledge Agent** – Retrieves company and product information using FAQ/RAG and product lookup tools.
5. **Research Agent** – Performs external web research using Serper.
6. **Quality Assurance Agent** – Reviews proposed responses for accuracy and unsupported claims.

## Project Architecture

```text
Customer
   |
   v
Streamlit Frontend
   |
   v
FastAPI Backend
   |
   v
Backend Request Router
   |
   +--> Business Workflows and Tools
   |      +--> Product and Order Excel Records
   |      +--> Shopping Cart Tool
   |      +--> Support Ticket CSV
   |      +--> Gmail Notifications
   |      +--> Human Approval Records
   |      +--> SQLite Customer Memory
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
          +--> FAISS / OpenAI Embeddings
          +--> Serper Web Search
          +--> MCP Server Tools
   |
   v
Customer Response
```

## Project Structure

```text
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
|-- .gitignore
|-- main.py
|-- requirements.txt
|-- README.md
|-- ARCHITECTURE.md
|-- BUILDATHON_SUBMISSION_CHECKLIST.md
```

### Important Files

| File | Purpose |
|---|---|
| `frontend/app.py` | Streamlit user interface |
| `frontend/backend_connection.py` | Backend request routing and customer workflow |
| `api/main.py` | FastAPI application and API endpoints |
| `agents/nexus_crew.py` | CrewAI team and MCP integration |
| `knowledge/faq_rag.py` | FAISS retrieval function |
| `tools/support_escalation_tool.py` | Support ticket creation and Gmail notification |
| `tools/mcp_server.py` | MCP server exposing product and order tools |
| `memory/customer_memory.py` | SQLite customer interaction memory |
| `config/logger.py` | Application logging configuration |

## Setup Instructions

### 1. Clone the repository

```powershell
git clone https://github.com/mytechlearning2026/NEXUS_AI_Ecommerce_Support.git
cd NEXUS_AI_Ecommerce_Support
```

### 2. Create and activate a virtual environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root and add your own credentials:

```env
OPENAI_API_KEY=your_openai_api_key
SERPER_API_KEY=your_serper_api_key
GMAIL_SENDER_EMAIL=your_gmail_address
GMAIL_APP_PASSWORD=your_gmail_app_password
```

Use valid credentials from your own accounts. Never commit `.env` or share API keys and Gmail App Passwords.

### 5. Start the FastAPI backend

Open a terminal and run:

```powershell
uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload
```

Useful endpoints:

- API Home: `http://127.0.0.1:8000/`
- Health Check: `http://127.0.0.1:8000/health`
- Interactive API Documentation: `http://127.0.0.1:8000/docs`

### 6. Start the Streamlit frontend

Open a second terminal, activate the virtual environment, and run:

```powershell
streamlit run frontend/app.py --server.port 8502
```

Open the local Streamlit URL displayed in the terminal.

## Test Scenarios Verified During Development

The following application behaviours were exercised during development:

| Feature | Test Performed | Observed Result |
|---|---|---|
| Product Lookup | Searched for Brass Kumkum Box | Retrieved ₹99 price and 100 units in stock |
| Order Lookup | Queried ORD1001 | Retrieved customer, product, quantity, and Shipped status |
| Cart Management | Added two Brass Kumkum Boxes | Returned subtotal of ₹198 |
| Cart Retrieval | Requested the current cart | Retained the item and quantity |
| Cart Total | Requested cart total | Returned ₹198 |
| FAQ | Asked about return/refund policy | Retrieved company FAQ information |
| FAISS Retrieval | Ran the RAG retrieval test | Retrieved relevant FAQ documents |
| RAG Customer Query | Asked how to check order status | Returned relevant order-status guidance |
| SQLite Memory | Saved preferred contact method | Saved Email preference |
| SQLite Memory Retrieval | Asked for saved contact preference | Retrieved Email preference |
| Human Approval | Requested refund approval for ORD1001 | Created a pending approval request |
| Human Approval Decision | Approved the generated request | Recorded the approval decision; no real refund executed |
| Support Ticket Lookup | Queried a test ticket | Retrieved issue, priority, and status |
| Gmail Escalation | Created a support ticket | Created ticket and successfully sent email notification |
| Web Research | Asked about ecommerce support trends | Generated a research summary with named sources |
| MCP | Tested product and order tools | Tools were discovered and invoked successfully |
| API Health | Accessed `/health` | Returned Healthy status |
| Logging | Inspected `logs/nexus_ai.log` | Recorded customer requests, responses, and health checks |

These are development test observations, not a claim of production readiness or independent certification. External services, credentials, network access, and provider availability can affect results.

## Important Implementation Notes and Limitations

- The SQLite memory implementation currently uses a shared `demo_customer` identifier in the demonstrated application flow. Authenticated customer IDs are needed before multi-customer production use.
- The human approval workflow records approval or rejection. It does not perform real refunds, cancellations, or address changes.
- Gmail notifications use SMTP and a Gmail App Password stored in the local `.env` file.
- The FAISS index must be present at the configured `knowledge/faiss_index` path.
- Product and order data are sample Excel records used for project demonstration.
- Cart state is held in the current application process. Persistence across application restarts or isolation between users should not be assumed.
- Authentication, authorization, and production-grade customer data isolation are future improvements.

## Security Checklist

- Keep `.env` and all API credentials out of Git.
- Do not place API keys or Gmail App Passwords in source code.
- Use sample data for demonstrations.
- Exclude virtual environments, logs, and generated local customer data from the public repository.
- Restrict access to customer records and application logs.
- Add authentication and authorization before exposing the API publicly.
- Validate and authorize sensitive operations before connecting them to real payment, order, or customer systems.

## Project Purpose

The purpose of NEXUS AI is to demonstrate how a multi-agent AI system can combine business data, retrieval-augmented generation, external research, customer memory, human approval, and communication tools to support common ecommerce customer service workflows.

## GitHub Repository

[https://github.com/mytechlearning2026/NEXUS_AI_Ecommerce_Support](https://github.com/mytechlearning2026/NEXUS_AI_Ecommerce_Support)
