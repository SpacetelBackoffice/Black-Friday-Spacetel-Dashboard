import pandas as pd, json, datetime

def norm_code(v):
    try:
        f = float(str(v).strip())
        return str(int(f)) if f.is_integer() else str(f).strip()
    except:
        return str(v).strip()

def get_code(s):
    for k in ['code','store_code','Store Code','storeCode']:
        if k in s and s[k] not in [None, '']:
            return norm_code(s[k])
    return ''

def get_name(s):
    for k in ['name','store_name','Store Name','storeName']:
        if k in s and s[k]:
            return str(s[k]).strip()
    return ''

def get_count(s):
    for k in ['count','total','total_activations','activations']:
        if k in s:
            try: return int(float(s[k] or 0))
            except: pass
    return 0

# 1. Read Master 124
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
      "code": norm_code(r['code']),
      "name": str(r['name']).strip(),
      "region": str(r['region']).strip(),
      "market": str(r['market']).strip(),
      "manager": str(r['manager']).strip()
    })

# 2. Read OLD good data.json
try:
    old = json.load(open('data.json'))
except:
    old = {}

old_stores = old.get('stores', []) or old.get('all_stores', []) or []
if isinstance(old_stores, dict):
    old_stores = list(old_stores.values())

active_by_code = {}
active_by_name = {}
for s in old_stores:
    c = get_code(s)
    n = get_name(s).lower()
    cnt = get_count(s)
    if c: active_by_code[c] = cnt
    if n: active_by_name[n] = cnt

# 3. Merge
stores = []
for m in all_stores:
    cnt = active_by_code.get(m['code'], active_by_name.get(m['name'].lower(), 0))
    stores.append({**m, "count": int(cnt)})

total = sum(s['count'] for s in stores)
out = {
  "total": total,
  "total_activations": total,
  "target": old.get('target', 1400),
  "updated": datetime.datetime.now().strftime("%m/%d/%Y %I:%M %p"),
  "plan_totals": old.get('plan_totals', {}),
  "top_devices": old.get('top_devices', []),
  "activation_fee_ctn": old.get('activation_fee_ctn', 0),
  "home_internet_ctn": old.get('home_internet_ctn', 0),
  "sales_file": old.get('sales_file', ''),
  "stores": stores,
  "all_stores": all_stores
}
json.dump(out, open('data.json','w'), indent=2)
print(f"Total: {total} | Stores: {len(stores)} | Zero: {len([s for s in stores if s['count']==0])}")
