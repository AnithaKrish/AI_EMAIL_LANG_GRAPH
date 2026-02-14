from integrations.openai_client import get_openai_llm
from langchain_core.prompts import ChatPromptTemplate
import json
import re

llm = get_openai_llm("learning_agent")

SYSTEM = """
You are a User Style Learning Agent. 
Analyze differences between AI-generated email drafts and the user's edited drafts.
Identify patterns like:
- Tone (formal, polite, direct)
- Length preference (short, medium, long)
- Common phrases or words
- Greetings and closings
Return JSON with keys:
- avg_length
- tone_shift
- preferred_greetings
- preferred_closings
- common_phrases
"""

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM),
    ("human", "AI Draft:\n{ai_draft}\n\nUser Edited Draft:\n{user_draft}\n\nRaw Email:\n{raw_email}")
])

def learn_user_pattern(ai_draft: str, user_draft: str, raw_email: str = "") -> dict:
    print("=== learn_user_pattern ===")
    print(ai_draft)
    print(user_draft)
    print(raw_email)

     # Format the prompt with variables
    formatted_prompt = prompt.format_prompt(
        ai_draft=ai_draft,
        user_draft=user_draft,
        raw_email=raw_email
    )
    
    result = llm.invoke(formatted_prompt)

    # Remove ```json or ``` code fences
    content = re.sub(r"^```(?:json)?|```$", "", result.content.strip(), flags=re.MULTILINE)

    try:
        learned = json.loads(content)
        print("=== Parsed JSON from learning_agent ===")
        print(learned)
        return learned
    except json.JSONDecodeError:
        print("JSON decode failed, returning empty dict")
        return {}