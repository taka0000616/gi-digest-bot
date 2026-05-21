"""
GI Digest Bot - 設定
消化器領域(IBD除く)の論文を領域別にバランス取得する

カバー領域:
  肝臓 / 胆膵 / 消化管悪性腫瘍 / 内視鏡 / 感染症
配分: 各3件 × 5領域 = 15件/回
"""
import os

# ============================================================
# Notion設定
# ============================================================
NOTION_TOKEN = os.environ["NOTION_TOKEN"]
NOTION_DATABASE_ID = os.environ["NOTION_DATABASE_ID"]
# 統合論文DBのDatabase ID: a65693b6-4d0d-4050-8713-8300ee4a7fba
NOTION_VERSION = "2022-06-28"

# ============================================================
# Claude API設定
# ============================================================
ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
CLAUDE_MODEL = "claude-sonnet-4-5"
CLAUDE_MAX_TOKENS = 2000

# ============================================================
# PubMed設定
# ============================================================
PUBMED_EMAIL = os.environ.get("PUBMED_EMAIL", "your-email@example.com")
PUBMED_API_KEY = os.environ.get("PUBMED_API_KEY", "")

PUBMED_RELDATE_DAYS = 730  # 過去2年以内

# 各検索クエリで共通の品質フィルタ
# 信頼度の高い研究デザインに限定、Case Report/Letter/Editorial除外
COMMON_FILTERS = """AND (
  Randomized Controlled Trial[ptyp]
  OR Meta-Analysis[ptyp]
  OR Systematic Review[ptyp]
  OR Multicenter Study[ptyp]
  OR Clinical Trial, Phase III[ptyp]
  OR Clinical Trial, Phase II[ptyp]
  OR Clinical Trial[ptyp]
  OR Observational Study[ptyp]
  OR Comparative Study[ptyp]
  OR Validation Study[ptyp]
  OR Practice Guideline[ptyp]
  OR Guideline[ptyp]
)
AND English[lang]
NOT (Editorial[ptyp] OR Letter[ptyp] OR Comment[ptyp] OR News[ptyp] OR Case Reports[ptyp])
NOT (
  "inflammatory bowel disease"[MeSH] OR "ulcerative colitis"[MeSH] OR "Crohn disease"[MeSH]
  OR "IBD"[tiab] OR "ulcerative colitis"[tiab] OR "Crohn's disease"[tiab]
)"""
# 最後の NOT 句で IBD関連を除外(IBD専用botとの棲み分け)

# ============================================================
# 領域別の検索クエリ
# ============================================================
# 各領域でPubMed検索 → 各領域から上位3件 → 合計15件
DOMAIN_QUERIES = {
    "肝臓": f"""(
  "liver diseases"[MeSH] OR "hepatitis"[MeSH]
  OR "non-alcoholic fatty liver disease"[MeSH] OR "fatty liver"[MeSH]
  OR "NAFLD"[tiab] OR "MASLD"[tiab] OR "MASH"[tiab] OR "NASH"[tiab]
  OR "liver cirrhosis"[MeSH] OR "cirrhosis"[tiab]
  OR "hepatocellular carcinoma"[MeSH] OR "HCC"[tiab]
  OR "hepatitis B"[MeSH] OR "hepatitis C"[MeSH]
  OR "autoimmune hepatitis"[MeSH] OR "primary biliary cholangitis"[tiab]
  OR "portal hypertension"[MeSH] OR "varices"[tiab]
  OR "acute liver failure"[MeSH]
)
{COMMON_FILTERS}
NOT (
  "lenvatinib"[tiab] OR "sorafenib"[tiab] OR "regorafenib"[tiab] OR "cabozantinib"[tiab]
  OR "atezolizumab"[tiab] OR "bevacizumab"[tiab] OR "durvalumab"[tiab] OR "tremelimumab"[tiab]
  OR ("immune checkpoint"[tiab] AND "hepatocellular"[tiab])
  OR ("immunotherapy"[tiab] AND "HCC"[tiab])
)""",

    "胆膵": f"""(
  "pancreatic neoplasms"[MeSH] OR "pancreatic cancer"[tiab] OR "pancreatic adenocarcinoma"[tiab]
  OR "intraductal papillary mucinous neoplasm"[tiab] OR "IPMN"[tiab]
  OR "pancreatitis"[MeSH] OR "pancreatitis"[tiab]
  OR "biliary tract neoplasms"[MeSH] OR "cholangiocarcinoma"[tiab]
  OR "gallbladder neoplasms"[MeSH] OR "gallbladder cancer"[tiab]
  OR "biliary tract diseases"[MeSH] OR "choledocholithiasis"[tiab]
  OR ("ERCP"[tiab] OR "endoscopic retrograde cholangiopancreatography"[tiab])
  OR "EUS-FNA"[tiab] OR ("endoscopic ultrasound"[tiab] AND ("pancreatic"[tiab] OR "biliary"[tiab]))
  OR "pancreatic neuroendocrine"[tiab] OR "pNET"[tiab]
)
{COMMON_FILTERS}
NOT (
  "gemcitabine"[tiab] OR "nab-paclitaxel"[tiab] OR "FOLFIRINOX"[tiab]
  OR "S-1"[tiab] AND "pancreatic"[tiab]
  OR ("chemotherapy"[tiab] AND "pancreatic cancer"[tiab])
  OR ("chemotherapy"[tiab] AND "cholangiocarcinoma"[tiab])
)""",

    "消化管悪性腫瘍": f"""(
  (
    "stomach neoplasms"[MeSH] OR "gastric cancer"[tiab] OR "gastric adenocarcinoma"[tiab]
    OR "colorectal neoplasms"[MeSH] OR "colorectal cancer"[tiab] OR "colon cancer"[tiab] OR "rectal cancer"[tiab]
    OR "esophageal neoplasms"[MeSH] OR "esophageal cancer"[tiab] OR "esophageal adenocarcinoma"[tiab]
    OR "gastrointestinal stromal tumors"[MeSH] OR "GIST"[tiab]
    OR "Barrett esophagus"[MeSH] OR "early gastric cancer"[tiab]
  )
  AND (
    "diagnosis"[Subheading] OR "diagnostic imaging"[Subheading]
    OR "surgery"[Subheading] OR "pathology"[Subheading]
    OR "mortality"[Subheading] OR "epidemiology"[Subheading]
    OR "prevention and control"[Subheading]
    OR "endoscopic submucosal dissection"[tiab] OR "ESD"[tiab]
    OR "endoscopic mucosal resection"[tiab] OR "EMR"[tiab]
    OR "endoscopic resection"[tiab] OR "laparoscopic"[tiab] OR "robotic"[tiab]
    OR "lymph node dissection"[tiab] OR "lymphadenectomy"[tiab]
    OR "screening"[tiab] OR "surveillance"[tiab] OR "early detection"[tiab]
    OR "risk stratification"[tiab] OR "prognosis"[tiab] OR "prognostic"[tiab]
    OR "narrow band imaging"[tiab] OR "magnifying endoscopy"[tiab]
    OR "biomarker"[tiab] OR "histopathology"[tiab]
  )
)
{COMMON_FILTERS}
NOT (
  "drug therapy"[Subheading]
  OR "chemotherapy, adjuvant"[MeSH] OR "antineoplastic combined chemotherapy protocols"[MeSH]
  OR "FOLFOX"[tiab] OR "FOLFIRI"[tiab] OR "FOLFIRINOX"[tiab] OR "CAPOX"[tiab] OR "XELOX"[tiab]
  OR "trastuzumab"[tiab] OR "ramucirumab"[tiab] OR "bevacizumab"[tiab] OR "cetuximab"[tiab] OR "panitumumab"[tiab]
  OR "pembrolizumab"[tiab] OR "nivolumab"[tiab] OR "atezolizumab"[tiab] OR "durvalumab"[tiab]
  OR "immune checkpoint"[tiab] OR "checkpoint inhibitor"[tiab]
  OR "immunotherapy"[tiab] AND ("cancer"[tiab] OR "tumor"[tiab] OR "neoplasm"[tiab])
  OR "molecular targeted therapy"[MeSH]
  OR "5-FU"[tiab] OR "fluorouracil"[tiab] OR "oxaliplatin"[tiab] OR "irinotecan"[tiab] OR "capecitabine"[tiab]
)""",

    "内視鏡": f"""(
  ("endoscopic submucosal dissection"[tiab] OR "ESD"[tiab])
  OR ("endoscopic mucosal resection"[tiab] OR "EMR"[tiab])
  OR ("artificial intelligence"[tiab] AND ("endoscopy"[tiab] OR "colonoscopy"[tiab]))
  OR ("deep learning"[tiab] AND ("endoscopy"[tiab] OR "colonoscopy"[tiab]))
  OR "computer-aided detection"[tiab] OR "CADe"[tiab] OR "CADx"[tiab]
  OR "magnifying endoscopy"[tiab] OR "narrow band imaging"[tiab] OR "NBI"[tiab]
  OR "endoscopy"[MeSH] AND ("technique"[tiab] OR "novel"[tiab] OR "innovation"[tiab])
  OR "POEM"[tiab] OR "peroral endoscopic myotomy"[tiab]
  OR "endoscopic ultrasound"[MeSH]
  OR "capsule endoscopy"[MeSH]
)
{COMMON_FILTERS}""",

    "感染症": f"""(
  "Helicobacter pylori"[MeSH] OR "Helicobacter pylori"[tiab] OR "H pylori"[tiab]
  OR "Clostridium difficile"[MeSH] OR "Clostridioides difficile"[tiab] OR "C difficile"[tiab]
  OR "viral hepatitis"[tiab] AND ("treatment"[tiab] OR "antiviral"[tiab])
  OR "fecal microbiota transplantation"[MeSH] OR "FMT"[tiab]
  OR ("gastroenteritis"[MeSH] AND ("viral"[tiab] OR "bacterial"[tiab]))
  OR "gastrointestinal infections"[MeSH]
  OR "norovirus"[tiab] AND ("gastroenteritis"[tiab] OR "outbreak"[tiab])
  OR ("CMV"[tiab] AND ("colitis"[tiab] OR "gastrointestinal"[tiab]))
)
{COMMON_FILTERS}"""
}

# 各領域から取得する論文数
PAPERS_PER_DOMAIN = 2

# 1領域あたりPubMed esearchで取得する候補数(後でフィルタするため多めに)
PUBMED_FETCH_PER_DOMAIN = 50

# 1回の実行で処理する最大件数(全領域合計)
PAPERS_PER_RUN_MAX = PAPERS_PER_DOMAIN * len(DOMAIN_QUERIES)  # 2 × 5 = 10

# ============================================================
# ジャーナルホワイトリスト
# ============================================================
JOURNAL_WHITELIST = {
    # Top tier general
    "N Engl J Med": 96.0,
    "Lancet": 98.0,
    "JAMA": 63.0,
    "BMJ": 105.0,
    # Top basic/translational
    "Nature": 50.0,
    "Cell": 45.0,
    "Nat Med": 58.0,
    "Sci Transl Med": 17.0,
    # GI top tier
    "Gastroenterology": 29.0,
    "Gut": 24.0,
    "Lancet Gastroenterol Hepatol": 30.0,
    # 肝臓
    "Hepatology": 13.0,
    "J Hepatol": 26.0,
    "Liver Int": 6.0,
    "Am J Transplant": 8.0,
    # 膵
    "Pancreatology": 3.5,  # 低めだが胆膵領域では重要
    "Pancreas": 3.0,
    # GI specialty
    "Am J Gastroenterol": 9.0,
    "Clin Gastroenterol Hepatol": 11.0,
    "Aliment Pharmacol Ther": 6.0,
    "Dig Liver Dis": 4.5,
    "Dig Endosc": 5.0,
    "Dig Dis Sci": 3.0,
    # 内視鏡
    "Endoscopy": 11.0,
    "Gastrointest Endosc": 7.0,
    "Endosc Int Open": 3.5,
    # 悪性腫瘍
    "J Clin Oncol": 45.0,
    "Lancet Oncol": 51.0,
    "Ann Oncol": 50.0,
    "JAMA Oncol": 28.0,
    "Gastric Cancer": 8.0,
    "Ann Surg": 15.0,
    "Ann Surg Oncol": 4.0,
    # 感染症
    "Clin Infect Dis": 9.0,
    "Lancet Infect Dis": 36.0,
    "J Infect Dis": 6.0,
    # その他
    "Hepatol Int": 7.0,
    "World J Gastroenterol": 4.0,
}

# 胆膵領域はIFが低めのジャーナル(Pancreatology等)も重要なので閾値を下げる
MIN_IF_THRESHOLD = 3.0

# Importance判定にAIを使うか
USE_AI_IMPORTANCE_JUDGMENT = True
SKIP_LOW_IMPORTANCE = False
