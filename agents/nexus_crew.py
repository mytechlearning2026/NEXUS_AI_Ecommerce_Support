
import atexit
import sys
from pathlib import Path

from crewai import Crew, Process
from crewai_tools import MCPServerAdapter
from mcp import StdioServerParameters

from config.settings import get_llm

from agents.manager_agent import create_manager_agent
from agents.order_agent import create_order_agent
from agents.support_agent import create_support_agent
from agents.knowledge_agent import create_knowledge_agent
from agents.research_agent import create_research_agent
from agents.qa_agent import create_qa_agent

from tasks.customer_request_task import create_customer_request_task


# =====================================================
# PROJECT CONFIGURATION
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MCP_SERVER_FILE = PROJECT_ROOT / "tools" / "mcp_server.py"

# Keep one MCP connection alive and reuse it across requests.
_mcp_adapter = None
_mcp_tools = None


# =====================================================
# MCP CONNECTION
# =====================================================

def get_nexus_mcp_tools():
    """
    Start the NEXUS AI MCP server and retrieve its tools.
    Reuse the connection for subsequent CrewAI requests.
    """

    global _mcp_adapter, _mcp_tools

    if _mcp_tools is not None:
        return _mcp_tools

    if not MCP_SERVER_FILE.exists():
        print("MCP server file not found. Continuing without MCP tools.")
        return []

    try:
        server_parameters = StdioServerParameters(
            command=sys.executable,
            args=[str(MCP_SERVER_FILE)],
            env=None
        )

        _mcp_adapter = MCPServerAdapter(
            server_parameters,
            connect_timeout=30
        )

        _mcp_tools = list(_mcp_adapter.tools)

        print("\nNEXUS AI MCP connection successful.")

        for tool in _mcp_tools:
            print("MCP tool available:", tool.name)

        return _mcp_tools

    except Exception as error:
        print("\nMCP connection failed:", error)
        print("Continuing with existing CrewAI tools.")

        if _mcp_adapter is not None:
            try:
                _mcp_adapter.stop()
            except Exception:
                pass

        _mcp_adapter = None
        _mcp_tools = None

        return []


# =====================================================
# MCP CLEANUP
# =====================================================

def close_nexus_mcp_connection():
    """Close the MCP connection when the application exits."""

    global _mcp_adapter, _mcp_tools

    if _mcp_adapter is not None:
        try:
            _mcp_adapter.stop()
            print("NEXUS AI MCP connection closed.")
        except Exception as error:
            print("MCP cleanup error:", error)

    _mcp_adapter = None
    _mcp_tools = None


atexit.register(close_nexus_mcp_connection)


# =====================================================
# CREATE NEXUS AI CREW
# =====================================================

def create_nexus_crew(customer_query):

    # Create the shared LLM
    llm = get_llm()

    # Connect to the NEXUS AI MCP server
    mcp_tools = get_nexus_mcp_tools()

    # Create the Managing Agent
    manager = create_manager_agent(llm)

    # Create specialist agents
    order = create_order_agent(llm)
    support = create_support_agent(llm)
    knowledge = create_knowledge_agent(llm)
    research = create_research_agent(llm)
    qa = create_qa_agent(llm)

    # Add MCP tools to relevant specialist agents
    if mcp_tools:

        for tool in mcp_tools:

            if tool.name == "get_order_status":
                order.tools.append(tool)

            elif tool.name == "search_products":
                order.tools.append(tool)
                knowledge.tools.append(tool)

        print("MCP tools assigned to specialist agents.")

    # Create the customer request task
    customer_task = create_customer_request_task(customer_query)

    # Create hierarchical Crew
    nexus_crew = Crew(
        agents=[
            order,
            support,
            knowledge,
            research,
            qa
        ],
        tasks=[customer_task],
        process=Process.hierarchical,
        manager_agent=manager,
        verbose=True
    )

    return nexus_crew
