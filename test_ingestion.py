import pytest
from src.ingestion import read_members,fingerprint

def test_country_and_normalization(tmp_path):
    p=tmp_path/'IND.csv'
    p.write_text('member_id,member_name,dob,flight_date,updated_date\n M1 ,Test,1990-01-01,2026-01-01,2026-02-01\n')
    row=list(read_members(p,'IND'))[0]
    assert row[0]=='M1' and row[4]=='IND'

def test_missing_columns(tmp_path):
    p=tmp_path/'bad.csv'; p.write_text('member_id\nM1\n')
    with pytest.raises(ValueError): list(read_members(p,'IND'))

def test_fingerprint():
    assert fingerprint(['a'])==fingerprint(['a'])
    assert fingerprint(['a'])!=fingerprint(['b'])
