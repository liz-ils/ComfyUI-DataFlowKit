# ComfyUI-DataFlowKit 技術仕様書 & 開発ガイド

**バージョン**: v0.1.0  
**最終更新**: 2026-05-18  
**対象環境**: ComfyUI v0.4+, Python 3.10+

---

## 1. 概要と設計方針

| 項目 | 内容 |
|------|------|
| **目的** | プロンプト・パラメータの一括管理、生成メタデータの循環活用、マルチフォーマット対応を単一プラグインで実現 |
| **設計原則** | `入力ファイル → 共通スキーマ検証 → LIST[DICT] 出力 → ループ連携` の一貫パイプライン |
| **対応フォーマット** | `.csv` `.json` `.yaml` `.yml`（拡張子/内容自動判定＋内部統一変換） |
| **メモリ方針** | 巨大ファイルは `batch_size` 単位で分割出力。ComfyUI グラフ実行と整合するため真のストリーミングは避け、分割チャンク＋外部ループ制御を推奨 |

---

## 2. アーキテクチャ & ディレクトリ構成

「ComfyUI依存層」と「純Pythonビジネスロジック層」を完全分離し、テスト可能性・再利用性・CI連携を最大化する。

```
ComfyUI-DataFlowKit/
├── __init__.py               # NODE_CLASS_MAPPINGS 登録のみ（薄く）
├── pyproject.toml            # パッケージ情報・レジストリ設定
├── requirements.txt          # 依存関係（旧版マネージャ互換）
├── core/                     # 純Pythonロジック（ComfyUI非依存）
│   ├── __init__.py
│   ├── parsers.py            # CSV/JSON/YAML 自動判定＋パース
│   ├── schema.py             # Pydantic v2 バリデーション
│   ├── metadata.py           # PNG INFO/EXIF 抽出・再構成
│   └── prompts.py            # ダイナミックプロンプト展開エンジン
├── nodes/                    # ComfyUI 接着層（INPUT_TYPES/RETURN_TYPES）
│   ├── __init__.py
│   ├── loader.py             # DFK_BatchParameterLoader
│   ├── metadata.py           # DFK_MetadataExporter / DFK_MetadataImporter
│   └── prompt.py             # DFK_DynamicPromptEngine
├── js/                       # フロントエンド拡張（任意）
│   └── index.js              # app.registerExtension(...)
├── tests/
│   ├── test_parsers.py
│   ├── test_schema.py
│   └── data/                 # 検証用 .csv .json .yaml
├── .github/
│   ├── ISSUE_TEMPLATE/       # feature.yml, bug.yml
│   └── workflows/            # CI (ruff, pytest)
└── docs/
    ├── ARCHITECTURE.md       # アーキテクチャ詳細
    └── usage.md              # ワークフロー例・ノード説明
```

### 設計上のポイント

- `core/` は `pytest` で単体テスト可能。ComfyUI のグラフ実行・ノードシステムに一切依存しない
- `nodes/` は `core/` の関数を呼び出すだけ。`INPUT_TYPES` の定義・型マッピング・ComfyUI固有の型変換に専念
- 依存関係の注入は `nodes/` で行い、`core/` は引数・返り値で完結させる（DI原則）

---

## 3. ノード構成 & 命名規則

| 項目 | 内容 |
|------|------|
| **プレフィックス** | `DFK_`（DataFlowKit） |
| **リポジトリ名** | `ComfyUI-DataFlowKit` |
| **衝突回避策** | `__init__.py` で `NODE_CLASS_MAPPINGS` キーをプレフィックス付きで登録。公開前に ComfyUI Manager で `DFK_` 検索必須 |
| **表示名** | 絵文字＋英語名（例: `🔹 Batch Param Loader`）で視認性確保 |

### ノード一覧

| クラス名 | 表示名 | 入力 | 出力 | 役割 |
|----------|--------|------|------|------|
| `DFK_BatchParameterLoader` | 🔹 Batch Param Loader | パス, フォーマット, カラムマッピング, バッチサイズ | `LIST[DICT]` | CSV/JSON/YAML を読み込み、型検証＋マッピングして出力 |
| `DFK_MetadataExporter` | 📤 Metadata Exporter | `IMAGE`/`IMAGE_BATCH`, 設定, 保存パス | `STRING` | PNG INFO/EXIF からパラメータ抽出しファイル保存 |
| `DFK_MetadataImporter` | 📥 Metadata Importer | メタファイルパス, フィルタ条件 | `LIST[DICT]` | 保存済みメタを Loader 互換形式に変換 |
| `DFK_DynamicPromptEngine` | 🎲 Dynamic Prompt Expander | テンプレート文字列, シード, 展開モード | `STRING` | `{a\|b}` `[1-3]` `<wildcard>` 等を展開 |
| `DFK_FormatAdapter` | 🔗 Format Adapter | `LIST[DICT]`, ターゲット名, キー変換ルール | 多形式 | Impact Pack / WAS / Efficiency Nodes との橋渡し |

---

## 4. 統一データスキーマ & フォーマット対応

### 内部共通形式

全ノードは `LIST[DICT]` を標準入出力とする。未定義キーは `meta` ディクショナリに隔離（下位互換性確保）。

```json
[
  {
    "prompt": "A cat in {style}, {lighting}",
    "negative_prompt": "lowres, bad anatomy",
    "seed": 42,
    "cfg": 7.5,
    "steps": 20,
    "loras": [{"name": "v2.safetensors", "weight": 0.6}],
    "meta": {"source_file": "batch_v1.csv", "row_index": 0}
  }
]
```

### フォーマット判定・変換ルール

| フォーマット | 判定方法 | 変換処理 | 注意点 |
|--------------|----------|----------|--------|
| JSON | 先頭 `{` or `[` または `.json` 拡張子 | `json.load()` | 型保持が容易。推奨ベース |
| YAML | `.yaml`/`.yml` または `:` 構造 | `yaml.safe_load()` | タブ混在エラーを警告。コメント保持可能 |
| CSV | `.csv` または `,` 区切り | `csv.DictReader()` | 改行・カンマは `"` 囲み必須。配列・ネストは `JSON_STRING` 列で対応 |

---

## 5. 各ノード詳細仕様

### DFK_BatchParameterLoader

**入力**:
- `file_path` (STRING)
- `auto_detect` (BOOLEAN)
- `column_map` (DICT)
- `batch_size` (INT)

**処理**:
1. 拡張子/内容からパーサ選択
2. JSON Schema 検証（必須列: `prompt`。他は任意）
3. 型キャスト: `"7.5"→7.5`, `"true"→True`, `"100"→100`
4. `batch_size` 単位で `LIST[DICT]` に分割出力

**出力**:
- `batch_data` (LIST)
- `total_rows` (INT)
- `errors` (LIST)

### DFK_MetadataExporter / DFK_MetadataImporter

**対応メタ形式**:
- PNG INFO (`parameters`)
- EXIF (`piexif`)
- 側面ファイル (`.json`/`.txt`)

**出力カラム例**:
`filename`, `prompt`, `negative_prompt`, `seed`, `cfg`, `steps`, `model`, `lora`, `timestamp`, `width`, `height`

**保存形式**: `.csv`, `.json`, `.yaml` 切り替え可能

**インポート時**: メタデータを DICT に戻し、Loader 互換パイプラインに流用

### DFK_DynamicPromptEngine

**構文サポート**:
- 選択: `{A|B|C}`
- 範囲: `[1-5]`
- ワイルドカード: `<animals>`
- 変数: `$var_name$`

**展開モード**:
- `PRE_BATCH`: ファイル読み込み時1回
- `PER_ITERATION`: ループ毎に再展開

---

## 6. ComfyUI レジストリ対応

### pyproject.toml 必須構造

```toml
[project]
name = "ComfyUI-DataFlowKit"
version = "0.1.0"
description = "Unified batch parameter loader, metadata exporter/importer, and dynamic prompt engine for ComfyUI."
requires-python = ">=3.10"
dependencies = ["pyyaml>=6.0", "pydantic>=2.0", "piexif>=1.1"]

[tool.comfy]
PublisherId = "your_github_username"
DisplayName = "DataFlowKit"
Icon = "📦"
NodeClassMappings = [
  "DFK_BatchParameterLoader",
  "DFK_MetadataExporter",
  "DFK_MetadataImporter",
  "DFK_DynamicPromptEngine",
  "DFK_FormatAdapter"
]
Tags = ["batch", "csv", "json", "yaml", "metadata", "dynamic-prompt", "dataflow", "utility"]
```

- ComfyUI Manager は `pyproject.toml` または `__init__.py` のマッピングを自動認識
- `web/` ディレクトリは不要（純Pythonノードのため）

---

## 7. Git 運用フロー & Issue 管理

### ブランチ戦略

| ブランチ | 役割 | マージルール | タグ付け |
|----------|------|--------------|----------|
| `main` | 安定版・レジストリ公開用 | `develop` から PR マージ後、`main` に fast-forward | `v0.1.0`, `v0.2.0`（SemVer） |
| `develop` | 機能統合・テスト用 | `feat/*` `fix/*` から PR マージ | なし |

### Issue 運用（個人開発でも推奨）

| 観点 | メリット | 現実的な使い方 |
|------|----------|----------------|
| タスク可視化 | スコープ逸脱を防ぐ | `TODO` `IN_PROGRESS` `DONE` ラベル＋GitHub Projects カンバン |
| スコープ管理 | 機能追加の衝動を制御 | Phase1 Phase2 マイルストーンに紐付け |
| CI/CD連携 | `fix: #12` で自動Close | リリースノート生成が自動化 |
| 未来の資産 | 仕様決定理由がログ化 | 他ユーザーの貢献ハードル低下 |

### Issueテンプレート配置例

```bash
mkdir -p .github/ISSUE_TEMPLATE
# feature.yml / bug.yml を最小項目（title, description, steps）で作成
```

---

## 8. JS フロントエンド拡張指針（任意）

ComfyUI v0.4+ では `js/index.js` が自動読み込み。LiteGraph ベースの拡張 API を使用。

### 実装可能なUI強化例

| 機能 | 実現方法 |
|------|----------|
| カラムマッピングのドロップダウン動的更新 | ファイル読み込み後に列名取得 → `widget.options.values` 上書き |
| パス選択ダイアログ | STRING ウィジェットにカスタムボタン追加（公式 LoadImage 実装参考） |
| バリデーション警告表示 | `node.addProperty()` でカスタムプロパティ追加、実行前チェック |
| 進捗/チャンク表示 | `node.setProgress()` または `status` プロパティ描画 |

### 最小スケルトン

```js
import { app } from "../../../scripts/app.js";

app.registerExtension({
  name: "DFK.DataFlowKit",
  async beforeRegisterNodeDef(nodeType, nodeData, app) {
    if (nodeData.name === "DFK_BatchParameterLoader") {
      const onNodeCreated = nodeType.prototype.onNodeCreated;
      nodeType.prototype.onNodeCreated = function() {
        onNodeCreated?.apply(this, arguments);
        this.addWidget("button", "Load Columns", null, async () => {
          // ファイル読み込み → 列名取得 → widget.options.values 更新
        });
      };
    }
  }
});
```

> **注意点**: JSはオプションに設計。Pythonのみでも完全動作するべき。ComfyUI API は esm 移行進行中のため、フォールバック対応を考慮。

---

## 9. 技術的課題 & 回避策

| 課題 | 対策 |
|------|------|
| 大量行で OOM / UI フリーズ | `batch_size` 強制上限デフォルト 500。超える場合はファイル分割を警告。ジェネレータ実装でメモリ圧迫抑制 |
| プロンプト内の改行/カンマ破綻 | CSV読み込み時は `csv.QUOTE_ALL` + エスケープ自動修正。JSON/YAML はネイティブ対応を優先 |
| ComfyUI 型システム互換性 | `LIST[DICT]` は `ANY` タイプでラップし、実行時に内部検証。旧版向けに `JSON_STRING` フォールバック実装 |
| LoRA/ControlNet パス解決 | 相対パスは `models/` ベースで絶対展開。存在チェックをバリデーション段階で実行 |
| ノード名衝突 | プレフィックス `DFK_` + リポジトリ名二段構え。公開前に Manager 検索必須 |

---

## 10. 開発ロードマップ & 即時実行ステップ

### フェーズ計画

| フェーズ | 目標 | 成果物 |
|----------|------|--------|
| Phase 1 | 基盤パーサ＋Loader 実装 | CSV/JSON/YAML 読み込み、型検証、`LIST[DICT]` 出力 |
| Phase 2 | メタデータ Export/Import | PNG INFO 解析、側面ファイル対応、循環フィードバックテスト |
| Phase 3 | ダイナミックプロンプト＋アダプタ | テンプレート展開、Impact Pack / WAS 連携検証 |
| Phase 4 | レジストリ公開＋CI | `pyproject.toml` 整備、ドキュメント、ComfyUI Manager 登録 |

### 即時コマンド（develop ブランチ）

```bash
# 1. 骨格配置＆CI準備
mkdir -p core nodes js tests/data .github/ISSUE_TEMPLATE docs
touch core/__init__.py nodes/__init__.py tests/__init__.py

# 2. 開発依存インストール
pip install ruff pytest pydantic pyyaml piexif

# 3. Issue初回登録（例）
gh issue create --title "Phase1: マルチフォーマットパーサ基盤" --label "feature,phase1"
gh issue create --title "Phase1: DFK_BatchParameterLoader 実装" --label "feature,phase1"

# 4. 初回コミット
git add .
git commit -m "feat: init project structure, core/nodes separation, issue tracking"
git push origin develop
```

> **補足**: 初回空コミットで `main` をプッシュ後、`develop` に切り替え `develop` をプッシュ済み。現在のディレクトリは `git clone` でクローンしたもの。
