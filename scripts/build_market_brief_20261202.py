#!/usr/bin/env python3
"""Build the 2026-12-02 market brief, archive report and local icon bundles."""

from datetime import datetime
import json
from pathlib import Path
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parents[1]
DATE, STAMP, PREV, BASELINE = "2026-12-02", "20261202", "20261201", "2026-09-03"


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
    labels = {
        "entry": f"进入/回榜 #{item['rank']}", "exit": f"从 #{item['rank']} 掉榜",
        "up": f"上升 {amount} 位至 #{item['rank']}", "down": f"下降 {amount} 位至 #{item['rank']}",
    }
    return {
        "store": store, "productId": str(product_id), "gameName": item["gameName"],
        "currentRank": item["rank"] if current else None,
        "previousRank": item["rank"] if not current else (prior["rank"] if prior else None),
        "changeType": kind, "changeLabel": labels[kind], "analysis": analysis,
        "iconKey": f"{store}:{product_id}", "assetRank": item["assetRank"],
    }


google_products = [
    card("googlePlay", "com.YoStarEN.Arknights", "entry", "Arknights回榜#54；12月1日仍在iOS榜外、今天两端同时进入，但单日同步只记待验证信号。"),
    card("googlePlay", "com.ProjectMoon.LimbusCompany", "exit", "Limbus Company从#60掉榜，兑现榜尾风险；单次退出不等同生命周期衰退。"),
    card("googlePlay", "com.wb.goog.got.conquest", "up", "Game of Thrones: Conquest上升9位至#37，延续昨日iOS活动脉冲后的跨端变化；尚不足以确认持续回升。"),
    card("googlePlay", "com.proximabeta.aoemobile", "down", "Age of Empires Mobile下降11位至#58，而iOS仍在前25附近；跨端差异扩大，先按Google榜尾风险观察。"),
    card("googlePlay", "com.igg.android.lordsmobile", "up", "Lords Mobile上升4位至#25，iOS同步升5位至#45；双端同向但幅度有限，需连续快照确认。"),
    card("googlePlay", "com.games.foundation", "up", "Foundation: Galactic Frontier上升4位至#22；没有核验到能单独解释本次变化的新节点，按待验证信号记录。"),
]


ios_products = [
    card("ios", "1464872022", "entry", "Arknights回榜#51并与Google同步进入；仍处后十名，先按回榜待验证信号处理。"),
    card("ios", "1575590830", "entry", "The Tower回榜#52，前一日刚掉榜，更像榜尾轮换而非长期反转。"),
    card("ios", "6740232087", "entry", "Aliens vs Zombies: Invasion进入#56；处后五名且无明确重大节点，优先观察能否连续留榜。"),
    card("ios", "966810173", "entry", "Vikings: War of Clans回榜#58；成熟4X位于榜尾风险区，单次回归不代表生命周期改善。"),
    card("ios", "6755173751", "entry", "Evo Defense回榜#59；近90天新品仍处首发验证，连续留榜是下一验证条件。"),
    card("ios", "672150402", "exit", "Boom Beach从#49掉榜，前一日回榜未延续；成熟产品的单次轮换不作长期衰退判断。"),
    card("ios", "1241932094", "exit", "Last Day on Earth从#56掉榜，兑现后五名风险；未发现可确认的单一重大转折。"),
    card("ios", "6447354150", "exit", "Morimens首日进入#57后即掉榜；周年版本同窗未形成连续TOP60承接证据。"),
    card("ios", "1611722542", "exit", "Kingdom Clash从#59掉榜，属于典型榜尾轮换，不能据此推断长期趋势。"),
    card("ios", "6760406772", "exit", "Last Shelter: War Z从#60掉榜，连续处于榜尾；归属仍按证据不足的疑似口径保留。"),
    card("ios", "852912420", "up", "Summoners War上升26位至#29，为今日最大涨幅；没有足够证据锁定原因，按活动峰值候选而非确定因果。"),
    card("ios", "6742809194", "up", "Warline上升13位至#40，脱离榜尾；仍需未来两个快照确认是否持续。"),
    card("ios", "6741568655", "up", "Mobile Legends: Bang Bang.US上升13位至#19；其为MOBA交叉分类，不外推为核心SLG趋势。"),
    card("ios", "529479190", "up", "Clash of Clans上升10位至#5，回到头部；未核验到足以单独解释幅度的新节点。"),
    card("ios", "6743368869", "down", "Draft Showdown下降15位至#50；Season 4进榜后的高位未延续，转入榜尾风险观察。"),
    card("ios", "850057092", "down", "The Battle Cats下降15位至#57，PAC-MAN联动窗口内出现回落；需联动结束后再判断承接。"),
    card("ios", "1570095804", "down", "Kingdom Guard下降14位至#55，前一日回榜后的改善快速回吐，属于榜尾风险。"),
    card("ios", "1599937506", "down", "Warhammer 40,000: Tacticus下降8位至#54；IP产品单日下行先记待验证信号。"),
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
    {"category":"卡牌策略 / 新赛季","date":"2026-12-02","title":"Draft Showdown开启Season 4","summary":"App Store版本资料列出Season 4、新Draft Pass、新Epic单位及赛季末双倍Hearts。","impact":"产品本期iOS进入#33；新赛季与进榜同窗，但是否形成持续收入支撑需后续快照验证。","source":"Apple App Store","url":"https://apps.apple.com/us/app/id6743368869"},
    {"category":"RPG策略 / 版本更新","date":"2026-11-10","title":"RAID: Shadow Legends发布11.90版本","summary":"Plarium官方资料列出Boss与阵营战争调整、后台多战、传奇英雄系统和Relic保底等更新。","impact":"RAID本期iOS上升23位至#23；版本与回流计划可作背景，但不能据单期榜位证明因果。","source":"Plarium官方论坛","url":"https://forum.plarium.com/raid-shadow-legends/843_news/43851_new-update-version-11-90-0/"},
    {"category":"双端异动 / 长线SLG","date":"2026-12-02","title":"Lords Mobile双端均上升10位","summary":"官方商店页仍以王国建设、英雄与联盟战争为核心，本期Google升至#27、iOS升至#50。","impact":"方向一致值得观察，但缺少可确认的单一新节点，先记待验证信号。","source":"Google Play美国区商品页","url":"https://play.google.com/store/apps/details?id=com.igg.android.lordsmobile&hl=en_US&gl=US"},
    {"category":"长线4X / 活动回吐","date":"2026-12-02","title":"Game of Thrones: Conquest回吐前一期涨幅","summary":"官方11月版本与War for the Throne活动窗口可核验；产品本期iOS从#25降至#56。","impact":"前一期+28未形成连续高位，更接近短期活动脉冲，而非长期趋势确认。","source":"Game of Thrones: Conquest官方","url":"https://www.gotconquest.com/news/2026/11/17/release-notes-2026_11/"},
    {"category":"城建生存 / 节日活动","date":"2026-11-24","title":"Whiteout Survival Harvests and Feasts持续至12月3日","summary":"美国区App Store活动卡显示感恩节宴会与联盟活动覆盖11月底至12月初。","impact":"产品本期iOS升至#1、Google仍为#2；高位与活动同窗，不等于活动单独驱动收入。","source":"Apple App Store美国区商品页","url":"https://apps.apple.com/us/app/id6443575749"},
    {"category":"城建生存 / 节日活动","date":"2026-11-23","title":"Kingshot Harvest Feast进入收尾阶段","summary":"美国区商店活动卡显示Harvest Feast持续至12月3日。","impact":"Kingshot本期Google仍为#1、iOS降至#2；双端互换榜首需在活动结束后继续复核。","source":"Apple App Store美国区商品页","url":"https://apps.apple.com/us/app/id6739554056"},
    {"category":"塔防 / IP联动","date":"2026-11-26","title":"The Battle Cats继续处于PAC-MAN联动窗口","summary":"PONOS宣布限定角色、关卡与任务于11月26日开放。","impact":"产品本期iOS升至#35；连续改善使活动承接信号增强，但仍需联动后榜位验证。","source":"PONOS / Inven Global","url":"https://www.invenglobal.com/articles/29165/the-battle-cats-begins-pac-man-collaboration-on-november-26"},
    {"category":"双端异动 / 版本更新","date":"2026-11-26","title":"Limbus Company更新后未形成双端连续留榜","summary":"Project Moon发布1.120.0定期更新与热修安排。","impact":"产品Google降至#59、iOS从#33掉榜；同窗关系未转化为持续榜位证据。","source":"Project Moon / Steam官方公告","url":"https://store.steampowered.com/news/app/1973530/view/667257305800114906"},
    {"category":"IP新品 / 首发运营","date":"2026-11-12","title":"Transformers: Eternal War进入首发承接阶段","summary":"产品已在iOS与Android全球上线，商店资料持续展示限时角色与付费活动。","impact":"本期iOS下降6位至#36但仍属近90天新品；未来两次快照用于判断前40承接。","source":"Apple App Store","url":"https://apps.apple.com/us/app/id6772922295"},
    {"category":"软启动 / 新品观察","date":"2026-11-24","title":"多家厂商继续扩充区域测试管线","summary":"行业报道汇总SYBO、Scopely、Moon Active等厂商在测产品；信息仍可能变化。","impact":"非官方确认项目只作为新品雷达，不写成正式发布或当前榜单趋势。","source":"Gameforce Mobile（报道）","url":"https://www.gameforcemobile.com/category/soft-launches"},
]
for index, item in enumerate(news, 1):
    item["rank"] = index


closing = [
    {"type":"判断","title":"iOS周末跨度波动仍显著高于Google","detail":"Google 2进2出，最大涨跌为+10与−15；iOS 6进6出，并出现+23与−31。榜面后半段轮换更剧烈。"},
    {"type":"判断","title":"活动承接出现明显分化","detail":"The Battle Cats在PAC-MAN联动期继续上升，Draft Showdown新赛季进榜；Game of Thrones两款产品则同步回吐，说明活动同窗不等于持续商业化改善。"},
    {"type":"判断","title":"精确90天基准恢复后，成熟产品飙升重新可见","detail":"两端各有10款满足精确基准提升超过5位；Google有1款、iOS有2款近90天新品，状态已不再依赖pending。"},
    {"type":"关注","title":"下一有效快照：核验八款榜尾进入产品","detail":"重点观察Kiss of War、Idle Heroes、War Machines、Kingdom Clash及三款回榜产品能否连续留榜；#55以后优先按榜尾风险处理。"},
    {"type":"关注","title":"未来2个快照：确认Lords Mobile双端改善","detail":"若Google继续守住前30且iOS不再回落，才把双端+10升级为短期改善；否则维持周末波动判断。"},
    {"type":"关注","title":"12月3日后：复核节日活动退潮","detail":"Kingshot与Whiteout Survival活动卡均覆盖至12月3日前后，活动结束后的两个工作日快照用于观察榜首与前二稳定度。"},
]


news = [
    {"category":"全球收入 / 官方月榜","date":"2026-12-01","title":"Sensor Tower发布11月全球手游收入TOP10","summary":"官方完整图表显示Last War回到全球总榜第7、Whiteout位列第8；口径为App Store与Google Play消费者支出估算。","impact":"策略子集仍只有2款，且不含第三方Android商店；全球总榜名次变化不能换算成收入增幅。","source":"Sensor Tower官方","url":"https://develop.sensortower.com/blog/top-10-worldwide-mobile-games-by-revenue-and-downloads-in-november-2026"},
    {"category":"卡牌策略 / 周年版本","date":"2026-11-30","title":"Morimens周年版本进入首发承接检验","summary":"官方版本资料列出2.7周年内容；产品昨日iOS进入#57、今日即掉榜。","impact":"版本同窗未形成连续TOP60证据，短期仅作为一次活动峰值候选。","source":"Morimens官方 / Steam公告","url":"https://store.steampowered.com/news/app/3052450/view/699908403098552180"},
    {"category":"长线4X / 双端异动","date":"2026-12-02","title":"Game of Thrones: Conquest转为Google端反弹","summary":"11月官方版本与活动节点可核验；产品今日Google升9位至#37。","impact":"此前iOS大幅波动后出现跨端异动，但尚不足以确认长期回升。","source":"Game of Thrones: Conquest官方","url":"https://www.gotconquest.com/news/2026/11/17/release-notes-2026_11/"},
    {"category":"长线RPG策略 / 榜位异动","date":"2026-12-02","title":"Summoners War在iOS单日上升26位","summary":"美国区商品页显示产品持续长线更新，今日由#55升至#29。","impact":"目前没有足够公开证据锁定原因，按待验证活动峰值处理。","source":"Apple App Store","url":"https://apps.apple.com/us/app/id852912420"},
    {"category":"长线策略 / 头部回升","date":"2026-12-02","title":"Clash of Clans回到iOS第5","summary":"今日iOS上升10位，重新进入头部；官方商店仍以村庄建设与部落战争为核心。","impact":"单日回升不能直接归因，未来两个快照用于判断是否稳定在前10。","source":"Apple App Store","url":"https://apps.apple.com/us/app/id529479190"},
    {"category":"城建生存 / 节日活动","date":"2026-11-23","title":"Kingshot Harvest Feast临近12月3日结束","summary":"美国区活动卡显示节日活动覆盖至12月3日，产品当前双端第1。","impact":"活动结束后的两个工作日是核验头部稳定度的关键窗口。","source":"Apple App Store","url":"https://apps.apple.com/us/app/id6739554056"},
    {"category":"城建生存 / 节日活动","date":"2026-11-24","title":"Whiteout Survival节日活动进入收尾","summary":"Harvests and Feasts活动覆盖至12月3日；产品当前双端第2。","impact":"高位与活动同窗不代表单一因果，应观察活动退潮后的榜位。","source":"Apple App Store","url":"https://apps.apple.com/us/app/id6443575749"},
    {"category":"塔防 / IP联动","date":"2026-11-26","title":"The Battle Cats仍处PAC-MAN联动窗口","summary":"PONOS宣布限定角色、关卡与任务开放；产品今日iOS下降15位至#57。","impact":"联动窗口内回落使榜尾风险升高，需联动结束后再评估承接。","source":"PONOS / Inven Global","url":"https://www.invenglobal.com/articles/29165/the-battle-cats-begins-pac-man-collaboration-on-november-26"},
    {"category":"卡牌策略 / 新赛季","date":"2026-11-30","title":"Draft Showdown Season 4进榜后回落","summary":"App Store版本资料列出新Draft Pass与赛季内容；产品今日下降15位至#50。","impact":"新赛季同窗未形成连续高位，现阶段更接近短期活动峰值。","source":"Apple App Store","url":"https://apps.apple.com/us/app/id6743368869"},
    {"category":"RPG策略 / 版本更新","date":"2026-11-10","title":"RAID 11.90继续作为长线运营节点","summary":"Plarium官方资料列出Boss、阵营战争、后台多战及Relic保底调整。","impact":"属于可核验运营背景，但不据此解释其他产品或当日榜位因果。","source":"Plarium官方论坛","url":"https://forum.plarium.com/raid-shadow-legends/843_news/43851_new-update-version-11-90-0/"},
]
for index, item in enumerate(news, 1):
    item["rank"] = index

closing = [
    {"type":"判断","title":"iOS榜尾轮换显著高于Google","detail":"Google 1进1出，iOS 5进5出；iOS同时出现+26与−15，后半段波动明显更强。"},
    {"type":"判断","title":"双端头部仍由Kingshot与Whiteout占据","detail":"两款产品在Google与iOS均为第1、第2；Sensor Tower 11月全球总榜中Whiteout第8，而Kingshot已退出TOP10，两个口径不能混用。"},
    {"type":"判断","title":"活动同窗的承接分化加剧","detail":"Morimens周年内容未形成连续留榜，Draft Showdown与Battle Cats回落；Game of Thrones: Conquest则在Google反弹，均只能作短期信号。"},
    {"type":"关注","title":"下一有效快照：核验五款iOS进入产品","detail":"重点观察Arknights、The Tower、Aliens vs Zombies、Vikings和Evo Defense能否连续留榜；#56以后优先按榜尾风险处理。"},
    {"type":"关注","title":"未来2个快照：确认Summoners War与Clash of Clans","detail":"若两款继续守住前30与前10，才把今日涨幅升级为短期改善，否则维持单日峰值判断。"},
    {"type":"关注","title":"12月3日后两个工作日：复核节日活动退潮","detail":"Kingshot与Whiteout活动临近结束，观察双端前二是否稳定以及Sensor Tower月榜与美国单区榜的差异。"},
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
    "date": DATE, "timezone": "Asia/Shanghai", "title": "iOS五进五出，榜尾轮换加剧",
    "summary": "较12月1日前一有效快照，Google Play 1进1出，Game of Thrones: Conquest上升9位、Age of Empires Mobile下降11位；iOS 5进5出，Summoners War上升26位，Draft Showdown与The Battle Cats各下降15位。精确90天基准可用，Google有1款新品、14款飙升，iOS有2款新品、12款飙升。",
    "newsMethod": "编辑热度：按时效、厂商/IP体量、双榜关联度与品类影响综合排序；不是第三方阅读量或舆情指数。",
    "iconBundle": f"assets/market-icons-{STAMP}-01.json", "iconOverrideBundles": [f"assets/market-icons-{STAMP}-{i:02d}.json" for i in range(2, (len(cards) + 4) // 5 + 1)],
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
    lines = [f"# {DATE} 美国区策略手游双端市场日报", "", f"**{value['title']}**", "", value["summary"], "", "## 数据源与口径", "", f"- Google Play：`{google_history['sourceCapturedAt']}`（北京时间直连抓取）", f"- Apple App Store：RSS `updated={ios_history['sourceUpdated']}`，对应北京时间榜单日期 `{ios_history['dataDate']}`", f"- Google锚点：{value['rankingDynamics']['googlePlay']['anchors']}", f"- iOS锚点：{value['rankingDynamics']['ios']['anchors']}", "- 对比基准：各自上一份最终有效快照为2026-11-27。", f"- 近90天：精确基准日{BASELINE}同口径快照可用；先按各商店releaseDate判定新品，再按baselineRank-currentRank>5判定飙升。", "", "## 1. 双榜当日异动产品", ""]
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
