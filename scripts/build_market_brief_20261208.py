#!/usr/bin/env python3
"""Build the 2026-12-08 market brief, archive report and local icon bundles."""

from datetime import datetime
import json
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
DATE, STAMP, PREV, BASELINE = "2026-12-08", "20261208", "20261207", "2026-09-09"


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
    card("googlePlay", "com.Sunborn.SnqxExilium.Glo", "entry", "GIRLS' FRONTLINE 2回榜#56，ILIAD限时活动仍在进行但12月9日结束；当前仍属榜尾待验证信号。"),
    card("googlePlay", "com.innogames.foeandroid", "entry", "Forge of Empires回榜#60，冬季活动已从12月1日开启；触及榜尾，不能仅凭同窗活动确认因果。"),
    card("googlePlay", "com.wb.goog.got.conquest", "exit", "Game of Thrones: Conquest从#47掉榜，连续两个快照由#33下滑至退出，短期承接转弱。"),
    card("googlePlay", "com.YoStarEN.Arknights", "exit", "Arknights从#48掉榜，前一快照位于后13名；单次退出仍按榜尾轮换处理。"),
    card("googlePlay", "com.supercell.clashroyale", "up", "Clash Royale上升13位至#16；12月赛季与Barbarian King、Archer Queen Evolution同窗，先记版本承接信号。"),
    card("googlePlay", "com.wb.goog.hotd.socialstrategy", "down", "Game of Thrones: Dragonfire下降11位至#42，仍在中后段；未发现可确认的单一重大转折。"),
    card("googlePlay", "com.plarium.vikings", "down", "Vikings回落6位至#50，部分回吐前一快照14位涨幅，仍需连续观察。"),
]

ios_products = [
    card("ios", "1570095804", "entry", "Kingdom Guard回榜#47，仍位于后14名；未发现可确认的单一活动节点，先按榜尾轮换观察。"),
    card("ios", "6805006706", "entry", "Age of Spirits回榜#58；1.1.1版本新增Shaman俘获与成长内容同窗，但当前仍处高掉榜风险区。"),
    card("ios", "1411917616", "entry", "Rise of Castles回榜#59，缺少可确认的当日重大节点，暂记待验证信号。"),
    card("ios", "6450099588", "exit", "BrownDust2从#53掉榜，3.5周年首日进入#22后两次快照快速回吐，活动脉冲特征进一步增强。"),
    card("ios", "1480616990", "exit", "Wild Rift从#57掉榜，前一快照已处后四名；其为MOBA交叉分类，只按榜尾轮换处理。"),
    card("ios", "1342290011", "exit", "Last Shelter: Survival从#59掉榜，前一快照触及后两名，属于榜尾风险兑现。"),
    card("ios", "1053012308", "up", "Clash Royale上升11位至#3，与Google升至#16方向一致；12月赛季是可核验背景，但持续性仍待验证。"),
    card("ios", "6738109752", "up", "Tiles Survive!上升9位至#22，回补前期波动；未发现可确认的重大转折。"),
    card("ios", "1554247785", "down", "Yu-Gi-Oh! Master Duel下降10位至#31，Chaotic Horizon上线后仍在榜内，但回榜峰值已回吐一部分。"),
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
    {"category":"即时策略 / 新赛季","date":"2026-12-01","title":"Clash Royale开启Fight the Holiday Spirit赛季","summary":"Supercell官方列出Barbarian King、Archer Queen Evolution、活动与每日谜题。","impact":"产品今日Google升13位至#16、iOS升11位至#3；双端同向但仍需后续快照确认持续性。","source":"Supercell官方","url":"https://supercell.com/en/games/clashroyale/blog/release-notes/new-season-fight-the-holiday-spirit/"},
    {"category":"战术RPG / 限时活动","date":"2026-11-19","title":"GIRLS' FRONTLINE 2推进ILIAD限时活动","summary":"官方Steam活动页显示ILIAD持续至12月9日。","impact":"产品Google回榜#56与活动末段同窗，但仍在榜尾，只能记待验证信号。","source":"GIRLS' FRONTLINE 2官方","url":"https://store.steampowered.com/news/app/3347400/view/716795632988194385"},
    {"category":"卡牌策略 / 新卡包","date":"2026-12-04","title":"Yu-Gi-Oh! Master Duel上线Chaotic Horizon","summary":"官方公告列出新卡包、限定扩展卡图与多套牌组的新卡。","impact":"产品iOS从回榜#21回落至#31，仍在榜内；内容承接存在但峰值已部分回吐。","source":"Yu-Gi-Oh! Master Duel官方","url":"https://store.steampowered.com/news/app/1449850/view/701034303005395544"},
    {"category":"4X / 新品版本","date":"2026-12-08","title":"Age of Spirits发布1.1.1版本","summary":"App Store版本记录列出Shaman俘获、装备槽、集结槽与成长节奏调整。","impact":"产品iOS回榜#58且仍属近90天新品；版本同窗只构成首发验证信号。","source":"Apple App Store","url":"https://apps.apple.com/us/app/id6805006706"},
    {"category":"城建 / 冬季活动","date":"2026-12-01","title":"Forge of Empires开启2026冬季活动","summary":"InnoGames官方说明活动持续至1月1日，包含木铃、房屋棋盘与新建筑奖励。","impact":"产品Google回榜#60，活动提供可核验背景，但榜尾位置意味着承接仍弱。","source":"InnoGames官方","url":"https://support.innogames.com/kb/ForgeOfEmpires/en_DK/7026/Winter-Event-2026-Mechanics"},
    {"category":"4X / IP联动","date":"2026-11-27","title":"Lords Mobile继续Dune Survival内容","summary":"Google Play资料显示Dune沙虫联动与Kingdom Reckoning等玩法更新。","impact":"产品Google位于#25、iOS #56，跨端差距较大；需按各商店分别观察。","source":"Google Play","url":"https://play.google.com/store/apps/details?id=com.igg.android.lordsmobile&hl=en_US"},
    {"category":"全球收入 / 官方月榜","date":"2026-12-01","title":"Sensor Tower 11月全球收入榜仍为最新一期","summary":"官方博客本次工作日检查未见更新月份；Last War全球总榜#7、Whiteout #8仍为核心策略子集。","impact":"继续保留11月真实统计期，不因日榜更新而改写月榜。","source":"Sensor Tower官方","url":"https://develop.sensortower.com/blog/top-10-worldwide-mobile-games-by-revenue-and-downloads-in-november-2026"},
    {"category":"IP联动 / 长线运营","date":"2026-12-01","title":"The Battle Cats开展PAC-MAN联动","summary":"Google Play活动资料显示PAC-MAN联动持续至12月11日。","impact":"产品iOS回落4位至#38但连续在榜；活动结束后的榜位更能检验承接。","source":"Google Play","url":"https://play.google.com/store/apps/details?id=jp.co.ponos.battlecatsen"},
    {"category":"RPG策略 / 周年活动","date":"2026-12-03","title":"BrownDust2 3.5周年峰值快速回吐","summary":"官方周年页列出Operation Christmas与长期奖励；产品已从#22降至#53后掉榜。","impact":"连续两个快照增强短期活动脉冲判断，但不能据此断言产品长期衰退。","source":"BrownDust2官方","url":"https://www.browndust2.com/3-5-anniversary/en/"},
    {"category":"城建生存 / 长线运营","date":"2026-12-05","title":"Last War更新账户通行密钥功能","summary":"Apple版本记录显示近期版本加入passkey绑定与管理。","impact":"产品仍在双端前十；本次更新偏账户功能，不能作为榜位变化的直接解释。","source":"Apple App Store","url":"https://apps.apple.com/us/app/id6448786147"},
]
for index, item in enumerate(news, 1):
    item["rank"] = index

closing = [
    {"type":"判断","title":"榜面波动较前一快照收敛","detail":"Google 2进2出、iOS 3进3出，换榜数量低于前一日；除Clash Royale双端上升外，大幅位移减少，仍不能据单日定义长期稳定。"},
    {"type":"判断","title":"Clash Royale是今日最明确的双端同向信号","detail":"Google +13至#16、iOS +11至#3，且12月赛季在12月7日进入主要活动阶段；时间同窗增强关联，但不是收入因果证明。"},
    {"type":"判断","title":"头部重新由Kingshot双端领跑","detail":"Kingshot在Google维持#1、iOS由#2升至#1；Whiteout Survival iOS回到#2。一次换位只说明当日排序，不外推份额迁移。"},
    {"type":"关注","title":"未来2个有效快照：验证Clash Royale赛季承接","detail":"若双端继续守住当前区间，版本承接信号增强；若快速回吐，则更接近赛季首日峰值。"},
    {"type":"关注","title":"至12月9日至11日：观察活动结束后的留榜","detail":"GFL2的ILIAD与Battle Cats的PAC-MAN联动临近结束；活动后1—2个快照可检验回榜是否持续。"},
    {"type":"关注","title":"下一有效快照：检查五款榜尾进入产品","detail":"Google两款进入位于#56/#60，iOS三款进入位于#47/#58/#59；逐款确认连续留榜，避免把轮换误写成长线趋势。"},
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
    "date": DATE, "timezone": "Asia/Shanghai", "title": "Clash Royale双端上升，Kingshot重回双端榜首",
    "summary": "较12月7日前一有效快照，Google Play 2进2出，Clash Royale上升13位至#16；iOS 3进3出，Clash Royale上升11位至#3，BrownDust2在周年首日进入#22后两次快照内掉榜。两端均具备2026-09-09精确90天基准，Google为1款近90天新品、6款近三个月飙升，iOS为3款新品、9款飙升，无pending。",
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
             "- 对比基准：各自上一份最终有效快照为2026-12-07。",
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
