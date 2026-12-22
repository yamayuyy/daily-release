#!/usr/bin/env python3
"""その日のリリースノートを作り、history.md に1行足す。

- 年の進み具合のバー
- 月齢（計算で出す）
- 東京の天気（Open-Meteo。取れなくても止まらない）
- おみくじ（data/omikuji.json。日付を種にするので、同じ日なら何度動かしても同じ結果）
"""
import json
import os
import random
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

JST = timezone(timedelta(hours=9))
ROOT = Path(__file__).resolve().parent.parent

WEATHER = {
    0: ("☀️", "快晴"), 1: ("🌤", "晴れ"), 2: ("⛅", "晴れときどきくもり"), 3: ("☁️", "くもり"),
    45: ("🌫", "霧"), 48: ("🌫", "霧"),
    51: ("🌦", "弱い霧雨"), 53: ("🌦", "霧雨"), 55: ("🌧", "強い霧雨"),
    56: ("🌧", "冷たい霧雨"), 57: ("🌧", "冷たい霧雨"),
    61: ("🌦", "小雨"), 63: ("🌧", "雨"), 65: ("🌧", "大雨"),
    66: ("🌧", "冷たい雨"), 67: ("🌧", "冷たい大雨"),
    71: ("🌨", "小雪"), 73: ("🌨", "雪"), 75: ("❄️", "大雪"), 77: ("🌨", "あられ"),
    80: ("🌦", "にわか雨"), 81: ("🌧", "にわか雨"), 82: ("⛈", "激しいにわか雨"),
    85: ("🌨", "にわか雪"), 86: ("❄️", "激しいにわか雪"),
    95: ("⛈", "雷雨"), 96: ("⛈", "ひょうを伴う雷雨"), 99: ("⛈", "ひょうを伴う雷雨"),
}

MOON = [  # (この月齢まで, 絵文字, 名前)
    (1.85, "🌑", "新月"), (5.54, "🌒", "三日月"), (9.23, "🌓", "上弦の月"),
    (12.92, "🌔", "十三夜"), (16.61, "🌕", "満月"), (20.30, "🌖", "居待月"),
    (23.99, "🌗", "下弦の月"), (27.68, "🌘", "有明月"), (99, "🌑", "新月"),
]
SYNODIC = 29.530588853


def year_progress(today: date) -> str:
    start, end = date(today.year, 1, 1), date(today.year + 1, 1, 1)
    total = (end - start).days
    done = (today - start).days + 1
    ratio = done / total
    width = 20
    filled = int(ratio * width)  # 切り捨て。大晦日までは満タンにしない
    bar = "█" * filled + "░" * (width - filled)
    return f"{today.year}年 `{bar}` {ratio * 100:.1f}%（残り {total - done} 日）"


def moon(today: date):
    noon = datetime(today.year, today.month, today.day, 12, tzinfo=JST)
    ref = datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc)  # 基準の新月
    age = ((noon - ref).total_seconds() / 86400) % SYNODIC
    for limit, emoji, name in MOON:
        if age < limit:
            return emoji, f"月齢 {age:.1f}（{name}）"


RAIN_THRESHOLD = 30  # 降水確率がこれ未満なら、雨・雪とは書かない


def cloud_code(cover):
    """平均の雲の量（%）から、晴れ〜くもりの天気コードを返す。"""
    if cover is None:
        return 3
    if cover <= 20:
        return 0
    if cover <= 50:
        return 1
    if cover <= 80:
        return 2
    return 3


def weather():
    url = (
        "https://api.open-meteo.com/v1/forecast?latitude=35.6895&longitude=139.6917"
        "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,cloud_cover_mean"
        "&timezone=Asia%2FTokyo&forecast_days=1"
    )
    try:
        with urllib.request.urlopen(url, timeout=15) as res:
            d = json.load(res)["daily"]
        code = d["weather_code"][0]
        rain = d["precipitation_probability_max"][0]
        # weather_code は「その日でいちばん悪い時間」の天気。降水確率が低い日は、雨や雪と書かず雲の量で決める
        if code >= 51 and rain is not None and rain < RAIN_THRESHOLD:
            code = cloud_code(d.get("cloud_cover_mean", [None])[0])
        emoji, text = WEATHER.get(code, ("🌡", "不明"))
        hi, lo = round(d["temperature_2m_max"][0]), round(d["temperature_2m_min"][0])
        line = f"{emoji} 東京：{text}　最高 {hi}℃ / 最低 {lo}℃"
        if rain is not None:
            line += f"　降水確率 {rain}%"
        return line, f"{emoji}{hi}℃"
    except Exception as e:  # 天気が取れなくてもリリースは出す
        print(f"weather: {e}")
        return "🌡 東京：天気を取得できませんでした", ""


def omikuji(today: date):
    data = json.loads((ROOT / "data" / "omikuji.json").read_text(encoding="utf-8"))
    rng = random.Random(f"omikuji-{today.isoformat()}")
    fortunes = data["fortunes"]
    f = rng.choices(fortunes, weights=[x["weight"] for x in fortunes])[0]
    cats = rng.sample(list(data["categories"]), data["pick_categories"])
    lines = [
        f"## ⛩ 今日のおみくじ：{f['emoji']} {f['name']}",
        "",
        f"> {rng.choice(f['words'])}",
        "",
        "| 項目 | |",
        "|---|---|",
    ]
    for c in cats:
        lines.append(f"| {c} | {rng.choice(data['categories'][c][f['tier']])} |")
    lines += ["", "**ラッキー**", ""]
    for k, items in data["lucky"].items():
        v = rng.choice(items)
        lines.append(f"- {k}：`{v}`" if k == "コマンド" else f"- {k}：{v}")
    return f, "\n".join(lines)


def update_history(tag: str, summary: str) -> int:
    path = ROOT / "history.md"
    lines = [l for l in path.read_text(encoding="utf-8").splitlines() if l.startswith("- v")]
    idx = next((i for i, l in enumerate(lines) if l.startswith(f"- {tag}（")), None)
    if idx is None:
        lines.append("")
        idx = len(lines) - 1
    day = idx + 1
    lines[idx] = f"- {tag}（{day} 日目）{summary}".rstrip()
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return day


def main():
    today = datetime.now(JST).date()
    tag = f"v{today:%Y.%m.%d}"
    moon_emoji, moon_text = moon(today)
    weather_text, weather_short = weather()
    fortune, omikuji_md = omikuji(today)

    day = update_history(tag, f"{fortune['emoji']}{fortune['name']} {moon_emoji} {weather_short}")

    notes = "\n".join([
        f"# Daily Release {tag} {moon_emoji}",
        "",
        year_progress(today),
        "",
        weather_text,
        f"{moon_emoji} {moon_text}",
        "",
        f"今日も 1 日ぶんのリリースです。通算 {day} 日目。",
        "",
        omikuji_md,
        "",
    ])
    (ROOT / "release-notes.md").write_text(notes, encoding="utf-8")

    title = f"Daily Release {tag} {fortune['emoji']}{fortune['name']} {moon_emoji}"
    env = os.environ.get("GITHUB_ENV")
    if env:
        with open(env, "a", encoding="utf-8") as fh:
            fh.write(f"TAG_NAME={tag}\nRELEASE_TITLE={title}\n")
    print(title)


if __name__ == "__main__":
    main()
