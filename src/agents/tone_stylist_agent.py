from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from integrations.openai_client import get_openai_llm


SYSTEM = """
You are a Tone Stylist Agent.

Your job is to decide the FINAL tone and writing style rules
for an email.

Allowed tones:
- formal
- casual
- assertive

Consider:
- detected intent
- tone_hint from parser
- recipient type
- user style preferences (if any)

Return strict JSON with keys:
- tone
- style_rules (array of strings)
"""

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM),
    ("human", "{context}")
])

chain = prompt | get_openai_llm("tone") | JsonOutputParser()

def tone_stylist_node(state):
    print("=== INPUT to tone_stylist_node ===")
    print(state)
    parsed = state["parsed"]
    intent = state["intent"]["intent"]
    review = state.get("review", {})

  # Detect if this is a retry
    review_issues = review.get("issues", [])
    if review_issues:
        adjustment_note = (
            "Previous draft had issues: " + ", ".join(review_issues)
            + ". Adjust tone/style accordingly."
        )
    else:
        adjustment_note = "Follow original intent and tone hint."

    ctx = f"""
Intent: {intent}
Recipient: {parsed.get('recipient')}
Tone hint: {parsed.get('tone_hint')}
Adjustment Note: {adjustment_note}
"""
    result = chain.invoke({"context": ctx})
    print("=== OUTPUT from tone_stylist_node ===")    
    print(result)
    return {
        "tone": result,
    }
