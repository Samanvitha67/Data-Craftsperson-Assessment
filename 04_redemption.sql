DELETE FROM REDEMPTION;
INSERT INTO REDEMPTION
SELECT f.value:redemption_id::VARCHAR, r.payload:member_id::VARCHAR,
TRY_TO_NUMBER(f.value:points::VARCHAR), TRY_TO_DATE(f.value:redemption_date::VARCHAR,'YYYY-MM-DD')
FROM RAW_REDEMPTION r, LATERAL FLATTEN(input=>r.payload:redemptions) f
WHERE NULLIF(f.value:redemption_id::VARCHAR,'') IS NOT NULL
QUALIFY ROW_NUMBER() OVER(PARTITION BY f.value:redemption_id::VARCHAR ORDER BY r.ROW_KEY DESC, f.index DESC)=1;
