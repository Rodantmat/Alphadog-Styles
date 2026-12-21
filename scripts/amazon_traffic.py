"""READ-ONLY: Amazon Sales & Traffic report (page views, sessions, units, orders) per ASIN, last 30 days. Prints aggregates only."""
import os,sys,json,datetime
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import amazon_sp as A
c={"CLIENT_ID":os.environ["AMZ_LWA_CLIENT_ID"].strip(),"CLIENT_SECRET":os.environ["AMZ_LWA_CLIENT_SECRET"].strip(),"REFRESH_TOKEN":os.environ["AMZ_LWA_REFRESH_TOKEN"].strip()}
end=datetime.date.today()-datetime.timedelta(days=1); start=end-datetime.timedelta(days=29)
for lvl in ("CHILD",):
    st,txt=A.report(c,"GET_SALES_AND_TRAFFIC_REPORT",start.isoformat()+"T00:00:00Z",end.isoformat()+"T23:59:59Z",{"asinGranularity":lvl,"dateGranularity":"MONTH"},wait_minutes=25)
    print("REPORT",lvl,st,len(txt))
    if st!="DONE": continue
    d=json.loads(txt)
    print("SALES_TRAFFIC_TOTAL",json.dumps(d.get("salesAndTrafficByDate")or d.get("reportSpecification"))[:900])
    rows=d.get("salesAndTrafficByAsin") or []
    print("ASIN_ROWS",len(rows))
    tv=sum((r.get("trafficByAsin") or {}).get("pageViews",0) for r in rows); ts=sum((r.get("trafficByAsin") or {}).get("sessions",0) for r in rows)
    tu=sum((r.get("salesByAsin") or {}).get("unitsOrdered",0) for r in rows)
    print("TOTALS pageViews",tv,"sessions",ts,"units",tu)
    top=sorted(rows,key=lambda r:-(r.get("trafficByAsin") or {}).get("pageViews",0))[:10]
    for r in top: print("TOP",r.get("childAsin"),(r.get("trafficByAsin") or {}).get("pageViews"),(r.get("trafficByAsin") or {}).get("sessions"),(r.get("salesByAsin") or {}).get("unitsOrdered"))
