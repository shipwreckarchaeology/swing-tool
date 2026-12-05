#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
株価・財務データ取得スクリプト (修正版)
yfinanceからデータを取得し、stock_data.jsonに保存します。
指標計算はPython側で完結し、JSは表示専用とします。

使い方:
    python fetch_data.py
"""

import yfinance as yf
import json
import os
import sys
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

OUTPUT_FILE = os.path.join(os.path.dirname(__file__), 'stock_data.json')
LOG_FILE = os.path.join(os.path.dirname(__file__), 'logs', 'fetch.log')

# 監視銘柄リスト
WATCH_STOCKS = [
    {"code": "6947.T", "name": "図研", "sectorGroup": "tech", "market": "prime"},
    {"code": "6501.T", "name": "日立製作所", "sectorGroup": "tech", "market": "prime"},
    {"code": "6702.T", "name": "富士通", "sectorGroup": "tech", "market": "prime"},
    {"code": "4307.T", "name": "野村総合研究所", "sectorGroup": "tech", "market": "prime"},
    {"code": "6758.T", "name": "ソニーグループ", "sectorGroup": "tech", "market": "prime"},
    {"code": "7974.T", "name": "任天堂", "sectorGroup": "tech", "market": "prime"},
    {"code": "4689.T", "name": "Zホールディングス", "sectorGroup": "tech", "market": "prime"},
    {"code": "4755.T", "name": "楽天グループ", "sectorGroup": "tech", "market": "prime"},
    {"code": "6861.T", "name": "キーエンス", "sectorGroup": "tech", "market": "prime"},
    {"code": "9432.T", "name": "NTT", "sectorGroup": "tech", "market": "prime"},
    {"code": "4063.T", "name": "信越化学", "sectorGroup": "materials", "market": "prime"},
    {"code": "6920.T", "name": "レーザーテック", "sectorGroup": "semi", "market": "prime"},
    {"code": "6146.T", "name": "ディスコ", "sectorGroup": "semi", "market": "prime"},
    {"code": "6526.T", "name": "ソシオネクスト", "sectorGroup": "semi", "market": "prime"},
    {"code": "7203.T", "name": "トヨタ", "sectorGroup": "auto", "market": "prime"},
    {"code": "7267.T", "name": "本田技研", "sectorGroup": "auto", "market": "prime"},
    {"code": "7011.T", "name": "三菱重工", "sectorGroup": "machinery", "market": "prime"},
    {"code": "6301.T", "name": "小松製作所", "sectorGroup": "machinery", "market": "prime"},
    {"code": "7013.T", "name": "IHI", "sectorGroup": "machinery", "market": "prime"},
    {"code": "8306.T", "name": "三菱UFJ", "sectorGroup": "finance", "market": "prime"},
    {"code": "8411.T", "name": "みずほFG", "sectorGroup": "finance", "market": "prime"},
    {"code": "1605.T", "name": "INPEX", "sectorGroup": "energy", "market": "prime"},
    {"code": "9501.T", "name": "東京電力", "sectorGroup": "energy", "market": "prime"},
    {"code": "9101.T", "name": "日本郵船", "sectorGroup": "shipping", "market": "prime"},
    {"code": "9104.T", "name": "商船三井", "sectorGroup": "shipping", "market": "prime"},
    {"code": "9107.T", "name": "川崎汽船", "sectorGroup": "shipping", "market": "prime"},
    {"code": "6178.T", "name": "日本郵政", "sectorGroup": "logistics", "market": "prime"},
    {"code": "8058.T", "name": "三菱商事", "sectorGroup": "trading", "market": "prime"},
    {"code": "8001.T", "name": "伊藤忠", "sectorGroup": "trading", "market": "prime"},
    {"code": "2914.T", "name": "JT", "sectorGroup": "food", "market": "prime"},
    {"code": "2802.T", "name": "味の素", "sectorGroup": "food", "market": "prime"},
    {"code": "8267.T", "name": "イオン", "sectorGroup": "retail", "market": "prime"},
    {"code": "9843.T", "name": "ニトリHD", "sectorGroup": "retail", "market": "prime"},
    {"code": "3402.T", "name": "東レ", "sectorGroup": "materials", "market": "prime"},
    {"code": "5401.T", "name": "日本製鉄", "sectorGroup": "materials", "market": "prime"},
    {"code": "4502.T", "name": "武田薬品", "sectorGroup": "pharma", "market": "prime"},
    {"code": "4523.T", "name": "エーザイ", "sectorGroup": "pharma", "market": "prime"},
    {"code": "8801.T", "name": "三菱地所", "sectorGroup": "realestate", "market": "prime"},
    {"code": "8802.T", "name": "三菱地所リート", "sectorGroup": "realestate", "market": "prime"},
    {"code": "1803.T", "name": "清水建設", "sectorGroup": "construction", "market": "prime"},
    {"code": "1808.T", "name": "長谷工", "sectorGroup": "construction", "market": "prime"},
]

# テンバガー候補銘柄
TENBAG_STOCKS = [
    {"code": "4751.T", "name": "サイバーエージェント", "theme": "AI/広告", "market": "prime"},
    {"code": "3825.T", "name": "リミックスポイント", "theme": "AI/データ", "market": "standard"},
    {"code": "4587.T", "name": "ペプチドリーム", "theme": "創薬/バイオ", "market": "prime"},
    {"code": "4586.T", "name": "メドレックス", "theme": "医療機器", "market": "growth"},
    {"code": "9984.T", "name": "ソフトバンクG", "theme": "AI/半導体投資", "market": "prime"},
    {"code": "6526.T", "name": "ソシオネクスト", "theme": "半導体設計", "market": "prime"},
    {"code": "3993.T", "name": "PKSHA", "theme": "AI/ソフトウェア", "market": "growth"},
    {"code": "4385.T", "name": "メルカリ", "theme": "フリマ/決済", "market": "prime"},
    {"code": "6871.T", "name": "カナミック", "theme": "AI/画像認", "market": "growth"},
    {"code": "4350.T", "name": "フロンテオ", "theme": "AI/医療", "market": "growth"},
    {"code": "4078.T", "name": "オープン8", "theme": "AI/動画", "market": "growth"},
    {"code": "7172.T", "name": "GMOフィナンシャル", "theme": "FX/仮想通貨", "market": "standard"},
    {"code": "3673.T", "name": "ブロードリーフ", "theme": "AI/エンジニア", "market": "growth"},
    {"code": "3929.T", "name": "ラクス", "theme": "AI/マーケ", "market": "growth"},
    {"code": "2352.T", "name": "DNS", "theme": "AI/クラウド", "market": "standard"},
]


def log(msg):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    line = f"[{timestamp}] {msg}"
    print(line)
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(line + '\n')


def calc_rsi(prices, window=14):
    """RSIを計算"""
    if len(prices) < window + 1:
        return 50.0
    delta = prices.diff()
    gain = delta.where(delta > 0, 0).rolling(window=window).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return float(rsi.iloc[-1]) if not (rsi.iloc[-1] != rsi.iloc[-1]) else 50.0


def calc_ma(series, window):
    """移動平均を計算"""
    return series.rolling(window=window).mean()


def fetch_stock_data(ticker_symbol, name):
    """株価データと技術指標を一括取得"""
    try:
        ticker = yf.Ticker(ticker_symbol)
        hist = ticker.history(period="6mo")

        if hist.empty or len(hist) < 30:
            log(f"⚠️ {name}({ticker_symbol}): データ不足")
            return None

        closes = hist['Close']
        volumes = hist['Volume']

        # 基本価格データ
        current = float(closes.iloc[-1])
        prev = float(closes.iloc[-2])
        change_yen = round(current - prev, 1)
        change_pct = round((current - prev) / prev * 100, 2)

        # 移動平均
        ma5 = calc_ma(closes, 5)
        ma25 = calc_ma(closes, 25)
        ma75 = calc_ma(closes, 75)

        ma5_current = float(ma5.iloc[-1])
        ma25_current = float(ma25.iloc[-1])
        ma75_current = float(ma75.iloc[-1]) if not (ma75.iloc[-1] != ma75.iloc[-1]) else ma25_current

        # 前日のMA（GC判定用）
        ma5_prev = float(ma5.iloc[-2]) if len(ma5) >= 2 else ma5_current
        ma25_prev = float(ma25.iloc[-2]) if len(ma25) >= 2 else ma25_current

        # GC判定: 前日はMA5<MA25、当日はMA5>MA25
        gc = (ma5_prev < ma25_prev) and (ma5_current > ma25_current)
        gc_near = abs(ma5_current - ma25_current) / ma25_current < 0.02  # 2%以内で接近

        # RSI
        rsi = calc_rsi(closes)

        # ボリンジャーバンド
        ma20 = closes.rolling(window=20).mean()
        std20 = closes.rolling(window=20).std()
        bb_upper = float(ma20.iloc[-1] + 2 * std20.iloc[-1])
        bb_lower = float(ma20.iloc[-1] - 2 * std20.iloc[-1])
        bb_position = (current - bb_lower) / (bb_upper - bb_lower) if bb_upper != bb_lower else 0.5

        # 高値・安値
        high_52w = float(closes.max())
        low_52w = float(closes.min())
        high_20 = float(closes.tail(20).max())
        drop_from_high = round((high_20 - current) / high_20 * 100, 2) if high_20 > 0 else 0

        # 出来高
        vol_5d = float(volumes.tail(5).mean())
        vol_20d = float(volumes.tail(20).mean())
        vol_ratio = round(vol_5d / vol_20d, 2) if vol_20d > 0 else 1.0

        # 25日線乖離率
        dev25 = round((current - ma25_current) / ma25_current * 100, 2)

        return {
            "price": round(current, 1),
            "previous": round(prev, 1),
            "changeYen": change_yen,
            "changePct": change_pct,
            "ma5": round(ma5_current, 1),
            "ma25": round(ma25_current, 1),
            "ma75": round(ma75_current, 1),
            "ma5Prev": round(ma5_prev, 1),
            "ma25Prev": round(ma25_prev, 1),
            "gc": gc,
            "gcNear": gc_near,
            "rsi": round(rsi, 1),
            "bbUpper": round(bb_upper, 1),
            "bbLower": round(bb_lower, 1),
            "bbPosition": round(bb_position, 3),
            "high20": round(high_20, 1),
            "low20": round(float(closes.tail(20).min()), 1),
            "high52w": round(high_52w, 1),
            "low52w": round(low_52w, 1),
            "dropFromHigh": drop_from_high,
            "vol5d": round(vol_5d, 0),
            "vol20d": round(vol_20d, 0),
            "volRatio": vol_ratio,
            "dev25": dev25,
        }
    except Exception as e:
        log(f"❌ {name}({ticker_symbol}): {str(e)[:80]}")
        return None


def fetch_financial_data(ticker_symbol, name):
    """財務データを取得"""
    try:
        ticker = yf.Ticker(ticker_symbol)
        info = ticker.info

        mcap_jpy = info.get('marketCap', 0) or 0
        mcap_oku = round(mcap_jpy / 100000000, 1) if mcap_jpy else 0

        per = info.get('trailingPE', 0) or 0
        pbr = info.get('priceToBook', 0) or 0

        total_equity = info.get('totalStockholderEquity', 0) or 0
        total_assets = info.get('totalAssets', 0) or 0
        equity_ratio = round(total_equity / total_assets * 100, 1) if total_assets > 0 else 0

        rev_growth = info.get('revenueGrowth', 0) or 0
        earnings_growth = info.get('earningsGrowth', 0) or 0

        hist = ticker.history(period="1y")
        if len(hist) >= 2:
            return_1y = round((hist['Close'].iloc[-1] - hist['Close'].iloc[0]) / hist['Close'].iloc[0] * 100, 1)
        else:
            return_1y = 0

        return {
            "mcap": mcap_oku,
            "per": round(per, 1) if per else 0,
            "pbr": round(pbr, 2) if pbr else 0,
            "equityRatio": equity_ratio,
            "revGrowth": round(rev_growth * 100, 1) if rev_growth else 0,
            "earningsGrowth": round(earnings_growth * 100, 1) if earnings_growth else 0,
            "return1y": return_1y,
        }
    except Exception as e:
        log(f"❌ 財務 {name}({ticker_symbol}): {str(e)[:80]}")
        return None


def main():
    log("=" * 50)
    log("株価・財務データ取得開始 (修正版)")
    log("=" * 50)

    result = {
        "generatedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "watchData": {},
        "tenbagData": {},
    }

    # 監視銘柄
    log(f"📊 監視銘柄 {len(WATCH_STOCKS)}社の株価データを得中...")
    success_watch = 0
    for stock in WATCH_STOCKS:
        data = fetch_stock_data(stock['code'], stock['name'])
        fin = fetch_financial_data(stock['code'], stock['name'])
        if data:
            result["watchData"][stock['code'].replace('.T', '')] = {
                **data,
                "name": stock['name'],
                "sectorGroup": stock['sectorGroup'],
                "market": stock['market'],
                **(fin or {}),
            }
            success_watch += 1
    log(f"✅ 監視銘柄: {success_watch}/{len(WATCH_STOCKS)}社取得成功")

    # テンバガー候補
    log(f"🚀 テンバガー候補 {len(TENBAG_STOCKS)}社のデータを取得中...")
    success_tenbag = 0
    for stock in TENBAG_STOCKS:
        price_data = fetch_stock_data(stock['code'], stock['name'])
        fin_data = fetch_financial_data(stock['code'], stock['name'])
        if price_data or fin_data:
            result["tenbagData"][stock['code'].replace('.T', '')] = {
                "name": stock['name'],
                "theme": stock['theme'],
                "market": stock['market'],
                **(price_data or {}),
                **(fin_data or {}),
            }
            success_tenbag += 1
    log(f"✅ テンバガー候補: {success_tenbag}/{len(TENBAG_STOCKS)}社取得成功")

    # JSON保存
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    log(f"💾 {OUTPUT_FILE} に保存完了")
    log(f"   監視銘柄: {success_watch}件 / テンバガー候補: {success_tenbag}件")
    log(f"   生成時刻: {result['generatedAt']}")
    log("=" * 50)


if __name__ == '__main__':
    main()
