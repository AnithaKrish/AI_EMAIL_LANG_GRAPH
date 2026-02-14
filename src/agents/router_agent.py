def router_node(state):
    review = state["review"]
    confidence = review.get("confidence", 0)
    retry_count = state.get("retry_count", 0)

    print(
        f"=== ROUTER === confidence={confidence}, retry_count={retry_count}"
    )

    # Accept draft
    if confidence >= 0.8:
        return "end"

    # Retry by adjusting tone instructions
    if retry_count < 2:
        return "retry"

    # Safety fallback
    return "fallback"

def retry_node(state):
    print("=== RETRY NODE ===")
    state["retry_count"] = state.get("retry_count", 0) + 1
    return state

def fallback_node(state):
    fallback_draft = (
        "Dear User,\n\n"
        "Our AI Email Assistant is currently unavailable.\n\n"
        "Please try again after some time. We apologize for the inconvenience.\n\n"
        "Thank you."
    )

    return {
        "personalized_draft": fallback_draft,
        "review": {
            "grammar_ok": True,
            "tone_match": True,
            "coherence_ok": True,
            "issues": ["Universal system fallback used"],
            "confidence": 0.5,
            "fallback_used": True
        },
        "retry_count": state.get("retry_count", 0)
    }

