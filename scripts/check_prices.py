import hashlib
import json
import os
import re
import urllib.request
from datetime import datetime, timezone

TARGETS = {
    "Webshare": "https://www.webshare.io/pricing",
    "Decodo": "https://decodo.com/pricing",
    "SOAX": "https://soax.com/pricing",
    "Bright Data": "https://brightdata.com/pricing/proxy-network",
}

STATE_FILE = "pricing-state.json"
CHANGELOG_FILE = "pricing-changelog.json"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; ProxyCalcBot/1.0)"}


def fetch_price_snapshot(url: str) -> dict:
  req = urllib.request.Request(url, headers=HEADERS)
  with urllib.request.urlopen(req, timeout=15) as resp:
    html = resp.read().decode("utf-8", errors="ignore")

  # 去除 script/style 與多餘空白，降低前端雜訊造成的誤報
  text = re.sub(
      r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.S | re.I
  )
  text = re.sub(r"<[^>]+>", " ", text)
  text = re.sub(r"\s+", " ", text).strip()

  # 抓取頁面上出現的所有 $/GB 或價格片段（去重排序）
  prices = sorted(
      set(
          re.findall(
              r"\$\d+(?:\.\d{1,2})?\s*(?:/\s*GB|per\s*GB)?", text, flags=re.I
          )
      )
  )
  digest = hashlib.sha256(" | ".join(prices).encode("utf-8")).hexdigest()[:16]
  return {"hash": digest, "prices": prices[:30]}


def load_json(path: str, default):
  if os.path.exists(path):
    with open(path, "r", encoding="utf-8") as f:
      return json.load(f)
  return default


def main():
  prev_state = load_json(STATE_FILE, {})
  changelog = load_json(CHANGELOG_FILE, [])
  now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
  new_state = {}
  changed = False

  for name, url in TARGETS.items():
    try:
      snap = fetch_price_snapshot(url)
      new_state[name] = snap
      old = prev_state.get(name)

      if old and old.get("hash") != snap["hash"]:
        old_set = set(old.get("prices", []))
        new_set = set(snap["prices"])
        added = sorted(new_set - old_set)
        removed = sorted(old_set - new_set)

        if added or removed:
          changed = True
          changelog.insert(
              0,
              {
                  "date": now,
                  "provider": name,
                  "url": url,
                  "added": added[:5],
                  "removed": removed[:5],
              },
          )
          print(f"[DIFF] {name}: +{added[:5]} / -{removed[:5]}")
      elif not old:
        print(f"[INIT] {name}: baseline captured ({len(snap['prices'])} tokens)")
      else:
        print(f"[OK] {name}: no change")
    except Exception as e:
      print(f"[WARN] {name} fetch failed: {e}")
      if name in prev_state:
        new_state[name] = prev_state[name]

  # 只保留最近 50 筆異動紀錄
  with open(STATE_FILE, "w", encoding="utf-8") as f:
    json.dump(new_state, f, indent=2, ensure_ascii=False)
  with open(CHANGELOG_FILE, "w", encoding="utf-8") as f:
    json.dump(changelog[:50], f, indent=2, ensure_ascii=False)

  if changed:
    print("Pricing changes recorded.")


if __name__ == "__main__":
  main()
