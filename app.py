
import streamlit as st
import tempfile
import os

from src.document_processor import extract_text_from_pdf
from src.llm_extractor import extract_purchase_details
from src.database import initialize_database, save_purchase, get_all_purchases
from src.warranty_checker import investigate_warranty
from src.agent import agent

from langchain_core.messages import HumanMessage


# ---------------- CONFIG ----------------

st.set_page_config(
    page_title="RecallX",
    page_icon="🛡️",
    layout="wide"
)

initialize_database()


# ---------------- SIDEBAR ----------------

st.sidebar.title("🛡️ RecallX")
st.sidebar.caption("Agentic Warranty & Purchase Protection")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Upload Invoice",
        "Warranty Investigator"
    ]
)


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.title("🛡️ RecallX Dashboard")
    st.write("Your personal purchase and warranty intelligence system.")

    purchases = get_all_purchases()

    total = len(purchases)
    active = 0
    expired = 0
    unknown = 0

    for purchase in purchases:
        result = investigate_warranty(purchase[0])

        if result.get("status") == "Active":
            active += 1
        elif result.get("status") == "Expired":
            expired += 1
        else:
            unknown += 1

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Purchases", total)
    col2.metric("Active Warranties", active)
    col3.metric("Expired Warranties", expired)
    col4.metric("Unknown Status", unknown)

    st.divider()

    st.subheader("Purchase History")

    if purchases:

        for purchase in purchases:

            result = investigate_warranty(purchase[0])

            with st.expander(
                f"{purchase[1]} | Warranty: {result.get('status', 'Unknown')}"
            ):

                st.write(f"**Seller:** {purchase[2]}")
                st.write(f"**Purchase Date:** {purchase[3]}")
                st.write(f"**Price:** ₹{purchase[4]}")
                st.write(f"**Warranty:** {purchase[5]} months")

                if result.get("expiry_date"):
                    st.write(
                        f"**Expiry Date:** {result['expiry_date']}"
                    )

                st.write(
                    f"**Status:** {result.get('status', 'Unknown')}"
                )

    else:
        st.info("No purchases yet. Upload an invoice to get started.")


# ---------------- UPLOAD INVOICE ----------------

elif page == "Upload Invoice":

    st.title("📄 Upload Purchase Invoice")

    st.write(
        "Upload a PDF invoice. RecallX will extract its purchase "
        "details using Gemini and save them to your database."
    )

    uploaded_file = st.file_uploader(
        "Choose invoice PDF",
        type=["pdf"]
    )

    if uploaded_file:

        if st.button("Extract Purchase Details", type="primary"):

            temp_path = None

            try:
                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=".pdf"
                ) as temp_file:

                    temp_file.write(uploaded_file.getvalue())
                    temp_path = temp_file.name

                with st.spinner("Reading invoice and extracting details..."):

                    text = extract_text_from_pdf(temp_path)
                    details = extract_purchase_details(text)

                st.session_state["extracted_details"] = details

                st.success("Invoice details extracted successfully!")

            except Exception as e:
                st.error(f"Extraction failed: {e}")

            finally:
                if temp_path and os.path.exists(temp_path):
                    os.remove(temp_path)

    details = st.session_state.get("extracted_details")

    if details:

        st.subheader("Extracted Purchase Information")

        st.write(f"**Product:** {details.product_name}")
        st.write(f"**Seller:** {details.seller}")
        st.write(f"**Purchase Date:** {details.purchase_date}")
        st.write(f"**Price:** ₹{details.purchase_price}")
        st.write(
            f"**Warranty:** {details.warranty_duration_months} months"
        )

        if st.button("Save Purchase to RecallX", type="primary"):

            try:
                purchase_id = save_purchase(details)

                st.success(
                    f"Purchase saved successfully! ID: {purchase_id}"
                )

                del st.session_state["extracted_details"]

            except Exception as e:
                st.error(f"Database save failed: {e}")


# ---------------- WARRANTY INVESTIGATOR ----------------

elif page == "Warranty Investigator":

    st.title("🤖 RecallX AI Investigator")

    st.write(
        "Ask questions about your purchases, warranty coverage, "
        "expiry dates, and purchase history."
    )

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input(
        "Ask RecallX about your purchases..."
    )

    if question:

        st.session_state.chat_history.append(
            {
                "role": "user",
                "content": question
            }
        )

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("Investigating your purchases..."):

                try:

                    result = agent.invoke(
                        {
                            "messages": [
                                HumanMessage(content=question)
                            ]
                        }
                    )

                    response_content = result["messages"][-1].content

                    if isinstance(response_content, list):
                        response = "\n".join(
                            item["text"]
                            for item in response_content
                            if isinstance(item, dict)
                            and item.get("type") == "text"
                        )
                    else:
                        response = str(response_content)

                    st.markdown(response)

                    st.session_state.chat_history.append(
                        {
                            "role": "assistant",
                            "content": response
                        }
                    )

                except Exception as e:
                    st.error(f"Investigation failed: {e}")
