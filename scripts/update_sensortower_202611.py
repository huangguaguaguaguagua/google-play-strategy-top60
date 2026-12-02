#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def load(path):
    return json.loads((ROOT / path).read_text())

def save(path, value):
    (ROOT / path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")

def find_asset(store, rank, suffix="icon"):
    manifest = load("assets/ios-manifest.json" if store == "ios" else "assets/manifest.json")
    for name in reversed(manifest["files"]):
        data = load("assets/" + name)
        key = f"{rank:02d}_{suffix}"
        if key in data:
            return data[key]
    raise KeyError((store, rank, suffix))

google = load("data/games-20261202.json")
by_name = {row["gameName"]: row for row in google}
icons = {
    "last-war-survival": find_asset("google", by_name["Last War:Survival Game"]["assetRank"]),
    "whiteout-survival": find_asset("google", by_name["Whiteout Survival"]["assetRank"]),
}
save("assets/sensortower-strategy-icons-202611.json", icons)

source = "https://develop.sensortower.com/blog/top-10-worldwide-mobile-games-by-revenue-and-downloads-in-november-2026"
previous = "https://develop.sensortower.com/blog/top-10-worldwide-mobile-games-by-revenue-and-downloads-in-october-2026"
top10_names = [
    (1, "ROBLOX", "Roblox"),
    (2, "Gossip Harbor", "Microfun"),
    (3, "MONOPOLY GO!", "Scopely"),
    (4, "Royal Match", "Dream Games"),
    (5, "Honor of Kings", "Tencent"),
    (6, "Candy Crush Saga", "King"),
    (7, "Last War: Survival", "FirstFun / FUNFLY PTE. LTD."),
    (8, "Whiteout Survival", "Century Games"),
    (9, "Pokémon GO", "Niantic / Scopely"),
    (10, "Royal Kingdom", "Dream Games"),
]
prev = {"ROBLOX": 1, "Gossip Harbor": 3, "MONOPOLY GO!": 7, "Royal Match": 4,
        "Honor of Kings": 2, "Candy Crush Saga": 6, "Whiteout Survival": 5}
def move(rank, name):
    old = prev.get(name)
    if old is None: return None, "new", "上月未进全球TOP10"
    delta = old-rank
    if delta > 0: return old, "up", f"较上月上升{delta}位"
    if delta < 0: return old, "down", f"较上月下降{-delta}位"
    return old, "flat", "较上月持平"

market = {
    "globalConsumerSpendingUsd": 6260000000,
    "monthOverMonthPercent": 1.7,
    "previousYearSameMonthConsumerSpendingUsd": None,
    "yearOverYearPercentApprox": None,
    "yearOverYearCalculationNote": "未取得同口径的Sensor Tower 2025年11月官方四舍五入市场总额，因此不计算全市场同比约值。",
    "marketShares": [{"market":"美国","percent":28.8},{"market":"中国","qualifier":"仅iOS","percent":14.7},{"market":"日本","percent":12.5}],
}
raw_rankings = []
for rank, name, publisher in top10_names:
    old, movement, label = move(rank, name)
    raw_rankings.append({"rank":rank,"gameName":name,"publisher":publisher,"previousPeriodRank":old,"movement":movement,"movementLabel":label})

raw = {
    "schemaVersion":1,"reportId":"sensortower-worldwide-mobile-games-revenue-2026-11",
    "title":"Sensor Tower 全球手游月收入 TOP10（来源审计）","period":"2026-11","periodLabel":"2026年11月",
    "publicationLabel":"2026年12月","estimateAsOf":"2026-12-01","checkedAt":"2026-12-02",
    "source":"Sensor Tower","sourceUrl":source,"sourceEvidence":"Sensor Tower官方完整图表‘Worldwide Top 10 Mobile Games by Revenue (November 2026)’",
    "scope":{"region":"全球","stores":"Apple App Store + Google Play","metric":"Sensor Tower估算的移动游戏消费者支出排名","exclusions":"不含第三方Android商店","individualRevenueAmountsPublished":False},
    "marketSummary":market,"rankings":raw_rankings,
    "methodologyNote":"完整TOP10仅用于来源审计；公开模块与日报只展示其中符合核心策略定义的产品。"
}
save("data/sensortower-global-revenue-top10-202611.json", raw)

definition = "核心循环属于SLG、4X、城建生存、塔防或战术经营；不因商店多标签而纳入MOBA、体育、消除、派对、射击或RPG产品"
rankings = [
    {"rank":7,"gameName":"Last War: Survival","publisher":"FirstFun / FUNFLY PTE. LTD.","strategyGenre":"丧尸生存SLG / 4X","iconKey":"last-war-survival","previousPeriodRank":None,"rankChange":None,"movement":"new","movementLabel":"重返全球TOP10","yoyRevenuePercent":None,"yoyRevenueLabel":"单品同比未公开"},
    {"rank":8,"gameName":"Whiteout Survival","publisher":"Century Games","strategyGenre":"4X生存策略","iconKey":"whiteout-survival","previousPeriodRank":5,"rankChange":-3,"movement":"down","movementLabel":"较上月下降3位","yoyRevenuePercent":None,"yoyRevenueLabel":"单品同比未公开"},
]
report = {
    "schemaVersion":2,"reportId":"sensortower-worldwide-mobile-games-revenue-strategy-subset-2026-11","title":"Sensor Tower 全球收入榜 · 策略产品",
    "period":"2026-11","periodLabel":"2026年11月","previousPeriod":"2026-10","publicationLabel":"2026年12月","estimateAsOf":"2026-12-01","checkedAt":"2026-12-02",
    "source":"Sensor Tower","sourceUrl":source,"previousPeriodSourceUrl":previous,"yearOverYearSourceUrl":None,
    "sourceEvidence":"Sensor Tower官方2026年11月完整全球手游收入TOP10图表及2026年10月官方榜图",
    "sourceTop10Archive":"data/sensortower-global-revenue-top10-202611.json","iconBundle":"assets/sensortower-strategy-icons-202611.json","downloadPath":"data/sensortower-global-strategy-revenue-202611.json",
    "updatePolicy":"每个工作日仅检查Sensor Tower是否发布新一期官方全球收入月榜；发布后筛选其中核心策略产品并更新一次，未发布时不改月份或数值。",
    "strategyDefinition":definition,"sourceTop10Size":10,"strategyMatches":2,
    "scope":{"region":"全球","stores":"Apple App Store + Google Play","metric":"Sensor Tower估算的移动游戏消费者支出排名","displayPopulation":"Sensor Tower全球手游收入TOP10中的核心策略产品","strategyDefinition":definition,"sourceTop10Size":10,"strategyMatches":2,"isCompleteStrategyCategoryRanking":False,"exclusions":"不含第三方Android商店","individualRevenueAmountsPublished":False,"individualYoYPercentPublished":False},
    "marketSummary":market,"rankings":rankings,
    "officialHighlights":["Last War: Survival重返11月全球手游收入总榜第7；这是全球总榜名次状态，不代表收入环比或同比。","Whiteout Survival位列全球总榜第8，较10月第5下降3位；Kingshot从10月第9退出全球TOP10。","本期全球收入TOP10仅有2款符合核心策略口径，不能据此把它们重新编号为完整全球策略品类前两名。"],
    "methodologyNote":"页面只展示Sensor Tower官方全球收入TOP10中的核心策略产品，并保留其全球总榜名次。逐款箭头比较的是2026年10月至11月的榜位变化，不是收入同比；官方公开材料未披露单品收入同比，因此均显示‘单品同比未公开’。"
}
save("data/sensortower-global-strategy-revenue-202611.json", report)
save("data/sensortower-global-strategy-revenue-latest.json", report)
print("updated Sensor Tower 2026-11 strategy subset")
