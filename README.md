# genitrader-news

GeniTrader 홈페이지가 불러오는 **공개 데이터 저장소**입니다. 이 저장소의 파일은 누구나 볼 수 있으므로
뉴스 제목·출처·링크·직접 쓴 요약, 그리고 공개용 리포트(PDF)만 올립니다. 토큰·키·개인정보는 올리지 않습니다.

## 파일
- `news.json` — 오늘의 브리핑, 시세 요약, 뉴스 목록
- `reports.json` — 테마 분석 리포트 목록
- `reports/` — 리포트 PDF 파일

## news.json 형식
```json
{
  "updated": "2026-11-10T08:20:00+09:00",
  "market": [{ "name": "금", "value": "4,120.5", "change": "+0.4%" }],
  "brief": { "headline": "한 줄 요약", "points": ["핵심 1", "핵심 2"] },
  "items": [
    {
      "category": "경제·증시 | 부동산 | 해외시장",
      "title": "제목", "source": "출처", "url": "https://...",
      "summary": "직접 쓴 한두 줄 요약", "published": "2026-11-10T07:40:00+09:00"
    }
  ]
}
```

## reports.json 형식
```json
{
  "items": [
    { "title": "주간 테마 분석 리포트", "date": "2026-11-09", "file": "reports/2026-11-09.pdf",
      "themes": ["테마 A", "테마 B"], "summary": "배경과 흐름 요약" }
  ]
}
```

## 원칙
- 기사 본문을 옮기지 않습니다(제목·링크·직접 쓴 요약만). 저작권은 각 언론사에 있습니다.
- 모든 자료는 참고용이며 특정 종목의 매수·매도 추천이 아닙니다.

## 해외 뉴스 줄띠 (world.json)
`.github/workflows/world-news.yml` 이 6시간마다 `scripts/world_news.py auto` 를 실행해 `world.json` 을 갱신합니다
(해외 경제 뉴스 제목·출처·링크와 한국어 번역 제목만 담습니다). `world_ko_cache.json` 은 번역 결과 캐시입니다.

## 국내 뉴스 자동 갱신
같은 워크플로가 `scripts/news_auto.py` 를 실행합니다. 최신 기사가 4시간 넘게 지났을 때만 분류별 2건을 추가합니다(제목·출처·링크만).
PC 브리핑이 정상이면 아무것도 하지 않습니다.
