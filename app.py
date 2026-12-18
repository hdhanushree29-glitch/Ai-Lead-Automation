import streamlit as st, requests, json, pandas as pd
API=st.sidebar.text_input("API URL","http://127.0.0.1:8000")
st.title("Prewise | AI Lead Automation")
st.caption("Capture → Qualify → Store → Score → Act")
with st.expander("Submit a test lead", expanded=True):
    source=st.selectbox("Source",["instagram","website"])
    external=st.text_input("External ID","demo-001")
    name=st.text_input("Name","Asha Rao")
    email=st.text_input("Email","asha@example.com")
    phone=st.text_input("Phone","+919876543210")
    message=st.text_area("Message","I am the founder and need an AI chatbot urgently this month. Budget ₹2 lakh.")
    if st.button("Process lead"):
        payload={"source":source,"external_id":external,"name":name,"email":email or None,"phone":phone or None,"message":message}
        try:
            r=requests.post(API+"/webhook/lead",json=payload,timeout=30)
            st.json(r.json())
        except Exception as e: st.error(str(e))
st.subheader("CRM records")
if st.button("Refresh leads"):
    st.session_state["refresh"]=True
try:
    rows=requests.get(API+"/leads",timeout=5).json()
    if rows:
        df=pd.DataFrame(rows)
        st.dataframe(df[["id","source","name","email","score","confidence","status","created_at"]],use_container_width=True)
        selected=st.number_input("Activity history for lead ID",min_value=1,step=1)
        if st.button("Show activity"):
            st.json(requests.get(f"{API}/leads/{selected}/activity").json())
    else: st.info("No leads yet. Submit a sample lead above or run the evaluation harness.")
except Exception: st.warning("Start the FastAPI server to connect the dashboard.")
