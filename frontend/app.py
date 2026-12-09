
import streamlit as st
import requests


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="NEXUS AI | Ecommerce Support",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# FASTAPI CONFIGURATION
# =====================================================

API_URL = "http://127.0.0.1:8000/chat"


def get_customer_response(customer_query):
    """
    Send the customer question to FastAPI.
    FastAPI calls the existing NEXUS AI backend.
    """

    try:
        response = requests.post(
            API_URL,
            json={"customer_query": customer_query},
            timeout=300
        )

        response.raise_for_status()

        result = response.json()

        if result.get("success"):
            return result.get(
                "response",
                "Sorry, no response was received."
            )

        return "Sorry, we could not process your request."

    except requests.exceptions.ConnectionError:
        return (
            "NEXUS AI backend is currently unavailable. "
            "Please ensure the FastAPI server is running."
        )

    except requests.exceptions.Timeout:
        return (
            "Your request is taking longer than expected. "
            "Please try again."
        )

    except requests.exceptions.RequestException as error:
        print("API communication error:", error)

        return (
            "Sorry, we encountered a communication error. "
            "Please try again."
        )


# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown("""
<style>

.main {
    background-color: #f8fafc;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1100px;
}

.nexus-header {
    background: linear-gradient(120deg, #172554, #1d4ed8);
    padding: 28px;
    border-radius: 16px;
    color: white;
    margin-bottom: 22px;
}

.nexus-header h1 {
    color: white;
    font-size: 36px;
    margin-bottom: 5px;
}

.nexus-header p {
    color: #dbeafe;
    font-size: 16px;
    margin-bottom: 0;
}

.feature-card {
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 16px;
    text-align: center;
    min-height: 105px;
}

.feature-card h3 {
    margin: 0;
    color: #1e40af;
    font-size: 17px;
}

.feature-card p {
    color: #64748b;
    font-size: 13px;
    margin-top: 7px;
}

div[data-testid="stChatMessage"] {
    border-radius: 12px;
    padding: 12px;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# SESSION STATE
# =====================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.title("🤖 NEXUS AI")

    st.caption("Intelligent Ecommerce Support System")

    st.divider()

    st.subheader("How can we help?")

    st.write(
        "Our AI support assistant can help you "
        "with products, orders, payments and complaints."
    )

    st.divider()

    st.subheader("Quick Questions")

    suggested_questions = [
        "What is the price of Brass Kumkum Box?",
        "What is the status of order ORD1001?",
        "How long does shipping take?",
        "I have not received my order. Please help me."
    ]

    for index, question in enumerate(suggested_questions):

        if st.button(
            question,
            key=f"suggestion_{index}",
            use_container_width=True
        ):
            st.session_state.pending_prompt = question

    st.divider()

    st.subheader("Conversation")

    if st.button(
        "🗑️ Clear Chat",
        use_container_width=True
    ):
        st.session_state.messages = []
        st.session_state.pending_prompt = None
        st.rerun()

    st.divider()

    st.caption("Powered by Streamlit, FastAPI, CrewAI and FAISS")


# =====================================================
# MAIN HEADER
# =====================================================

st.markdown("""
<div class="nexus-header">
    <h1>🤖 NEXUS AI</h1>
    <p>Intelligent Ecommerce Support System</p>
    <p>
        Your smart assistant for product enquiries,
        order tracking and customer support.
    </p>
</div>
""", unsafe_allow_html=True)


# =====================================================
# FEATURE CARDS
# =====================================================

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("""
    <div class="feature-card">
        <h3>📦 Orders</h3>
        <p>Check order status</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="feature-card">
        <h3>🛍️ Products</h3>
        <p>Price and availability</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="feature-card">
        <h3>🚚 Shipping</h3>
        <p>Shipping information</p>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown("""
    <div class="feature-card">
        <h3>🎫 Support</h3>
        <p>Customer complaints</p>
    </div>
    """, unsafe_allow_html=True)


st.divider()


# =====================================================
# CHAT HISTORY
# =====================================================

st.subheader("💬 Chat with NEXUS AI")

if not st.session_state.messages:

    st.info(
        "Welcome! 👋 Ask your first question below "
        "or select a suggested question from the sidebar."
    )


for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# =====================================================
# CUSTOMER INPUT
# =====================================================

customer_query = st.chat_input(
    "Ask about products, orders, shipping or support..."
)

if st.session_state.pending_prompt:

    customer_query = st.session_state.pending_prompt
    st.session_state.pending_prompt = None


# =====================================================
# PROCESS CUSTOMER REQUEST THROUGH FASTAPI
# =====================================================

if customer_query:

    st.session_state.messages.append({
        "role": "user",
        "content": customer_query
    })

    with st.chat_message("user"):
        st.markdown(customer_query)

    with st.chat_message("assistant"):

        with st.spinner(
            "NEXUS AI is processing your request..."
        ):

            response = get_customer_response(customer_query)

        st.markdown(response)

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.markdown(
    "<div style='text-align:center;color:gray;font-size:13px;'>"
    "NEXUS AI | Intelligent Ecommerce Support System<br>"
    "AI-powered customer assistance"
    "</div>",
    unsafe_allow_html=True
)
