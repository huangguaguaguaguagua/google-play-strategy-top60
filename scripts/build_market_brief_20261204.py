#!/usr/bin/env python3
"""Build the 2026-12-04 market brief, archive report and local icon bundles."""

from datetime import datetime
import json
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
DATE, STAMP, PREV, BASELINE = "2026-12-04", "20261204", "20261203", "2026-09-05"


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def save(path, value, compact=False):
    (ROOT / path).write_text(json.dumps(value, ensure_ascii=False, indent=None if compact else 2,
                                      separators=(",", ":") if compact else None) + "\n", encoding="utf-8")


datasets = {
    "googlePlay": {"now": load(f"data/games-{STAMP}.json"), "prior": load(f"data/games-{PREV}.json"), "id": "packageName", "label": "Google Play · Android"},
    "ios": {"now": load(f"data/ios-games-{STAMP}.json"), "prior": load(f"data/ios-games-{PREV}.json"), "id": "appId", "label": "App Store · iPhone/iOS"},
}


def find(store, product_id, current=True):
    key = datasets[store]["id"]
    return next(row for row in datasets[store]["now" if current else "prior"] if str(row[key]) == str(product_id))


def card(store, product_id, kind, analysis):
    current = kind != "exit"
    item = find(store, product_id, current)
    prior = None if not current else next((row for row in datasets[store]["prior"] if str(row[datasets[store]["id"]]) == str(product_id)), None)
    amount = str(item.get("dailyChange", "+0"))[1:]
    labels = {"entry": f"进入/回榜 #{item['rank']}", "exit": f"从 #{item['rank']} 掉榜",
              "up": f"上升 {amount} 位至 #{item['rank']}", "down": f"下降 {amount} 位至 #{item['rank']}"}
    return {"store": store, "productId": str(product_id), "gameName": item["gameName"],
            "currentRank": item["rank"] if current else None,
            "previousRank": item["rank"] if not current else (prior["rank"] if prior else None),
            "changeType": kind, "changeLabel": labels[kind], "analysis": analysis,
            "iconKey": f"{store}:{product_id}", "assetRank": item["assetRank"]}


google_products = [
    card("googlePlay", "com.mrtgd2us.google", "entry", "Duck Survival进入#57，处于榜尾风险区；缺少可确认的单一活动或版本节点，先记待验证信号。"),
    card("googlePlay", "com.plarium.vikings", "entry", "Vikings: War of Clans回榜#58，成熟4X产品仍在榜尾轮换，连续留榜是下一验证条件。"),
    card("googlePlay", "com.wireless.defenseland", "entry", "Raid Rush回榜#59；塔防产品位于倒数第二，不能据一次回榜外推品类趋势。"),
    card("googlePlay", "com.QuestLab.DraftWar", "entry", "Draft Showdown回榜#60，Season 4窗口仍在，但已触及榜尾，活动承接需后续快照验证。"),
    card("googlePlay", "com.farlightgames.samo.gp", "exit", "Call of Dragons从#55掉榜，昨日已在后六名，属于已显现的榜尾风险兑现。"),
    card("googlePlay", "com.tap4fun.kissofwar.googleplay", "exit", "Kiss of War从#56掉榜，昨日回榜未形成连续承接。"),
    card("googlePlay", "com.lavalabs.autodrill", "exit", "Auto Drill: Galaxy从#57掉榜，近90天新品的首发验证出现中断，不推演后续。"),
    card("googlePlay", "com.riotgames.league.wildrift", "exit", "Wild Rift从#60掉榜；其为MOBA交叉分类，不写成核心SLG市场变化。"),
    card("googlePlay", "aliens.zombies.invasion", "up", "Aliens vs Zombies上升5位至#54，仍在后七名，先按榜尾回补观察。"),
    card("googlePlay", "com.funplus.kingofavalon", "up", "King of Avalon上升4位至#36，成熟4X产品改善幅度有限，未发现可确认的重大转折。"),
    card("googlePlay", "com.sivona.stormshot.e", "down", "Stormshot下降6位至#50，进入后11名；单日回落不足以定义长期衰退。"),
    card("googlePlay", "com.wb.goog.got.conquest", "down", "Game of Thrones: Conquest下降14位至#46，iOS也降8位至#43；双端同向回落是短期信号，仍需排除活动回吐。"),
]

ios_products = [
    card("ios", "6450099588", "entry", "BrownDust2首次进入#22；12月3日3.5周年、圣诞角色包与1200+抽奖励同窗，记作周年活动峰值待验证，不断言长期趋势。"),
    card("ios", "1529067679", "entry", "Warpath回榜#55，成熟战争策略产品处于后六名，榜尾风险较高。"),
    card("ios", "1480616990", "entry", "Wild Rift回榜#56，而Google同日掉榜；MOBA交叉分类的跨端方向相反，不能串榜解释。"),
    card("ios", "6476261995", "entry", "Age of Empires Mobile回榜#58，仍在榜尾；Google当前未在榜，跨端承接继续分化。"),
    card("ios", "1181774280", "exit", "Fire Emblem Heroes从#56掉榜，昨日位于后五名，属于榜尾轮换。"),
    card("ios", "6743368869", "exit", "Draft Showdown从#57掉榜，而Google回榜#60；Season 4未形成iOS连续承接。"),
    card("ios", "850057092", "exit", "The Battle Cats从#58掉榜，PAC-MAN联动期此前的改善未转为连续留榜。"),
    card("ios", "6450953550", "exit", "Top Heroes从#60掉榜，昨日已触及榜尾；Google仍在#27，跨端差距扩大。"),
    card("ios", "6751086804", "up", "Dragon Traveler上升24位至#23，幅度最大但没有可确认的单一运营节点，先记待验证信号。"),
    card("ios", "1480616748", "up", "TFT上升12位至#40；其为自走棋交叉分类，单日上升不代表4X市场变化。"),
    card("ios", "6738469826", "down", "Lands of Jail下降11位至#53，进入后八名风险区；下一有效快照将检验是否继续下探。"),
    card("ios", "852912420", "down", "Summoners War下降10位至#42，成熟RPG策略产品单日回落，未发现可确认的重大转折。"),
]


def assets(store):
    manifest = load("assets/manifest.json" if store == "googlePlay" else "assets/ios-manifest.json")
    result = {}
    for filename in manifest["files"]:
        result.update(load("assets/" + filename))
    return result


asset_maps = {"googlePlay": assets("googlePlay"), "ios": assets("ios")}
cards = google_products + ios_products
for start in range(0, len(cards), 5):
    bundle = {}
    for item in cards[start:start + 5]:
        value = asset_maps[item["store"]].get(f"{int(item['assetRank']):02d}_icon")
        if not str(value).startswith("data:image/"):
            raise RuntimeError(f"Missing local icon for {item['gameName']}")
        bundle[item["iconKey"]] = value
    save(f"assets/market-icons-{STAMP}-{start // 5 + 1:02d}.json", bundle, compact=True)


news = [
    {"category":"RPG策略 / 周年活动","date":"2026-12-03","title":"BrownDust2上线3.5周年圣诞更新","summary":"官方周年页列出Operation Christmas角色包、领地防御、季节活动与八周1200+抽奖励。","impact":"产品今日iOS首次进入#22；活动与进榜同窗，但是否持续需后续快照验证。","source":"BrownDust2官方","url":"https://www.browndust2.com/3-5-anniversary/en/"},
    {"category":"新品 / 平衡更新","date":"2026-12-02","title":"Pokémon Champions发布1.3.0平衡更新","summary":"Pokémon官方说明维护调整招式、特性与对战平衡。","impact":"产品今日iOS下降5位至#35，仍属近90天新品，只能列为首发验证信号。","source":"Pokémon官方","url":"https://www.pokemon.com/uk/news/pokemon-champions-balance-patch-update-december-2026"},
    {"category":"卡牌 / 长线运营","date":"2026-12-01","title":"Hearthstone 37.2与Battlegrounds Season 15上线","summary":"Blizzard官方列出新关键词、英雄、卡牌与限时2v2 Tavern Brawl。","impact":"产品今日iOS从#21降至#28附近的卡牌竞争区，版本同窗未形成单向上涨。","source":"Blizzard官方","url":"https://hearthstone.blizzard.com/en-us/news/24316976/an-early-look-at-patch-372-battlegrounds-season-15-2v2-tavern-brawl-and-more"},
    {"category":"卡牌策略 / 新赛季","date":"2026-11-30","title":"MARVEL SNAP开启Doomsday: Unleashed","summary":"官方赛季资料列出12月新卡、地点、Grand Arena与Winterverse安排。","impact":"产品今日仍在双端榜内，但单日位移分化，不能直接断言赛季驱动。","source":"MARVEL SNAP官方","url":"https://marvelsnap.com/new-season-doomsday-unleashed/"},
    {"category":"全球收入 / 官方月榜","date":"2026-12-01","title":"Sensor Tower 11月全球收入榜仍为最新一期","summary":"官方博客今日检查未见更新月份；Last War全球总榜#7、Whiteout #8仍为核心策略子集。","impact":"继续保留11月真实统计期，不因日榜更新而改写月榜。","source":"Sensor Tower官方","url":"https://develop.sensortower.com/blog/top-10-worldwide-mobile-games-by-revenue-and-downloads-in-november-2026"},
    {"category":"城建生存 / 活动退潮","date":"2026-12-04","title":"Kingshot节日活动结束后仍居双端榜首","summary":"美国区活动卡此前显示Harvest Feast覆盖至12月3日；今日产品仍为双端#1。","impact":"首个活动后快照仍稳定，但至少再观察一个有效快照才增强存量盘判断。","source":"Apple App Store","url":"https://apps.apple.com/us/app/id6739554056"},
    {"category":"城建生存 / 活动退潮","date":"2026-12-04","title":"Whiteout Survival继续保持双端第二","summary":"Harvests and Feasts窗口结束后的首个快照中，产品仍为双端#2。","impact":"高位稳定提示长线盘支撑，但不能据单日排除节日余波。","source":"Apple App Store","url":"https://apps.apple.com/us/app/id6443575749"},
    {"category":"卡牌策略 / 新赛季承接","date":"2026-12-04","title":"Draft Showdown跨端一进一出","summary":"Season 4窗口中，产品Google回榜#60、iOS从#57掉榜。","impact":"跨端方向相反且均在榜尾，暂不支持持续商业化改善判断。","source":"Apple App Store","url":"https://apps.apple.com/us/app/id6743368869"},
    {"category":"长线4X / 双端回落","date":"2026-11-17","title":"Game of Thrones: Conquest双端同步下跌","summary":"官方11月版本与War for the Throne活动可核验；今日Google降14位、iOS降8位。","impact":"可能是活动回吐，但没有收入归因证据，只记双端短期回落。","source":"Game of Thrones: Conquest官方","url":"https://www.gotconquest.com/news/2026/11/17/release-notes-2026_11/"},
    {"category":"IP新品 / 首发承接","date":"2026-11-12","title":"Transformers: Eternal War继续首发验证","summary":"产品已在iOS与Android全球上线，商店资料持续展示限时角色与付费活动。","impact":"今日iOS仍在榜内，作为近90天新品继续观察两个有效快照。","source":"Apple App Store","url":"https://apps.apple.com/us/app/id6772922295"},
]
for index, item in enumerate(news, 1):
    item["rank"] = index

closing = [
    {"type":"判断","title":"两端均四进四出，但进入层级明显不同","detail":"Google四款进入均位于#57—#60；iOS的BrownDust2直接进入#22，其余三款在#55以后。iOS既有周年峰值，也有榜尾轮换。"},
    {"type":"判断","title":"头部稳定与中后段波动并存","detail":"Kingshot、Whiteout Survival继续占据双端前二；Google最大下跌14位，iOS最大上涨24位，波动集中在中后段。"},
    {"type":"判断","title":"缺失精确90天基准时严格保留不确定性","detail":"2026-09-05无同口径完整快照；两端近90天新品仍按各自商店releaseDate识别，其余旧产品内部pending、页面按常规展示，不伪造飙升。"},
    {"type":"关注","title":"未来2个有效快照：核验BrownDust2周年峰值","detail":"若iOS持续守住前30，活动承接信号增强；若快速回落，则更接近周年更新脉冲。"},
    {"type":"关注","title":"下一有效快照：检查八款榜尾进入产品","detail":"Google四款进入及iOS的Warpath、Wild Rift、Age of Empires Mobile均在#55以后，需逐款确认连续留榜。"},
    {"type":"关注","title":"未来2个工作日：复核节日活动退潮","detail":"Kingshot与Whiteout Survival若继续稳定双端前二，长线存量盘支撑判断将进一步增强。"},
]

google_history = load(f"data/history/google-play/{DATE}.json")
ios_history = load(f"data/history/ios/{DATE}.json")
revenue = load("data/sensortower-global-strategy-revenue-latest.json")
ios_source_date = datetime.fromisoformat(ios_history["sourceUpdated"].replace("Z", "+00:00")).astimezone(ZoneInfo("Asia/Shanghai"))


def anchors(rows):
    return " · ".join(f"#{rank} {rows[rank - 1]['gameName']}" for rank in (1, 25, 60))


def count_status(store, status):
    return sum(row["comparison90d"]["status"] == status for row in datasets[store]["now"])


brief = {
    "date": DATE, "timezone": "Asia/Shanghai", "title": "BrownDust2周年进入iOS前25，双端各四进四出",
    "summary": "较12月3日前一有效快照，Google Play 4进4出，进入产品全部位于#57—#60，Game of Thrones: Conquest下降14位；iOS 4进4出，BrownDust2借3.5周年节点首次进入#22，Dragon Traveler上升24位。2026-09-05精确90天基准缺失，Google有1款、iOS有2款按本商店releaseDate识别的近90天新品，其余旧产品内部pending并按常规展示。",
    "newsMethod": "编辑热度：按时效、厂商/IP体量、双榜关联度与品类影响综合排序；不是第三方阅读量或舆情指数。",
    "iconBundle": f"assets/market-icons-{STAMP}-01.json",
    "iconOverrideBundles": [f"assets/market-icons-{STAMP}-{i:02d}.json" for i in range(2, (len(cards) + 4) // 5 + 1)],
    "rankingSources": {"googlePlay": f"data/games-{STAMP}.json", "ios": f"data/ios-games-{STAMP}.json"},
    "previousRankingSources": {"googlePlay": f"data/games-{PREV}.json", "ios": f"data/ios-games-{PREV}.json"},
    "rankingDynamics": {
        "googlePlay": {"label": datasets["googlePlay"]["label"], "sourceTime": f"北京时间 {google_history['sourceCapturedAt']} 直连抓取", "anchors": "榜单锚点：" + anchors(datasets["googlePlay"]["now"]), "products": google_products},
        "ios": {"label": datasets["ios"]["label"], "sourceTime": f"Apple RSS 北京时间 {ios_source_date:%Y-%m-%d %H:%M:%S}（源更新：{ios_history['sourceUpdated']}）", "anchors": "榜单锚点：" + anchors(datasets["ios"]["now"]), "products": ios_products},
    },
    "marketNews": news, "closing": closing, "globalStrategyRevenue": revenue,
    "status": {
        "googlePlay": {"top60": 60, "newRelease90d": count_status("googlePlay", "new"), "surge90d": 0, "pending90d": count_status("googlePlay", "pending"), "baselineAvailable": False, "baselineDate": BASELINE},
        "ios": {"top60": 60, "newRelease90d": count_status("ios", "new"), "surge90d": 0, "pending90d": count_status("ios", "pending"), "baselineAvailable": False, "baselineDate": BASELINE},
    },
    "sources": [
        {"label":"Google Play美国区策略畅销榜直连", "url":google_history["sourceUrl"], "capturedAt":google_history["sourceCapturedAt"]},
        {"label":"Apple官方美国区iPhone策略畅销RSS", "url":ios_history["sourceUrl"], "updated":ios_history["sourceUpdated"], "sourceDateBeijing":ios_history["dataDate"]},
        {"label":"Sensor Tower全球收入榜中的策略产品", "url":revenue["sourceUrl"], "period":revenue["period"], "estimateAsOf":revenue["estimateAsOf"]},
    ],
    "downloads": {"markdown": f"reports/{DATE}.md", "json": f"data/market-brief-{STAMP}.json"},
}


def markdown(value):
    lines = [f"# {DATE} 美国区策略手游双端市场日报", "", f"**{value['title']}**", "", value["summary"], "", "## 数据源与口径", "",
             f"- Google Play：`{google_history['sourceCapturedAt']}`（北京时间直连抓取）",
             f"- Apple App Store：RSS `updated={ios_history['sourceUpdated']}`，对应北京时间榜单日期 `{ios_history['dataDate']}`",
             f"- Google锚点：{value['rankingDynamics']['googlePlay']['anchors']}", f"- iOS锚点：{value['rankingDynamics']['ios']['anchors']}",
             "- 对比基准：各自上一份最终有效快照为2026-12-03。",
             f"- 近90天：精确基准日{BASELINE}无同口径完整TOP60；按各商店releaseDate先识别新品，旧产品内部pending并在页面按常规展示。", "", "## 1. 双榜当日异动产品", ""]
    for store in ("googlePlay", "ios"):
        section = value["rankingDynamics"][store]
        lines += [f"### {section['label']}", "", section["sourceTime"] + "。", ""]
        for item in section["products"]:
            lines += [f"#### {item['gameName']}｜{item['changeLabel']}", "", item["analysis"], ""]
    lines += ["## 2. 策略手游市场热点", "", value["newsMethod"], ""]
    for item in news:
        lines += [f"### {item['rank']}. [{item['title']}]({item['url']})", "", f"- 类别：{item['category']}｜发布日期：{item['date']}｜来源：{item['source']}", f"- 事实摘要：{item['summary']}", f"- 市场含义：{item['impact']}", ""]
    lines += ["## 3. 综合判断与后续关注", ""]
    for item in closing:
        lines += [f"### {item['type']}｜{item['title']}", "", item["detail"], ""]
    lines += ["## 4. Sensor Tower 全球收入榜中的策略产品", "", f"- 数据期：{revenue['periodLabel']}｜{revenue['strategyMatches']}款核心策略产品", ""]
    for item in revenue["rankings"]:
        lines += [f"- 全球总榜 #{item['rank']}｜{item['gameName']}｜{item['publisher']}｜{item['movementLabel']}｜{item['yoyRevenueLabel']}"]
    lines += ["", revenue["methodologyNote"], "", "## 下载与来源", "", f"- JSON：`{value['downloads']['json']}`", f"- Markdown：`{value['downloads']['markdown']}`", ""]
    return "\n".join(lines)


save(f"data/market-brief-{STAMP}.json", brief)
(ROOT / f"reports/{DATE}.md").write_text(markdown(brief), encoding="utf-8")
manifest = load("reports/manifest.json")
entry = {"date": DATE, "title": brief["title"], "summary": brief["summary"], "markdown": brief["downloads"]["markdown"], "json": brief["downloads"]["json"]}
manifest["updated"] = DATE
manifest["reports"] = sorted([entry] + [item for item in manifest["reports"] if item["date"] != DATE], key=lambda item: item["date"], reverse=True)
save("reports/manifest.json", manifest)
print(f"Wrote {len(cards)} product cards, {len(news)} news items and {(len(cards) + 4) // 5} icon bundles")
