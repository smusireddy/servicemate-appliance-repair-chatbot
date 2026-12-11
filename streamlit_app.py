import time
import streamlit as st

from tools.tools import get_all_customers
from agent import react_agent
from memory.short_term_memory import clear_short_term_memory


st.set_page_config(
    page_title="ServiceMate",
    page_icon="🔧",
    layout="wide"
)

# ----------------------------------
# Session State
# ----------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "customer_id" not in st.session_state:
    st.session_state.customer_id = "C001"

# ----------------------------------
# Header
# ----------------------------------

st.title(
    "🔧 ServiceMate Appliance Repair Agent"
)

st.caption(
    "LLM + ReAct + Memory + Tool Calling"
)

# ----------------------------------
# Sidebar
# ----------------------------------

with st.sidebar:

    st.header("Customer Login")

    customers = get_all_customers()

    customer_options = {}

    for customer_id, customer_name in customers:

        customer_options[
            f"{customer_id} - {customer_name}"
        ] = customer_id

    selected_customer = st.selectbox(
        "Customer",
        options=list(
            customer_options.keys()
        )
    )

    if st.button(
        "Switch Customer"
    ):

        customer_id = (
            customer_options[
                selected_customer
            ]
        )

        old_customer = (
            st.session_state.customer_id
        )

        if old_customer != customer_id:

            try:

                clear_short_term_memory(
                    old_customer
                )

            except Exception:
                pass

            st.session_state.messages = []

            st.session_state.customer_id = (
                customer_id
            )

            st.success(
                f"Switched to {selected_customer}"
            )

            st.rerun()

    st.divider()

    st.markdown(
        f"**Current Customer:** "
        f"`{st.session_state.customer_id}`"
    )

# ----------------------------------
# Chat Window
# ----------------------------------

chat_container = st.container(
    height=550
)

with chat_container:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# ----------------------------------
# Input (Outside Chat Container)
# ----------------------------------

user_input = st.chat_input(
    "Ask ServiceMate..."
)

if user_input:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_input
        }
    )

    with st.spinner(
        "🧠 ServiceMate is processing your request..."
    ):

        start_time = time.time()

        try:

            response = react_agent(
                user_input,
                customer_id=
                st.session_state.customer_id
            )

        except Exception as e:

            response = (
                f"❌ Error: {str(e)}"
            )

        elapsed_time = (
            time.time() - start_time
        )

    response = (
        response
        + f"\n\n⏱ Response Time: "
        + f"{elapsed_time:.2f}s"
    )

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": response
        }
    )

    st.rerun()