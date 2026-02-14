from memory.draft_store import save_user_draft
from memory.user_profiles import (update_user_profile, get_user_profile as fetch_user_profile)
def personalization_node(state):
    draft = state["draft"]
    profile = state.get("user_profile", {})
    style = profile.get("style_preferences", {})

    # --- Sender-pref personalized draft (existing) ---

    signoff_style = style.get("sign_off", "formal")

    signoffs = {
        "formal": "Regards,",
        "friendly": "Best regards,",
        "minimal": "-"
    }

    signoff = signoffs.get(signoff_style, "Regards,")

    signature_lines = []

    if profile.get("name"):
        signature_lines.append(profile["name"])
    if profile.get("role"):
        signature_lines.append(profile["role"])
    if profile.get("company"):
        signature_lines.append(profile["company"])

    signature = "\n".join(signature_lines)

    if signoff_style == "minimal":
        personalized_pref = f"{draft}\n\n{signature}"
    else:
        personalized_pref = f"{draft}\n\n{signoff}\n{signature}"

    
    print("=== OUTPUT from personalization_node ===")    
    print(personalized_pref)
    state["personalized_draft"] = personalized_pref
    return state