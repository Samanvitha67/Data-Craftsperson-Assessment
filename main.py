import os
from pathlib import Path
from dotenv import load_dotenv
import snowflake.connector
from src.ingestion import read_members,load_members,load_redemption
ROOT=Path(__file__).resolve().parents[1]

def run_sql(cur,name):
    for statement in (ROOT/'sql'/name).read_text().split(';'):
        if statement.strip(): cur.execute(statement)

def main():
    load_dotenv()
    config={k:os.environ['SNOWFLAKE_'+k.upper()] for k in ('account','user','password','warehouse','database','schema')}
    with snowflake.connector.connect(**config) as conn:
        with conn.cursor() as cur:
            run_sql(cur,'01_create_tables.sql')
            # Temporary view DDL commits implicitly; create it before transaction.
            staging=(ROOT/'sql/02_staging.sql').read_text().split(';')
            cur.execute(staging[0])
            cur.execute('BEGIN')
            try:
                for country,filename in [('AUS','AUS.xlsx'),('USA','USA.csv'),('IND','IND.csv')]:
                    load_members(cur,read_members(ROOT/'data'/filename,country))
                load_redemption(cur,ROOT/'data/redemption.json')
                for statement in staging[1:]:
                    if statement.strip(): cur.execute(statement)
                run_sql(cur,'03_country_load.sql')
                run_sql(cur,'04_redemption.sql')
                run_sql(cur,'05_validation.sql')
                failures=cur.fetchall()
                if any(n for _,n in failures): raise ValueError(failures)
                cur.execute('COMMIT')
                print('Pipeline completed',failures)
            except Exception:
                cur.execute('ROLLBACK')
                raise

if __name__=='__main__': main()
