"""Builds the clean tables, runs the 12 questions, writes docs/answers.md and data/fact.parquet."""
import duckdb, re, pathlib

con = duckdb.connect()
con.execute(pathlib.Path("sql/01_clean.sql").read_text())

blocks = re.split(r"(?m)^(?=-- Q\d+:)", pathlib.Path("sql/02_questions.sql").read_text())
out = ["# Answer table\n"]
for b in filter(str.strip, blocks):
    title, sql = b.strip().split("\n", 1)
    res = con.execute(sql).df()
    out.append(f"## {title[3:]}\n\n**Answer**\n\n{res.to_markdown(index=False, disable_numparse=True)}\n\n```sql\n{sql.strip()}\n```\n")
    print(title, "\n", res.to_string(index=False))
pathlib.Path("docs/answers.md").write_text("\n".join(out))

counts = {t: con.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in ["raw", "dedup", "clean", "orders"]}
print(counts, "store-nights", con.execute("SELECT count(*) FROM store_nights").fetchone()[0])
con.execute("COPY orders TO 'data/fact.parquet' (FORMAT parquet, COMPRESSION zstd)")
con.execute("COPY store_nights TO 'data/store_nights.parquet' (FORMAT parquet)")
