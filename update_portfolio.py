#!/usr/bin/env python3
"""
KRX 공격형 테마주 가상 투자 (400만 원) 자동 시세 갱신 스크립트
- Python 표준 라이브러리만 사용 (별도 pip 설치 불필요)
- Yahoo Finance v8 chart JSON API로 최신 KRX/KOSDAQ 가격을 조회
- 기존 data.json의 보유 수량, 평균 매수가, 현금, 선정 이유를 그대로 유지
- 종목별 평가금액/손익, 총 평가자산, 총 손익, 투자 비중, updatedAt(KST) 재계산
"""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

KST = timezone(timedelta(hours=9))
DATA_PATH = Path(__file__).resolve().parent / "data.json"
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
)


def fetch_yahoo_price(symbol: str, timeout: int = 10) -> tuple[int | None, str | None]:
    """Fetch latest market price and timestamp from Yahoo Finance v8 chart API."""
    encoded = urllib.parse.quote(symbol, safe="")
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{encoded}?interval=1d&range=5d"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ValueError) as exc:
        print(f"[WARN] {symbol} 시세 조회 실패: {exc}", file=sys.stderr)
        return None, None

    try:
        result = payload["chart"]["result"][0]
        meta = result["meta"]
        raw_price = meta.get("regularMarketPrice")
        if raw_price is None or raw_price <= 0:
            raw_price = meta.get("chartPreviousClose") or meta.get("previousClose")
        if raw_price is None or raw_price <= 0:
            return None, None

        market_ts = meta.get("regularMarketTime")
        if isinstance(market_ts, (int, float)) and market_ts > 0:
            as_of = datetime.fromtimestamp(market_ts, tz=KST).strftime("%Y-%m-%d %H:%M KST")
        else:
            as_of = datetime.now(tz=KST).strftime("%Y-%m-%d %H:%M KST")

        return int(round(float(raw_price))), as_of
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        print(f"[WARN] {symbol} 응답 파싱 실패: {exc}", file=sys.stderr)
        return None, None


def recalculate(data: dict) -> dict:
    """Recalculate per-holding and portfolio-level metrics safely."""
    holdings = data.get("holdings", [])
    initial_capital = int(data.get("initialCapital", 4_000_000))
    cash = int(data.get("cash", 0))
    realized_pnl = int(data.get("realizedPnl", 0))

    stock_value = 0
    stock_cost = 0

    for h in holdings:
        qty = int(h.get("qty", 0))
        avg_price = int(h.get("avgPrice", 0))
        cur_price = int(h.get("currentPrice", avg_price))

        eval_amt = qty * cur_price
        cost_amt = qty * avg_price
        pnl = eval_amt - cost_amt
        pnl_pct = round((pnl / cost_amt) * 100, 2) if cost_amt > 0 else 0.0

        h["evalAmount"] = eval_amt
        h["costAmount"] = cost_amt
        h["pnl"] = pnl
        h["pnlPct"] = pnl_pct

        stock_value += eval_amt
        stock_cost += cost_amt

    total_asset = stock_value + cash
    unrealized_pnl = stock_value - stock_cost
    total_pnl = total_asset - initial_capital
    total_pnl_pct = round((total_pnl / initial_capital) * 100, 2) if initial_capital > 0 else 0.0
    invest_ratio = round((stock_value / total_asset) * 100, 2) if total_asset > 0 else 0.0

    data["realizedPnl"] = realized_pnl
    data["summary"] = {
        "stockValue": stock_value,
        "stockCost": stock_cost,
        "totalAsset": total_asset,
        "unrealizedPnl": unrealized_pnl,
        "totalPnl": total_pnl,
        "totalPnlPct": total_pnl_pct,
        "investRatio": invest_ratio,
    }
    return data


def main() -> int:
    if not DATA_PATH.exists():
        print(f"[ERROR] {DATA_PATH} 파일을 찾을 수 없습니다.", file=sys.stderr)
        return 1

    with DATA_PATH.open("r", encoding="utf-8") as f:
        data = json.load(f)

    updated_count = 0
    for h in data.get("holdings", []):
        symbol = h.get("yahooSymbol")
        if not symbol:
            continue
        price, as_of = fetch_yahoo_price(symbol)
        if price is not None:
            h["currentPrice"] = price
            h["priceAsOf"] = as_of
            updated_count += 1
            print(f"[OK] {h.get('name')} ({symbol}): {price:,}원 ({as_of})")
        else:
            print(f"[KEEP] {h.get('name')} ({symbol}): 기존 시세 {int(h.get('currentPrice', 0)):,}원 유지")

    recalculate(data)
    now_kst = datetime.now(tz=KST).strftime("%Y-%m-%d %H:%M KST")

    if updated_count > 0:
        data["updatedAt"] = now_kst
        data["source"] = f"Yahoo Finance 자동 갱신 ({updated_count}/{len(data.get('holdings', []))}종목)"
    else:
        print("[INFO] 갱신된 종목이 없어 기존 updatedAt과 시세를 유지합니다.")

    with DATA_PATH.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")

    s = data["summary"]
    print(
        f"[DONE] 총 평가자산 {s['totalAsset']:,}원 | "
        f"총 손익 {s['totalPnl']:+,}원 ({s['totalPnlPct']:+.2f}%) | "
        f"현금 {data['cash']:,}원"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
