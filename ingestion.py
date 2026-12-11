import hashlib
import json
from pathlib import Path
import pandas as pd

FIELDS = ['MEMBER_ID','MEMBER_NAME','DOB','FLIGHT_DATE','COUNTRY','UPDATED_DATE']

def fingerprint(values):
    return hashlib.sha256(json.dumps(values, ensure_ascii=False).encode()).hexdigest()

def read_members(path, country):
    path = Path(path)
    df = (pd.read_excel(path, dtype=str) if path.suffix.lower()=='.xlsx' else pd.read_csv(path,dtype=str)).fillna('')
    df.columns = df.columns.str.strip().str.upper().str.replace(' ','_',regex=False)
    if 'COUNTRY' not in df: df['COUNTRY'] = country
    missing = set(FIELDS)-set(df.columns)
    if missing: raise ValueError(f'{path.name}: missing columns {sorted(missing)}')
    for values in df[FIELDS].itertuples(index=False,name=None):
        values = [str(v).strip() for v in values]
        values[4] = values[4].upper()
        yield (*values,path.name,fingerprint(values))

def load_members(cur, rows):
    for row in rows:
        cur.execute('MERGE INTO RAW_MEMBERS t USING (SELECT %s MEMBER_ID,%s MEMBER_NAME,%s DOB,%s FLIGHT_DATE,%s COUNTRY,%s UPDATED_DATE,%s SOURCE_FILE,%s ROW_KEY) s ON t.ROW_KEY=s.ROW_KEY WHEN NOT MATCHED THEN INSERT (MEMBER_ID,MEMBER_NAME,DOB,FLIGHT_DATE,COUNTRY,UPDATED_DATE,SOURCE_FILE,ROW_KEY) VALUES (s.MEMBER_ID,s.MEMBER_NAME,s.DOB,s.FLIGHT_DATE,s.COUNTRY,s.UPDATED_DATE,s.SOURCE_FILE,s.ROW_KEY)',row)

def load_redemption(cur,path):
    records=json.loads(Path(path).read_text())
    if isinstance(records,dict): records=[records]
    for record in records:
        payload=json.dumps(record,sort_keys=True)
        cur.execute('MERGE INTO RAW_REDEMPTION t USING (SELECT PARSE_JSON(%s) PAYLOAD,%s ROW_KEY) s ON t.ROW_KEY=s.ROW_KEY WHEN NOT MATCHED THEN INSERT (PAYLOAD,ROW_KEY) VALUES (s.PAYLOAD,s.ROW_KEY)',(payload,fingerprint(payload)))
