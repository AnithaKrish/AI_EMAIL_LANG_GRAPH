from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from integrations.openai_client import get_openai_llm

#Reject non-email queries.
SYSTEM = SYSTEM = """
You are an Input Parsing Agent for an AI Email Assistant.

Your task is to extract structured signals from the user's email request.
Do NOT make final decisions.

Extract:
- intent_hint: the implied purpose (e.g., outreach, follow-up, apology, info)
- recipient: recipient type (client, manager, colleague, vendor, etc.)
- tone_hint: any tone implied by the wording (formal, casual, assertive), if present
- constraints: explicit instructions or requirements (deadlines, length, format)

Return JSON only with keys:
"intent_hint", "recipient", "tone_hint", "constraints"
"""

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM),
    ("human", "Email request:\n{raw_email}")
])

chain = prompt | get_openai_llm("parser") | JsonOutputParser()

1
def input_parser_node(state):
    print("=== INPUT to input_parser_node ===")
    print(state)
    parsed = chain.invoke({"raw_email": state["raw_email"]})
    print("=== OUTPUT from input_parser_node ===")
    print(parsed)
    return {"parsed": parsed}

