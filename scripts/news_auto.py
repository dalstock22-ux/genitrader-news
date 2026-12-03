"""국내 경제 뉴스 자동 갱신 (AI·PC 없이 GitHub Actions 에서 실행). 제목·출처·링크만 다룬다.

news.json 의 최신 기사가 STALE_H 시간보다 오래됐을 때만 분류별 2건을 더한다.
PC 의 브리핑(선별본)이 정상 게시하면 이 스크립트는 아무것도 하지 않는다. brief·market 은 건드리지 않는다.
사용법: python scripts/news_auto.py [--force] [--dry-run]
"""
import html
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

KST = timezone(timedelta(hours=9))
PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "news.json")
STALE_H, PER_CAT, MAX_ITEMS, KEEP_DAYS = 4, 2, 40, 7
FEEDS = {
    "경제·증시": [("연합뉴스", "https://www.yna.co.kr/rss/economy.xml"),
               ("한국경제", "https://www.hankyung.com/feed/economy"),
               ("한국경제", "https://www.hankyung.com/feed/finance")],
    "부동산": [("한국경제", "https://www.hankyung.com/feed/realestate")],
    "해외시장": [("한국경제", "https://www.hankyung.com/feed/international")],
}
BAD = re.compile(r"\[(광고|포토|부고|인사|사진|영상|운세|게시판|신간)|협찬|이벤트|모델하우스|견본주택|연예|결혼|별세")


def tag(block, name):
    m = re.search(rf"<{name}[^>]*>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</{name}>", block, re.S)
    return html.unescape(m.group(1)).strip() if m else ""


def parse(xml, outlet, cat):
    rows = []
    for b in re.findall(r"<item>.*?</item>", xml, re.S)[:25]:
        title = re.sub(r"[\x00-\x1f\x7f\s]+", " ", tag(b, "title")).strip()[:140]
        link = tag(b, "link")
        if not title or BAD.search(title) or not re.match(r"^https://[^\s<>\"']{1,490}$", link):
            continue
        try:
            ts = parsedate_to_datetime(tag(b, "pubDate")).astimezone(KST)
        except (TypeError, ValueError):
            continue
        rows.append({"category": cat, "title": title, "source": outlet, "url": link,
                     "published": ts.isoformat(timespec="seconds")})
    return rows


def key(title):
    return re.sub(r"\W+", "", title)[:20]


def merge(items, candidates, now):
    """분류별 새 기사 PER_CAT 건을 더한 목록과 추가 건수."""
    urls, titles = {i["url"] for i in items}, {key(i["title"]) for i in items}
    new, count = [], {}
    for c in sorted(candidates, key=lambda c: c["published"], reverse=True):
        age = now - datetime.fromisoformat(c["published"])
        if (age > timedelta(hours=24) or c["url"] in urls or key(c["title"]) in titles
                or count.get(c["category"], 0) >= PER_CAT):
            continue
        urls.add(c["url"])
        titles.add(key(c["title"]))
        count[c["category"]] = count.get(c["category"], 0) + 1
        new.append(c)
    cutoff = now - timedelta(days=KEEP_DAYS)
    out = [i for i in items + new if datetime.fromisoformat(i["published"]) >= cutoff]
    out.sort(key=lambda i: i["published"], reverse=True)
    return out[:MAX_ITEMS], len(new)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    with open(PATH, encoding="utf-8") as f:
        news = json.load(f)
    now = datetime.now(KST)
    newest = max((datetime.fromisoformat(i["published"]) for i in news["items"]), default=None)
    if "--force" not in sys.argv and newest and now - newest < timedelta(hours=STALE_H):
        print(f"SKIP 최신 기사 {newest:%m-%d %H:%M}")
        return 0
    candidates = []
    for cat, feeds in FEEDS.items():
        for outlet, url in feeds:
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                candidates += parse(urllib.request.urlopen(req, timeout=15).read().decode("utf-8", "replace"), outlet, cat)
            except Exception as e:  # 한 곳이 죽어도 나머지로 진행
                print(f"WARN {outlet} {url}: {e}")
    if not candidates:  # 전부 실패면 워크플로를 실패시켜 GitHub 가 메일로 알리게 한다
        print("FAIL 모든 피드 수집 실패")
        return 1
    news["items"], added = merge(news["items"], candidates, now)
    print(f"OK 신규 {added}건 / 총 {len(news['items'])}건")
    if added and "--dry-run" not in sys.argv:
        news["updated"] = now.isoformat(timespec="seconds")
        with open(PATH, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(news, ensure_ascii=False, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
