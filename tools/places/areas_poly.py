import duckdb, sys
S = sys.argv[1]
con = duckdb.connect()
for s in ["INSTALL httpfs","LOAD httpfs","INSTALL spatial","LOAD spatial","SET s3_region='us-west-2'","SET memory_limit='1GB'"]:
    con.execute(s)
con.execute(f"""
COPY (
  SELECT division_id, subtype, class, names.primary AS name, ST_AsText(geometry) AS wkt
  FROM read_parquet('s3://overturemaps-us-west-2/release/2026-11-18.0/theme=divisions/type=division_area/*', hive_partitioning=1)
  WHERE country='IN' AND bbox.xmin < 77.6 AND bbox.xmax > 76.7 AND bbox.ymin < 29.0 AND bbox.ymax > 28.2
    AND subtype IN ('region','county','locality','macrohood','neighborhood')
) TO '{S}/places/division_areas.parquet' (FORMAT parquet)""")
print(con.execute(f"select subtype, count(*) from '{S}/places/division_areas.parquet' group by 1").fetchall())
print(con.execute(f"select subtype, name, class, length(wkt) from '{S}/places/division_areas.parquet' where subtype in ('region','county') or (subtype='locality' and name in ('Noida','Greater Noida','Gurgaon','Faridabad','Ghaziabad','Delhi','New Delhi'))").fetchall())
