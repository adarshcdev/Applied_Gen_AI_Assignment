from pathlib import Path
import tiktoken
enc=tiktoken.get_encoding("cl100k_base")
files=sorted(Path("registry/prompts").glob("*/v*.txt"))
counts={str(p):len(enc.encode(p.read_text())) for p in files}
for k,v in counts.items(): print(f"{v:5d}  {k}")
base=[v for k,v in counts.items() if k.endswith("v1.0.0.txt")]
print("Base four total:",sum(base))
assert len(base)==4 and min(base)>=500 and sum(base)>=4000, "Prompt token requirement not met"
