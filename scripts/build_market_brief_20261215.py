#!/usr/bin/env python3
"""Build the 2026-12-15 market brief, archive and local icon bundles."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE, STAMP, PREV, BASELINE = "2026-12-15", "20261215", "20261214", "2026-09-16"


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def save(path, value):
    (ROOT / path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


google, old_google = load(f"data/games-{STAMP}.json"), load(f"data/games-{PREV}.json")
ios, old_ios = load(f"data/ios-games-{STAMP}.json"), load(f"data/ios-games-{PREV}.json")
gh, ih = load(f"data/history/google-play/{DATE}.json"), load(f"data/history/ios/{DATE}.json")
revenue = load("data/sensortower-global-strategy-revenue-latest.json")


def trends(prefix, rows, key, stamp):
    by_rank = load(f"data/{prefix}trends-{stamp}.json")
    return {str(row[key]): by_rank[str(row["rank"])] for row in rows}


gt, ogt = trends("", google, "packageName", STAMP), trends("", old_google, "packageName", PREV)
it, oit = trends("ios-", ios, "appId", STAMP), trends("ios-", old_ios, "appId", PREV)

overrides = {
    "com.YoStarEN.Arknights": "Arknights进入Google #58，属于成熟产品回榜而非新发行；当前仅能确认榜尾回榜信号，未发现可将其归因于单一活动的充分证据。",
    "com.gtarcade.ioe.global": "Infinity Kingdom由Google #44升至#33、iOS由#38升至#23，双端同向上升；3.0.2版本窗口与异动同窗，但仍需后续有效快照验证承接。",
    "1235601864": "Summoners War由iOS #45升至#21；12月运营内容与上升同窗，但一次日榜位移不能直接证明活动效果。",
    "1599393571": "Infinity Kingdom由iOS #38升至#23，同时Google升至#33；双端同向是较强待验证信号，仍不等同于长期趋势。",
    "6737197238": "Kingdom Clash进入iOS #43，位于中后段；当前按回榜信号处理，未发现可确认的单一重大转折。",
    "6756003594": "Galaxy Defense进入iOS #46，仍在榜尾风险区；上线时间较短，继续按首发验证阶段观察。",
    "1540339328": "Rise of Castles回到iOS #50；Google同期位于#24，跨端排名差异明显，不能用Android表现替代iOS判断。",
    "1470664587": "Last Fortress回到iOS #55，Google同步升至#50；两端均接近截线，当前更接近回榜与榜尾风险信号。",
    "1348957988": "Last Shelter回到iOS #56；成熟4X产品在截线附近再入榜，未发现可确认的新增重大转折。",
    "1611014885": "Forge Master由iOS #31降至#42；单日下移先记为待验证信号，不能据此断言长线衰退。",
    "1595826387": "Age of Empires Mobile由iOS #41降至#52，进入榜尾风险区；平台扩展是长期节点，不能直接解释本次位移。",
    "1078618802": "Top War由iOS #50降至#60，已触及截线；Google同步降至#45，需观察下个有效快照是否掉榜。",
    "1354260888": "万国觉醒由iOS #22降至#31；近期素材仍以城建资源与真实会战为主，单日下降不覆盖其长期运营判断。",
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
            change_type, label = ("up" if delta > 0 else "down"), f"{'上升' if delta > 0 else '下降'} {abs(delta)} 位至 #{cur['rank']}"
        game = cur or prev
        trend = (current_trends if cur else previous_trends).get(product_id, {})
        signal = trend.get("sections", {}).get("turningPoints") or "未发现可确认的近期重大转折。"
        analysis = overrides.get(product_id, f"{game['gameName']}{label}；{signal} 本次仅作待验证信号。")
        result.append({"store":store,"productId":product_id,"gameName":game["gameName"],"currentRank":cur and cur["rank"],"previousRank":prev and prev["rank"],"changeType":change_type,"changeLabel":label,"analysis":analysis,"iconKey":f"{store}:{product_id}","assetRank":game["assetRank"]})
    return result


google_cards = cards_for(google, old_google, "packageName", "googlePlay", gt, ogt)
ios_cards = cards_for(ios, old_ios, "appId", "ios", it, oit)
cards = google_cards + ios_cards


def assets(path):
    values = {}
    for filename in load(path)["files"]:
        values.update(load("assets/" + filename))
    return values


ga, ia, icon_values = assets("assets/manifest.json"), assets("assets/ios-manifest.json"), {}
for card in cards:
    icon_values[card["iconKey"]] = (ga if card["store"] == "googlePlay" else ia)[f"{int(card['assetRank']):02d}_icon"]
bundles = []
for index in range(0, len(icon_values), 5):
    filename = f"market-icons-{STAMP}-{index // 5 + 1:02d}.json"
    save("assets/" + filename, dict(list(icon_values.items())[index:index + 5]))
    bundles.append("assets/" + filename)

news = [
    {"category":"全球收入 / 官方月榜","date":"2026-12","title":"Sensor Tower最新官方月榜仍为2026年11月期","summary":"官方博客最新完整Worldwide Top 10仍为11月期；本次工作日检查未发现新一期。","impact":"继续保留真实月份与策略子集，不用第三方12月中途榜替代官方月榜。","source":"Sensor Tower官方","url":revenue["sourceUrl"]},
    {"category":"双端异动 / 4X","date":"2026-12-15","title":"Infinity Kingdom双端同步上升","summary":"相较12月14日，Google升11位至#33，iOS升15位至#23。","impact":"双端同向强于单端波动，但仍需连续快照确认是否由版本窗口稳定承接。","source":"当日双榜官方源","url":"https://forum.gtarcade.com/topic/264600"},
    {"category":"长线运营 / RPG策略","date":"2026-12-15","title":"Summoners War升至iOS #21","summary":"产品单日上升24位；官方12月开发与运营计划仍在推进。","impact":"大幅日变动可能是活动峰值，但没有充分证据时不把名次变化直接归因于单一活动。","source":"Summoners War官方","url":"https://www.summonerswar.com/de/skyarena/news/list/7184?category=event"},
    {"category":"4X / 版本更新","date":"2026-12-01","title":"万国觉醒推进Roman Conquest赛季内容","summary":"版本预览包含新征服赛季叙事、城市争夺与联盟结构战。","impact":"iOS本日回落至#31，版本节点与单日名次不能直接建立因果，后续看真实会战内容承接。","source":"Rise of Kingdoms官方资料","url":"https://www.youtube.com/@RiseofKingdoms"},
    {"category":"并购 / 长线运营","date":"2026-12-09","title":"DECA Group收购Stillfront成熟游戏资产组合","summary":"Embracer披露DECA以3000万美元收购BitLife及一组成熟移动与在线游戏资产。","impact":"专业团队接管成熟产品、延长生命周期的行业路径继续强化。","source":"Embracer Group官方","url":"https://embracer.com/releases/deca-group-acquires-bitlife-and-a-portfolio-of-established-games-from-stillfront/"},
    {"category":"公司战略 / 软启动","date":"2026-12-09","title":"Stillfront结束战略审查并调整产品组合","summary":"Stillfront披露北美资产处置与产品组合调整，包含对软启动项目的取舍。","impact":"强IP与策略标签仍须通过软启动期留存、付费和规模化发行验证。","source":"Stillfront官方","url":"https://www.stillfront.com/en/stillfront-divests-its-north-american-games-and-concludes-the-strategic-review/"},
    {"category":"战术策略 / 区域发行","date":"2026-12-01","title":"Three Kingdoms: Tactical Edition推进亚洲区域发行","summary":"Qookka的三国战棋产品在部分亚洲市场上线，并结合Final Fantasy Tactics联动内容。","impact":"战棋SLG继续借成熟IP与区域发行降低获量门槛，但尚不能外推至美国榜表现。","source":"发行信息汇总","url":"https://thisisgamesea.com/game/new-mobile-games-december-2026/"},
    {"category":"策略IP / 平台扩展","date":"2026-12-07","title":"Age of Empires年度回顾确认Mobile PC Edition扩展","summary":"World’s Edge确认Age of Empires Mobile PC Edition扩展至Steam、Microsoft Store与Game Pass。","impact":"平台扩展是长期运营节点；本日iOS降至#52，不能据此判断扩展成败。","source":"Age of Empires官方","url":"https://www.ageofempires.com/news/age-of-empires-franchise-2026-update-a-look-back-and-a-look-forward"},
    {"category":"IP联动 / 头部运营","date":"2026-11-23","title":"MONOPOLY GO!公布Avengers: Doomsday联动","summary":"Scopely宣布Marvel高认知角色进入限时联动。","impact":"头部产品继续组合强IP、限时收集和社交竞赛制造付费节点。","source":"Scopely官方","url":"https://www.scopely.com/en/news/scopely-partners-with-marvel-for-monopoly-go-and-avengers-doomsday-crossover"},
    {"category":"全球市场 / 月度观察","date":"2026-12","title":"Sensor Tower指出11月收入榜由成熟产品和节庆活动共同驱动","summary":"官方报告称11月全球App Store与Google Play手游消费者支出约60亿美元，并排除第三方Android商店。","impact":"周年、电竞节点和IP联动仍是年末成熟产品的主要运营工具，但不能替代单品官方数据。","source":"Sensor Tower官方","url":revenue["sourceUrl"]},
]
for rank, item in enumerate(news, 1):
    item["rank"] = rank

closing = [
    {"type":"判断","title":"iOS榜面波动显著高于Google","detail":"Google仅1进1出且主要位移集中在Infinity Kingdom；iOS有5进5出并出现多款9位以上变化，单日结果更应按待验证信号处理。"},
    {"type":"判断","title":"Infinity Kingdom形成双端同向信号","detail":"Google升至#33、iOS升至#23，是当日最清晰的跨端共同变化；仍需连续有效快照确认版本窗口后的留存承接。"},
    {"type":"判断","title":"榜尾成熟4X发生轮换","detail":"Last Fortress、Last Shelter与Rise of Castles回到iOS榜尾，Top War降至#60；这更像截线附近轮换，尚非长期复苏或衰退结论。"},
    {"type":"关注","title":"未来1—2个有效快照：验证Infinity Kingdom","detail":"若两端继续保持Google TOP35、iOS TOP25，再提高持续性判断；若快速回落则按活动峰值处理。"},
    {"type":"关注","title":"下个有效快照：检查iOS五款回榜产品","detail":"观察Kingdom Clash、Galaxy Defense、Rise of Castles、Last Fortress与Last Shelter是否连续在榜，尤其#50以后产品。"},
    {"type":"关注","title":"未来两个有效快照：复核Top War与万国觉醒","detail":"Top War若跌出iOS TOP60、万国觉醒继续低于#30，才把本日下移升级为连续风险信号。"},
]


def status(rows):
    return {"top60":60,"newRelease90d":sum(x["comparison90d"]["status"] == "new" for x in rows),"surge90d":sum(x["comparison90d"]["status"] == "surge" for x in rows),"pending90d":sum(x["comparison90d"]["status"] == "pending" for x in rows),"baselineAvailable":True,"baselineDate":BASELINE}


brief = {
    "date":DATE,"timezone":"Asia/Shanghai","title":f"{DATE} 美国区策略手游双端市场日报",
    "summary":"相较12月14日有效快照，Google 1进1出、iOS 5进5出；2026-09-16精确90天基准可用。Infinity Kingdom双端同步上升，iOS榜尾成熟4X集中轮换。",
    "rankingSources":{"googlePlay":f"data/games-{STAMP}.json","ios":f"data/ios-games-{STAMP}.json"},"previousRankingSources":{"googlePlay":f"data/games-{PREV}.json","ios":f"data/ios-games-{PREV}.json"},
    "iconBundle":bundles[0],"iconOverrideBundles":bundles[1:],
    "rankingDynamics":{
        "googlePlay":{"label":"Google Play · Android","sourceTime":f"北京时间 {gh['sourceCapturedAt']} 直连抓取","anchors":"榜单锚点：#1 Evony · #25 The Grand Mafia · #60 Call of Dragons","products":google_cards},
        "ios":{"label":"App Store · iPhone/iOS","sourceTime":f"Apple RSS updated={ih['sourceUpdated']}（北京时间榜单日期 {ih['dataDate']}）","anchors":"榜单锚点：#1 Whiteout Survival · #25 Police Chief · #60 Top War","products":ios_cards}},
    "newsMethod":"编辑热度：按时效、厂商/IP体量、双榜关联度与品类影响综合排序；不是第三方阅读量或舆情指数。","marketNews":news,"closing":closing,"globalStrategyRevenue":revenue,"status":{"googlePlay":status(google),"ios":status(ios)},
    "sources":[{"label":"Google Play美国区策略畅销榜直连","url":gh["sourceUrl"],"capturedAt":gh["sourceCapturedAt"]},{"label":"Apple官方美国区iPhone策略畅销RSS","url":ih["sourceUrl"],"updated":ih["sourceUpdated"],"sourceDateBeijing":ih["dataDate"]},{"label":"Sensor Tower全球收入榜中的策略产品","url":revenue["sourceUrl"],"period":revenue["period"],"estimateAsOf":revenue["estimateAsOf"]}],
    "downloads":{"markdown":f"reports/{DATE}.md","json":f"data/market-brief-{STAMP}.json"},
}


def markdown(value):
    lines = [f"# {DATE} 美国区策略手游双端市场日报","",value["summary"],"","## 数据源与口径","",f"- Google Play：`{gh['sourceCapturedAt']}`（北京时间直连抓取）",f"- Apple App Store：RSS `updated={ih['sourceUpdated']}`，北京时间榜单日期 `{ih['dataDate']}`",f"- 90天基准：{BASELINE}两端同口径完整快照可用。","","## 1. 双榜当日异动产品",""]
    for store in ("googlePlay", "ios"):
        section = value["rankingDynamics"][store]
        lines += [f"### {section['label']}","",section["sourceTime"] + "。",""]
        for item in section["products"]:
            lines += [f"#### {item['gameName']}｜{item['changeLabel']}","",item["analysis"],""]
    lines += ["## 2. 策略手游市场热点","",value["newsMethod"],""]
    for item in news:
        lines += [f"### {item['rank']}. [{item['title']}]({item['url']})","",f"- 类别：{item['category']}｜发布日期：{item['date']}｜来源：{item['source']}",f"- 事实摘要：{item['summary']}",f"- 市场含义：{item['impact']}",""]
    lines += ["## 3. 综合判断与后续关注",""]
    for item in closing:
        lines += [f"### {item['type']}｜{item['title']}","",item["detail"],""]
    lines += ["## 4. Sensor Tower 全球收入榜中的策略产品","",f"- 数据期：{revenue['periodLabel']}｜{revenue['strategyMatches']}款核心策略产品",""]
    for item in revenue["rankings"]:
        lines += [f"- 全球总榜 #{item['rank']}｜{item['gameName']}｜{item['publisher']}｜{item['movementLabel']}｜{item['yoyRevenueLabel']}"]
    lines += ["",revenue["methodologyNote"],"","## 下载与来源","",f"- JSON：`{value['downloads']['json']}`",f"- Markdown：`{value['downloads']['markdown']}`",""]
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
