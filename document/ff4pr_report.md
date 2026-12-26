# FF4ピクセルリマスター MOD導入手順（Steam版）

## 1. 使用するファイル

- BepInEx 6.0.0-pre.2（IL2CPP・Windows x64）
- Magicite 2.2.0
- UnityPlayerDLL 1.2.0b
- 100 Percent Item Drop Mod

展開フォルダ：

```
BepInEx-Unity.IL2CPP-win-x64-6.0.0-pre.2
Magicite-2-2-0
UnityPlayerDLL-81-1-2-0b-1759971394
100 Percent Item Drop Mod-94-1-1743220857
```

## 2. 事前準備

FF4PRを終了して、セーブデータをバックアップする。

SteamライブラリでFF4PRを右クリックし、「管理」→「ローカルファイルを閲覧」を選択する。

標準のインストール先：

```
C:\Program Files (x86)\Steam\steamapps\common\FINAL FANTASY IV PR
```

以降、このフォルダをゲームフォルダとする。

## 3. BepInExの導入

展開済みの `BepInEx-Unity.IL2CPP-win-x64-6.0.0-pre.2` フォルダを開き、中身をすべてゲームフォルダへコピーする。

外側のフォルダごとではなく、中身をコピーすること。

コピー後、ゲームのexeと `winhttp.dll` などが同じ階層になる。

## 4. Magiciteの導入

`Magicite-2-2-0` フォルダの中身をゲームフォルダにコピーする。

BepInExフォルダが重複する場合は統合する。

MagiciteはCSVなどのゲームデータを上書きするためのプラグイン。

## 5. UnityPlayer.dllの置換

ゲームフォルダ内のオリジナルの `UnityPlayer.dll` を別の場所にバックアップする。

次に、`UnityPlayerDLL-81-1-2-0b-1759971394` フォルダ内の `UnityPlayer.dll` をゲームフォルダにコピーし、既存ファイルを上書きする。

## 6. 初回起動

SteamからFF4PRを起動する。

初回はBepInExの初期化処理により起動に時間がかかることがある。

タイトル画面まで進んだらゲームを終了する。

以下のフォルダや設定ファイルが生成されていることを確認する。

```
BepInEx\config
BepInEx\plugins
BepInEx\config\silvris.magicite.cfg
```

## 7. 100%ドロップMODの導入

以下の場所に `Magicite` フォルダを作成する（既に存在する場合は不要）。

```
FINAL FANTASY IV PR
└─ FINAL FANTASY IV_Data
   └─ StreamingAssets
      └─ Magicite
```

作成したMagiciteフォルダ内に、展開した100 Percent Item Drop ModのMOD本体フォルダをコピーする。

MOD本体の直下に `master` や `keys` などの配布時のデータ構造が来るようにする。余計なフォルダ階層を挟まないこと。

## 8. 動作確認

FF4PRを起動し、テスト用のセーブデータで戦闘する。

敵のドロップ率が100%になっていることを確認する。

※このMODはレアアイテムの出現率や隠し召喚獣の性能も変更するため、通常のドロップ率の検証には使わない。

## 9. MODの一時解除

ゲームを終了し、100 Percent Item Drop Modのフォルダを `StreamingAssets\Magicite` の外へ移動する。

ゲームを再起動すれば、当該MODが読み込まれなくなる。

BepInExやMagiciteを毎回削除する必要はない。

## 10. 完全なバニラ環境に戻す場合

- 導入したMOD・Magicite・BepInEx関連ファイルを取り除く。
- バックアップしたオリジナルのUnityPlayer.dllに戻す。
- Steamの「ゲームファイルの整合性を確認」を実行する。

※整合性確認だけでは追加したMOD関連ファイルが残る場合があるので注意。

<br><br><br><br><br>

# FF4PR バニラCSV抽出・ドロップテーブル変更手順

## 1. 作業目的

最新版の戦闘テンポやドロップ率を維持したまま、ゴブリンのドロップテーブルのみ初期バージョンの配置に戻す。

| ドロップ枠 | 変更前 | 変更後 |
|---|---|---|
| 第1枠 | ポーション | ポーション |
| 第2枠 | テント | テント |
| 第3枠 | ゴブリン | 銅の砂時計 |
| 第4枠 | 銅の砂時計 | ゴブリン |

基本ドロップ発生率は変更しない。

## 2. 事前準備

- BepInEx 6.0.0-pre.2を導入済み
- Magicite 2.2.0を導入済み
- UnityPlayerDLL 1.2.0bを導入済み
- セーブデータをバックアップ済み

100%ドロップMODなど、既存のデータ変更MODはすべてMagiciteフォルダの外へ移動しておく。

## 3. Magiciteのエクスポート設定

FF4PRを終了する。

以下の設定ファイルをテキストエディタで開く。

```
C:\Program Files (x86)\Steam\steamapps\common\FINAL FANTASY IV PR\BepInEx\config\silvris.magicite.cfg
```

以下の設定項目を探す。

変更前：

```ini
[General]

Export Enabled = false
```

変更後：

```ini
[General]

Export Enabled = true
```

また、入出力先の設定を確認する。

```ini
[Magicite Paths]

Import Directory = %StreamingAssets%/Magicite
Export Directory = %StreamingAssets%/MagiciteExport
```

標準設定であれば変更不要。

設定ファイルを保存する。

## 4. バニラデータのエクスポート

SteamからFF4PRを起動する。

Magiciteによってゲーム内のデータが抽出される。抽出処理には時間がかかる場合があるため、完了するまで待つ。

抽出が完了したらゲームを終了する。

標準の出力先：

```
FINAL FANTASY IV PR
└─ FINAL FANTASY IV_Data
   └─ StreamingAssets
      └─ MagiciteExport
```

正常にエクスポートが完了すると、設定ファイルの `Export Enabled` は自動的に `false` に戻る。

## 5. マスターCSVの確認

以下のような階層にマスターデータが出力される。

```
MagiciteExport
└─ master
   └─ Assets
      └─ GameAssets
         └─ Serial
            └─ Data
               └─ Master
```

確認対象となる主なCSV：

| ファイル名 | 内容 |
|---|---|
| monster.csv | モンスターの基本情報 |
| item.csv | アイテムの性能・情報 |
| content.csv | 各種コンテンツのID対応情報 |
| monster_party.csv | 敵の出現編成 |

実際に抽出されたファイル名・構造を優先する。

抽出したオリジナルのCSVはバックアップ用としてそのまま残す。

## 6. ゴブリンのドロップテーブルの変更

`monster.csv` をコピーして、LibreOffice Calcまたはテキストエディタで開く。

CSVをCalcで開く際は、カンマ区切りとして読み込む。

1. ゴブリンに対応するデータ行を探す。
2. ドロップアイテムの第1～第4枠に該当するカラムを確認する。
3. 第3枠と第4枠のアイテムIDを入れ替える。
4. 基本ドロップ率など、その他のカラムには手を加えない。
5. 元と同じ文字コード・CSV形式で保存する。

変更する内容のイメージ：

```text
変更前:
ポーション, テント, ゴブリン, 銅の砂時計

変更後:
ポーション, テント, 銅の砂時計, ゴブリン
```

実際のCSVではアイテム名ではなく数値IDで管理されている可能性があるため、該当するIDを入れ替えること。

※上記は説明用であり、実際のCSV形式ではない。

## 7. 部分上書き用CSVの作成

MagiciteはCSVの部分上書きに対応している。

そのため、すべてのモンスターのデータをMODに含める必要はない。

変更用の `monster.csv` には以下だけを残す。

- 1行目：元のヘッダー行
- 2行目：変更後のゴブリンのデータ行

ゴブリンの行については、ドロップ枠以外のカラムも元の値をすべて保持する。

これにより、他のモンスターのデータへの影響を最小限に抑えられる。

## 8. 自作MODフォルダの作成

`StreamingAssets\Magicite` 内に自作MOD用フォルダを作成する。

今回は `Goblin_Original_Drop` という名前にする。

フォルダ構成例：

```
Magicite
└─ Goblin_Original_Drop
   ├─ keys
   │  └─ master.json
   └─ master
      └─ Assets
         └─ GameAssets
            └─ Serial
               └─ Data
                  └─ Master
                     └─ monster.csv
```

変更用のCSVを所定の場所へコピーする。

MagiciteがCSVを読み込むには、対応するキー定義のJSONファイルも必要になる。

`master.json` の記述例：

```json
{
  "keys": [
    "monster"
  ],
  "values": [
    "Assets/GameAssets/Serial/Data/Master/monster"
  ]
}
```

実際のキー名、JSONファイル名、パスはエクスポート時に生成されたキー定義を確認し、その構造に合わせる。

エクスポートしたデータ一式をMagiciteへコピーする必要はない。変更対象のCSVと対応するキー定義だけを配置する。

## 9. 動作確認

FF4PRを起動する。

1. タイトル画面のモンスター図鑑を確認する。
2. ゴブリンのドロップアイテムの掲載順に変更が反映されているか確認する。
3. テスト用セーブデータでゴブリンを倒す。
4. 正常に戦闘が進行し、アイテムがドロップすることを確認する。
5. 召喚士狩りツールで大量撃破し、ドロップ率を計測する。

図鑑の表示順だけでは実際の確率まで確認できないため、最終的には実戦で検証する。

エラーが発生した場合は `BepInEx\LogOutput.log` を確認する。

## 10. MODの解除

FF4PRを終了する。

以下のフォルダをMagiciteフォルダの外へ移動する。

```
Magicite\Goblin_Original_Drop
```

ゲームを再起動すれば、ドロップテーブルは最新版の通常設定に戻る。

## 注意事項

- 初期バージョンのCSV全体を最新版に適用しない。
- 100%ドロップMODとは併用しない。
- 抽出したオリジナルのCSVは直接変更しない。
- ゲーム更新後はCSVの互換性を確認する。
- エクスポートした全データをインポートすると、不具合の原因になる可能性がある。

<br><br><br><br><br>

# 【FF4PR】最新版のアイテムドロップ率解析

Magiciteを使用してSteam版FF4ピクセルリマスターのバニラデータを抽出し、ドロップ率に関する設定を確認した。

## ■ 基本ドロップ発生率

`monster.csv` の `drop_rate` に定義されている。

通常モンスターの基本設定値は6（6%）。

## ■ 各ドロップ枠の確率配分

`game_constant_int.csv` に以下の設定が存在する。

```csv
200,MONSTER_DROP_RATE_1,43,0
201,MONSTER_DROP_RATE_2,31,0
202,MONSTER_DROP_RATE_3,19,0
203,MONSTER_DROP_RATE_4,7,0
204,MONSTER_DROP_RATE_5,0,0
205,MONSTER_DROP_RATE_6,0,0
206,MONSTER_DROP_RATE_7,0,0
207,MONSTER_DROP_RATE_8,0,0
```

## ■ 各ドロップ枠の確率比較

基本ドロップ発生率を6%に統一し、SFC版とPR版のドロップ率を比較する。

| ドロップ枠 | SFC版の配分 | PR版の配分 | SFC式の入手率 | PR版の入手率 |
|---|---:|---:|---:|---:|
| 第1枠 | 50.00% | 43% | 3.000% | 2.58% |
| 第2枠 | 31.25% | 31% | 1.875% | 1.86% |
| 第3枠 | 17.19% | 19% | 1.031% | 1.14% |
| 第4枠 | 1.56% | 7% | 0.094% | **0.42%** |
| 合計 | 100% | 100% | 6% | 6% |

※比較条件を統一するため、SFC式も基本ドロップ発生率6%で計算している。SFC版の通常の基本発生率15/256（約5.86%）とは若干異なる。

## ■ SFC式に対するPR版の変化

- 第1枠：約0.86倍
- 第2枠：約0.99倍
- 第3枠：約1.11倍
- 第4枠：約4.48倍

## ■ 判明したこと

- 第1枠のドロップ率は低下。
- 第2枠のドロップ率はほぼ変化なし。
- 第3枠のドロップ率は若干上昇。
- 第4枠のドロップ率は大幅に上昇。
- 第3枠と第4枠の確率差は従来の11倍から約2.7倍に縮小。
- データ構造上は8枠存在するが、第5～第8枠の選択率は0。

## ■ 主なアイテムの推定ドロップ率

| アイテム | 対象モンスター | ドロップ枠 | 入手率 |
|---|---|---|---:|
| 目覚まし時計 | ヘルフラッパー | 第3枠 | 1.14% |
| 大地のドラム | アルケニー | 第3枠 | 1.14% |
| 銅の砂時計 | ゴブリン | 第4枠 | 0.42% |
| クアールのヒゲ | ケットシー・クアール | 第2・第3枠 | 3.00% |
| 金のリンゴ | 雷竜・機械竜 | 第4枠 | 0.42% |
| ピンクのしっぽ | プリンプリンセス | 第3枠 | 1.14% |

※基本ドロップ発生率6%として算出。

## ■ 解析に使用したファイル

- `monster.csv`
- `game_constant_int.csv`

各枠の設定値はバニラCSVから直接確認したもの。最終的なドロップ率は設定値に基づく理論値であり、ゲーム内部の抽選処理までは未検証。