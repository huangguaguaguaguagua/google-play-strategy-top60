#!/usr/bin/env python3
"""Build the 2026-12-18 market brief, archive and local icon bundles."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE, STAMP, PREV, BASELINE = "2026-12-18", "20261218", "20261217", "2026-09-19"


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def save(path, value):
    (ROOT / path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


google, old_google = load(f"data/games-{STAMP}.json"), load(f"data/games-{PREV}.json")
ios, old_ios = load(f"data/ios-games-{STAMP}.json"), load(f"data/ios-games-{PREV}.json")
gh, ih = load(f"data/history/google-play/{DATE}.json"), load(f"data/history/ios/{DATE}.json")
revenue = load("data/sensortower-global-strategy-revenue-latest.json")


def trend_map(prefix, rows, key, stamp):
    by_rank = load(f"data/{prefix}trends-{stamp}.json")
    return {str(row[key]): by_rank[str(row["rank"])] for row in rows}


gt = trend_map("", google, "packageName", STAMP)
ogt = trend_map("", old_google, "packageName", PREV)
it = trend_map("ios-", ios, "appId", STAMP)
oit = trend_map("ios-", old_ios, "appId", PREV)

analyses = {
    "com.farlightgames.samo.gp": "Call of Dragons回到Google #59；成熟4X仍以巨兽战场、自由行军和联盟战争承接。本次只确认榜尾回归，未发现可确认的单一新增运营节点。",
    "com.cyberjoy.galaxydefense": "Galaxy Defense回到Google #60，iOS同期为#57；双端都贴近截线，先按塔防/肉鸽产品的短期回榜信号处理。",
    "com.YoStarEN.Arknights": "Arknights从Google #59掉榜，但iOS回到#38；12月17日官方开启Bolívar Diagnosed活动，跨端反向说明不能把活动窗口直接等同于双端同步提升。",
    "com.a3.topgirl.gplay": "Top Girl由Google #33直接掉出TOP60；未发现可确认的单一版本或活动原因，需要下个有效快照判断是抓取日波动还是持续回落。",
    "com.Sunborn.SnqxExilium.Glo": "GIRLS' FRONTLINE 2由Google #25降至#48；二周年内容窗口后的单日回吐明显，但一个快照不足以判断活动承接结束。",
    "6450099588": "BrownDust2回到iOS #36；12月16日更新、3.5周年投票和新皮肤是可核验同窗节点，仍需后续快照区分活动峰值与稳定回升。",
    "1464872022": "Arknights回到iOS #38、同时退出Google；12月17日新故事集和限时寻访提供活动候选，但跨端表现分化。",
    "6755173751": "Evo Defense回到iOS #52；当前仍在榜尾轮换区，未发现可确认的单一重大转折。",
    "1540557475": "Last Fortress回到iOS #56，Google同期为#44；成熟末日4X仍由基地、英雄与联盟存量盘支撑，本次只记截线回榜。",
    "1529067679": "Warpath回到iOS #60；成熟军事4X压线进入，未发现足以解释本次名次的确定性新节点。",
    "1118115766": "Bloons TD 6从iOS #57掉榜；买断制塔防长期依赖内容和核心用户，本次仅是分类畅销榜截线退出。",
    "1411917616": "Rise of Castles昨日回到iOS #53后立即掉榜，而Google仍为#21；一天回榜未形成承接，跨端差距继续扩大。",
    "1274354704": "Guns of Glory从iOS #60掉榜，Google却升至#30；成熟4X的双端收入窗口明显不同，禁止用Google改善替代iOS判断。",
    "1058528141": "War Machines昨日回到iOS #58后立即掉榜；一次榜尾进入未形成连续留榜，仍按短期轮换处理。",
    "1554247785": "Yu-Gi-Oh! Master Duel昨日回到iOS #55后再次掉榜；12月卡表窗口未形成连续榜位承接。",
    "6751086804": "Dragon Traveler上升17位至iOS #22；12月17日开启Tohka Yatogami限定召唤和主题活动，与上涨同窗，但因果仍待后续快照验证。",
    "1181774280": "Fire Emblem Heroes下降15位至iOS #50；Book XI活动仍在进行，名次回落说明内容上线与即时付费榜并非持续同向。",
    "6476261995": "Age of Empires Mobile下降13位至iOS #58；产品已接近截线，当前未找到可确认的单一新原因。",
    "1241932094": "Last Day on Earth上升12位至iOS #39；成熟生存产品回到中段，但没有明确节点时只作为待验证回补信号。",
    "1642607669": "Game of Thrones: Dragonfire上升10位至iOS #20；单日进入前20有分析价值，但未发现可确认的当日重大节点。",
}


def cards_for(current, previous, key, store, current_trends, previous_trends):
    now, old = {str(x[key]): x for x in current}, {str(x[key]): x for x in previous}
    chosen = set(now) ^ set(old)
    chosen |= {x for x in set(now) & set(old) if abs(old[x]["rank"] - now[x]["rank"]) >= 9}
    result = []
    for product_id in sorted(chosen, key=lambda x: ((now.get(x) or old[x])["rank"], x)):
        cur, prev = now.get(product_id), old.get(product_id)
        if cur and not prev:
            change_type, label = "entry", f"进入/回榜 #{cur['rank']}"
        elif prev and not cur:
            change_type, label = "exit", f"从 #{prev['rank']} 掉榜"
        else:
            delta = prev["rank"] - cur["rank"]
            change_type = "up" if delta > 0 else "down"
            label = f"{'上升' if delta > 0 else '下降'} {abs(delta)} 位至 #{cur['rank']}"
        game = cur or prev
        trend = (current_trends if cur else previous_trends).get(product_id, {})
        signal = trend.get("sections", {}).get("turningPoints") or "未发现可确认的近期重大转折。"
        result.append({
            "store": store, "productId": product_id, "gameName": game["gameName"],
            "currentRank": cur and cur["rank"], "previousRank": prev and prev["rank"],
            "changeType": change_type, "changeLabel": label,
            "analysis": analyses.get(product_id, f"{game['gameName']}{label}；{signal} 本次仅作待验证信号。"),
            "iconKey": f"{store}:{product_id}", "assetRank": game["assetRank"],
        })
    return result


google_cards = cards_for(google, old_google, "packageName", "googlePlay", gt, ogt)
ios_cards = cards_for(ios, old_ios, "appId", "ios", it, oit)
cards = google_cards + ios_cards


def asset_map(manifest_path):
    values = {}
    for filename in load(manifest_path)["files"]:
        values.update(load("assets/" + filename))
    return values


ga, ia = asset_map("assets/manifest.json"), asset_map("assets/ios-manifest.json")
icon_values = {}
for card in cards:
    source = ga if card["store"] == "googlePlay" else ia
    icon_values[card["iconKey"]] = source[f"{int(card['assetRank']):02d}_icon"]
bundles = []
for index in range(0, len(icon_values), 5):
    filename = f"market-icons-{STAMP}-{index // 5 + 1:02d}.json"
    save("assets/" + filename, dict(list(icon_values.items())[index:index + 5]))
    bundles.append("assets/" + filename)

news = [
    {"category":"全球收入 / 官方月榜","date":"2026-12","title":"Sensor Tower最新官方完整榜仍为2026年11月期","summary":"本次工作日仅检查一次官方博客，未发现12月期Worldwide Top 10。","impact":"继续保留11月真实统计期和策略子集，不使用第三方中途榜或自算动能。","source":"Sensor Tower官方","url":revenue["sourceUrl"]},
    {"category":"塔防RPG / 官方活动","date":"2026-12-17","title":"Arknights开启Bolívar Diagnosed故事集与限时寻访","summary":"官方同步开放故事集、Deterministic Chaos寻访、Holographic Combat Matrix Batch#2及自动作战优化。","impact":"产品iOS回榜#38但Google掉榜，活动窗口与两端榜位出现分化。","source":"Arknights官方","url":"https://www.arknights.global/news/5338"},
    {"category":"RPG / 周年运营","date":"2026-12-17","title":"BrownDust2承接3.5周年投票、新皮肤与更新窗口","summary":"官方公告显示3.5周年投票半决赛、新特殊皮肤及12月16日更新已上线。","impact":"产品回到iOS #36，可列为周年活动承接候选，但尚不能确认长期趋势。","source":"BrownDust2官方","url":"https://www.browndust2.com/en-us/news/"},
    {"category":"IP联动 / 限定召唤","date":"2026-12-17","title":"Dragon Traveler开启Tohka Yatogami限定活动","summary":"官方更新后开启限定召唤、The Princess's Feast主题活动与专属成长奖励。","impact":"产品同日上升17位至iOS #22，是本日最强活动窗口候选信号。","source":"Dragon Traveler官方","url":"https://www.youtube.com/channel/UCHqRzthWpn_wtwDuYuTMRkw"},
    {"category":"战棋RPG / 长线内容","date":"2026-12-18","title":"Fire Emblem Heroes仍处Book XI活动期但榜位回落","summary":"Book XI登录、任务、召唤与Aether Raids内容持续至12月21日。","impact":"产品iOS下降15位至#50，说明活动仍在并不代表付费榜持续走强。","source":"Nintendo官方","url":"https://fire-emblem-heroes.com/en/"},
    {"category":"头部SLG / 双榜","date":"2026-12-18","title":"Kingshot连续第二个有效快照保持双端榜首","summary":"Google与iOS均为#1；官方产品定位继续强调城镇发展、防御、资源与联盟竞争。","impact":"类Thronefall塔防获量层承接城镇经营和联盟4X的头部稳定性继续增强。","source":"Century Games官方","url":"https://www.centurygames.com/games/kingshot/"},
    {"category":"IP策略 / 活动窗口","date":"2026-12-16","title":"Game of Thrones: Conquest公布12月王座战争解锁安排","summary":"官方公布War for the Throne与Rebellion Weekends相关SOP解锁时间。","impact":"产品本日继续下降至iOS #54，活动公告与即时榜位仍未形成同向关系。","source":"Game of Thrones: Conquest官方","url":"https://www.gotconquest.com/news/2026/12/16/upcoming-sop-unlocks-december-war-for-the-throne-and-rebellion-weekends/"},
    {"category":"4X / 联盟活动","date":"2026-12-08","title":"Infinity Kingdom 3.0.2的联盟活动窗口继续承接","summary":"官方版本加入Warfront Breakthrough、队伍预设与既有活动调整。","impact":"产品Google #24、iOS #25，双端中段位置接近，适合继续观察版本后的稳定度。","source":"Infinity Kingdom官方论坛","url":"https://forum.gtarcade.com/topic/264600"},
    {"category":"并购 / 长线运营","date":"2026-12-09","title":"DECA以3000万美元收购Stillfront成熟游戏资产组合","summary":"交易包含Battle Pirates、War Commander等长线产品，并计划在约六个月过渡期内接管运营。","impact":"以精细化买量和技术平台延长成熟产品生命周期的行业路径继续强化。","source":"Embracer Group官方","url":"https://www.embracer.com/releases/deca-group-acquires-bitlife-and-a-portfolio-of-established-games-from-stillfront/"},
    {"category":"公司战略 / 软启动","date":"2026-12-09","title":"Stillfront结束战略审查并收缩北美与软启动项目","summary":"公司出售北美资产，并决定不将软启动中的Supremacy: Warhammer 40,000推向全球。","impact":"题材和IP不足以替代软启动留存、付费与规模化获量验证。","source":"Stillfront官方","url":"https://www.stillfront.com/en/stillfront-divests-its-north-american-games-and-concludes-the-strategic-review/"},
]
for rank, item in enumerate(news, 1):
    item["rank"] = rank

closing = [
    {"type":"判断","title":"Google席位稳定但出现两次大幅回吐","detail":"Google 2进2出；GFL2下降23位、Top Girl由#33直接掉榜，波动不再只集中于最后几名。"},
    {"type":"判断","title":"iOS活动窗口对产品的承接明显分化","detail":"Dragon Traveler +17、BrownDust2与Arknights回榜；Fire Emblem却在Book XI活动期下降15位，不能把“有活动”直接写成增长。"},
    {"type":"判断","title":"双端差异在成熟产品上继续扩大","detail":"Arknights退出Google但进入iOS，Guns of Glory退出iOS却升至Google #30；两端必须独立判断。"},
    {"type":"关注","title":"未来2个有效快照：验证三款活动候选","detail":"若Dragon Traveler守住TOP30、BrownDust2与Arknights守住TOP45，才提高活动承接判断；否则按短期峰值处理。"},
    {"type":"关注","title":"下个有效快照：复核Google中段冲击","detail":"重点看GFL2能否从#48回补，以及Top Girl是否快速回榜；两者决定本日大幅回吐是单日噪声还是持续信号。"},
    {"type":"关注","title":"未来1—2个有效快照：检查iOS榜尾一日回榜","detail":"Rise of Castles、Master Duel与War Machines昨日进入后今日全部掉榜；需观察是否继续出现同类截线轮换。"},
]


def status(rows):
    return {
        "top60": 60,
        "newRelease90d": sum(x["comparison90d"]["status"] == "new" for x in rows),
        "surge90d": 0,
        "pending90d": sum(x["comparison90d"]["status"] == "pending" for x in rows),
        "baselineAvailable": False,
        "baselineDate": BASELINE,
    }


brief = {
    "date": DATE, "timezone": "Asia/Shanghai", "title": f"{DATE} 美国区策略手游双端市场日报",
    "summary": "相较12月17日有效快照，Google 2进2出、iOS 5进5出；2026-09-19精确90天基准缺失，较老产品内部pending。活动窗口对Dragon Traveler、Arknights与Fire Emblem的榜位承接明显分化。",
    "rankingSources": {"googlePlay": f"data/games-{STAMP}.json", "ios": f"data/ios-games-{STAMP}.json"},
    "previousRankingSources": {"googlePlay": f"data/games-{PREV}.json", "ios": f"data/ios-games-{PREV}.json"},
    "iconBundle": bundles[0], "iconOverrideBundles": bundles[1:],
    "rankingDynamics": {
        "googlePlay": {"label":"Google Play · Android","sourceTime":f"北京时间 {gh['sourceCapturedAt']} 直连抓取","anchors":"榜单锚点：#1 Kingshot · #25 The Grand Mafia · #60 Galaxy Defense","products":google_cards},
        "ios": {"label":"App Store · iPhone/iOS","sourceTime":f"Apple RSS updated={ih['sourceUpdated']}（北京时间榜单日期 {ih['dataDate']}）","anchors":"榜单锚点：#1 Kingshot · #25 Infinity Kingdom · #60 Warpath","products":ios_cards},
    },
    "newsMethod": "编辑热度：按时效、厂商/IP体量、双榜关联度与品类影响综合排序；不是第三方阅读量或舆情指数。",
    "marketNews": news, "closing": closing, "globalStrategyRevenue": revenue,
    "status": {"googlePlay": status(google), "ios": status(ios)},
    "sources": [
        {"label":"Google Play美国区策略畅销榜直连","url":gh["sourceUrl"],"capturedAt":gh["sourceCapturedAt"]},
        {"label":"Apple官方美国区iPhone策略畅销RSS","url":ih["sourceUrl"],"updated":ih["sourceUpdated"],"sourceDateBeijing":ih["dataDate"]},
        {"label":"Sensor Tower全球收入榜中的策略产品","url":revenue["sourceUrl"],"period":revenue["period"],"estimateAsOf":revenue["estimateAsOf"]},
    ],
    "downloads": {"markdown":f"reports/{DATE}.md","json":f"data/market-brief-{STAMP}.json"},
}


def markdown(value):
    lines = [f"# {DATE} 美国区策略手游双端市场日报", "", value["summary"], "", "## 数据源与口径", "", f"- Google Play：`{gh['sourceCapturedAt']}`（北京时间直连抓取）", f"- Apple App Store：RSS `updated={ih['sourceUpdated']}`，北京时间榜单日期 `{ih['dataDate']}`", f"- 90天基准：{BASELINE}无完整快照；近90天新品照常识别，较老产品内部pending、页面按常规展示。", "", "## 1. 双榜当日异动产品", ""]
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
entry = {"date":DATE,"title":brief["title"],"summary":brief["summary"],"markdown":brief["downloads"]["markdown"],"json":brief["downloads"]["json"]}
manifest["updated"] = DATE
manifest["reports"] = sorted([entry] + [x for x in manifest["reports"] if x["date"] != DATE], key=lambda x:x["date"], reverse=True)
save("reports/manifest.json", manifest)
for stable, versioned in (("data/games.json",f"data/games-{STAMP}.json"),("data/ios-games.json",f"data/ios-games-{STAMP}.json"),("data/enrichment.json",f"data/enrichment-{STAMP}.json"),("data/ios-enrichment.json",f"data/ios-enrichment-{STAMP}.json"),("data/trends.json",f"data/trends-{STAMP}.json"),("data/ios-trends.json",f"data/ios-trends-{STAMP}.json")):
    save(stable, load(versioned))
print(f"Wrote {len(cards)} product cards, {len(news)} news items and {len(bundles)} icon bundles")
