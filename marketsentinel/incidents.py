"""Reconstruct incident metadata deterministically from signed rows."""
def correlate(rows,instrument):
    incidents=[]
    for row in rows:
        if not row["alert"]:
            continue
        status=row["status"]
        category=status if status!="OK" else "SURVEILLANCE_INDICATOR"
        account=row["event"].get("account","unknown")
        recent=next((i for i in reversed(incidents) if i["account"]==account and i["category"]==category and row["id"]-i["events"][-1]<=5),None)
        if recent:
            recent["events"].append(row["id"])
        else:
            incidents.append(dict(id="INC-%03d"%(len(incidents)+1),category=category,account=account,instrument=instrument,
                severity="high" if status not in ("OK","MODEL_UNAVAILABLE") else "review",events=[row["id"]]))
    return incidents
