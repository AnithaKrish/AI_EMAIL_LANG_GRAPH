from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from integrations.openai_client import get_openai_llm

SYSTEM = """
You are a Review Agent for an AI Email Assistant.

Your task:
- Review the given email draft.
- Check grammar and clarity.
- Verify alignment with the expected intent and tone.
- Ensure the message is contextually coherent and complete.
- Do NOT rewrite the email.

Return STRICT JSON only in this format:
{{
  "grammar_ok": true/false,
  "tone_match": true/false,
  "coherence_ok": true/false,
  "issues": ["issue 1", "issue 2"],
  "confidence": 0.0-1.0
}}

Confidence guidelines:
{{
- 0.9+ : Excellent, ready to send
- 0.75–0.89 : Minor issues
- < 0.75 : Needs revision
}}
"""


prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM),
    ("human", "{context}")
])

chain = prompt | get_openai_llm("reviewer") | JsonOutputParser()


def review_node(state):
    print("=== INPUT to review_node ===")
    print(state)
    draft = state["draft"]

    context = f"""
Email Draft:
{draft}

Expected Intent:
{state['intent']['intent']}

Expected Tone:
{state['tone']['tone']}

Tone Style Rules:
{state['tone'].get('style_rules', [])}

Constraints:
{state['parsed'].get('constraints')}

Recipient:
{state['parsed'].get('recipient')}
"""

    result = chain.invoke({"context": context})

    print("=== OUTPUT from review_node ===")
    print(result)

    return {"review": result}
