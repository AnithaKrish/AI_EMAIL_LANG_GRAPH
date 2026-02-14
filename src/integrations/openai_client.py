import os, yaml
from langchain_openai import ChatOpenAI

with open("config/mcp.yaml") as f:
    MCP = yaml.safe_load(f)

def get_openai_llm(purpose: str):
    return ChatOpenAI(
        model=MCP["model"]["default_model"],
        temperature=MCP["model"]["temperature"].get(purpose, 0.3),
        max_tokens=MCP["model"]["max_output_tokens"],
        api_key=os.getenv("OPENAI_API_KEY")
    )
