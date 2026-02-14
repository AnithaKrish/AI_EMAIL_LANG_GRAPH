from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from integrations.openai_client import get_openai_llm

SYSTEM = """
You are an Intent Detection Agent.

Your job is to determine the FINAL intent of the email.

Allowed intents:
- outreach
- follow_up
- apology
- info
- escalation

Use the provided intent_hint and context, but make your own decision.

Return strict JSON:
{{
  "intent": "<one of allowed intents>",
  "confidence": <float between 0 and 1>
}}
"""



prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM),
    ("human", "{context}")
])

chain = prompt | get_openai_llm("intent") | JsonOutputParser()

def intent_detection_node(state):
    print("=== INPUT to intent_detection_node ===")
    print(state)
    parsed = state["parsed"]
    ctx = f"""
            Intent hint: {parsed.get('intent_hint')}
            Recipient: {parsed.get('recipient')}
            Constraints: {parsed.get('constraints')}
        """
    intent = chain.invoke({"context": ctx})
    print("=== OUTPUT from intent_detection_node ===")    
    print(intent)  
    return {"intent":intent}
