"""Re-fetch the corpus listed in inventory.csv (stdlib only; runs in Colab as-is).

    python corpus/fetch_corpus.py --inventory corpus/inventory.csv --out corpus/raw

Downloads files missing from --out, checks every file's sha256 against the inventory and
prints a report. Exit code 1 if any file failed to download or does not match its sha256."""
import argparse, csv, hashlib, os, ssl, sys, time, urllib.request
from pathlib import Path

try:  # optional: OS trust store behind TLS-intercepting proxies; not needed in Colab
    import truststore; truststore.inject_into_ssl()
except ImportError:
    pass

UA = "Mozilla/5.0 (BITS PCAM ZG516 corpus fetcher)"
MAGIC = {"pdf": b"%PDF-", "pptx": b"PK"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def download(url, dest, file_type, retries=3):
    """GET url into dest. Returns None on success or an error string."""
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120, context=ssl.create_default_context()) as r:
                data = r.read()
            if not data.startswith(MAGIC[file_type]):  # an HTML landing page, not the file
                return f"not a {file_type} (got {r.headers.get('Content-Type')})"
            tmp = dest.with_suffix(dest.suffix + ".part")
            tmp.write_bytes(data)
            os.replace(tmp, dest)
            return None
        except Exception as e:
            err = f"{type(e).__name__}: {e}"
            time.sleep(2 * (attempt + 1))
    return err


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inventory", default="corpus/inventory.csv")
    ap.add_argument("--out", default="corpus/raw")
    ap.add_argument("--delay", type=float, default=0.5, help="seconds between downloads (politeness)")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader(open(a.inventory, newline="", encoding="utf-8")))
    ok, fetched, failed, mismatched = 0, 0, [], []
    for i, r in enumerate(rows, 1):
        dest = out / Path(r["file"]).name
        if not dest.exists():
            err = download(r["url"], dest, r["file_type"])
            time.sleep(a.delay)
            if err:
                failed.append((r["doc_id"], r["url"], err))
                print(f"[{i}/{len(rows)}] FAIL {r['doc_id']}: {err}", flush=True)
                continue
            fetched += 1
        got = sha256(dest)
        if got != r["sha256"]:
            mismatched.append((r["doc_id"], r["url"], got))
            print(f"[{i}/{len(rows)}] SHA MISMATCH {r['doc_id']} (publisher may have re-issued the file)", flush=True)
        else:
            ok += 1
    print(f"\n{len(rows)} in inventory: {ok} verified, {fetched} downloaded now, "
          f"{len(mismatched)} sha256 mismatches, {len(failed)} failed")
    for d, u, e in failed:
        print(f"  FAILED   {d}  {u}  {e}")
    for d, u, g in mismatched:
        print(f"  MISMATCH {d}  {u}  got {g}")
    sys.exit(1 if failed or mismatched else 0)


if __name__ == "__main__":
    main()
