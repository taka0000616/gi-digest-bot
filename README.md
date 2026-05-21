# GI Digest Bot

PubMedから過去6ヶ月以内の消化器領域(IBD除く)の高品質論文を**領域別にバランス取得**し、Claude APIで日本語要約してNotion統合DBに自動投稿するbot。

## スコープと配分

5領域から各2件、合計10件/回:

| 領域 | 1回あたり枠 | 含まれるトピック例 |
|---|---|---|
| 肝臓 | 2件 | NAFLD/MASLD, 肝硬変, HCC, 肝炎ウイルス, 自己免疫性肝疾患 |
| 胆膵 | 2件 | 膵癌, IPMN, 胆管癌, 膵炎, ERCP/EUS-FNA |
| 消化管悪性腫瘍 | 2件 | 胃癌, 大腸癌, 食道癌, GIST, NET |
| 内視鏡 | 2件 | ESD/EMR, AI内視鏡, EUS, POEM, NBI |
| 感染症 | 2件 | H. pylori, C. difficile, FMT, 消化器感染症 |

**IBDは含まれません(別の IBD paper bot で処理)**

## 信頼度フィルタ

1. **PubMed検索段階**: RCT / Meta-analysis / Systematic Review / Multicenter Study / Validation Study / Guideline 等に限定
2. **ジャーナルホワイトリスト**: 推定IF ≥ 3.0(胆膵領域の専門誌をカバーするため少し低め)
3. **AI判定**: Claudeが★★★/★★/★を自動判定

## 実行スケジュール

GitHub Actions cron で JST 8:00 / 13:00 / 19:00 / 23:00 の1日4回。
**IBD bot(7:00 / 12:00 / 18:00 / 22:00)とは1時間ずらして実行**することで、Notion API/Anthropic API への同時負荷を回避。

## セットアップ

IBD paper bot と同じNotion統合論文DBを使用する前提。

### GitHub Secrets(IBD paper botと同じ値を使用)

| Secret名 | 値 |
|---|---|
| `NOTION_TOKEN` | Notion Integration token |
| `NOTION_DATABASE_ID` | `a65693b6-4d0d-4050-8713-8300ee4a7fba` |
| `ANTHROPIC_API_KEY` | Anthropic API key |
| `PUBMED_EMAIL` | NCBIメール |
| `PUBMED_API_KEY` | (任意) NCBI API key |

### コスト見積もり

10件 × 4回/日 = 40件/日が最大。重複排除後の実投稿数は徐々に減るため、定常運用では月**$10-20**程度。

## ファイル構成

```
src/
├── main.py          # 領域別ループでPubMed検索 → 各3件処理
├── config.py        # 領域別クエリ、ジャーナルホワイトリスト
├── pubmed.py        # PubMed E-utilities ラッパー(汎用化)
├── filter.py        # 領域別スコアリングとCategory mapping
├── ai_summarize.py  # Claude API要約
└── notion_writer.py # Notion API投稿(Source Bot = "GI Digest")
```

## チューニング

`src/config.py` で以下を調整可能:

- `PAPERS_PER_DOMAIN`: 各領域からの取得数(デフォルト3)
- `MIN_IF_THRESHOLD`: IFカットオフ(デフォルト3.0)
- `DOMAIN_QUERIES`: 各領域の検索クエリ(キーワード追加・除外)
- `JOURNAL_WHITELIST`: 採用ジャーナル一覧
