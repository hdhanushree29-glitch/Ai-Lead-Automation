import os, sys, json, tempfile, time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from database import init_db, create_or_get_lead, update_lead, DB_PATH
from qualification import extract
from scoring import score_lead
from routing import choose_action
from sklearn.metrics import confusion_matrix, classification_report, accuracy_score
import pandas as pd

DATA=Path(__file__).resolve().parents[1]/"data"/"synthetic_leads.json"
def run():
    with open(DATA,encoding="utf-8") as f: cases=json.load(f)
    init_db()
    results=[]; start=time.perf_counter()
    for item in cases:
        data={k:item[k] for k in ["source","external_id","name","email","phone","message"]}
        lead,created,dedupe=create_or_get_lead(data)
        q,version=extract(data); s=score_lead(data,q); status,action=choose_action(data,q,s)
        if created:
            if status not in {"Handed Over", "Opted-out"}:
                update_lead(lead["id"],q.model_dump(),s.score,s.reason,s.confidence,"Qualifying")
                update_lead(lead["id"],q.model_dump(),s.score,s.reason,s.confidence,"Scored")
            update_lead(lead["id"],q.model_dump(),s.score,s.reason,s.confidence,status)
        results.append({"case_id":item["case_id"],"category":item["category"],"expected":item["expected"],
                        "predicted":s.score,"confidence":s.confidence,"status":status,"dedupe":dedupe,
                        "model_version":version,"signals":s.signals,"reason":s.reason,"action":action})
    elapsed=(time.perf_counter()-start)
    y=[x["expected"] for x in results]; p=[x["predicted"] for x in results]
    labels=["Hot","Warm","Cold"]
    cm=confusion_matrix(y,p,labels=labels)
    report=classification_report(y,p,labels=labels,output_dict=True,zero_division=0)
    out={"total":len(results),"accuracy":accuracy_score(y,p),"confusion_matrix":{"labels":labels,"matrix":cm.tolist()},
         "classification_report":report,"avg_latency_seconds":elapsed/len(results),
         "estimated_cost_per_lead_usd":0.0 if not os.getenv("OPENAI_API_KEY") else "Check provider usage dashboard",
         "hot_recall":report["Hot"]["recall"],"results":results}
    outdir=Path(__file__).resolve().parent
    (outdir/"evaluation_results.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
    pd.DataFrame(results).to_csv(outdir/"case_results.csv",index=False)
    print(json.dumps({k:v for k,v in out.items() if k!="results"},indent=2))
    print("\\nNote: duplicate cases are evaluated as scoring examples; API-level dedupe is tested separately.")
if __name__=="__main__": run()
