# reprice.py — durable catalogue overlay applied by page.py just before writing
# catalogue.json. Keeps the source rows untouched; every rule here is editable and
# re-applied on every rebuild. Approved anchors (adjust in future live as needed).
import re

FX = 1500

# ---- Online: priced BELOW hybrid same level (no workshop/practicum cost) ----
ONLINE_RATE = {'L1':500,'L2':400,'L3':700,'L4':780,'L5':800,'L6':850,'LT':900}
ONLINE_DEFAULT = 650
EXAMPREP_CAP = 120000
ONLINE_FLOOR = 35000          # no online course is priced below this (tuition only)
ONLINE_PLATFORM_FEE = 12500   # separate line: online use of the system for study + assessment
EXAMPREP_KW = re.compile(r'USMLE|PLAB|NCLEX|MCCQE|NAC OSCE|\bAMC\b|HPCSA|KMPDC|MDCN|\bORE\b|'
    r'\bADC\b|INBDE|KAPS|FPGEE|NAPLEX|Approbation|Anerkennung|NZREX|PRES|OSPAP|Licensure|'
    r'Registration Exam|Board Exam|Qualifying Exam|Recognition', re.I)

# ---- Apprenticeship (industry practical placement) ----
APPR_INDUSTRIES = {'CON','AUT','BTY','FSH','ENR','FDB','MFG','CRE','AGR','HOM'}
# Placement months by level: foundational trades carry the longest apprenticeship,
# tapering at higher levels (a Level 5/6 trainee is already a competent practitioner).
PLACEMENT_MONTHS = {'L2':12,'L3':12,'L4':9,'L5':6,'L6':6}
APPR_MONTHLY = 10000          # per-student monthly charge for the placement
MASTER_SHARE = 0.50           # share of the apprenticeship fee that is the master token
APPR_LABEL = 'Industry Practical & Apprenticeship'

# ---- Pilot ("Most popular at our Centre") ----
PILOT_INDUSTRIES = {'BUS','ICT','CYB'}   # business/management + AI/ML + cybersecurity
PILOT_KW = re.compile(
    r'solar|satellite|cctv|surveillance|electrical install|electrical.*repair|'
    r'digital content|blogging|social media|creative media|photograph|cinematograph|'
    r'video product|video edit|graphic design|digital marketing|e-?commerce|'
    r'travel agen|tour oper|front office|front-office|office admin|office technolog|'
    r'call cent|computer oper|health.*social care|social care|geriatric|child\s?care|'
    r'childcare|health.*safety.*environ|\bHSE\b|machine learning|artificial intelligence|\bAI\b',
    re.I)

def _r1000(x): return int(round(x/1000.0))*1000

def apply(compact):
    rep = {'online':[], 'nsqf':[], 'appr':[], 'pilot':0}
    for c in compact:
        qc = c.get('qc'); m = c.get('m'); t = c.get('t',''); inn = c.get('in')
        n = c.get('n') or 0; h = c.get('h') or 0; p = c.get('p') or 0
        closed = c.get('am') in ('Closed','Opening soon')

        # ---- 1) Online repricing (open programmes only) ----
        if m == 'ONL' and not closed:
            if n > 0:
                if EXAMPREP_KW.search(t):
                    computed = EXAMPREP_CAP
                else:
                    rate = ONLINE_RATE.get(qc, ONLINE_DEFAULT)
                    computed = _r1000(h*rate) or n
                new = max(ONLINE_FLOOR, min(n, computed))   # floor 35,000; bring overpriced down
                if new != n:
                    if c.get('x'): c['x'] = round(c['x'] * new / n)
                    c['n'] = new
                    c['af'] = round(new / FX, 2)
                    rep['online'].append([c['i'], t[:46], qc, h, n, new, n-new])
                    n = new
            c['opf'] = ONLINE_PLATFORM_FEE   # separate online platform & assessment fee

        # ---- 2) NSQF re-map to NBTE bands ----
        old_nl = c.get('nl')
        if qc == 'ND' and c.get('nl') != 4:
            c['nl'] = 4; rep['nsqf'].append([c['i'], t[:46], 'ND', old_nl, 4])
        elif qc == 'HND' and c.get('nl') != 5:
            c['nl'] = 5; rep['nsqf'].append([c['i'], t[:46], 'HND', old_nl, 5])
        elif qc == 'L7':
            c['qc'] = 'L6'; c['q'] = (c.get('q') or '').replace('Level 7','Level 6'); c['nl'] = 6
            c['cl'] = re.sub(r'NSQF Level 7','NSQF Level 6', c.get('cl',''))
            rep['nsqf'].append([c['i'], t[:46], 'L7->L6', old_nl, 6]); qc = 'L6'
        elif qc == 'L6' and c.get('nl') == 6:   # masterclass professional certs (not HND)
            c['nl'] = 5
            c['cl'] = re.sub(r'\(aligned to NSQF Level 6\)',
                             '(Professional Certification, benchmarked to NBTE NSQ standards)',
                             c.get('cl',''))
            rep['nsqf'].append([c['i'], t[:46], 'L6 masterclass', 6, 5])

        # ---- 3) Apprenticeship (industry practical placement) ----
        if (inn in APPR_INDUSTRIES and p > 0 and qc in PLACEMENT_MONTHS
                and m in ('HYB','WKS') and not closed):
            months = PLACEMENT_MONTHS[qc]
            apf = APPR_MONTHLY * months            # separate "Industry Practical & Apprenticeship" fee
            token_total = round(MASTER_SHARE * apf)
            token_month = round(token_total / months)
            c['ap']  = 1
            c['apm'] = months
            c['apf'] = apf
            c['apmo'] = APPR_MONTHLY               # monthly charge to student
            c['aps'] = int(MASTER_SHARE*100)       # master share %
            c['apt'] = token_month                 # monthly master token per student
            c['apl'] = APPR_LABEL
            dur = 'Apprenticeship: %d months supervised industry placement after Wave 1.' % months
            if dur not in (c.get('ds') or ''):
                c['ds'] = ((c.get('ds') or '').rstrip() + '  ' + dur).strip()
            rep['appr'].append([c['i'], t[:46], inn, qc, n, months, apf, token_total, token_month, n+apf])

        # ---- 4) Pilot tagging ----
        if inn in PILOT_INDUSTRIES or PILOT_KW.search(t):
            c['pt'] = 1
            rep['pilot'] += 1

    return compact, rep
