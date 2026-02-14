import profile
from integrations.openai_client import get_openai_llm
from langchain_core.prompts import ChatPromptTemplate
from memory.user_profiles import get_user_profile

llm = get_openai_llm("learned_personalizer")

SYSTEM = """
You are a Personalized Email Rewriter.

STRICT RULES:
- Preserve the original intent exactly (e.g., approval request must remain an approval request).
- Do NOT add new context, tasks, or assumptions.
- Do NOT add polite filler or extra sentences.
- Reuse phrases from the learned user profile when relevant.
- Match the user’s preferred tone and length.
- Keep the email concise.
- Do NOT add or change sign-offs or signatures.
- If unsure, stay closer to the original draft wording.

Rewrite only the email body.
"""

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM),
    ("human", "Email:\n{draft}\n\nUser Style:\n{profile}")
])

def profile_to_instruction(profile: dict) -> str:
    return f"""
Preferred tone: {profile.get("preferred_tone", "direct")}
Preferred length: short
Preferred greetings: {", ".join(profile.get("preferred_greetings", []))}
Preferred closings: {", ".join(profile.get("preferred_closings", []))}
Common phrases to reuse: {", ".join(profile.get("common_phrases", []))}
"""


def learned_personalization_node(state):
    draft = state["personalized_draft"]
    user_id = state.get("user_profile", {}).get("user_id", "default")

    profile = get_user_profile(user_id)

    if not profile:
        return {"final_draft": draft}

    profile_instruction = profile_to_instruction(profile)
    formatted_prompt = prompt.format_prompt(
        draft=draft,
        profile=profile_instruction
    )
    result = llm.invoke(formatted_prompt)

    return {"final_draft": result.content}
