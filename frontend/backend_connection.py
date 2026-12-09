
import sys
import re
import csv
import uuid
from pathlib import Path

import pandas as pd

# =====================================================
# PROJECT PATH
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# =====================================================
# PROJECT IMPORTS
# =====================================================

from agents.nexus_crew import create_nexus_crew
from knowledge.faq_rag import retrieve_faq_information
from guardrails.evidence_guardrail import check_evidence

# Use the same cart storage as the existing Cart Management Tool
from tools.cart_management_tool import shopping_cart
from tools.support_escalation_tool import support_escalation_tool
from integrations.human_approval import (
    create_approval_request,
    decide_approval,
    list_pending_approvals,
)
from memory.customer_memory import (
    get_recent_memories,
    save_customer_interaction,
)


# =====================================================
# PRODUCT LOOKUP
# =====================================================

def retrieve_product_information(customer_query):

    file_path = PROJECT_ROOT / "data" / "products.xlsx"

    try:
        df = pd.read_excel(file_path)
        query = customer_query.lower()

        matches = df[
            df["product_name"].apply(
                lambda name: str(name).lower() in query
            )
        ]

        if matches.empty:
            return None

        return matches.iloc[0].to_dict()

    except Exception as error:
        print(f"Product lookup error: {error}")
        return None


# =====================================================
# ORDER LOOKUP
# =====================================================

def retrieve_order_information(order_id):

    file_path = PROJECT_ROOT / "data" / "orders.xlsx"

    try:
        df = pd.read_excel(file_path)

        required_columns = [
            "order_id",
            "customer_name",
            "product_name",
            "quantity",
            "order_status"
        ]

        if not all(column in df.columns for column in required_columns):
            print("Order Excel file is missing required columns.")
            return None

        matches = df[
            df["order_id"].astype(str).str.upper()
            == order_id.upper()
        ]

        if matches.empty:
            return None

        return matches.iloc[0].to_dict()

    except Exception as error:
        print(f"Order lookup error: {error}")
        return None


# =====================================================
# SUPPORT TICKET LOOKUP
# =====================================================

def retrieve_support_ticket(ticket_id):

    ticket_file = PROJECT_ROOT / "data" / "support_tickets.csv"

    try:
        if not ticket_file.exists():
            return None

        df = pd.read_csv(ticket_file, dtype=str)

        if "ticket_id" not in df.columns:
            return None

        matches = df[
            df["ticket_id"].str.upper() == ticket_id.upper()
        ]

        if matches.empty:
            return None

        return matches.iloc[0].to_dict()

    except Exception as error:
        print(f"Ticket lookup error: {error}")
        return None


# =====================================================
# CART MANAGEMENT
# =====================================================

def manage_customer_cart(customer_query):

    query = customer_query.strip()
    query_lower = query.lower()

    # ADD PRODUCT TO CART

    add_match = re.search(
        r"\badd\s+(\d+)\s+(.+?)\s+to\s+(?:my\s+)?cart\b",
        query,
        re.IGNORECASE
    )

    if add_match:

        quantity = int(add_match.group(1))
        product_name = add_match.group(2).strip()

        if quantity <= 0:
            return "Please enter a quantity greater than zero."

        file_path = PROJECT_ROOT / "data" / "products.xlsx"

        try:
            df = pd.read_excel(file_path)

            matches = df[
                df["product_name"].astype(str).str.lower()
                == product_name.lower()
            ]

            if matches.empty:
                return (
                    f"Sorry, {product_name} was not found "
                    "in our product catalogue."
                )

            product = matches.iloc[0]

            actual_name = str(product["product_name"])
            price = float(product["price"])
            stock = int(product["stock_quantity"])

            # Calculate existing quantity in cart
            existing_quantity = sum(
                item["quantity"]
                for item in shopping_cart
                if item["product_name"].lower() == actual_name.lower()
            )

            if existing_quantity + quantity > stock:
                return (
                    f"Sorry, only {stock} units of {actual_name} "
                    "are available in stock. "
                    f"You already have {existing_quantity} in your cart."
                )

            shopping_cart.append({
                "product_name": actual_name,
                "quantity": quantity,
                "price": price
            })

            line_total = quantity * price

            return (
                "Great! Your product has been added to the cart. 😊\n\n"
                f"Product: {actual_name}\n"
                f"Quantity: {quantity}\n"
                f"Unit Price: Rs. {price:.2f}\n"
                f"Subtotal: Rs. {line_total:.2f}\n\n"
                "Would you like to view your cart?"
            )

        except Exception as error:
            print(f"Cart add error: {error}")
            return "Sorry, we could not add the product to your cart."

    # VIEW CART

    if any(phrase in query_lower for phrase in [
        "show my cart",
        "view my cart",
        "view cart",
        "show cart",
        "what is in my cart",
        "cart contents"
    ]):

        if not shopping_cart:
            return "Your shopping cart is currently empty."

        response = ["Here are your shopping cart items: 😊\n"]

        for item in shopping_cart:

            subtotal = item["quantity"] * item["price"]

            response.append(
                f"{item['product_name']} | "
                f"Quantity: {item['quantity']} | "
                f"Unit Price: Rs. {item['price']:.2f} | "
                f"Subtotal: Rs. {subtotal:.2f}"
            )

        return "\n\n".join(response)

    # CALCULATE CART TOTAL

    if any(phrase in query_lower for phrase in [
        "cart total",
        "calculate total",
        "total amount",
        "calculate my cart",
        "cart value",
        "total of my cart"
    ]):

        if not shopping_cart:
            return "Your shopping cart is empty. There is no total to calculate."

        total = sum(
            item["quantity"] * item["price"]
            for item in shopping_cart
        )

        return (
            "Your shopping cart total is: 😊\n\n"
            f"Total Amount: Rs. {total:.2f}\n\n"
            "Thank you for shopping with us!"
        )

    return None


# =====================================================
# CUSTOMER COMPLAINT DETECTION
# =====================================================

def is_customer_complaint(customer_query):

    complaint_keywords = [
        "not received",
        "not delivered",
        "haven't received",
        "have not received",
        "never received",
        "missing order",
        "damaged",
        "broken",
        "wrong product",
        "wrong item",
        "complaint",
        "problem with my order",
        "issue with my order",
        "order is missing"
    ]

    query = customer_query.lower()

    return any(
        keyword in query
        for keyword in complaint_keywords
    )


# =====================================================
# WEB RESEARCH INTENT DETECTION
# =====================================================

def is_web_research_request(customer_query):

    query = customer_query.lower()

    research_phrases = [
        "search the web",
        "search online",
        "web search",
        "latest trends",
        "latest news",
        "latest developments",
        "research",
        "compare competitors",
        "market trends",
        "industry trends",
        "find online",
        "with sources",
        "recent trends",
        "current trends",
        "current market",
        "online research"
    ]

    return any(
        phrase in query
        for phrase in research_phrases
    )


# =====================================================
# VERIFIED FAQ LOOKUP
# =====================================================

def retrieve_direct_faq_answer(customer_query):

    faq_file = PROJECT_ROOT / "knowledge" / "company_faq.txt"

    topic_keywords = {
        "ORDER PROCESSING": [
            "processing",
            "process my order",
            "when will my order",
            "payment confirmation"
        ],
        "ORDER STATUS": [
            "order status",
            "track my order",
            "check my order",
            "order update"
        ],
        "SHIPPING": [
            "shipping",
            "delivery",
            "courier",
            "tracking",
            "how long",
            "dispatch"
        ],
        "PAYMENT": [
            "payment",
            "pay for",
            "payment method",
            "payment methods"
        ],
        "RETURN AND REFUND": [
            "return",
            "refund",
            "money back",
            "cancel and refund"
        ],
        "CUSTOMER SUPPORT": [
            "customer support",
            "contact support",
            "contact customer service",
            "how can i contact support"
        ],
        "PRODUCT INFORMATION": [
            "product information",
            "product details",
            "product availability",
            "specifications"
        ]
    }

    try:

        if not faq_file.exists():
            return None

        content = faq_file.read_text(encoding="utf-8")

        sections = re.split(
            r"(?=^\s*\d+\.\s+)",
            content,
            flags=re.MULTILINE
        )

        query = customer_query.lower()

        for section in sections:

            lines = section.strip().splitlines()

            if not lines:
                continue

            heading_match = re.match(
                r"^\s*\d+\.\s+(.+)",
                lines[0].strip()
            )

            if not heading_match:
                continue

            heading = heading_match.group(1).strip().upper()
            keywords = topic_keywords.get(heading, [])

            if any(keyword in query for keyword in keywords):

                answer = "\n".join(
                    line.strip()
                    for line in lines[1:]
                    if line.strip()
                )

                if answer:
                    print(f"FAQ topic matched: {heading}")
                    return heading, answer

        return None

    except Exception as error:
        print(f"FAQ retrieval error: {error}")
        return None


# =====================================================
# CREATE SUPPORT TICKET
# =====================================================

def create_customer_support_ticket(customer_query):
    """
    Create a support ticket through the Gmail-enabled CrewAI tool.
    The tool saves the ticket to CSV and attempts the email notification.
    """

    try:
        print("\nCreating customer support ticket through Support Escalation Tool...")

        query = (customer_query or "").strip()

        # Extract a customer name only when the customer explicitly provides it.
        name_match = re.search(
            r"\bmy name is\s+([A-Za-z][A-Za-z .'-]{0,79}?)(?=[,.;!?]|\s+i\s|$)",
            query,
            re.IGNORECASE
        )
        customer_name = name_match.group(1).strip() if name_match else "Not provided"

        # Determine priority from the issue wording.
        query_lower = query.lower()
        if any(word in query_lower for word in ["urgent", "emergency", "serious", "dangerous"]):
            priority = "Urgent"
        elif any(word in query_lower for word in ["damaged", "broken", "wrong product", "wrong item"]):
            priority = "High"
        else:
            priority = "Medium"

        # Use the shared Gmail-enabled tool; it creates the CSV ticket and sends email.
        tool_result = support_escalation_tool.run(
            customer_name=customer_name,
            issue=query,
            priority=priority
        )

        result_text = str(tool_result)
        print("Support Escalation Tool result:", result_text)

        return (
            "We are sorry for the inconvenience. "
            "Our support team will look into your issue. 😊\n\n"
            f"{result_text}\n\n"
            "Please keep your ticket ID for future reference."
        )

    except Exception as error:
        print(f"Support ticket creation error: {error}")
        return (
            "We could not create your support ticket right now. "
            "Please try again or contact our customer support team."
        )


# =====================================================
# CUSTOMER RESPONSE FUNCTIONS
# =====================================================

def create_product_response(product):

    return (
        f"Thank you for your interest in "
        f"{product['product_name']}! 😊\n\n"
        f"Price: {product['price']}\n"
        f"Available stock: {product['stock_quantity']} units.\n\n"
        "Would you like any more product details?"
    )


def create_order_response(order):

    return (
        f"Hello {order['customer_name']}! 😊\n\n"
        "Here are your order details:\n\n"
        f"Order ID: {order['order_id']}\n"
        f"Product: {order['product_name']}\n"
        f"Quantity: {order['quantity']}\n"
        f"Order Status: {order['order_status']}\n\n"
        "Live courier tracking and delivery dates are not "
        "available in our current order records.\n\n"
        "Thank you for shopping with us!"
    )


def create_ticket_response(ticket):

    return (
        "Here is your support ticket information. 😊\n\n"
        f"Ticket ID: {ticket['ticket_id']}\n"
        f"Issue: {ticket['issue']}\n"
        f"Priority: {ticket['priority']}\n"
        f"Status: {ticket['status']}\n\n"
        "Thank you. Our support team will look into your request."
    )


def create_faq_response(faq_result):

    heading, answer = faq_result

    return (
        "Thank you for contacting NEXUS AI! 😊\n\n"
        f"{heading.title()} Information:\n\n"
        f"{answer}\n\n"
        "Please let us know if you need any further assistance."
    )


# =====================================================
# CREWAI WORKFLOW
# =====================================================

def run_crewai_workflow(customer_query, use_guardrail=True, customer_id="demo_customer"):

    print("\nStarting NEXUS AI CrewAI workflow...")

    # Retrieve saved context from earlier interactions for this customer.
    memories = get_recent_memories(customer_id, limit=5)
    memory_context = ""
    if memories:
        memory_lines = [
            "Relevant previous customer interactions (historical context only):"
        ]
        for item in memories:
            memory_lines.append(
                f"Customer previously asked: {item['user_message']}\n"
                f"NEXUS AI previously replied: {item['assistant_response']}"
            )
        memory_context = "\n\n".join(memory_lines)

    crew_query = customer_query
    if memory_context:
        crew_query = (
            f"{customer_query}\n\n{memory_context}\n\n"
            "Use previous interactions only as conversational context. "
            "Never treat them as verified order, payment, product, stock, "
            "or policy records. Verify those facts using the current tools."
        )

    crew = create_nexus_crew(crew_query)

    crew_result = crew.kickoff()

    ai_response = str(crew_result)

    print("\nCrewAI execution completed.")

    if not use_guardrail:
        print("\nReturning web research response.")
        return ai_response

    faq_evidence = retrieve_faq_information(customer_query)

    if not faq_evidence:
        return (
            "Sorry, I could not find verified information "
            "to answer your question. Please contact customer support."
        )

    validation_result = check_evidence(
        ai_response,
        faq_evidence
    )

    print("Guardrail approved:", validation_result["approved"])

    return validation_result["response"]



# =====================================================
# HUMAN-IN-THE-LOOP APPROVAL
# =====================================================

def detect_sensitive_action(customer_query):
    query = customer_query.lower()

    # Require a clear action request; informational policy questions are excluded.
    refund_phrases = [
        "i want a refund", "request a refund", "please refund",
        "refund my money", "get my money back", "process my refund"
    ]
    cancellation_phrases = [
        "cancel my order", "cancel the order", "please cancel",
        "i want to cancel", "request order cancellation"
    ]
    address_phrases = [
        "change my address", "change delivery address",
        "update my address", "update delivery address",
        "change shipping address", "correct my delivery address"
    ]

    if any(phrase in query for phrase in refund_phrases):
        return "Refund"
    if any(phrase in query for phrase in cancellation_phrases):
        return "Order Cancellation"
    if any(phrase in query for phrase in address_phrases):
        return "Delivery Address Change"
    return None


def handle_human_approval_command(customer_query):
    query = customer_query.strip()
    match = re.search(
        r"\b(approve|approved|reject|rejected)\s+(APR-[A-Za-z0-9]+)\b",
        query,
        re.IGNORECASE
    )
    if match:
        decision = "Approved" if match.group(1).lower().startswith("approv") else "Rejected"
        approval, error = decide_approval(match.group(2), decision)
        if error:
            return error
        return (
            f"Human review decision saved.\n\n"
            f"Approval ID: {approval['approval_id']}\n"
            f"Request type: {approval['request_type']}\n"
            f"Decision: {approval['status']}\n\n"
            "This records the approval decision only. No refund, cancellation, "
            "or address change has been executed."
        )

    if any(phrase in query.lower() for phrase in [
        "show pending approvals", "list pending approvals", "pending approval requests"
    ]):
        pending = list_pending_approvals()
        if not pending:
            return "There are no pending human approval requests."
        lines = ["Pending human approval requests:\n"]
        for item in pending:
            lines.append(
                f"{item['approval_id']} | {item['request_type']} | "
                f"Order: {item['order_id']} | Request: {item['customer_request']}"
            )
        lines.append("\nTo decide, send: approve APR-XXXXXXXX or reject APR-XXXXXXXX.")
        return "\n".join(lines)

    return None


def create_human_approval_response(customer_query, request_type):
    order_match = re.search(r"\bORD\d+\b", customer_query, re.IGNORECASE)
    order_id = order_match.group(0).upper() if order_match else "Not provided"
    approval = create_approval_request(request_type, customer_query, order_id)
    return (
        "Your request requires human review before any action can be taken.\n\n"
        f"Request type: {request_type}\n"
        f"Order ID: {order_id}\n"
        f"Approval ID: {approval['approval_id']}\n"
        "Status: Pending\n\n"
        "A human reviewer must review this request and send "
        f"“approve {approval['approval_id']}” or "
        f"“reject {approval['approval_id']}”.\n\n"
        "No refund, cancellation, or address change has been performed."
    )


# =====================================================
# CUSTOMER MEMORY HANDLER
# =====================================================

def handle_customer_memory_query(customer_query, customer_id="demo_customer"):
    """Save and retrieve simple customer preferences using SQLite history."""
    query = (customer_query or "").strip()
    query_lower = query.lower()

    # Save a preference when the customer explicitly tells us their method.
    preference_match = re.search(
        r"\b(?:my\s+)?preferred\s+contact\s+method\s+is\s+(email|phone|telephone|whatsapp)\b",
        query_lower,
        re.IGNORECASE,
    )
    if preference_match:
        method = preference_match.group(1).lower()
        if method == "telephone":
            method = "phone"
        return (
            f"Thank you! I've saved your preferred contact method as "
            f"{method.title()} in your customer memory."
        )

    # Also recognise common ways of stating the same preference.
    preference_match = re.search(
        r"\b(?:i\s+prefer|please\s+contact\s+me\s+by|contact\s+me\s+via)\s+"
        r"(email|phone|telephone|whatsapp)\b",
        query_lower,
        re.IGNORECASE,
    )
    if preference_match:
        method = preference_match.group(1).lower()
        if method == "telephone":
            method = "phone"
        return (
            f"Thank you! I've saved your preferred contact method as "
            f"{method.title()} in your customer memory."
        )

    memory_questions = (
        "what contact method did i say",
        "what is my preferred contact method",
        "what's my preferred contact method",
        "what contact method do i prefer",
        "what did i say my preferred contact method was",
        "what is my contact preference",
    )
    if any(phrase in query_lower for phrase in memory_questions):
        memories = get_recent_memories(customer_id, limit=20)
        for item in reversed(memories):
            previous_message = str(item.get("user_message", "")).lower()
            previous_response = str(item.get("assistant_response", "")).lower()

            saved_match = re.search(
                r"\b(?:my\s+)?preferred\s+contact\s+method\s+is\s+"
                r"(email|phone|telephone|whatsapp)\b",
                previous_message,
                re.IGNORECASE,
            )
            if not saved_match:
                saved_match = re.search(
                    r"\b(?:i\s+prefer|please\s+contact\s+me\s+by|contact\s+me\s+via)\s+"
                    r"(email|phone|telephone|whatsapp)\b",
                    previous_message,
                    re.IGNORECASE,
                )

            if saved_match:
                method = saved_match.group(1).lower()
                if method == "telephone":
                    method = "phone"
                return (
                    f"You previously told me that your preferred contact "
                    f"method is {method.title()}."
                )

        return (
            "I couldn't find a saved contact preference in your customer "
            "memory. Please tell me your preferred contact method."
        )

    return None


# =====================================================
# MAIN CUSTOMER RESPONSE ROUTER
# =====================================================

def _process_customer_request(customer_query, customer_id="demo_customer"):

    try:

        query = customer_query.strip()

        if not query:
            return "Please enter your question."

        # STEP 0: HUMAN APPROVAL DECISION / PENDING QUEUE
        approval_command_response = handle_human_approval_command(query)
        if approval_command_response is not None:
            return approval_command_response

        # STEP 0B: SENSITIVE ACTIONS REQUIRE HUMAN APPROVAL
        sensitive_action = detect_sensitive_action(query)
        if sensitive_action is not None:
            return create_human_approval_response(query, sensitive_action)

        # STEP 0C: CUSTOMER LONG-TERM MEMORY
        memory_response = handle_customer_memory_query(
            query, customer_id=customer_id
        )
        if memory_response is not None:
            print("\nCustomer memory request processed.")
            return memory_response

        # STEP 1: SUPPORT TICKET LOOKUP

        ticket_ids = re.findall(
            r"\bTKT-[A-Za-z0-9-]+\b",
            query,
            re.IGNORECASE
        )

        if ticket_ids:

            ticket = retrieve_support_ticket(ticket_ids[0])

            if ticket is None:
                return (
                    f"Sorry, we could not find ticket "
                    f"{ticket_ids[0]}. Please check the ticket ID."
                )

            return create_ticket_response(ticket)

        # STEP 2: ORDER LOOKUP

        order_ids = re.findall(
            r"\bORD\d+\b",
            query.upper()
        )

        if order_ids:

            order = retrieve_order_information(order_ids[0])

            if order is None:
                return (
                    f"Sorry, we could not find order "
                    f"{order_ids[0]}. Please check your order ID."
                )

            return create_order_response(order)

        # STEP 3: CART MANAGEMENT

        cart_response = manage_customer_cart(query)

        if cart_response is not None:
            print("\nCart request processed.")
            return cart_response

        # STEP 4: PRODUCT LOOKUP

        print("\nChecking product catalogue...")

        product = retrieve_product_information(query)

        if product is not None:
            print("Product found in Excel.")
            return create_product_response(product)

        # STEP 5: CUSTOMER COMPLAINT

        if is_customer_complaint(query):
            return create_customer_support_ticket(query)

        # STEP 6: WEB RESEARCH

        if is_web_research_request(query):

            print("\nWeb research request detected.")

            return run_crewai_workflow(
                query,
                use_guardrail=False,
                customer_id=customer_id
            )

        # STEP 7: VERIFIED FAQ

        faq_result = retrieve_direct_faq_answer(query)

        if faq_result is not None:
            return create_faq_response(faq_result)

        # STEP 8: OTHER QUESTIONS THROUGH CREWAI

        return run_crewai_workflow(
            query,
            use_guardrail=True,
            customer_id=customer_id
        )

    except Exception as error:

        print("\nNEXUS AI ERROR:")
        print(error)

        return (
            "Sorry, we are unable to process your request right now. "
            "Please try again or contact our customer support team."
        )


# =====================================================
# LONG-TERM CUSTOMER MEMORY (SQLITE)
# =====================================================

def get_customer_response(customer_query, customer_id="demo_customer"):
    """Process a customer request and persist the interaction in SQLite.

    The current demo UI uses one default demo profile. When customer login is
    added, pass a stable unique customer_id for each authenticated customer.
    """
    query = (customer_query or "").strip()
    if not query:
        return "Please enter your question."

    try:
        response = _process_customer_request(query, customer_id=customer_id)
    except Exception as error:
        print("Customer memory wrapper error:", error)
        response = (
            "Sorry, we are unable to process your request right now. "
            "Please try again or contact our customer support team."
        )

    try:
        save_customer_interaction(
            customer_id=customer_id,
            user_message=query,
            assistant_response=str(response),
        )
    except Exception as memory_error:
        # A memory failure must not prevent the customer from receiving a reply.
        print("Customer memory save error:", memory_error)

    return str(response)
