# Daily Release

毎日 1 回、GitHub Actions が日付つきのリリースを出すだけのリポジトリです。

- 毎日 00:17（日本時間）に [daily-release.yml](.github/workflows/daily-release.yml) が動く
- [history.md](history.md) に 1 行足し、[release-notes.md](release-notes.md) を書き換えてコミットする
- `vYYYY.MM.DD` のタグでリリースを作る

参考：[horiyu/earth-bot](https://github.com/horiyu/earth-bot)
