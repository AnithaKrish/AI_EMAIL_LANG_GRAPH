# AI Email Language Graph

## Overview
AI-powered intelligent email generation system using LangGraph, combining multiple specialized agents to create, personalize, and review professional emails. This system orchestrates a multi-agent workflow to transform user input into high-quality, contextually appropriate emails through intent detection, tone styling, draft composition, personalization, and quality review.

## Features
- **Intent Detection**: Analyze and classify user intent (outreach, follow-up, apology, escalation, info)
- **Draft Writing**: Generate complete, well-structured email bodies
- **Tone Styling**: Determine and apply appropriate tone and style rules
- **Personalization**: Customize emails for specific recipients with learned user preferences
- **Review & Validation**: Grammar, tone, and coherence quality assurance
- **Multi-Agent Orchestration**: Coordinated workflow with intelligent routing and error recovery
- **User Profile Management**: Store and leverage learned user communication patterns
- **Retry & Fallback Mechanisms**: Graceful error handling with automatic retry logic

## Architecture & Workflow

### System Architecture
The system follows a **multi-agent orchestration pattern** using LangGraph to coordinate specialized agents:

```
User Input → LangGraph State Manager → Sequential Agent Pipeline → Final Output
```

### Workflow Flow
The email generation workflow follows this sequential and conditional path:

```
1. INPUT PARSING PHASE
   ↓
2. INTENT DETECTION
   ↓
3. TONE STYLING
   ↓
4. DRAFT WRITING
   ↓
5. QUALITY REVIEW
   ↓
6. ROUTING DECISION
   ├─→ RETRY (tone/style adjustment) → back to step 3
   ├─→ FALLBACK (system error) → generic response
   └─→ PERSONALIZATION (accepted quality)
   ↓
7. LEARNED PERSONALIZATION
   ↓
8. FINAL OUTPUT
```

### State Management
The system maintains an `EmailState` object that flows through all agents, containing:
- `raw_email`: Original user input
- `parsed`: Extracted signals (intent_hint, recipient, tone_hint, constraints)
- `intent`: Detected email intent and confidence score
- `tone`: Final tone and style rules
- `draft`: Generated email body
- `review`: Quality assessment and feedback
- `personalized_draft`: Draft with signature and sign-off
- `final_draft`: Output with learned personalizations
- `user_profile`: User-specific preferences and history
- `retry_count`: Tracking for retry attempts

### Technology Stack
- **LangGraph**: Multi-agent orchestration framework
- **LangChain**: Prompt management and LLM chaining
- **OpenAI GPT**: Primary LLM for agent reasoning
- **Streamlit**: User interface
- **Python 3.11+**: Core language

## Project Structure
```
src/
├── agents/                              # Agent implementations
│   ├── input_parser_agent.py           # Parse and extract structured signals
│   ├── intent_detection_agent.py       # Detect email intent
│   ├── draft_writer_agent.py           # Generate email body
│   ├── tone_stylist_agent.py           # Determine tone and style
│   ├── personalization_agent.py        # Add signature and formatting
│   ├── learned_personalization_agent.py # Apply learned user patterns
│   ├── review_agent.py                 # Quality assurance
│   └── router_agent.py                 # Conditional routing logic
├── workflow/
│   ├── langgraph_flow.py              # LangGraph workflow definition
│   └── state.py                        # Email state schema
├── integrations/
│   ├── openai_client.py               # OpenAI API client
│   └── cohere_client.py               # Cohere API client
├── memory/
│   ├── user_profiles.py               # User profile management
│   ├── draft_store.py                 # Draft persistence
│   └── user_profiles.json             # User data storage
└── ui/
    └── streamlit_app.py               # Web interface
data/
└── tone_samples/                       # Tone reference samples
config/
└── mcp.yaml                           # Configuration settings
```

## Agent Descriptions

### 1. **Input Parser Agent** (`input_parser_agent.py`)
**Role**: Extract and structure user requirements from raw email requests

**Responsibilities**:
- Parse unstructured user input
- Extract key signals: intent_hint, recipient type, tone hints, constraints
- Classify recipient relationship (client, manager, colleague, vendor, etc.)
- Identify explicit user requirements (deadlines, length, format)

**Output**: Structured JSON with parsed signals for downstream agents

**LLM Model**: OpenAI (parser configuration)

---

### 2. **Intent Detection Agent** (`intent_detection_agent.py`)
**Role**: Determine the final intent classification of the email

**Responsibilities**:
- Analyze parsed signals and context to detect true email intent
- Classify into allowed intents:
  - `outreach`: New contact/relationship initiation
  - `follow_up`: Continuity on previous communication
  - `apology`: Expressing regret or seeking reconciliation
  - `info`: Information sharing or updates
  - `escalation`: Urgent or high-priority matters
- Provide confidence score for detection

**Output**: JSON with intent type and confidence (0.0-1.0)

**LLM Model**: OpenAI (intent configuration)

---

### 3. **Tone Stylist Agent** (`tone_stylist_agent.py`)
**Role**: Determine appropriate tone and generate style rules

**Responsibilities**:
- Decide final email tone based on:
  - Detected intent
  - Recipient type and relationship
  - User preferences from profile
  - Parser-detected tone hints
- Generate style rules as list of guidelines:
  - Formal tone: Professional language, structured format, formal greetings
  - Casual tone: Conversational language, relaxed structure, friendly tone
  - Assertive tone: Direct statements, minimal filler, clear demands
- Handle retry scenarios by adjusting tone based on previous review feedback

**Output**: JSON with selected tone and array of style rules

**LLM Model**: OpenAI (tone configuration)

---

### 4. **Draft Writer Agent** (`draft_writer_agent.py`)
**Role**: Generate the complete email body

**Responsibilities**:
- Compose well-structured email body
- Follow style rules strictly
- Include appropriate greeting for recipient type
- Incorporate user length preference (short, medium, long)
- Include clear call-to-action
- Respect all constraints from user input
- Ensure professional quality
- Exclude closings/sign-offs (handled in personalization)

**Output**: Complete email body text

**LLM Model**: OpenAI (drafter configuration)

---

### 5. **Review Agent** (`review_agent.py`)
**Role**: Quality assurance and validation before sending

**Responsibilities**:
- Check grammar and spelling
- Verify tone matches intended style
- Ensure email coherence and completeness
- Validate alignment with original intent
- Identify issues for improvement
- Provide confidence score indicating readiness

**Output**: JSON with:
- `grammar_ok`: Boolean
- `tone_match`: Boolean
- `coherence_ok`: Boolean
- `issues`: Array of identified problems
- `confidence`: 0.0-1.0 score (0.9+: ready, 0.75-0.89: minor issues, <0.75: needs revision)

**LLM Model**: OpenAI (reviewer configuration)

---

### 6. **Router Agent** (`router_agent.py`)
**Role**: Intelligent routing based on review results

**Responsibilities**:
- **Accept Path**: If confidence ≥ 0.80, proceed to personalization
- **Retry Path**: If confidence < 0.80 and retries < 2, loop back to tone styling
  - Tone stylist receives review feedback and adjusts style rules
  - Cycle continues to improve quality
- **Fallback Path**: If retries exhausted (≥ 2 attempts), use generic safe email
  - Prevents infinite loops
  - Ensures system always produces output
  - Returns email with fallback flag

**Output**: Routing decision: "end" (personalize), "retry" (adjust), "fallback" (error)

---

### 7. **Personalization Agent** (`personalization_agent.py`)
**Role**: Add user-specific signature and formatting

**Responsibilities**:
- Apply user profile information:
  - Name, role, company
  - Preferred sign-off style (formal, friendly, minimal)
- Format email with appropriate closure:
  - Select sign-off based on style preference
  - Append signature block
- Save draft to persistent storage
- Update user interaction history

**Output**: Email with signature block and personalized formatting

---

### 8. **Learned Personalization Agent** (`learned_personalization_agent.py`)
**Role**: Apply learned communication patterns specific to user

**Responsibilities**:
- Retrieve user's communication history and patterns from profile
- Rewrite email body to match learned preferences:
  - Preferred tone and length
  - Favorite greetings and closings
  - Common phrases and language patterns
- Preserve original intent (does not alter message fundamentally)
- Match user's unique communication style
- Ensure email remains concise and natural

**Output**: Final email draft with learned personalizations applied

---

## Installation

### Prerequisites
- Python 3.11+
- Docker (optional)
- API Keys: OpenAI (required)

### Local Setup
```bash
# Clone repository
git clone <repository-url>
cd AI_EMAIL_LANG_GRAPH

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
export OPENAI_API_KEY="your-key-here"
# (On Windows: set OPENAI_API_KEY=your-key-here)
```

### Docker Setup
```bash
docker build -t ai-email-lang-graph .
docker run -e OPENAI_API_KEY="your-key-here" -p 8501:8501 ai-email-lang-graph
```

## Usage

### Running the Streamlit App
```bash
streamlit run src/ui/streamlit_app.py
```

The application will start at `http://localhost:8501`

### Workflow Execution
The LangGraph workflow is compiled and executed through:
```python
from workflow.langgraph_flow import email_graph

# Invoke the graph
result = email_graph.invoke({
    "raw_email": "User email request",
    "user_profile": {...}
})
final_email = result["final_draft"]
```

## Configuration
Configuration settings can be found in `config/mcp.yaml`.

### Model Configuration
Each agent has its own LLM configuration accessed via:
- `get_openai_llm("parser")` - Input parsing
- `get_openai_llm("intent")` - Intent detection
- `get_openai_llm("tone")` - Tone styling
- `get_openai_llm("drafter")` - Draft writing
- `get_openai_llm("reviewer")` - Quality review
- `get_openai_llm("learned_personalizer")` - Learned personalization

## API Integration
- **OpenAI**: Integration via `src/integrations/openai_client.py`
  - Used for all agent reasoning and generation
  - Configurable model deployments for different agent types
- **Cohere**: Integration via `src/integrations/cohere_client.py`
  - Alternative language model integration

## Data Storage
- **User Profiles**: `src/memory/user_profiles.json` - Stores user communication preferences and history
- **Draft History**: Stored via `DraftStore` for audit and learning
- **Tone Samples**: `data/tone_samples/` - Reference examples for tone styling

## Error Handling & Recovery
- **Retry Mechanism**: Failed reviews trigger tone adjustment and retry (max 2 attempts)
- **Fallback Email**: If max retries exceeded, system returns safe generic email
- **Graceful Degradation**: System always produces output, never fails silently
- **Confidence Scoring**: All agents provide confidence metrics for transparency


## License
[Add license information here]
