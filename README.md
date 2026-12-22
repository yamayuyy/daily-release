# Daily Release

毎日 1 回、GitHub Actions が日付つきのリリースを出すリポジトリです。

毎日 00:17（日本時間）に [daily-release.yml](.github/workflows/daily-release.yml) が動き、[scripts/make_notes.py](scripts/make_notes.py) が次の中身でリリースノートを作ります。

- 📅 年の進み具合のバー
- 🌤 東京の天気（[Open-Meteo](https://open-meteo.com/)）
- 🌕 月齢と月の名前
- ⛩ おみくじ（運勢 8 段階・14 項目・ラッキーアイテムなど。中身は [data/omikuji.json](data/omikuji.json)）

おみくじは日付を種にしているので、同じ日なら何度動かしても同じ結果です。
同じ日に動かし直したときは、その日のリリースを書き換えます。

参考：[horiyu/earth-bot](https://github.com/horiyu/earth-bot)
