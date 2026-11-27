import pandas as pd, json, datetime

# 1. MASTER 124 LIST from CSBF
master = pd.read_excel('CSBF.xlsx', sheet_name='Sheet1')
master = master.rename(columns={
  'Store Code':'code',
  'Store Name (Reporting)':'name',
  'Area Manager':'manager',
  'Region':'region',
  'Market Name':'market'
})
all_stores = []
for _, r in master.iterrows():
    all_stores.append({
      "code": str(r['code']),
      "name": str(r['name']).strip(),
      "region": str(r['region']).strip(),
      "market": str(r['market']).strip(),
      "manager": str(r['manager']).strip()
    })

# 2. ACTIVATIONS - replace 'activations.xlsx' with your activations file name
# Your activations file should have: Store Code | Activations (or Count)
# If you already have data.json with stores, this will reuse it:
try:
    old = json.load(open('data.json'))
    active_stores = old.get('stores', [])
    plan_totals = old.get('plan_totals', {})
    top_devices = old.get('top_devices', [])
except:
    active_stores, plan_totals, top_devices = [], {}, []

# Build lookup by code
active_by_code = {str(s.get('code','')): s for s in active_stores}

# 3. Build final stores list = 124 master, with count from active or 0
stores = []
for m in all_stores:
    a = active_by_code.get(m['code'], {})
    # Also try match by name if code didn't match
    if not a:
        for s in active_stores:
            if str(s.get('name','')).strip().lower() == m['name'].lower():
                a = s; break
    stores.append({
      "code": m['code'],
      "name": m['name'],
      "region": m['region'],
      "market": m['market'],
      "manager": m['manager'],
      "count": int(a.get('count', a.get('total', 0)) or 0)
    })

total = sum(s['count'] for s in stores)
zero = [s for s in stores if s['count']==0]

out = {
  "total": total,
  "target": 1400,
  "updated": datetime.datetime.now().strftime("%m/%d/%Y %I:%M %p"),
  "plan_totals": plan_totals,
  "top_devices": top_devices,
  "stores": stores,          # 124 with counts (0 included)
  "all_stores": all_stores   # 124 master for 0 Acts tab
}
json.dump(out, open('data.json','w'), indent=2)
print(f"Total: {total} | Stores: {len(stores)} | Zero Acts: {len(zero)}")
print(f"Zero sample: {[s['name'] for s in zero[:5]]}")
