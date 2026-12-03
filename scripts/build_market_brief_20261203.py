#!/usr/bin/env python3
"""Build the 2026-12-03 market brief, archive report and local icon bundles."""

from datetime import datetime
import json
from pathlib import Path
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parents[1]
DATE, STAMP, PREV, BASELINE = "2026-12-03", "20261203", "20261202", "2026-09-04"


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
    card("googlePlay", "com.nvsgames.snap", "entry", "MARVEL SNAP回榜#46；12月Doomsday: Unleashed赛季已上线，榜位与赛季同窗，但仍需后续快照验证承接。"),
    card("googlePlay", "com.proximabeta.aoemobile", "exit", "Age of Empires Mobile从#58掉榜，兑现昨日Google榜尾风险；iOS仍在榜，跨端表现继续分化。"),
    card("googlePlay", "com.kingsgroup.sos", "up", "State of Survival上升6位至#51，仍处后十名；暂按榜尾回补，不解释为长期反转。"),
    card("googlePlay", "com.YoStarEN.Arknights", "up", "Arknights回榜次日再升5位至#49，但iOS今日掉榜；跨端方向相反，先记待验证信号。"),
    card("googlePlay", "com.wb.goog.got.conquest", "up", "Game of Thrones: Conquest再升5位至#32，而iOS下降9位至#35；同产品跨端分化扩大。"),
    card("googlePlay", "com.wb.goog.hotd.socialstrategy", "up", "Game of Thrones: Dragonfire上升4位至#28，iOS则下降4位至#25；不足以归因为共同活动。"),
    card("googlePlay", "com.more.lastshelter.gp", "down", "Last Shelter: War Z下降6位至#41，iOS同名产品回榜#59；不同商店包与榜位不可混算。"),
    card("googlePlay", "com.Sunborn.SnqxExilium.Glo", "down", "GIRLS' FRONTLINE 2下降5位至#54，进入后七名风险区；单日回落不外推生命周期。"),
    card("googlePlay", "com.games.foundation", "down", "Foundation下降4位至#26，iOS同步下降7位至#39；双端同向但仍只构成短期信号。"),
]


ios_products = [
    card("ios", "625257520", "entry", "Hearthstone回榜#21；官方37.2补丁与Battlegrounds Season 15于12月1日上线，榜位与版本同窗但不能据此确认因果。"),
    card("ios", "1592081003", "entry", "MARVEL SNAP回榜#22，与Google同步进入；Doomsday: Unleashed赛季提供可核验背景。"),
    card("ios", "6741503079", "entry", "Pokémon Champions进入#30；12月2日1.3.0平衡更新与本次进榜同窗，仍处新品验证。"),
    card("ios", "1118115766", "entry", "Bloons TD 6回榜#50；成熟塔防产品位于后11名，先按榜尾轮换观察。"),
    card("ios", "1480616748", "entry", "TFT回榜#52；其为自走棋交叉分类，不外推为核心4X市场趋势。"),
    card("ios", "6760406772", "entry", "Last Shelter: War Z回榜#59，仍处榜尾；连续留榜是下一验证条件。"),
    card("ios", "1464872022", "exit", "Arknights从#51掉榜，而Google升至#49；昨日双端同步进入未形成iOS连续留榜。"),
    card("ios", "1575590830", "exit", "The Tower从#52掉榜，回榜仅持续一天；按榜尾轮换而非长期衰退处理。"),
    card("ios", "1570095804", "exit", "Kingdom Guard从#55掉榜，昨日已跌14位，连续风险最终转为退出。"),
    card("ios", "966810173", "exit", "Vikings从#58掉榜，昨日回榜未形成连续承接。"),
    card("ios", "6755173751", "exit", "Evo Defense从#59掉榜，近90天新品仍处首发验证，不能推演后续。"),
    card("ios", "6741674823", "exit", "Watcher of Realms - US从#41掉榜，幅度较大但缺少单一可确认节点，先记待验证信号。"),
    card("ios", "1035712810", "down", "Game of Thrones: Conquest下降9位至#35，与Google上升5位方向相反。"),
    card("ios", "1342290011", "down", "Last Shelter: Survival下降7位至#49，而War Z包回榜#59；两个产品包分开统计。"),
    card("ios", "6450953550", "down", "Top Heroes下降7位至#60，已触及榜尾；下一快照需重点观察是否掉榜。"),
    card("ios", "6447612873", "down", "Sea War下降7位至#53，回到后八名风险区；未发现可确认重大转折。"),
    card("ios", "6746636289", "up", "Forge Master上升6位至#24，进入前25；单日变化仍需连续快照验证。"),
    card("ios", "921022358", "up", "Star Wars: Galaxy of Heroes上升5位至#18，成熟IP产品重回前20，原因暂不锁定。"),
    card("ios", "6743368869", "down", "Draft Showdown再降7位至#57，Season 4进榜后的承接继续走弱，进入榜尾风险。"),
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
    {"category":"卡牌策略 / 新赛季","date":"2026-12-03","title":"Draft Showdown开启Season 4","summary":"App Store版本资料列出Season 4、新Draft Pass、新Epic单位及赛季末双倍Hearts。","impact":"产品本期iOS进入#33；新赛季与进榜同窗，但是否形成持续收入支撑需后续快照验证。","source":"Apple App Store","url":"https://apps.apple.com/us/app/id6743368869"},
    {"category":"RPG策略 / 版本更新","date":"2026-11-10","title":"RAID: Shadow Legends发布11.90版本","summary":"Plarium官方资料列出Boss与阵营战争调整、后台多战、传奇英雄系统和Relic保底等更新。","impact":"RAID本期iOS上升23位至#23；版本与回流计划可作背景，但不能据单期榜位证明因果。","source":"Plarium官方论坛","url":"https://forum.plarium.com/raid-shadow-legends/843_news/43851_new-update-version-11-90-0/"},
    {"category":"双端异动 / 长线SLG","date":"2026-12-03","title":"Lords Mobile双端均上升10位","summary":"官方商店页仍以王国建设、英雄与联盟战争为核心，本期Google升至#27、iOS升至#50。","impact":"方向一致值得观察，但缺少可确认的单一新节点，先记待验证信号。","source":"Google Play美国区商品页","url":"https://play.google.com/store/apps/details?id=com.igg.android.lordsmobile&hl=en_US&gl=US"},
    {"category":"长线4X / 活动回吐","date":"2026-12-03","title":"Game of Thrones: Conquest回吐前一期涨幅","summary":"官方11月版本与War for the Throne活动窗口可核验；产品本期iOS从#25降至#56。","impact":"前一期+28未形成连续高位，更接近短期活动脉冲，而非长期趋势确认。","source":"Game of Thrones: Conquest官方","url":"https://www.gotconquest.com/news/2026/11/17/release-notes-2026_11/"},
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
    {"category":"新品 / 平衡更新","date":"2026-12-02","title":"Pokémon Champions发布1.3.0平衡更新","summary":"Pokémon官方说明12月2日维护调整招式、特性与对战平衡；产品今日iOS进入#30。","impact":"版本与进榜同窗且仍属近90天新品，只能列为首发验证信号。","source":"Pokémon官方","url":"https://www.pokemon.com/uk/news/pokemon-champions-balance-patch-update-december-2026"},
    {"category":"卡牌策略 / 新赛季","date":"2026-11-30","title":"MARVEL SNAP开启Doomsday: Unleashed","summary":"官方赛季资料列出12月新卡、地点、Grand Arena与Winterverse安排。","impact":"产品今日Google回榜#46、iOS回榜#22；双端同步值得复核，但不直接断言赛季驱动。","source":"MARVEL SNAP官方","url":"https://marvelsnap.com/new-season-doomsday-unleashed/"},
    {"category":"卡牌 / 长线运营","date":"2026-12-01","title":"Hearthstone 37.2与Battlegrounds Season 15上线","summary":"Blizzard官方列出新关键词、英雄、卡牌与限时2v2 Tavern Brawl。","impact":"Hearthstone今日iOS回榜#21，版本同窗构成可验证背景。","source":"Blizzard官方","url":"https://hearthstone.blizzard.com/en-us/news/24316976/an-early-look-at-patch-372-battlegrounds-season-15-2v2-tavern-brawl-and-more"},
    {"category":"全球收入 / 官方月榜","date":"2026-12-01","title":"Sensor Tower 11月全球收入榜仍为最新一期","summary":"官方博客今日未发布更新月份；Last War全球总榜#7、Whiteout #8仍是策略子集。","impact":"继续保留11月真实统计期，不因日榜更新而改写月榜。","source":"Sensor Tower官方","url":"https://develop.sensortower.com/blog/top-10-worldwide-mobile-games-by-revenue-and-downloads-in-november-2026"},
    {"category":"长线4X / 跨端分化","date":"2026-12-03","title":"Game of Thrones: Conquest跨端方向相反","summary":"今日Google升5位至#32，iOS降9位至#35；11月官方活动是已知背景。","impact":"跨端差异说明不能用单一活动解释两端走势，继续按待验证信号处理。","source":"Game of Thrones: Conquest官方","url":"https://www.gotconquest.com/news/2026/11/17/release-notes-2026_11/"},
    {"category":"城建生存 / 活动收尾","date":"2026-12-03","title":"Kingshot Harvest Feast今日进入结束窗口","summary":"美国区活动卡显示节日活动覆盖至12月3日；产品今日仍为双端第1。","impact":"接下来两个工作日用于观察活动退潮后的头部稳定度。","source":"Apple App Store","url":"https://apps.apple.com/us/app/id6739554056"},
    {"category":"城建生存 / 活动收尾","date":"2026-12-03","title":"Whiteout Survival节日活动同步收尾","summary":"Harvests and Feasts活动覆盖至12月3日；产品今日仍为双端第2。","impact":"活动结束后的榜位变化才可用于验证高位是否主要由长线盘支撑。","source":"Apple App Store","url":"https://apps.apple.com/us/app/id6443575749"},
    {"category":"4X / 榜尾回榜","date":"2026-12-03","title":"Last Shelter: War Z重返iOS第59","summary":"产品今日回榜，商店版本资料仍以竞技场、联盟与世界玩法优化为主。","impact":"#59属于高掉榜风险，不能把一次回榜写成长期改善。","source":"Apple App Store","url":"https://apps.apple.com/us/app/id6760406772"},
    {"category":"塔防 / 榜尾风险","date":"2026-12-03","title":"Bloons TD 6回榜至iOS第50","summary":"成熟买断制塔防重新进入TOP60，但仍位于后11名。","impact":"本次回榜更适合观察品类轮换，不代表塔防整体收入上行。","source":"Apple App Store","url":"https://apps.apple.com/us/app/id1118115766"},
    {"category":"卡牌策略 / 新赛季承接","date":"2026-12-03","title":"Draft Showdown连续回落至第57","summary":"Season 4开启后产品已连续两日下降，今日再降7位。","impact":"新赛季同窗未形成持续高位，当前按榜尾风险而非长期趋势处理。","source":"Apple App Store","url":"https://apps.apple.com/us/app/id6743368869"},
]
for index, item in enumerate(news, 1):
    item["rank"] = index

closing = [
    {"type":"判断","title":"iOS轮换扩大，Google仍相对稳定","detail":"Google 1进1出，iOS 6进6出；iOS进入产品集中在#21—#59，既有版本窗口，也有明显榜尾轮换。"},
    {"type":"判断","title":"卡牌产品成为今日主要进入群体","detail":"MARVEL SNAP双端回榜，Hearthstone与Pokémon Champions进入iOS；版本节点可核验，但单日榜位仍不足以证明长期品类趋势。"},
    {"type":"判断","title":"同产品跨端分化仍然明显","detail":"Arknights在Google上升但iOS掉榜，Game of Thrones: Conquest两端方向相反；美国双商店必须继续独立判断。"},
    {"type":"关注","title":"下一有效快照：核验六款iOS进入产品","detail":"重点观察Pokémon Champions、Hearthstone、MARVEL SNAP能否守住前30，以及Bloons、TFT、Last Shelter能否连续留榜。"},
    {"type":"关注","title":"未来2个工作日：复核节日活动退潮","detail":"Kingshot与Whiteout活动于12月3日前后收尾；若仍稳定双端前二，长期存量盘支撑判断会增强。"},
    {"type":"关注","title":"下一快照：观察Top Heroes与Draft Showdown榜尾风险","detail":"两款分别位于#60与#57；若退出TOP60，需区分短期活动承接结束与新品/赛季生命周期。"},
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
    "date": DATE, "timezone": "Asia/Shanghai", "title": "卡牌产品集中回榜，iOS六进六出",
    "summary": "较12月2日前一有效快照，Google Play 1进1出，State of Survival上升6位、Last Shelter: War Z下降6位；iOS 6进6出，Hearthstone、MARVEL SNAP与Pokémon Champions进入前30，Game of Thrones: Conquest下降9位。精确90天基准可用，Google有1款新品、12款飙升，iOS有2款新品、10款飙升。",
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
