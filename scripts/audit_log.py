"""Append-only audit log of buyer-data access (NO personal data: time, order id, action). Kept in the repo >= 12 months."""
import os, datetime as dt
def log(action, order_id, note=""):
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audit"); os.makedirs(d, exist_ok=True)
    f = os.path.join(d, "buyer-data-access-%s.log" % dt.datetime.utcnow().strftime("%Y-%m"))
    with open(f, "a") as h: h.write("%s\t%s\t%s\t%s\n" % (dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"), action, order_id, note))
