"""NYC incidents closed as 'patient pronounced dead' (83) with a final code other than ARREST. One file per year."""
import requests,concurrent.futures as c,os
os.makedirs("data/nyc83",exist_ok=True)
C="incident_id,incident_datetime,initial_call_type,initial_severity_level_code,final_call_type,final_severity_level_code,dispatch_response_seconds_qy,incident_response_seconds_qy,incident_travel_tm_seconds_qy,valid_incident_rspns_time_indc,valid_dispatch_rspns_time_indc,first_assignment_datetime,first_activation_datetime,first_on_scene_datetime,incident_disposition_code,borough,zipcode,held_indicator,reopen_indicator,transfer_indicator,special_event_indicator,standby_indicator"
def g(y):
    f=f"data/nyc83/{y}.csv"
    if os.path.exists(f):return
    r=requests.get("https://data.cityofnewyork.us/resource/76xm-jjuj.csv",params={"$select":C,"$where":f"incident_disposition_code='83' AND final_call_type!='ARREST' AND incident_datetime between '{y}-01-01T00:00:00' and '{y}-12-31T23:59:59'","$order":"incident_id","$limit":50000},timeout=300);r.raise_for_status();open(f,"w",encoding="utf8").write(r.text);print(y,r.text.count("\n")-1,flush=True)
with c.ThreadPoolExecutor(6) as x:list(x.map(g,range(2005,2027)))
