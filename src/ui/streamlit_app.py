import streamlit as st
import json
from agents.personalized_learning_agent import learn_user_pattern
from memory.user_profiles import update_user_profile
from workflow.langgraph_flow import email_graph
from memory.draft_store import save_user_draft
from agents.learned_personalization_agent import learned_personalization_node


st.title("AI Email Assistant")

email = st.text_area("Paste email")

st.subheader("Sender Preferences")

name = st.text_input("Name")
role = st.text_input("Role")
company = st.text_input("Company")

length_pref = st.selectbox(
    "Email Length",
    ["short", "normal", "verbose"]
)

signoff_pref = st.selectbox(
    "Sign-off Style",
    ["formal", "friendly", "minimal"]
)

  # For demo;

if st.button("Generate"):
    user_profile = {
    "user_id": "user-001",
    "name": name,
    "role": role,
    "company": company,
    "style_preferences": {
        "length": length_pref,
        "sign_off": signoff_pref
    }
}

    result = email_graph.invoke({
        "raw_email": email,
        "retry_count": 0,
        "user_profile": user_profile
    })

  #  st.text_area("Final Email", result["personalized_draft"], height=300)

    st.session_state.generated_email = result["personalized_draft"]
     # Store outputs in session_state to persist across Save
    st.session_state.ai_draft = result["draft"]
    st.session_state.pref_draft =  result["personalized_draft"]

    learned_result = learned_personalization_node(result)
    st.session_state.learned_draft = learned_result.get("final_draft", "")


    # --- DISPLAY SIDE BY SIDE ---
    st.subheader("Draft Comparison")
    col1, col2 = st.columns(2)

    with col1:
        st.write("**Preference-based Draft**")
        st.text_area("Preference Draft", st.session_state.pref_draft, height=300)

    with col2:
        st.write("**AI-Learned Draft**")
        st.text_area("Learned Draft", st.session_state.learned_draft, height=300)


# --- SAVE USER EDITS ---
st.subheader("Edit & Save Your Draft")
user_edited_draft = st.text_area(
    "Your Edited Draft", st.session_state.get("learned_draft", ""), height=300
)
st.session_state.user_edited_draft = user_edited_draft

if st.button("Save Edits"):
    save_user_draft(
        user_id="user-001",
        raw_email=email,
        ai_draft=st.session_state.ai_draft,
        user_draft=st.session_state.user_edited_draft
    )

    # Learn pattern from this edit
    learned_pattern = learn_user_pattern(
        ai_draft=st.session_state.ai_draft,
        user_draft=st.session_state.user_edited_draft,
        raw_email=email
    )

    print("=== Learned Pattern to Update Profile ===")
    print(learned_pattern)
    if learned_pattern:
        update_user_profile("user-001", learned_pattern)