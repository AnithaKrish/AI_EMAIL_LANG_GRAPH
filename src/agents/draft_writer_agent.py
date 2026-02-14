from langchain_core.prompts import ChatPromptTemplate
from integrations.openai_client import get_openai_llm


SYSTEM = """
You are a Draft Writer Agent for an AI Email Assistant.

Your task:
- Write a complete, well-structured email body.
- Follow the given intent, tone, and style rules strictly.
- Be concise, clear, and professional.
- Use an appropriate greeting.
- DO NOT include any closing or sign-off from the raw email, such as "Thank you", "Best regards", "Sincerely", or "Regards".
- Do NOT explain your reasoning.
- Do NOT return JSON.

CRITICAL RULES:
- Style rules are mandatory.
- If tone is assertive, avoid polite filler language.
- Include a clear action request.
- Respect user length preference.

"""

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM),
    ("human", "{context}")
])

chain = prompt | get_openai_llm("drafter")


def draft_writer_node(state):
    print("=== INPUT to draft_writer_node ===")
    print(state)

    parsed = state["parsed"]
    intent = state["intent"]["intent"]
    tone = state["tone"]["tone"]
    style_rules = state["tone"].get("style_rules", [])
    constraints = parsed.get("constraints")
    recipient = parsed.get("recipient")
    length_pref = state.get("user_profile", {}) \
                       .get("style_preferences", {}) \
                       .get("length", "medium")

    style_rules_text = "\n".join(f"- {rule}" for rule in style_rules)

    context = f"""
Raw Email Input:
{state.get("raw_email")}

Intent:
{intent}

Tone:
{tone}

MANDATORY STYLE RULES:
{style_rules_text}

Constraints:
{constraints}

Recipient Type:
{recipient}

Length Preference:
{length_pref}

Write the email accordingly.
"""

    result = chain.invoke({"context": context})

    print("=== OUTPUT from draft_writer_node ===")
    print(result)

    return {"draft": result.content}
