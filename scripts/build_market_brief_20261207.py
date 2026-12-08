#!/usr/bin/env python3
"""Build the 2026-12-07 market brief, archive report and local icon bundles."""

from datetime import datetime
import json
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
DATE, STAMP, PREV, BASELINE = "2026-12-07", "20261207", "20261204", "2026-09-08"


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
    card("googlePlay", "com.riotgames.league.wildrift", "entry", "Wild Rift回榜#54，距上次掉榜仅一个有效快照；其为MOBA交叉分类，只按榜尾轮换观察。"),
    card("googlePlay", "com.doradogames.conflictnations.worldwar3", "entry", "Supremacy: World War 3回榜#57，未发现可确认的单一活动节点，先记榜尾待验证信号。"),
    card("googlePlay", "com.lavalabs.autodrill", "entry", "Auto Drill: Galaxy回榜#59；仍属近90天新品，处于首发验证与高掉榜风险并存阶段。"),
    card("googlePlay", "com.bw.ud.googleplay", "exit", "Sea War从#51掉榜，前一快照已位于后十名附近，属于榜尾风险兑现。"),
    card("googlePlay", "com.Sunborn.SnqxExilium.Glo", "exit", "GIRLS' FRONTLINE 2从#56掉榜，前一快照处于后五名，单次退出不外推生命周期。"),
    card("googlePlay", "com.QuestLab.DraftWar", "exit", "Draft Showdown从#60掉榜，Season 4窗口中的Google回榜只维持一个有效快照。"),
    card("googlePlay", "com.plarium.vikings", "up", "Vikings上升14位至#44，脱离榜尾但仍在后20名；未发现可确认的重大转折。"),
    card("googlePlay", "com.sivona.stormshot.e", "up", "Stormshot上升7位至#43，收复上期跌幅的一部分，先按短期回补处理。"),
    card("googlePlay", "com.fiveminlab.overgeared.hero.backpack.merge", "down", "Overgeared Hero下降10位至#51，进入后十名风险区；仍需下个有效快照确认承接。"),
    card("googlePlay", "com.greenmushroom.boomblitz.gp", "down", "Top Heroes下降8位至#35，而iOS已掉榜；跨端承接继续分化。"),
]

ios_products = [
    card("ios", "1554247785", "entry", "Yu-Gi-Oh! Master Duel回榜#21；12月4日Chaotic Horizon卡包上线与回榜同窗，但持续性仍待验证。"),
    card("ios", "850057092", "entry", "The Battle Cats回榜#34，PAC-MAN联动持续至12月11日，活动承接信号增强但不能确认单一因果。"),
    card("ios", "1181774280", "entry", "Fire Emblem Heroes回榜#55，距掉榜仅一个有效快照，仍属榜尾轮换。"),
    card("ios", "1241932094", "entry", "Last Day on Earth回榜#58，当前Operation Purge活动可作背景，但榜位处于高风险区。"),
    card("ios", "6743368869", "entry", "Draft Showdown回榜#60，Season 4窗口仍在但已触及榜尾；Google同日掉榜。"),
    card("ios", "6741503079", "exit", "Pokémon Champions从#35掉榜；近90天新品在平衡更新后未形成连续留榜，仍处首发验证。"),
    card("ios", "1480616748", "exit", "TFT从#40掉榜；其为自走棋交叉分类，不写成核心4X市场收缩。"),
    card("ios", "1035712810", "exit", "Game of Thrones: Conquest从#43掉榜，Google仍在#46，双端均处中后段压力区。"),
    card("ios", "6760406772", "exit", "Last Shelter: War Z从#48掉榜，上次回榜未形成连续承接。"),
    card("ios", "1529067679", "exit", "Warpath从#55掉榜，前一快照的榜尾回归未能延续。"),
    card("ios", "6476261995", "up", "Age of Empires Mobile上升16位至#42，脱离榜尾但仍在后20名；暂按短期回补。"),
    card("ios", "1496227521", "up", "MTG Arena上升13位至#24，12月赛季与Star Trek轮抽仍在进行，榜位改善需连续快照确认。"),
    card("ios", "6450099588", "down", "BrownDust2从#22降至#53，3.5周年首日峰值快速回吐；更接近活动脉冲，但仍需下一快照验证。"),
    card("ios", "625257520", "down", "Hearthstone从#28降至#56，37.2与Battlegrounds Season 15上线后的榜位未持续，进入榜尾风险区。"),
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
    {"category":"卡牌策略 / 新卡包","date":"2026-12-04","title":"Yu-Gi-Oh! Master Duel上线Chaotic Horizon","summary":"官方Steam公告列出Chaotic Horizon卡包与同期内容更新。","impact":"产品iOS回榜#21与内容上线同窗，但单个快照只能视为待验证的活动承接信号。","source":"Yu-Gi-Oh! Master Duel官方","url":"https://store.steampowered.com/news/app/1449850/view/701034303005395544"},
    {"category":"IP联动 / 长线运营","date":"2026-12-01","title":"The Battle Cats开展PAC-MAN联动","summary":"Google Play活动页显示PAC-MAN联动持续至12月11日。","impact":"产品iOS回榜#34，联动提供可核验背景；是否形成持续榜位抬升仍需连续快照。","source":"Google Play","url":"https://play.google.com/store/apps/details?id=jp.co.ponos.battlecatsen"},
    {"category":"RPG策略 / 周年活动","date":"2026-12-03","title":"BrownDust2上线3.5周年圣诞更新","summary":"官方周年页列出Operation Christmas角色包、领地防御、季节活动与八周奖励。","impact":"产品从iOS #22降至#53，周年首日峰值快速回吐，更接近活动脉冲但仍待复核。","source":"BrownDust2官方","url":"https://www.browndust2.com/3-5-anniversary/en/"},
    {"category":"卡牌策略 / 新赛季","date":"2026-12-01","title":"MTG Arena进入12月排位赛季","summary":"官方赛季页列出12月排位与赛季奖励，产品同期仍有主题轮抽内容。","impact":"产品iOS上升13位至#24；版本同窗可作背景，不能据单日断言长期趋势。","source":"Magic官方","url":"https://magic.wizards.com/en/news/mtg-arena/ranked-season-details"},
    {"category":"4X / 版本活动","date":"2026-11-19","title":"Age of Empires Mobile开放Chaos Rift","summary":"官方站点发布Chaos Rift玩法与活动说明。","impact":"产品iOS上升16位至#42，脱离榜尾；当前只记短期回补，等待下一快照。","source":"Age of Empires Mobile官方","url":"https://www.ageofempiresmobile.com/"},
    {"category":"全球收入 / 官方月榜","date":"2026-12-01","title":"Sensor Tower 11月全球收入榜仍为最新一期","summary":"官方博客本次检查未见更新月份；Last War全球总榜#7、Whiteout #8仍为核心策略子集。","impact":"继续保留11月真实统计期，不因日榜更新而改写月榜。","source":"Sensor Tower官方","url":"https://develop.sensortower.com/blog/top-10-worldwide-mobile-games-by-revenue-and-downloads-in-november-2026"},
    {"category":"生存经营 / 版本活动","date":"2026-12-04","title":"Last Day on Earth推进Operation Purge","summary":"商店更新资料展示Operation Purge及同期生存内容。","impact":"产品iOS回榜#58但仍在高风险区；活动只作为背景，不直接归因回榜。","source":"Google Play","url":"https://play.google.com/store/apps/details?id=zombie.survival.craft.z"},
    {"category":"新品 / 平衡更新","date":"2026-12-02","title":"Pokémon Champions发布1.3.0平衡更新","summary":"Pokémon官方说明维护调整招式、特性与对战平衡。","impact":"产品从iOS #35掉榜，近90天新品仍处首发验证，单次退出不外推生命周期。","source":"Pokémon官方","url":"https://www.pokemon.com/uk/news/pokemon-champions-balance-patch-update-december-2026"},
    {"category":"卡牌 / 长线运营","date":"2026-12-01","title":"Hearthstone 37.2与Battlegrounds Season 15上线","summary":"Blizzard官方列出新关键词、英雄、卡牌与限时2v2 Tavern Brawl。","impact":"产品iOS下降28位至#56，版本上线后未连续守位，进入榜尾风险区。","source":"Blizzard官方","url":"https://hearthstone.blizzard.com/en-us/news/24316976/an-early-look-at-patch-372-battlegrounds-season-15-2v2-tavern-brawl-and-more"},
    {"category":"卡牌策略 / 新赛季","date":"2026-11-30","title":"MARVEL SNAP开启Doomsday: Unleashed","summary":"官方赛季资料列出12月新卡、地点、Grand Arena与Winterverse安排。","impact":"产品继续双端在榜，但当前位移未形成一致方向，不能直接断言赛季驱动。","source":"MARVEL SNAP官方","url":"https://marvelsnap.com/new-season-doomsday-unleashed/"},
]
for index, item in enumerate(news, 1):
    item["rank"] = index

closing = [
    {"type":"判断","title":"iOS中后段波动显著高于Google Play","detail":"Google 3进3出，主要位移为+14/-10；iOS 5进5出，并出现BrownDust2 -31、Hearthstone -28等大幅回落。单日波动只作为待验证信号。"},
    {"type":"判断","title":"双端头部出现分化","detail":"Google仍由Kingshot居#1；iOS由Whiteout Survival升至#1。两款城建生存产品继续占据头部，但不能把一次换位写成长线份额迁移。"},
    {"type":"判断","title":"精确90天基准恢复，状态不再依赖pending","detail":"两端均存在2026-09-08同口径完整TOP60，按各自商店releaseDate优先识别新品，再计算旧产品较90天基准的飙升。"},
    {"type":"关注","title":"下一至两个有效快照：核验BrownDust2周年回吐","detail":"若继续停留后十名或掉榜，更支持短期活动峰值判断；若重新回到前30，则需复核周年内容承接。"},
    {"type":"关注","title":"至12月11日：观察Master Duel与Battle Cats活动承接","detail":"两款均有可核验内容窗口且iOS回榜；连续留榜与活动结束后的名次才是更强信号。"},
    {"type":"关注","title":"下一有效快照：检查Google三款榜尾进入产品","detail":"Wild Rift、Supremacy与Auto Drill均在#54以后；Auto Drill仍属近90天新品，需区分首发承接与榜尾轮换。"},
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
    "date": DATE, "timezone": "Asia/Shanghai", "title": "iOS五进五出且头部换位，Google榜面相对稳定",
    "summary": "较12月4日前一有效快照，Google Play 3进3出，Vikings上升14位、Overgeared Hero下降10位；iOS 5进5出，Whiteout Survival升至#1，BrownDust2与Hearthstone分别下降31位和28位。两端均具备2026-09-08精确90天基准，Google为1款近90天新品、9款近三个月飙升，iOS为2款新品、10款飙升，无pending。",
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
        "googlePlay": {"top60": 60, "newRelease90d": count_status("googlePlay", "new"), "surge90d": count_status("googlePlay", "surge"), "pending90d": count_status("googlePlay", "pending"), "baselineAvailable": True, "baselineDate": BASELINE},
        "ios": {"top60": 60, "newRelease90d": count_status("ios", "new"), "surge90d": count_status("ios", "surge"), "pending90d": count_status("ios", "pending"), "baselineAvailable": True, "baselineDate": BASELINE},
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
             "- 对比基准：各自上一份最终有效快照为2026-12-04。",
             f"- 近90天：两端均具备精确基准日{BASELINE}同口径完整TOP60；先按各商店releaseDate识别新品，再计算旧产品较基准的飙升。", "", "## 1. 双榜当日异动产品", ""]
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
