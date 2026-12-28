# Roblox Dev Skills

[English](./README.md) · 日本語

Roblox開発向けのAgent Skillsカタログです。MCP経由でRoblox Studioに3Dオブジェクトやマップを設計・制作するスキルと、同梱のヘルパー経由でRoblox Open CloudのREST APIを呼び出すスキルを収録しています。

## インストール

```bash
npx skills add ohzw/roblox-dev-skills
```

インストールせずに一覧を確認するには `--list`、1つだけ追加するには `--skill` を使います。

```bash
npx skills add ohzw/roblox-dev-skills --list
npx skills add ohzw/roblox-dev-skills --skill roblox-open-cloud
```

## 公開スキル

| スキル | できること | 必要な環境 |
| --- | --- | --- |
| [`roblox-design-consultant`](./skills/roblox-design-consultant/SKILL.md) | 抽象的なアイデアから対話で要件を整理し、作風・寸法・素材・主要構成をまとめたDesign Briefを作成します。Luaの記述やStudio上の変更は行いません。 | なし |
| [`building-3d-objects`](./skills/building-3d-objects/SKILL.md) | 小物・家具・乗り物・部屋の内装など、1つの `Model` に収まる対象を4フェーズで制作・検証します。CSG造形、関連バリエーションの順次制作、制作後の検証スクリプトに対応します。 | Roblox Studio MCP |
| [`building-maps`](./skills/building-maps/SKILL.md) | 複数の区画にまたがるマップ・アリーナ・ロビーを6フェーズで設計・制作します。原点基準の座標管理、フォルダ階層化、ランドマーク配置、`Lighting` や `Atmosphere` と `SpawnLocation` の設定、制作後の検証を行います。 | Roblox Studio MCP |
| [`roblox-open-cloud`](./skills/roblox-open-cloud/SKILL.md) | Robloxの公式OpenAPI仕様から操作を確認し、同梱のヘルパーで認証付きREST APIリクエストを送信します。 | Python 3、Open Cloud APIキー |

## スキルの使い分け

- 漠然としたアイデアから始める場合
  - まず `roblox-design-consultant` で短い対話を行い、作風・寸法・構成要素をDesign Briefにまとめます。
  - 出力されたDesign Briefを `building-3d-objects` に渡すと、Studio上で制作から検証まで進められます。
- Studio上で直接制作する場合
  - 成果物が1つの `Model` に収まるなら `building-3d-objects`、複数の区画にまたがる環境なら `building-maps` を使います。
  - どちらのスキルも、ステートレスな `mcp__roblox__run_code` の制約を前提にインスタンス参照を再取得し、制作後に検証を実行します。
- Open Cloud APIを操作する場合
  - Data Stores、Memory Stores、Messaging、Universes、Places、Assets、Creator Storeなど、APIキーに対応したRobloxのWeb APIには `roblox-open-cloud` を使います。
  - リクエスト送信前に公式仕様でホスト・パス・スキーマ・必要スコープを確認します。

## 利用前の設定

スキルのインストールだけでは、Roblox Studio MCPの接続やOpen Cloudの認証情報は設定されません。

### Roblox Studio MCP

`building-3d-objects` と `building-maps` を使う前に設定します。

- エージェントが `mcp__roblox__run_code` でLuauを実行できるよう、Roblox Studio MCPに接続します。
- macOSでのローカル設定例は [`.mcp.json`](./.mcp.json) と [`opencode.json`](./opencode.json) にあります。

### Roblox Open Cloud

`roblox-open-cloud` を使う前に設定します。

- Python 3を用意し、`create.roblox.com`、`apis.roblox.com` と、呼び出すその他のRoblox APIホスト（`badges.roblox.com` など）へのHTTPS通信を許可します。
- ヘルパーの実行環境に `ROBLOX_OPEN_CLOUD_API_KEY` を設定するか、`--project-dotenv` を渡してメインのGitチェックアウトの `.env` から読むよう明示的に有効化します。ローカルとCIでの設定方法は[認証情報の設定](./skills/roblox-open-cloud/references/setup.md)を参照してください。
- APIキーはチャットやコマンド引数に貼り付けません。
- リソースを変更するリクエストは、先に検証結果と実行計画だけを表示します。`--apply` を指定しない限り送信されません。

## リポジトリの構成

- `skills/`: 上記4つの公開スキルに加え、`metadata.internal: true` を設定した内部スキルを2つ含みます。内部スキルは既定のインストール対象に含まれません。
  - [`roblox-build-retrospective`](./skills/roblox-build-retrospective/SKILL.md): Studio制作セッションを振り返り、検証済みの知見を `building-3d-objects` のドキュメントへ反映するためのメンテナ向けスキルです。
  - [`roblox-ui-mastery`](./skills/roblox-ui-mastery/SKILL.md): 特定プロジェクトの構成を前提としたReact-Lua向けUI実装スキルです。
- `.claude/` と `.opencode/`: このリポジトリ内でモデリング系スキルを開発・A/Bテストするためのサブエージェント定義とルールを置いています。評価手順は [`CLAUDE.md`](./CLAUDE.md) を参照してください。
- `reports/`: AIによるプリミティブモデリングとCSGの課題および対策に関する調査レポートです。

## ライセンス

[MIT](./LICENSE)
