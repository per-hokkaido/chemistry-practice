# 化学 正誤ドリル

共通テスト化学の正誤問題395問と、誤答に応じて出る類題1,116問のアプリです。

## 出典

大学入学共通テスト「化学」（2021〜2026年度の本試験、追・再試験、2021年度第2日程）の問題（大学入試センター https://www.dnc.ac.jp/ ）を加工して作成しています。解説、類題、○×、図、カードは大学入試センターが作成・監修したものではありません。

## 構成

| 場所 | 役割 |
|---|---|
| `docs/` | アプリ本体。GitHub Pages で公開し、App Store版もこのフォルダを使う |
| `docs/store.js` | 学習記録の保存（ここだけが保存を担当） |
| `docs/data.json` | 問題データ。手で編集せず、下のコマンドで作り直す |
| `tools/sheet_keys.tsv` | 赤シートで隠す語句。書きかえたら、下のコマンドで反映する |
| `tools/colors.tsv` | 色の見本と色カードの元データ。`id` は学習記録と結びつくので変えない |
| `tools/structures.json` | 構造式の図と説明。描くプログラムは `tools/structures/`（rdkit と fonttools が必要） |
| `tools/figures.py` `tools/figures_inorg.py` | 要点ごとの図。確認が済んだものだけ `build_data.py` の READY に入れる |
| `tools/structure_links.tsv` | どの記述にどの構造式を出すか |
| `tools/build_data.py` | sqlite から `data.json` を作る |
| `capacitor.config.json` | App Store版にするための設定 |

## 公開する（GitHub Pages）

1. リポジトリの Settings → Pages を開く
2. Branch を `main`、フォルダを `/docs` にして Save
3. 表示されたURLを iPhone の Safari で開き、「ホーム画面に追加」する

## 問題を更新する

```
python3 tools/build_data.py chemistry_adaptive.sqlite
```

できた `docs/data.json` を GitHub に上げます。学習記録は別の場所にあるので消えません。

**問題ID（`26T-09-1` など）と類題番号は、公開後に付け直さないでください。** 記録はこの番号で問題と結びついています。問題を増やすときは、新しい番号を足します。

## 復習のしくみ

間違えた問題は、翌日・3日後・7日後に「今日の復習」に出ます。期日以降に正解すると次の段階へ進み、3回正解で終わりです。途中で間違えると翌日からやり直します。期日より前の正解では進みません。日数は `docs/app.js` の `STEP` で変えられます。

## 学習記録の守り方

- 答えた瞬間に保存する。「保存」ボタンや、終了時の処理には頼らない
- 問題データと学習記録を分ける
- 記録を読めなかったときは、空の記録で始めずに止まる
- ブラウザ版は IndexedDB、App Store版はアプリ専用フォルダのファイルに保存する
- 機種変更やブラウザ版からの引っ越しは、「記録を書き出す」「記録を読み込む」で行う

**公開後にサイトのURLを変えないでください。** ブラウザの記録はURLのドメインごとに保存されます。

## App Store版を作る（MacとXcode、Node.js 24以上が必要）

`capacitor.config.json` の `appId` を自分のものに変えてから実行します。公開後は変更できません。

```
npm install
npx cap add ios
npx cap sync
npx cap open ios
```

App Store版の保存処理は、模擬環境での確認までです。提出前に、実機で「解答 → アプリを完全終了 → 再起動」と「旧版から新版への更新」を必ず確認してください。
