#!/usr/bin/env python3
"""Build the 2026-12-14 market brief, archive and local icon bundles."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE, STAMP, PREV, BASELINE = "2026-12-14", "20261214", "20261211", "2026-09-15"


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def save(path, value):
    (ROOT / path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


google, old_google = load(f"data/games-{STAMP}.json"), load(f"data/games-{PREV}.json")
ios, old_ios = load(f"data/ios-games-{STAMP}.json"), load(f"data/ios-games-{PREV}.json")
gh, ih = load(f"data/history/google-play/{DATE}.json"), load(f"data/history/ios/{DATE}.json")
revenue = load("data/sensortower-global-strategy-revenue-latest.json")


def trend_by_product(prefix, rows, key, stamp):
    trends = load(f"data/{prefix}trends-{stamp}.json")
    return {str(row[key]): trends[str(row["rank"])] for row in rows}


gt = trend_by_product("", google, "packageName", STAMP)
ogt = trend_by_product("", old_google, "packageName", PREV)
it = trend_by_product("ios-", ios, "appId", STAMP)
oit = trend_by_product("ios-", old_ios, "appId", PREV)


overrides = {
    "com.Sunborn.SnqxExilium.Glo": "GIRLS’ FRONTLINE 2由Google #42升至#22，进入中段前列；二周年内容窗口与上升同窗，但这是跨周末累计位移，仍需下个有效快照验证。",
    "com.snowprintstudios.tacticus": "Warhammer 40,000: Tacticus由Google #46升至#33；iOS同步由#58升至#26，双端同向但不能仅凭一次跨周末快照断言长期回升。",
    "1599937506": "Warhammer 40,000: Tacticus由iOS #58升至#26，同时Google升13位至#33；双端同步是较强待验证信号，仍需后续快照确认持续性。",
    "6502505286": "GIRLS’ FRONTLINE 2从iOS #34掉榜，而Google升20位至#22，出现明显跨端分化；不能用Google走势替代iOS判断。",
    "6444112366": "Limbus Company从iOS #21掉榜，但Google由#58升至#50；双端方向相反，当前只记录为平台侧波动。",
    "1181774280": "Fire Emblem Heroes由iOS #43降至#56，Book XI内容窗口后的榜位继续回落；单次跨周末变化仍不足以判断活动成败。",
    "1554247785": "Yu-Gi-Oh! Master Duel由iOS #48降至#59，已接近截线；未找到可确认的单一周末节点，按榜尾风险信号处理。",
    "6741674823": "Watcher of Realms美国专属客户端进入iOS #37；产品并非新上架，本次按精确90天基准识别为飙升，先观察迁移后长线盘能否稳定承接。",
    "com.lavalabs.horderush": "Horde Rush回到Google #60；Google本店released为2026-10-16，因此仍归类近三个月新上榜，但连续快照均在截线附近。",
}


def cards_for(current, previous, key, store, current_trends, previous_trends):
    now, old = {str(x[key]): x for x in current}, {str(x[key]): x for x in previous}
    chosen = set(now) ^ set(old)
    for product_id in set(now) & set(old):
        if abs(old[product_id]["rank"] - now[product_id]["rank"]) >= 9:
            chosen.add(product_id)
    cards = []
    for product_id in sorted(chosen, key=lambda x: ((now.get(x) or old[x])["rank"], x)):
        current_game, previous_game = now.get(product_id), old.get(product_id)
        if current_game and not previous_game:
            change_type, label = "entry", f"进入/回榜 #{current_game['rank']}"
        elif previous_game and not current_game:
            change_type, label = "exit", f"从 #{previous_game['rank']} 掉榜"
        else:
            delta = previous_game["rank"] - current_game["rank"]
            change_type, label = ("up" if delta > 0 else "down"), f"{'上升' if delta > 0 else '下降'} {abs(delta)} 位至 #{current_game['rank']}"
        game = current_game or previous_game
        trend = (current_trends if current_game else previous_trends).get(product_id, {})
        sections = trend.get("sections", {})
        analysis = overrides.get(product_id)
        if not analysis:
            signal = sections.get("turningPoints") or sections.get("watch") or "未发现可确认的近期重大转折。"
            analysis = f"{game['gameName']}{label}；{signal} 本次为跨周末累计异动，仅作待验证信号。"
        cards.append({
            "store": store, "productId": product_id, "gameName": game["gameName"],
            "currentRank": current_game and current_game["rank"], "previousRank": previous_game and previous_game["rank"],
            "changeType": change_type, "changeLabel": label, "analysis": analysis,
            "iconKey": f"{store}:{product_id}", "assetRank": game["assetRank"],
        })
    return cards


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
    {"category":"全球收入 / 官方月榜","date":"2026-12","title":"Sensor Tower最新官方月榜仍为2026年11月期","summary":"官方博客当前最新完整Worldwide Top 10仍为11月期，策略子集仅Whiteout Survival，全球总榜第9。","impact":"本次只完成工作日检查，不改月榜文件；避免把第三方12月中途榜或日榜混入官方月榜。","source":"Sensor Tower官方","url":revenue["sourceUrl"]},
    {"category":"公司战略 / 软启动终止","date":"2026-12-09","title":"Stillfront终止Supremacy: Warhammer 40,000全球发行计划","summary":"Stillfront在战略审查结论中确认，仍处软启动阶段的Supremacy: Warhammer 40,000不再推进全球上线。","impact":"说明强IP与策略品类标签并不能替代软启动期留存、付费和规模化发行验证。","source":"Stillfront官方","url":"https://www.stillfront.com/en/stillfront-divests-its-north-american-games-and-concludes-the-strategic-review/"},
    {"category":"并购 / 长线运营","date":"2026-12-09","title":"DECA Group收购Stillfront一组成熟游戏资产","summary":"Embracer披露DECA以3000万美元收购BitLife及一组成熟移动与在线游戏资产。","impact":"交易继续强化由专业团队接管成熟产品、依靠精细化运营延长生命周期的行业路径。","source":"Embracer Group官方","url":"https://www.embracer.com/releases/deca-group-acquires-bitlife-and-a-portfolio-of-established-games-from-stillfront/"},
    {"category":"战术策略 / 双端异动","date":"2026-12-14","title":"Warhammer 40,000: Tacticus双端同步上升","summary":"相较12月11日有效快照，产品Google升13位至#33、iOS升32位至#26。","impact":"双端同向强于单端波动，但跨周末累计异动仍只能列为待验证信号。","source":"当日双榜官方源","url":"https://tacticusgame.com/"},
    {"category":"战棋RPG / 二周年","date":"2026-12-08","title":"GIRLS’ FRONTLINE 2继续推进Iliad与二周年内容","summary":"官方内容预览继续推进Iliad后续章节与周年运营窗口。","impact":"本次Google大幅升至#22、iOS却掉榜，跨端分化需要分别观察承接。","source":"GIRLS’ FRONTLINE 2官方","url":"https://www.youtube.com/watch?v=ej6Ix9LzRR4"},
    {"category":"战棋RPG / 新篇章","date":"2026-12-08","title":"Fire Emblem Heroes开启Book XI","summary":"Nintendo官方开放Book XI并推出Chosen Veronica、Attuned与Rearmed Heroes召唤活动。","impact":"产品本次iOS降至#56，内容上线与榜位变化不能直接写成活动成败。","source":"Nintendo官方","url":"https://fire-emblem-heroes.com/en/topics/index.html?id=detail-20261207"},
    {"category":"4X / 版本更新","date":"2026-12-11","title":"Infinity Kingdom 3.0.2上线Warfront Breakthrough","summary":"官方论坛列出Warfront Breakthrough、队伍预设及活动调整。","impact":"产品Google处中后段，后续有效快照才能检验版本承接。","source":"Infinity Kingdom官方论坛","url":"https://forum.gtarcade.com/topic/264600"},
    {"category":"策略IP / 年度节点","date":"2026-12-07","title":"Age of Empires年度回顾确认Mobile PC Edition扩展","summary":"World’s Edge确认Age of Empires Mobile PC Edition年内扩展至Steam、Microsoft Store与Game Pass。","impact":"本次Google掉榜、iOS升至#41；平台扩展是长期节点，不能解释单次商店名次。","source":"Age of Empires官方","url":"https://www.ageofempires.com/news/age-of-empires-franchise-2026-update-a-look-back-and-a-look-forward"},
    {"category":"长线RPG / 开发计划","date":"2026-12-10","title":"Summoners War公布12月更新方向","summary":"官方公布迷你游戏广场、内容减负及后续世界竞技场规则调整。","impact":"产品仍在iOS中段，部分计划尚未实装，不写成确定榜位原因。","source":"Summoners War官方","url":"https://www.summonerswar.com/de/skyarena/news/list/7184?category=event"},
    {"category":"IP联动 / 头部运营","date":"2026-11-23","title":"MONOPOLY GO!公布Avengers: Doomsday联动","summary":"Scopely宣布多名Marvel高认知角色进入限时联动。","impact":"头部产品继续用强IP、限时收集与社交竞赛组合制造付费节点。","source":"Scopely官方","url":"https://www.scopely.com/en/news/scopely-partners-with-marvel-for-monopoly-go-and-avengers-doomsday-crossover"},
]
for rank, item in enumerate(news, 1):
    item["rank"] = rank


closing = [
    {"type":"判断","title":"周末累计波动显著放大","detail":"Google 5进5出、iOS 6进6出，且两端均出现10位以上跃迁；周一快照包含周末累积，不能等同于单日冲榜。"},
    {"type":"判断","title":"Tacticus双端同步，GFL2与Limbus跨端分化","detail":"Tacticus两端共同上升；GFL2和Limbus则Google改善、iOS退出，说明同产品在两端的活动承接并不一致。"},
    {"type":"判断","title":"榜尾新品与成熟产品继续轮换","detail":"Google的Horde Rush仍属近90天新品但回到#60；iOS新进入者多数位于#49以后，截线风险仍高。"},
    {"type":"关注","title":"下个1—2个有效快照：验证Tacticus双端同步","detail":"若Google保持TOP35且iOS保持TOP30，才可认为周末上升获得连续承接；否则仍视为活动峰值。"},
    {"type":"关注","title":"下个有效快照：复核GFL2与Limbus跨端分化","detail":"观察iOS是否回榜，以及Google改善是否继续；只有双端或连续快照共同支持时再提高趋势判断。"},
    {"type":"关注","title":"未来两个有效快照：观察11款进入/回榜产品","detail":"重点检查Watcher of Realms能否守住iOS中段，以及Horde Rush、Call of Dragons、Aliens vs Zombies等榜尾产品是否再次退出。"},
]


def status(rows):
    counts = {name: sum(x["comparison90d"]["status"] == name for x in rows) for name in ("new", "surge", "pending")}
    return {"top60":60, "newRelease90d":counts["new"], "surge90d":counts["surge"], "pending90d":counts["pending"], "baselineAvailable":True, "baselineDate":BASELINE}


brief = {
    "date":DATE, "timezone":"Asia/Shanghai", "title":f"{DATE} 美国区策略手游双端市场日报",
    "summary":f"相较12月11日有效快照，Google 5进5出、iOS 6进6出；{BASELINE}精确90天基准可用。Tacticus双端同步上升，GFL2与Limbus出现跨端分化。",
    "rankingSources":{"googlePlay":f"data/games-{STAMP}.json","ios":f"data/ios-games-{STAMP}.json"},
    "previousRankingSources":{"googlePlay":f"data/games-{PREV}.json","ios":f"data/ios-games-{PREV}.json"},
    "iconBundle":bundles[0], "iconOverrideBundles":bundles[1:],
    "rankingDynamics":{
        "googlePlay":{"label":"Google Play · Android","sourceTime":f"北京时间 {gh['sourceCapturedAt']} 直连抓取","anchors":"榜单锚点：#1 Evony · #25 Foundation: Galactic Frontier · #60 Horde Rush","products":google_cards},
        "ios":{"label":"App Store · iPhone/iOS","sourceTime":f"Apple RSS 北京时间 2026-12-14 09:07:37（源更新：{ih['sourceUpdated']}）","anchors":"榜单锚点：#1 Whiteout Survival · #25 Magic: The Gathering Arena · #60 Aliens vs Zombies: Invasion","products":ios_cards},
    },
    "newsMethod":"编辑热度：按时效、厂商/IP体量、双榜关联度与品类影响综合排序；不是第三方阅读量或舆情指数。",
    "marketNews":news, "closing":closing, "globalStrategyRevenue":revenue,
    "status":{"googlePlay":status(google),"ios":status(ios)},
    "sources":[
        {"label":"Google Play美国区策略畅销榜直连","url":gh["sourceUrl"],"capturedAt":gh["sourceCapturedAt"]},
        {"label":"Apple官方美国区iPhone策略畅销RSS","url":ih["sourceUrl"],"updated":ih["sourceUpdated"],"sourceDateBeijing":ih["dataDate"]},
        {"label":"Sensor Tower全球收入榜中的策略产品","url":revenue["sourceUrl"],"period":revenue["period"],"estimateAsOf":revenue["estimateAsOf"]},
    ],
    "downloads":{"markdown":f"reports/{DATE}.md","json":f"data/market-brief-{STAMP}.json"},
}


def markdown(value):
    lines = [f"# {DATE} 美国区策略手游双端市场日报", "", value["summary"], "", "## 数据源与口径", "", f"- Google Play：`{gh['sourceCapturedAt']}`（北京时间直连抓取）", f"- Apple App Store：RSS `updated={ih['sourceUpdated']}`，对应北京时间榜单日期 `{ih['dataDate']}`", f"- 90天基准：{BASELINE}两端同口径完整快照可用。", "", "## 1. 双榜当日异动产品", ""]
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
save("data/games.json", google)
save("data/ios-games.json", ios)
save("data/enrichment.json", load(f"data/enrichment-{STAMP}.json"))
save("data/ios-enrichment.json", load(f"data/ios-enrichment-{STAMP}.json"))
save("data/trends.json", load(f"data/trends-{STAMP}.json"))
save("data/ios-trends.json", load(f"data/ios-trends-{STAMP}.json"))
print(f"Wrote {len(cards)} product cards, {len(news)} news items and {len(bundles)} icon bundles")
