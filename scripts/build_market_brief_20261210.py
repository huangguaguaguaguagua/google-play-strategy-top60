#!/usr/bin/env python3
"""Build the 2026-12-10 market brief, archive report and local icon bundles."""

from datetime import datetime
import json
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
DATE, STAMP, PREV, BASELINE = "2026-12-10", "20261210", "20261209", "2026-09-11"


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
    card("googlePlay", "com.lavalabs.horderush", "entry", "Horde Rush首次进入项目榜#58；按Google本店10月16日released归类为近三个月新上榜，只有12月1日错误修复记录，暂不把进榜归因于重大版本。"),
    card("googlePlay", "com.nvsgames.snap", "exit", "MARVEL SNAP从#58掉榜；Doomsday赛季内容上线后的两个快照持续下行，当前只能记录为内容窗口内承接不足，不能外推长期趋势。"),
]

ios_products = [
    card("ios", "1035712810", "entry", "Game of Thrones: Conquest回榜#51；12月Aegon's Conquest活动正在运行，回榜与活动同窗，但#51仍属后十名且不足以证明活动带来持续收入改善。"),
    card("ios", "913292932", "entry", "SimCity BuildIt回榜#53；未发现可确认的当日重大版本节点，先按成熟城建产品的榜尾轮换处理。"),
    card("ios", "1071976327", "entry", "Lords Mobile回榜#57，距掉榜仅一个有效快照；仍处后4名高风险区，不能把常规活动笼统写成回榜原因。"),
    card("ios", "6743368869", "entry", "Draft Showdown回榜#60，前一快照刚从#60退出，本次属于截线反复，尚无持续承接证据。"),
    card("ios", "1570095804", "exit", "Kingdom Guard从#54掉榜，前一快照已下降7位并进入后十名；本次属于榜尾风险兑现。"),
    card("ios", "6740232087", "exit", "Aliens vs Zombies从#55掉榜；未发现可确认的当日重大节点，只记录为后十名轮换。"),
    card("ios", "6450953550", "exit", "Top Heroes在昨日#58回榜后立即掉榜，未脱离后3名风险区，不能写成长线复苏。"),
    card("ios", "1411917616", "exit", "Rise of Castles从#60掉榜，前一快照压线留榜，本次为截线风险兑现。"),
    card("ios", "1575590830", "down", "The Tower在v30回榜#28后的下一快照下降12位至#40；版本仍有承接但首日位置明显回吐，持续性待验证。"),
    card("ios", "6446389130", "up", "Puzzles & Chaos上升9位至#26；未找到可核验的单一当日运营节点，先作为中前段待验证信号。"),
    card("ios", "852912420", "up", "Summoners War上升8位至#36；12月10日官方开发者说明公布迷你游戏广场和减负计划，与当日上升同窗但尚未实装，不能直接归因。"),
    card("ios", "6447612873", "up", "Sea War上升8位至#39，而Google仍位于榜尾附近；形成iOS改善、Android弱势的跨端分化，需后续快照确认。"),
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
    {"category":"长线RPG / 开发者计划","date":"2026-12-10","title":"Summoners War公布12月更新方向","summary":"Com2uS官方开发者说明公布迷你游戏广场、部分内容减负，以及计划于2027年1月生效的世界竞技场规则调整。","impact":"产品iOS当日上升8位至#36；说明发布与榜位同窗，但内容尚未实装，不能写成确定拉升原因。","source":"Summoners War官方","url":"https://www.summonerswar.com/de/skyarena/news/list/7184?category=event"},
    {"category":"塔防新品 / 首发验证","date":"2026-12-01","title":"Horde Rush进入Google策略畅销TOP60","summary":"Google Play商品页显示产品10月16日上架、12月1日更新，以峡谷兽人潮、扩军、主动技能与Prestige成长为核心。","impact":"产品首次进入项目Google榜#58并按本店released归类为近90天新品；位置仍靠近截线，需连续快照确认。","source":"Google Play","url":"https://play.google.com/store/apps/details?id=com.lavalabs.horderush&hl=en_US&gl=US"},
    {"category":"4X / 月度活动","date":"2026-12-02","title":"Game of Thrones: Conquest开启Aegon's Conquest月度线","summary":"官方12月预告列出新装备、龙装和12月2日至25日的Aegon's Conquest活动，并给出当月PvE/PvP日程。","impact":"产品iOS回榜#51与活动窗口同窗；后十名位置只支持记录为活动期信号，不能断言长期复苏。","source":"Game of Thrones: Conquest官方","url":"https://www.gotconquest.com/news/2026/12/02/december-preview-aegons-conquest-7/"},
    {"category":"放置塔防 / 大版本","date":"2026-12-07","title":"The Tower v30加入The Dome与双实例功能","summary":"开发者公告列出防御型终极武器The Dome、Perk Presets，以及正常跑图时进入锦标赛的双实例能力。","impact":"产品昨日回榜#28后今日下降12位至#40，说明版本窗口内出现首日回吐；仍需后续快照判断承接。","source":"The Tower开发者公告","url":"https://www.reddit.com/r/TheTowerGame/comments/1yf5m44/v30_patch_notes_december_7_2026/"},
    {"category":"卡牌策略 / 新赛季","date":"2026-12-08","title":"MARVEL SNAP推进Doomsday赛季内容","summary":"官方赛季页列出12月8日新卡、System Studios专辑与限时活动。","impact":"产品从Google #58掉榜、iOS仍在后段，内容上线与当日榜位没有形成同向拉升。","source":"MARVEL SNAP官方","url":"https://marvelsnap.com/new-season-doomsday-unleashed/"},
    {"category":"战棋RPG / 新篇章","date":"2026-12-08","title":"Fire Emblem Heroes开启Book XI","summary":"Nintendo官方说明Book XI于12月8日开放，并同步推出Chosen Veronica、Attuned与Rearmed Heroes召唤活动。","impact":"产品昨日大幅上升后今日回落至#33附近但仍守住中段；更适合继续观察内容峰值持续性。","source":"Nintendo官方","url":"https://fire-emblem-heroes.com/en/topics/index.html?id=detail-20261207"},
    {"category":"4X / 版本预热","date":"2026-12-08","title":"Infinity Kingdom预告3.0.2于12月11日上线","summary":"官方论坛预告Warfront Breakthrough、队伍预设和活动调整。","impact":"产品仍处iOS中段；12月11日更新落地后的两个快照才适合验证预热是否转化为持续榜位。","source":"Infinity Kingdom官方论坛","url":"https://forum.gtarcade.com/topic/264600"},
    {"category":"即时策略 / 新赛季","date":"2026-12-01","title":"Clash Royale继续Fight the Holiday Spirit赛季","summary":"Supercell官方列出Barbarian King、Archer Queen Evolution、活动与每日谜题。","impact":"产品双端仍处前20附近，当前仅能说明赛季窗口内头部稳定，不能由日榜推算收入增幅。","source":"Supercell官方","url":"https://supercell.com/en/games/clashroyale/blog/release-notes/new-season-fight-the-holiday-spirit/"},
    {"category":"IP联动 / 活动尾段","date":"2026-12-01","title":"The Battle Cats的PAC-MAN联动临近12月11日结束","summary":"Google Play活动资料显示PAC-MAN联动持续至12月11日。","impact":"产品iOS继续降至#58，活动尾段未阻止回落；结束后的1—2个快照可验证榜尾风险。","source":"Google Play","url":"https://play.google.com/store/apps/details?id=jp.co.ponos.battlecatsen"},
    {"category":"全球收入 / 官方月榜","date":"2026-12-01","title":"Sensor Tower最新官方收入榜仍为2026年11月","summary":"本次工作日仅检查官方博客一次，未发现更新月份；策略子集仍为Last War全球#7、Whiteout #8。","impact":"继续保留11月真实统计期，不因日榜变化或媒体转述改写月榜。","source":"Sensor Tower官方","url":"https://develop.sensortower.com/blog/top-10-worldwide-mobile-games-by-revenue-and-downloads-in-november-2026"},
]
for index, item in enumerate(news, 1):
    item["rank"] = index

closing = [
    {"type":"判断","title":"Google继续稳定，唯一换位由新品Horde Rush造成","detail":"Google仅1进1出，且共同在榜产品没有5位以上位移；Horde Rush首次进入#58、MARVEL SNAP掉榜，变化集中在截线附近。"},
    {"type":"判断","title":"iOS榜尾轮换扩大，版本窗口的承接出现分化","detail":"iOS 4进4出，The Tower在v30回榜次日从#28回落至#40；Summoners War在开发者说明发布日上升8位，但内容尚未实装，均不能写成确定因果。"},
    {"type":"判断","title":"双端头部保持稳定但中后段跨端分化","detail":"Kingshot与Whiteout Survival继续占据双端前二；Sea War在iOS上升8位至#39而Google仍靠近榜尾，说明同产品两端收入排序并不同步。"},
    {"type":"关注","title":"未来2个有效快照：验证Horde Rush首发榜位","detail":"若产品连续留榜并脱离#55以后，首发承接信号增强；若快速退出，只记录为新品截线信号。"},
    {"type":"关注","title":"12月11日至14日：观察Infinity Kingdom与Battle Cats节点","detail":"Infinity Kingdom 3.0.2计划12月11日上线，Battle Cats联动同日结束；分别用后续两个有效快照检验版本预热和活动尾段。"},
    {"type":"关注","title":"下一有效快照：复核四款iOS回榜产品","detail":"Game of Thrones、SimCity、Lords Mobile和Draft Showdown均位于#51以后；逐款确认留榜，避免把榜尾轮换写成持续增长。"},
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
    "date": DATE, "timezone": "Asia/Shanghai", "title": "Horde Rush首进Google，iOS四进四出",
    "summary": "较12月9日前一有效快照，Google Play 1进1出，Horde Rush首次进入#58、MARVEL SNAP掉榜，共同产品无5位以上位移；iOS 4进4出，The Tower下降12位至#40，Puzzles & Chaos上升9位、Summoners War与Sea War各上升8位。两端均具备2026-09-11精确90天基准，Google为2款近90天新品、9款近三个月飙升，iOS为2款新品、11款飙升，无pending。",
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
             "- 对比基准：各自上一份最终有效快照为2026-12-09。",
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
