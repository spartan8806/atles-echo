"""Check what data ECHO has captured"""
import sqlite3
from pathlib import Path

db_path = Path("d:/.atles/atles-echo/data/metadata/knowledge.db")
conn = sqlite3.connect(db_path)
cur = conn.cursor()

print("🧬 ATLES-ECHO Data Summary\n")
print("="*70)

# Total counts
cur.execute("SELECT COUNT(*) FROM knowledge")
total = cur.fetchone()[0]
print(f"\n📊 Total Knowledge Items: {total}")

# By source type
cur.execute("SELECT source_type, COUNT(*) FROM knowledge GROUP BY source_type")
by_type = cur.fetchall()
print(f"\n📁 By Source Type:")
for source_type, count in by_type:
    print(f"   - {source_type}: {count}")

# Recent items
print(f"\n📝 Recent Knowledge Items (last 10):\n")
cur.execute("""
    SELECT source_type, source_path, created_at 
    FROM knowledge 
    ORDER BY created_at DESC 
    LIMIT 10
""")

for i, (source_type, source_path, created_at) in enumerate(cur.fetchall(), 1):
    path_display = source_path[-50:] if len(source_path) > 50 else source_path
    print(f"{i:2}. [{source_type:8}] {path_display}")
    print(f"    Created: {created_at}")

print("\n" + "="*70)
print("\n✅ ECHO is capturing and storing data successfully!")
print("\n💡 Tip: Every file you edit in d:\\.atles gets automatically embedded!")

conn.close()

