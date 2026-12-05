#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
株価・財務データ取得スクリプト
yfinanceからデータを取得し、stock_data.jsonに保存します。

使い方:
    python fetch_data.py

cronで毎朝自動実行する例:
    0 8 * * 1-5 cd /path/to/app && /usr/bin/python3 fetch_data.py >> /path/to/app/logs/fetch.log 2>&1
"""

import yfinance as yf
import json
import os
import sys
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# 出力ファイル
OUTPUT_FILE = os.path.join(os.path.dirname(__file__), 'stock_data.json')
LOG_FILE = os.path.join(os.path.dirname(__file__), 'logs', 'fetch.log')

# 監視銘柄リスト
WATCH_STOCKS = [
    {"code": "6947.T", "name": "図研", "sectorGroup": "tech", "market": "prime"},
    {"code": "6861.T", "name": "キーエンス", "sectorGroup": "tech", "market": "prime"},
    {"code": "9432.T", "name": "NTT", "sectorGroup": "tech", "market": "prime"},
    {"code": "4063.T", "name": "信越化学", "sectorGroup": "semi", "market": "prime"},
    {"code": "6920.T", "name": "レーザーテック", "sectorGroup": "semi", "market": "prime"},
    {"code": "6146.T", "name": "ディスコ", "sectorGroup": "semi", "market": "prime"},
    {"code": "7203.T", "name": "トヨタ", "sectorGroup": "auto", "market": "prime"},
    {"code": "7267.T", "name": "本田", "sectorGroup": "auto", "market": "prime"},
    {"code": "7011.T", "name": "三菱重工", "sectorGroup": "machinery", "market": "prime"},
    {"code": "6301.T", "name": "小松製作所", "sectorGroup": "machinery", "market": "prime"},
    {"code": "7013.T", "name": "IHI", "sectorGroup": "machinery", "market": "prime"},
    {"code": "8306.T", "name": "三菱UFJ", "sectorGroup": "finance", "market": "prime"},
    {"code": "8411.T", "name": "みずほ", "sectorGroup": "finance", "market": "prime"},
    {"code": "5007.T", "name": "昭和シェル", "sectorGroup": "energy", "market": "prime"},
    {"code": "1605.T", "name": "INPEX", "sectorGroup": "energy", "market": "prime"},
    {"code": "9501.T", "name": "東京電力", "sectorGroup": "energy", "market": "prime"},
    {"code": "9101.T", "name": "日本郵船", "sectorGroup": "shipping", "market": "prime"},
    {"code": "9104.T", "name": "商船三井", "sectorGroup": "shipping", "market": "prime"},
    {"code": "9107.T", "name": "川崎汽船", "sectorGroup": "shipping", "market": "prime"},
    {"code": "6178.T", "name": "日本郵政", "sectorGroup": "shipping", "market": "prime"},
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
    {"code": "6947.T", "name": "図研", "theme": "AI", "market": "prime"},
    {"code": "6920.T", "name": "レーザーテック", "theme": "半導体", "market": "prime"},
    {"code": "6146.T", "name": "ディスコ", "theme": "半導体", "market": "prime"},
    {"code": "4751.T", "name": "サイバーエージェント", "theme": "DX", "market": "prime"},
    {"code": "3825.T", "name": "リミックスポイント", "theme": "クリーンエネ", "market": "growth"},
    {"code": "4587.T", "name": "ペプチドリーム", "theme": "創薬", "market": "growth"},
    {"code": "4586.T", "name": "メドレックス", "theme": "再生医療", "market": "growth"},
    {"code": "4523.T", "name": "エーザイ", "theme": "創薬", "market": "prime"},
    {"code": "7011.T", "name": "三菱重工", "theme": "宇宙", "market": "prime"},
    {"code": "9984.T", "name": "ソフトバンクG", "theme": "AI", "market": "prime"},
    {"code": "6526.T", "name": "ソシオネクスト", "theme": "半導体", "market": "prime"},
    {"code": "6525.T", "name": "PKSHA", "theme": "AI", "market": "growth"},
    {"code": "4385.T", "name": "メルカリ", "theme": "DX", "market": "prime"},
    {"code": "3939.T", "name": "カナミック", "theme": "DX", "market": "growth"},
    {"code": "2158.T", "name": "フロンテオ", "theme": "AI", "market": "growth"},
    {"code": "3992.T", "name": "オープン8", "theme": "AI", "market": "growth"},
    {"code": "5575.T", "name": "GMOフィナンシャル", "theme": "フィンテック", "market": "growth"},
    {"code": "4391.T", "name": "ブロードリーフ", "theme": "クリーンエネ", "market": "growth"},
    {"code": "141A.T", "name": "ラクス", "theme": "DX", "market": "growth"},
    {"code": "7354.T", "name": "DNS", "theme": "DX", "market": "growth"},
]


def log(msg):
    """ログ出力"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    line = f"[{timestamp}] {msg}"
    print(line)
    # ログファイルにも書き込み
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(line + '\n')


def fetch_price_data(ticker_symbol, name):
    """株価テクニカルデータを取得"""
    try:
        ticker = yf.Ticker(ticker_symbol)
        hist = ticker.history(period="3mo")

        if hist.empty:
            log(f"⚠️ {name}({ticker_symbol}): 株価データなし")
            return None

        current = float(hist['Close'].iloc[-1])
        prev = float(hist['Close'].iloc[-2]) if len(hist) >= 2 else current
        ma5 = float(hist['Close'].rolling(window=5).mean().iloc[-1])
        ma25 = float(hist['Close'].rolling(window=25).mean().iloc[-1])
        high_52w = float(hist['Close'].max())
        low_52w = float(hist['Close'].min())

        # RSI計算
        delta = hist['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        rsi_val = rs.iloc[-1]
        rsi = float(100 - (100 / (1 + rsi_val))) if not (rsi_val != rsi_val) else 50  # NaNチェック

        # ボリンジャーバンド
        ma20 = float(hist['Close'].rolling(window=20).mean().iloc[-1])
        std20 = float(hist['Close'].rolling(window=20).std().iloc[-1])
        bb_upper = ma20 + 2 * std20
        bb_lower = ma20 - 2 * std20
        bb_position = (current - bb_lower) / (bb_upper - bb_lower) if bb_upper != bb_lower else 0.5

        # 出来高
        vol_5d = float(hist['Volume'].tail(5).mean())
        vol_20d = float(hist['Volume'].tail(20).mean())
        vol_ratio = vol_5d / vol_20d if vol_20d > 0 else 1.0

        return {
            "current": round(current, 1),
            "previous": round(prev, 1),
            "changeYen": round(current - prev, 1),
            "changePct": round((current - prev) / prev * 100, 2),
            "ma5": round(ma5, 1),
            "ma25": round(ma25, 1),
            "ma75": round(float(hist['Close'].rolling(window=75).mean().mean()) if len(hist) >= 75 else ma25, 1),
            "high52w": round(high_52w, 1),
            "low52w": round(low_52w, 1),
            "rsi": round(rsi, 1),
            "bbPosition": round(bb_position, 3),
            "volRatio": round(vol_ratio, 2),
            "dev25": round((current - ma25) / ma25 * 100, 2),
            "dropFromHigh": round((high_52w - current) / high_52w * 100, 2),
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
        operating_cf = info.get('operatingCashflow', 0) or 0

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
            "operatingCF": operating_cf,
            "return1y": return_1y,
        }
    except Exception as e:
        log(f"❌ 財務 {name}({ticker_symbol}): {str(e)[:80]}")
        return None


def main():
    log("=" * 50)
    log("株価・財務データ取得開始")
    log("=" * 50)

    result = {
        "generatedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "watchData": {},
        "tenbagData": {},
    }

    # 監視銘柄
    log(f"📊 監視銘柄 {len(WATCH_STOCKS)}社の株価データを取得中...")
    success_watch = 0
    for stock in WATCH_STOCKS:
        data = fetch_price_data(stock['code'], stock['name'])
        if data:
            result["watchData"][stock['code'].replace('.T', '')] = {
                **data,
                "name": stock['name'],
                "sectorGroup": stock['sectorGroup'],
                "market": stock['market'],
            }
            success_watch += 1
    log(f"✅ 監視銘柄: {success_watch}/{len(WATCH_STOCKS)}社取得成功")

    # テンバガー候補
    log(f"🚀 テンガー候補 {len(TENBAG_STOCKS)}社のデータを取得中...")
    success_tenbag = 0
    for stock in TENBAG_STOCKS:
        price_data = fetch_price_data(stock['code'], stock['name'])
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
