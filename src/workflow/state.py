from typing import TypedDict, Optional, Dict, Any

class EmailState(TypedDict):
    raw_email: str

    parsed: Optional[Dict[str, Any]]
    intent: Optional[Dict[str, Any]]
    tone: Optional[Dict[str, Any]]

    draft: Optional[str]
    personalized_draft: Optional[str] # sender-preference based
    final_draft: Optional[str]             # Learned-personalized draft (final output)
    review: Optional[Dict[str, Any]]

    retry_count: int
    user_profile: Optional[Dict[str, Any]]
