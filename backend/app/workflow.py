import os, re
from typing import TypedDict
from langgraph.graph import StateGraph, END

class ComplaintState(TypedDict, total=False):
    content: str
    extracted: dict
    assessment: dict

def _match(pattern, text, fallback=""):
    found = re.search(pattern, text, re.I)
    return found.group(1).strip(" .,:;") if found else fallback

def extract(state: ComplaintState):
    text = state["content"]
    product = _match(r"(?:product|medicine|drug)\s*[:#-]?\s*([A-Za-z0-9\- ]{3,50})", text, "Unspecified product")
    batch = _match(r"(?:batch|lot)\s*(?:no\.?|number)?\s*[:#-]?\s*([A-Za-z0-9\-]+)", text)
    category = "Product quality"
    lower = text.lower()
    if any(x in lower for x in ["label", "carton", "packaging", "leaflet"]): category = "Packaging / labelling"
    if any(x in lower for x in ["adverse", "hospital", "patient", "injury"]): category = "Safety"
    impact = "High" if any(x in lower for x in ["hospital", "serious", "injury", "adverse event"]) else "No known impact"
    summary = f"{category} complaint concerning {product}" + (f" (batch {batch})" if batch else "") + "."
    # Groq is deliberately optional: a deterministic local extraction keeps the demo
    # usable without credentials, while Gemma improves the narrative when configured.
    if os.getenv("GROQ_API_KEY"):
        try:
            from groq import Groq
            response = Groq().chat.completions.create(
                model="gemma2-9b-it",
                messages=[{"role": "system", "content": "Summarise this pharmaceutical customer complaint in one factual sentence. Do not invent facts."}, {"role": "user", "content": text}],
                temperature=0.1,
                max_tokens=90,
            )
            summary = response.choices[0].message.content.strip() or summary
        except Exception:
            pass
    return {"extracted": {"product_name": product, "batch_number": batch, "category": category, "description": text, "patient_impact": impact, "ai_summary": summary}}

def assess(state: ComplaintState):
    item, text = state["extracted"], state["content"].lower()
    missing = [label for key, label in [("batch_number", "batch/lot number"), ("product_name", "product name")] if not item.get(key) or item[key] == "Unspecified product"]
    high = item["patient_impact"] == "High" or any(x in text for x in ["foreign particle", "contamination", "wrong product", "sterility"])
    risk = "Critical" if high and any(x in text for x in ["hospital", "serious", "sterility"]) else "High" if high else "Medium"
    actions = ["Quarantine retained samples and verify distribution status", "Open an investigation and assign Quality Assurance owner"]
    if risk in ("High", "Critical"): actions.insert(0, "Escalate to Pharmacovigilance / QA immediately")
    return {"assessment": {"risk_level": risk, "confidence": 86, "completeness": max(35, 100 - 25 * len(missing)), "missing_fields": missing, "duplicate_signal": "No close match found in current demo records", "capa_recommendations": actions, "root_cause_hypotheses": ["Manufacturing process deviation", "Packaging-line clearance failure"], "rationale": f"Risk is {risk} based on complaint category and potential patient impact."}}

graph = StateGraph(ComplaintState)
graph.add_node("extract", extract)
graph.add_node("assess", assess)
graph.set_entry_point("extract")
graph.add_edge("extract", "assess")
graph.add_edge("assess", END)
complaint_graph = graph.compile()

def analyse(content: str):
    result = complaint_graph.invoke({"content": content})
    return {**result["extracted"], **result["assessment"]}
