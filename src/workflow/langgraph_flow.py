from langgraph.graph import StateGraph, END

from workflow.state import EmailState

from agents.input_parser_agent import input_parser_node
from agents.intent_detection_agent import intent_detection_node
from agents.tone_stylist_agent import tone_stylist_node
from agents.draft_writer_agent import draft_writer_node
from agents.personalization_agent import personalization_node
from agents.review_agent import review_node
from agents.router_agent import router_node, retry_node, fallback_node
from agents.learned_personalization_agent import learned_personalization_node

graph = StateGraph(EmailState)

graph.set_entry_point("parse")

graph.add_node("parse", input_parser_node)
graph.add_node("intent", intent_detection_node)
graph.add_node("tone", tone_stylist_node)
graph.add_node("draft", draft_writer_node)
graph.add_node("personalize", personalization_node)
graph.add_node("personalize_learned", learned_personalization_node)
graph.add_node("review", review_node)
graph.add_node("retry", retry_node)
graph.add_node("fallback", fallback_node)

graph.add_edge("parse", "intent")
graph.add_edge("intent", "tone")
graph.add_edge("tone", "draft")
graph.add_edge("draft", "review")

graph.add_conditional_edges(
    "review",
    router_node,
    {
        "retry": "retry",
        "fallback": "fallback",
        "end": "personalize"
    }
)

graph.add_edge("retry", "tone")  # After increment, go back to tone
graph.add_edge("fallback", END)
graph.add_edge("personalize", "personalize_learned")
graph.add_edge("personalize_learned", END)


email_graph = graph.compile()
