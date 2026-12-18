from models import ScoreResult

def score_lead(lead, q):
    msg=lead["message"].lower()
    if q.opt_out:
        return ScoreResult(score="Cold", reason="Contact opted out; no marketing action is permitted.", confidence=1.0, signals=["opt_out"])
    if q.sensitive:
        return ScoreResult(score="Warm", reason="Sensitive request requires immediate human review; automated outreach is blocked.", confidence=1.0, signals=["sensitive_case"])
    points=0; signals=[]
    if q.need: points+=2; signals.append("defined_need")
    if q.budget: points+=2; signals.append("budget_provided")
    if q.timeline and any(x in q.timeline for x in ["immediately","urgent","this week","this month"]):
        points+=2; signals.append("urgent_timeline")
    elif q.timeline: points+=1; signals.append("timeline_provided")
    if q.decision_maker is True: points+=2; signals.append("decision_maker")
    if lead.get("email") or lead.get("phone"): points+=1; signals.append("contact_available")
    if any(x in msg for x in ["just browsing","student project","assignment","spam","free followers"]):
        points-=4; signals.append("low_intent_or_out_of_scope")
    if points>=7:
        label="Hot"
    elif points>=3:
        label="Warm"
    else:
        label="Cold"
    confidence=min(0.98, 0.55 + abs(points-3)*0.07 + (0.08 if len(signals)>=3 else 0))
    if len(q.missing_fields)>=3: confidence=min(confidence,0.64)
    reason=f"{label} lead based on {', '.join(signals) if signals else 'limited buying signals'} (rubric score {points})."
    return ScoreResult(score=label, reason=reason, confidence=round(confidence,2), signals=signals)
