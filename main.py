from fastapi import FastAPI, HTTPException
from models import LeadInput
from database import init_db, create_or_get_lead, update_lead, get_leads, get_activity, record_error
from qualification import extract
from scoring import score_lead
from routing import choose_action

app=FastAPI(title="Prewise Agentic Lead Automation", version="1.0.0")

@app.on_event("startup")
def startup():
    init_db()

@app.get("/")
def root():
    return {"name":"Prewise Lead Automation","workflow":"Capture -> Qualify -> Store -> Score -> Act","docs":"/docs"}

@app.post("/webhook/lead")
def ingest(payload: LeadInput):
    init_db()
    data=payload.model_dump()
    lead, created, dedupe_type=create_or_get_lead(data)
    if not created:
        return {"lead_id":lead["id"],"created":False,"dedupe":dedupe_type,"message":"Existing lead retained; no duplicate action triggered."}
    try:
        q, model_version=extract(data)
        score=score_lead(data,q)
        status, action=choose_action(data,q,score)
        if status not in {"Handed Over", "Opted-out"}:
            update_lead(lead["id"], q.model_dump(), score.score, score.reason, score.confidence, "Qualifying")
            update_lead(lead["id"], q.model_dump(), score.score, score.reason, score.confidence, "Scored")
        update_lead(lead["id"], q.model_dump(), score.score, score.reason, score.confidence, status,
                    owner="Sales team" if status=="Handed Over" else None)
        return {"lead_id":lead["id"],"created":True,"source":data["source"],
                "qualification":q.model_dump(),"score":score.model_dump(),
                "status":status,"action":action,"model_version":model_version}
    except Exception as e:
        record_error(lead["id"], "qualification_scoring_or_routing", e)
        raise HTTPException(status_code=500, detail=f"Processing failed; error recorded for operator review: {str(e)}")

@app.get("/leads")
def leads():
    init_db()
    return get_leads()

@app.get("/leads/{lead_id}/activity")
def activity(lead_id:int):
    init_db()
    return get_activity(lead_id)
