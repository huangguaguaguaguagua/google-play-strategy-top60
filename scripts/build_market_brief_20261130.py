#!/usr/bin/env python3
"""Build the 2026-11-30 market brief, archive report and local icon bundles."""

from datetime import datetime
import json
from pathlib import Path
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parents[1]
DATE, STAMP, PREV, BASELINE = "2026-11-30", "20261130", "20261127", "2026-09-01"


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
    card("googlePlay", "com.bw.ud.googleplay", "entry", "Sea War: Uboat Raid进入#47，iOS同步升至#38；商品页显示其11月仍有更新，但三天跨度只构成待验证信号，不能直接归因。"),
    card("googlePlay", "com.tap4fun.kissofwar.googleplay", "entry", "Kiss of War: Dead Blood回榜#56，与Sea War属于相近产品体系；当前仍在后五名，先按榜尾回榜观察。"),
    card("googlePlay", "com.wondergames.warpath.gp", "exit", "Warpath前一有效快照#53后掉榜；缺少对应的明确新节点，不将周末跨度解释为长期下滑。"),
    card("googlePlay", "com.YoStarEN.Arknights", "exit", "Arknights前一有效快照#59后掉榜，延续末二位风险；成熟产品单次退出不等同生命周期衰退。"),
    card("googlePlay", "com.igg.android.lordsmobile", "up", "Lords Mobile上升10位至#27，iOS同步上升10位至#50；双端方向一致，但尚未找到足以解释幅度的单一官方节点。"),
    card("googlePlay", "com.proximabeta.aoemobile", "up", "Age of Empires Mobile上升8位至#44，而iOS下降6位至#41；跨端方向相反，暂不归因于共同版本活动。"),
    card("googlePlay", "com.greenmushroom.boomblitz.gp", "up", "Top Heroes上升6位至#30，iOS本期未进入TOP60；Google端改善需连续快照确认。"),
    card("googlePlay", "com.Sunborn.SnqxExilium.Glo", "down", "GIRLS' FRONTLINE 2继上一期大跌后再下降15位至#49，已进入后12名；这是连续风险信号，但仍不直接推断长期衰退。"),
    card("googlePlay", "com.riotgames.league.wildrift", "down", "Wild Rift下降11位至#55，iOS仍未回榜；其为MOBA交叉分类，只记录双端走弱，不扩写为核心SLG趋势。"),
    card("googlePlay", "com.kingsgroup.sos", "down", "State of Survival下降6位至#54，进入后七名风险区；成熟末日SLG需观察下次快照是否回稳。"),
]


ios_products = [
    card("ios", "6743368869", "entry", "Draft Showdown进入#33；App Store版本资料显示11月30日开启Season 4与新Draft Pass，榜位与新赛季同窗，暂列活动峰值候选。"),
    card("ios", "1570095804", "entry", "Kingdom Guard回榜#45；前一有效快照刚掉榜，本次更像榜尾以上的短期回补，仍需连续留榜确认。"),
    card("ios", "1181774280", "entry", "Fire Emblem Heroes回榜#47；成熟战术RPG从前一快照掉榜后回归，暂按榜尾轮换而非长期反转。"),
    card("ios", "1153461915", "entry", "Idle Heroes进入#55，处后六名；没有核验到能解释本次进入的明确重大节点，先记待验证信号。"),
    card("ios", "1058528141", "entry", "War Machines进入#58，属于榜尾风险位置；单次进入不足以说明军事题材重新升温。"),
    card("ios", "1611722542", "entry", "Kingdom Clash进入#59，紧邻榜尾；应优先观察下一快照能否留榜。"),
    card("ios", "6444112366", "exit", "Limbus Company前一有效快照#33后掉榜，说明11月26日更新同窗未转化为连续留榜证据。"),
    card("ios", "1554247785", "exit", "Yu-Gi-Oh! Master Duel前一有效快照#36后掉榜；卡牌产品周末波动较大，单次退出只作待验证信号。"),
    card("ios", "6776076449", "exit", "近90天新品Plants on Fire从#53掉榜，首发验证期承接继续走弱；仍不推演其未来表现。"),
    card("ios", "6760406772", "exit", "Last Shelter: War Z从#54掉榜，前一回榜没有形成连续留存；公司最终归属仍维持疑似标注。"),
    card("ios", "6755173751", "exit", "Evo Defense从#57掉榜，兑现上一期后四名风险；仍处新品早期观察阶段。"),
    card("ios", "1342290011", "exit", "Last Shelter: Survival从#59掉榜，而Google升至#58；同产品跨端表现继续分化。"),
    card("ios", "1371565796", "up", "RAID: Shadow Legends上升23位至#23，为iOS最大涨幅；11.90版本与回流计划是可核验背景，但周末跨度不能证明直接驱动。"),
    card("ios", "6741674823", "up", "Watcher of Realms - US上升15位至#28，离开榜尾进入中段；美国专属包仍按Skystone与沐瞳产品体系归属。"),
    card("ios", "1071976327", "up", "Lords Mobile上升10位至#50，Google同步升10位至#27；双端一致改善值得后续两次快照复核。"),
    card("ios", "1496227521", "up", "Magic: The Gathering Arena上升9位至#22，进入前25；卡牌策略与核心4X分开观察。"),
    card("ios", "1035712810", "down", "Game of Thrones: Conquest回落31位至#56，前一期+28的涨幅基本消退，更接近短期活动脉冲。"),
    card("ios", "1575590830", "down", "The Tower下降13位至#54，进入后七名；暂未发现可确认的单一重大转折。"),
    card("ios", "6751086804", "down", "Dragon Traveler下降12位至#51，前一期回榜后未延续改善；仍按短期回榜信号处理。"),
    card("ios", "1642607669", "down", "Game of Thrones: Dragonfire下降12位至#27，与Conquest同向回落；周末跨度只支持活动后回吐判断。"),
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
    {"category":"卡牌策略 / 新赛季","date":"2026-11-30","title":"Draft Showdown开启Season 4","summary":"App Store版本资料列出Season 4、新Draft Pass、新Epic单位及赛季末双倍Hearts。","impact":"产品本期iOS进入#33；新赛季与进榜同窗，但是否形成持续收入支撑需后续快照验证。","source":"Apple App Store","url":"https://apps.apple.com/us/app/id6743368869"},
    {"category":"RPG策略 / 版本更新","date":"2026-11-10","title":"RAID: Shadow Legends发布11.90版本","summary":"Plarium官方资料列出Boss与阵营战争调整、后台多战、传奇英雄系统和Relic保底等更新。","impact":"RAID本期iOS上升23位至#23；版本与回流计划可作背景，但不能据单期榜位证明因果。","source":"Plarium官方论坛","url":"https://forum.plarium.com/raid-shadow-legends/843_news/43851_new-update-version-11-90-0/"},
    {"category":"双端异动 / 长线SLG","date":"2026-11-30","title":"Lords Mobile双端均上升10位","summary":"官方商店页仍以王国建设、英雄与联盟战争为核心，本期Google升至#27、iOS升至#50。","impact":"方向一致值得观察，但缺少可确认的单一新节点，先记待验证信号。","source":"Google Play美国区商品页","url":"https://play.google.com/store/apps/details?id=com.igg.android.lordsmobile&hl=en_US&gl=US"},
    {"category":"长线4X / 活动回吐","date":"2026-11-30","title":"Game of Thrones: Conquest回吐前一期涨幅","summary":"官方11月版本与War for the Throne活动窗口可核验；产品本期iOS从#25降至#56。","impact":"前一期+28未形成连续高位，更接近短期活动脉冲，而非长期趋势确认。","source":"Game of Thrones: Conquest官方","url":"https://www.gotconquest.com/news/2026/11/17/release-notes-2026_11/"},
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


google_history = load(f"data/history/google-play/{DATE}.json")
ios_history = load(f"data/history/ios/{DATE}.json")
revenue = load("data/sensortower-global-strategy-revenue-latest.json")
ios_source_date = datetime.fromisoformat(ios_history["sourceUpdated"].replace("Z", "+00:00")).astimezone(ZoneInfo("Asia/Shanghai"))


def anchors(rows):
    return " · ".join(f"#{rank} {rows[rank - 1]['gameName']}" for rank in (1, 25, 60))


def count_status(store, status):
    return sum(row["comparison90d"]["status"] == status for row in datasets[store]["now"])


brief = {
    "date": DATE, "timezone": "Asia/Shanghai", "title": "iOS六进六出，活动承接分化",
    "summary": "较11月27日前一有效快照，Google Play 2进2出，Lords Mobile上升10位、GIRLS' FRONTLINE 2再降15位；iOS 6进6出，RAID上升23位，Game of Thrones: Conquest回落31位。精确90天基准恢复，两端各有10款飙升，Google有1款、iOS有2款近90天新品。",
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
