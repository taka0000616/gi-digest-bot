"""
論文の信頼度スコアリングと領域別フィルタ
各領域のPubMed検索結果からそれぞれ上位N件を取得
"""
from typing import List, Dict
import config


# Publication Typeのエビデンスレベルスコア
PUB_TYPE_SCORE = {
    "Meta-Analysis": 10,
    "Systematic Review": 9,
    "Practice Guideline": 9,
    "Guideline": 8,
    "Randomized Controlled Trial": 8,
    "Clinical Trial, Phase III": 7,
    "Clinical Trial, Phase II": 5,
    "Multicenter Study": 5,
    "Validation Study": 5,
    "Clinical Trial": 4,
    "Observational Study": 3,
    "Comparative Study": 2,
}


def calculate_score(paper: Dict) -> float:
    """論文の総合スコア。Journal IF + Pub Type score の重み付き和"""
    journal_if = config.JOURNAL_WHITELIST.get(paper["journal_iso"], 0)
    pub_type_score = max(
        (PUB_TYPE_SCORE.get(pt, 0) for pt in paper["pub_types"]),
        default=0,
    )
    return journal_if + pub_type_score * 2


def filter_and_rank_for_domain(papers: List[Dict], domain: str) -> List[Dict]:
    """
    特定領域の論文リストをフィルタ&スコアリング
    各論文に「domain」属性を付与
    """
    filtered = []
    for paper in papers:
        journal_if = config.JOURNAL_WHITELIST.get(paper["journal_iso"], 0)
        if journal_if < config.MIN_IF_THRESHOLD:
            continue
        paper["score"] = calculate_score(paper)
        paper["estimated_if"] = journal_if
        paper["domain"] = domain
        filtered.append(paper)

    filtered.sort(
        key=lambda p: (p["score"], p["pub_date"] or ""),
        reverse=True,
    )

    return filtered[:config.PAPERS_PER_DOMAIN]


def map_pub_type_to_study_type(pub_types: List[str]) -> str:
    """PubMedのPublication TypeをNotionのStudy Type selectにマッピング"""
    pt_set = set(pub_types)
    if "Meta-Analysis" in pt_set:
        return "Meta-analysis"
    if "Systematic Review" in pt_set:
        return "Systematic Review"
    if "Practice Guideline" in pt_set or "Guideline" in pt_set:
        return "Guideline"
    if "Randomized Controlled Trial" in pt_set:
        return "RCT"
    if any("Clinical Trial" in pt for pt in pt_set):
        return "RCT"
    if "Validation Study" in pt_set:
        return "Cohort"
    if "Multicenter Study" in pt_set or "Observational Study" in pt_set:
        return "Cohort"
    if "Comparative Study" in pt_set:
        return "Case-control"
    if "Review" in pt_set:
        return "Review"
    return "Other"


def map_journal_to_select(journal_iso: str) -> str:
    """ジャーナルISO略称をNotionのJournal selectにマッピング"""
    mapping = {
        "N Engl J Med": "NEJM",
        "Lancet": "Lancet",
        "JAMA": "JAMA",
        "Nature": "Nature",
        "Cell": "Cell",
        "Nat Med": "Nature Medicine",
        "Gastroenterology": "Gastroenterology",
        "Gut": "Gut",
        "Hepatology": "Hepatology",
        "J Hepatol": "J Hepatol",
        "Am J Gastroenterol": "Am J Gastroenterol",
        "Clin Gastroenterol Hepatol": "CGH",
        "Aliment Pharmacol Ther": "Aliment Pharmacol Ther",
        "Endoscopy": "Endoscopy",
        "Gastrointest Endosc": "GIE",
    }
    return mapping.get(journal_iso, "Other")


def domain_to_category(domain: str) -> List[str]:
    """領域名をNotionのCategory selectにマッピング"""
    mapping = {
        "肝臓": ["肝臓"],
        "胆膵": ["膵胆道"],
        "消化管悪性腫瘍": ["消化管", "腫瘍"],
        "内視鏡": ["内視鏡"],
        "感染症": ["感染症"],
    }
    return mapping.get(domain, ["Other"])
