import duckdb, sys, time
out = sys.argv[1]
con = duckdb.connect()
for s in ["INSTALL httpfs","LOAD httpfs","INSTALL spatial","LOAD spatial","SET s3_region='us-west-2'","SET memory_limit='1GB'","SET threads=4"]:
    con.execute(s)
t=time.time()
con.execute(f"""
COPY (
  SELECT * EXCLUDE (geometry), ST_X(geometry) AS lng, ST_Y(geometry) AS lat
  FROM read_parquet('s3://overturemaps-us-west-2/release/2026-11-18.0/theme=places/type=place/*', hive_partitioning=1)
  WHERE bbox.xmin BETWEEN 76.80 AND 77.56 AND bbox.ymin BETWEEN 28.30 AND 28.93
) TO '{out}' (FORMAT parquet)
""")
print('rows', con.execute(f"select count(*) from '{out}'").fetchone()[0], 'secs', round(time.time()-t))
print(con.execute(f"describe select * from '{out}'").fetchall())
