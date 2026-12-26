import sys, json, time, urllib.request, urllib.error
sys.stdout.reconfigure(encoding='utf-8')
# Live-fetch published VEA record 24942211 (Zenodo down -> exit 3 = DATA-MISSING)
url = "https://zenodo.org/api/records/24942211"
for i in range(3):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "heng-chain-verify (contact: qiaohan558@gmail.com)"})
        d = json.loads(urllib.request.urlopen(req, timeout=90).read().decode())
        slim = {"ok": True, "doi": d.get("doi"),
                "files": [{"filename": f["key"], "filesize": f["size"], "checksum": f["checksum"]}
                          for f in d.get("files", [])]}
        json.dump(slim, open(r"D:\heng-chain\evidence\zenodo_vea_record.json", "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print("fetched:", slim["doi"], "| files:", len(slim["files"]))
        sys.exit(0)
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, OSError) as e:
        print(f"attempt {i}: {type(e).__name__} {str(e)[:80]}")
        time.sleep(20)
json.dump({"ok": False}, open(r"D:\heng-chain\evidence\zenodo_vea_record.json", "w", encoding="utf-8"))
print("DATA-MISSING: zenodo unreachable")
sys.exit(3)
