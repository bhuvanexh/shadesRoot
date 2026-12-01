import duckdb, sys
S = sys.argv[1]
con = duckdb.connect()
for s in ["INSTALL httpfs","LOAD httpfs","INSTALL spatial","LOAD spatial","SET s3_region='us-west-2'","SET memory_limit='1GB'"]:
    con.execute(s)
con.execute(f"""
COPY (
  SELECT id, subtype, class, names.primary AS name, population, parent_division_id, ST_X(geometry) lng, ST_Y(geometry) lat
  FROM read_parquet('s3://overturemaps-us-west-2/release/2026-11-18.0/theme=divisions/type=division/*', hive_partitioning=1)
  WHERE country='IN' AND bbox.xmin BETWEEN 76.80 AND 77.56 AND bbox.ymin BETWEEN 28.30 AND 28.93
) TO '{S}/places/divisions.parquet' (FORMAT parquet)""")
print(con.execute(f"select subtype, class, count(*) from '{S}/places/divisions.parquet' group by all order by 3 desc").fetchall())
print(con.execute(f"select name from '{S}/places/divisions.parquet' where subtype in ('neighborhood','macrohood','microhood') order by random() limit 40").fetchall())
f = f"{S}/places/ncr.parquet"
print(con.execute(f"select basic_category, count(*) from '{f}' where basic_category ilike '%station%' or basic_category ilike '%transit%' or basic_category ilike '%metro%' group by 1 order by 2 desc").fetchall())
print(con.execute(f"select taxonomy.primary, count(*) from '{f}' where taxonomy.primary ilike '%metro%' or taxonomy.primary ilike '%subway%' or taxonomy.primary ilike '%rail%' group by 1 order by 2 desc").fetchall())
