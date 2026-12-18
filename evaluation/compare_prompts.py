"""Lightweight controlled comparison: baseline rules vs a conservative rubric variant.
This is transparent and reproducible without paid API calls; the production extractor can
optionally use the configured LLM. The report labels the comparison accurately."""
import json
from pathlib import Path
cases=json.loads((Path(__file__).resolve().parents[1]/"data/synthetic_leads.json").read_text())
def baseline(x):
    t=x["message"].lower()
    if any(k in t for k in ["urgent","immediately","this week"]) and any(k in t for k in ["budget","₹","lakh","rs"]): return "Hot"
    if any(k in t for k in ["student","assignment","just browsing","spam","free classes"]): return "Cold"
    return "Warm"
def conservative(x):
    t=x["message"].lower()
    if any(k in t for k in ["complaint","legal notice","speak to a human","unsubscribe","stop messaging"]): return "Warm"
    if all(k in t for k in ["budget","this week"]) and any(k in t for k in ["founder","ceo","owner","director"]): return "Hot"
    if any(k in t for k in ["student","assignment","just browsing","spam","free classes"]): return "Cold"
    return "Warm"
for name,fn in [("baseline_keyword_prompt_proxy",baseline),("conservative_guardrail_proxy",conservative)]:
    correct=sum(fn(x)==x["expected"] for x in cases)
    print(f"{name}: {correct}/{len(cases)} = {correct/len(cases):.1%}")
