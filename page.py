import json, sys
sys.path.insert(0,"/home/claude/m")
from merge import INDUSTRY, SURCHARGE, PLATFORM_NGN, PLATFORM_USD, FX, MODES
from alias import aliases_for
import showcase

M = json.load(open("/home/claude/m/master.json"))
rows = M["rows"]

def admission(r):
    """Admission status. An explicit row value wins (e.g. 'Opening soon' for
    new programmes awaiting a fee). ND/HND are Closed (showcase); the rest Open."""
    if r.get("admission"): return r["admission"]
    lvl = str(r.get("level") or "").upper()
    lc  = str(r.get("level_code") or "").upper()
    if lc in ("ND","HND") or "HIGHER NATIONAL DIPLOMA" in lvl or lvl=="NATIONAL DIPLOMA":
        return "Closed"
    return "Open"

compact = []
for r in rows:
    compact.append({
      "i": r["id"], "t": r["title"], "pv": r["provider"], "se": r["series"],
      "in": r["industry"], "ct": r["category"], "sc": r["subcategory"],
      "q": r["level"], "qc": r["level_code"], "c": r["cert"],
      "m": r["mode"], "ma": r["modes"],
      "w": r["weeks"] or 4, "h": r["hours"], "o": r["online"], "p": r["prac"],
      "e": r["entry"], "n": r["ngn"], "a": r["af"], "x": r["intl"],
      "af": r["app_ngn"], "au": r["app_usd"], "cf": r["cert_ngn"],
      "vf": r.get("verif_ngn",2000), "pf": r.get("placement_ngn",0),
      "tr": bool(r["transcript"]), "ni": r["ni"], "pl": r["plan"],
      "d": r.get("doc",""), "dv": r.get("doc_view",""), "img": r.get("img",""),
      "rc": bool(r.get("recert")), "cp": bool(r.get("compl")),
      "dp": bool(r.get("derived_price")), "nt": (r.get("note") or "")[:150],
      "ab": aliases_for(r),
      "nl": r.get("nsqf_level"), "cl": r.get("cert_line",""),
      "ne": bool(r.get("nsq_eligible")), "na": bool(r.get("nsq_awarded")),
      "am": admission(r), "dl": "",
      "fl": r.get("flagship", 0), "dr": r.get("desc_link",""),
      "st": bool(r.get("self_taught")), "ds": r.get("desc",""),
    })

# Polytechnic (ND/HND) showcase programmes: admissions Closed, no live fee.
show = showcase.rows()
try:
    _st = json.load(open("/home/claude/m/showcase_teasers.json"))
except Exception:
    _st = {}
for s in show:
    # Full description PDF is generated and ready; frontend still hides it while Closed.
    s["dr"] = "desc/%s.pdf" % s["i"]
    s["ds"] = _st.get(s["i"], "")
    s["fl"] = 0; s["st"] = False
compact += show

# Closed or Opening-soon programmes carry NO fee data to the frontend. Fees are
# suggested and kept in the backend only; descriptions exist but the UI hides them.
for c in compact:
    if c.get("am") in ("Closed", "Opening soon"):
        for k in ("n", "a", "af", "au", "cf", "vf", "pf"):
            c[k] = 0
        c["pl"] = []

# Durable repricing / re-tagging overlay (approved anchors; editable in reprice.py).
import reprice
compact, _reprice_report = reprice.apply(compact)

counts = {}
for c in compact: counts[c["in"]] = counts.get(c["in"],0)+1
subs = {}
for c in compact: subs.setdefault(c["in"],set()).add(c["sc"])

META = json.dumps({
 "ind": INDUSTRY, "counts": counts,
 "subs": {k:sorted(v) for k,v in subs.items()},
 "modes": {k:{"n":v[0],"on":v[1],"pr":v[2],"f":v[3]} for k,v in MODES.items()},
 "sur": SURCHARGE, "pNGN": PLATFORM_NGN, "pUSD": PLATFORM_USD, "fx": FX,
 "providers": sorted({c["pv"] for c in compact}),
 "series": sorted({c["se"] for c in compact}),
 "levels": sorted({c["q"] for c in compact}),
}, separators=(",",":"))

ICONS = {
 "TRN":"M4 16V9a1 1 0 011-1h9v8M4 16h12m-12 0v2m12-2v2m0-8h3l2 3v3h-5",
 "FSH":"M8 4l-4 3 2 3 2-1v11h8V9l2 1 2-3-4-3-4 2-4-2z",
 "BTY":"M12 3a4 4 0 014 4c0 3-4 6-4 6s-4-3-4-6a4 4 0 014-4zm-3 13h6l1 5H8l1-5z",
 "CON":"M3 21h18M5 21V10l7-5 7 5v11M9 21v-6h6v6",
 "ENR":"M13 2L4 14h6l-1 8 9-12h-6l1-8z",
 "FDB":"M5 3v8a3 3 0 003 3v7M5 3h0m3 0v5M11 3v5M17 3c-1 0-2 3-2 6s1 3 1 3v9",
 "AGR":"M12 20V9m0 0C9 9 7 7 7 4c3 0 5 2 5 5zm0 0c3 0 5-2 5-5-3 0-5 2-5 5zM4 20h16",
 "AUT":"M5 17h14M5 17a2 2 0 11-4 0 2 2 0 014 0zm14 0a2 2 0 104 0 2 2 0 00-4 0zM3 13l2-6h14l2 6v4H3v-4z",
 "CRE":"M4 5h16v11H4zM9 20h6M12 16v4M8 10l2 2 3-4 3 4",
 "HOM":"M3 11l9-7 9 7v9a1 1 0 01-1 1h-5v-6H9v6H4a1 1 0 01-1-1v-9z",
 "RET":"M3 6h18l-2 12H5L3 6zm3 0a3 3 0 016 0m0 0a3 3 0 016 0",
 "BUS":"M4 7h16v12H4zM9 7V5a2 2 0 012-2h2a2 2 0 012 2v2M4 12h16",
 "ICT":"M4 5h16v10H4zM8 19h8M12 15v4M9 9l2 2-2 2m4 0h3",
 "CYB":"M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6l8-3zm0 6v4m0 3h.01",
 "FIN":"M12 3v18M8 7h6a3 3 0 010 6H9a3 3 0 000 6h7",
 "MFG":"M4 20V10l5 3V10l5 3V8l6 4v8H4zM7 16h.01M12 16h.01M17 16h.01",
 "ADV":"M9 9h6v6H9zM4 9h5M4 15h5M15 9h5M15 15h5M9 4v5M15 4v5M9 15v5M15 15v5",
 "LAB":"M9 3v6l-5 9a2 2 0 002 3h12a2 2 0 002-3l-5-9V3M8 3h8M7 15h10",
 "HSC":"M12 21s-7-4.5-7-10a4 4 0 017-2.5A4 4 0 0119 11c0 5.5-7 10-7 10zM12 9v5m-2.5-2.5h5",
 "LIC":"M12 3a9 9 0 100 18 9 9 0 000-18zM3 12h18M12 3c2.5 3 2.5 15 0 18M12 3c-2.5 3-2.5 15 0 18",
 "LNG":"M4 5h10M9 3v2m0 0c0 4-2 7-5 9m3-4c1 2 3 4 5 5M13 20l4-9 4 9m-7-3h6",
}

HTML = open("/home/claude/m/template.html").read()
HTML = (HTML.replace("__META__", META)
            .replace("__ICONS__", json.dumps(ICONS, separators=(",",":"))))
open("/home/claude/m/index.html","w").write(HTML)
open("/home/claude/m/catalogue.json","w").write(json.dumps(compact, separators=(",",":")))
print("index.html    :", round(len(HTML)/1024), "KB")
print("catalogue.json:", round(len(json.dumps(compact,separators=(',',':')))/1024), "KB")
print("entries:", len(compact), "| industries:", len(counts))
