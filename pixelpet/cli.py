import sys
from api.pet import build

query, out = sys.argv[1], sys.argv[2]
with open(out, "w", encoding="utf-8") as f:
    f.write(build(query))
