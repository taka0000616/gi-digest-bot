"""
GI Digest Bot - エントリーポイント

フロー:
1. 5領域それぞれでPubMed検索(過去6ヶ月、信頼度フィルタ)
2. 各領域でジャーナル/IFフィルタ後、スコア上位2件
3. 各論文をNotion DBで重複チェック
4. 重複なしの論文をClaude APIで要約
5. Notion DBに投稿(Category = 領域名)
"""
import sys
import time
import traceback

import config
import pubmed
import filter as paper_filter
import ai_summarize
import notion_writer


def collect_papers_from_all_domains():
    """全領域から論文を収集して返す。各論文に domain 属性が付く"""
    all_papers = []

    for domain, query in config.DOMAIN_QUERIES.items():
        print(f"\n--- Domain: {domain} ---")

        try:
            pmids = pubmed.search_papers(query, max_results=config.PUBMED_FETCH_PER_DOMAIN)
            if not pmids:
                print(f"  [WARN] No papers found for {domain}")
                continue

            papers = pubmed.fetch_paper_details(pmids)
            print(f"  Fetched {len(papers)} paper details")

            top_papers = paper_filter.filter_and_rank_for_domain(papers, domain)
            print(f"  → Top {len(top_papers)} papers selected")

            all_papers.extend(top_papers)

            # PubMed APIへの負荷軽減
            time.sleep(1)

        except Exception as e:
            print(f"  [ERROR] Domain {domain} failed: {e}")
            traceback.print_exc()
            continue

    return all_papers


def main():
    print("=" * 60)
    print("GI Digest Bot started")
    print(f"  Search window  : past {config.PUBMED_RELDATE_DAYS} days")
    print(f"  Domains        : {list(config.DOMAIN_QUERIES.keys())}")
    print(f"  Papers/domain  : {config.PAPERS_PER_DOMAIN}")
    print(f"  Total max      : {config.PAPERS_PER_RUN_MAX}")
    print(f"  Min IF         : {config.MIN_IF_THRESHOLD}")
    print("=" * 60)

    # Step 1: 全領域から論文収集
    papers = collect_papers_from_all_domains()

    if not papers:
        print("\n[INFO] No papers collected. Exit.")
        return

    print(f"\n[INFO] Total {len(papers)} papers to process:")
    for i, p in enumerate(papers, 1):
        print(f"  {i}. [{p['domain']}] [{p['score']:.1f}] {p['journal_iso']} - {p['title'][:70]}")
    print()

    # Step 2-4: 各論文を処理
    stats = {"added": 0, "duplicates": 0, "errors": 0, "skipped_low_importance": 0}

    for paper in papers:
        pmid = paper["pmid"]
        domain = paper["domain"]
        title_short = paper["title"][:60]

        try:
            # 重複チェック
            if notion_writer.is_pmid_exists(pmid):
                print(f"[SKIP-DUP] [{domain}] PMID {pmid}: {title_short}")
                stats["duplicates"] += 1
                continue

            # AI要約
            print(f"[SUMMARIZE] [{domain}] PMID {pmid}: {title_short}")
            summary = ai_summarize.summarize_paper(paper)
            if summary is None:
                print(f"  → summarize failed, skip")
                stats["errors"] += 1
                continue

            # 低Importanceスキップ判定
            importance = summary.get("importance", "★")
            if config.SKIP_LOW_IMPORTANCE and importance == "★":
                print(f"  → skipped (low importance ★)")
                stats["skipped_low_importance"] += 1
                continue

            # Notion投稿
            page_url = notion_writer.create_paper_page(paper, summary)
            if page_url:
                print(f"  → ADDED: {page_url} [Importance: {importance}]")
                stats["added"] += 1
            else:
                print(f"  → Notion create failed")
                stats["errors"] += 1

            # レート制限対策
            time.sleep(1)

        except Exception as e:
            print(f"[ERROR] PMID {pmid}: {e}")
            traceback.print_exc()
            stats["errors"] += 1
            continue

    # サマリ
    print("\n" + "=" * 60)
    print("Run summary:")
    print(f"  Added              : {stats['added']}")
    print(f"  Duplicates skipped : {stats['duplicates']}")
    print(f"  Low importance     : {stats['skipped_low_importance']}")
    print(f"  Errors             : {stats['errors']}")
    print("=" * 60)


if __name__ == "__main__":
    main()
