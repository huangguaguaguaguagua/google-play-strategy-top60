#!/usr/bin/env python3
"""Build the 2026-12-11 market brief, archive and local icon bundles."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE, STAMP, PREV, BASELINE = "2026-12-11", "20261211", "20261210", "2026-09-12"


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def save(path, value):
    (ROOT / path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


google, old_google = load(f"data/games-{STAMP}.json"), load(f"data/games-{PREV}.json")
ios, old_ios = load(f"data/ios-games-{STAMP}.json"), load(f"data/ios-games-{PREV}.json")
gh, ih = load(f"data/history/google-play/{DATE}.json"), load(f"data/history/ios/{DATE}.json")
revenue = load("data/sensortower-global-strategy-revenue-latest.json")

analysis = {
    "com.ProjectMoon.LimbusCompany": "Limbus Company回到Google榜#58；12月10日例行更新与进榜同窗，但位置仍在截线附近，只记为待验证信号。",
    "com.proximabeta.aoemobile": "Age of Empires Mobile回榜Google #60；12月3日商品页更新和年度回顾均不足以证明本次回榜由单一版本驱动。",
    "com.lavalabs.horderush": "Horde Rush昨日首次进入#58后立即掉榜，首发信号未形成连续留榜；仍不外推长期表现。",
    "com.bw.ud.googleplay": "Sea War从Google #59掉榜，而iOS同步由#39降至#51，双端都处后段压力区。",
    "com.Sunborn.SnqxExilium.Glo": "GIRLS' FRONTLINE 2上升11位至Google #42；二周年与Iliad更新同窗，但单日上升仍需后续快照确认。",
    "6444112366": "Limbus Company进入iOS #21、同时Google回榜#58；12月10日更新与双端异动同窗，但不能据此断言收入因果。",
    "6502505286": "GIRLS' FRONTLINE 2回榜iOS #34、Google升至#42；二周年内容形成双端同步信号，持续性待验证。",
    "1540557475": "Last Fortress回榜iOS #53，仍处后十名；未发现可确认的当日重大节点，按榜尾轮换观察。",
    "1342290011": "Last Shelter回榜iOS #57，前一日Google刚由#60退出；跨端表现反向且都接近截线。",
    "6450953550": "Top Heroes在昨日掉榜后回到iOS #60，属于截线反复，尚无持续承接证据。",
    "1575590830": "The Tower在v30回榜后由#40掉榜，版本窗口的短期承接继续回吐。",
    "913292932": "SimCity BuildIt昨日回榜#53后立即掉榜，符合成熟产品榜尾轮换特征。",
    "625257520": "Hearthstone从iOS #55掉榜；没有足够证据把单日出榜归因于具体活动。",
    "1241932094": "Last Day on Earth从iOS #59掉榜，属于榜尾风险兑现。",
    "6743368869": "Draft Showdown昨日压线回榜#60后再次掉榜，连续快照显示截线反复。",
    "921022358": "Star Wars: Galaxy of Heroes上升20位至iOS #22，是当日主要上升；原因未核实，先记待验证信号。",
    "1642607669": "Game of Thrones: Dragonfire上升9位至iOS #20，进入前20；单日跃升不能直接写成长期趋势。",
    "1035712810": "Game of Thrones: Conquest上升12位至iOS #39，脱离昨日后十名；仍需活动期后续快照验证。",
    "1181774280": "Fire Emblem Heroes下降10位至iOS #43，Book XI上线后的榜位波动仍在继续。",
    "1554247785": "Yu-Gi-Oh! Master Duel下降11位至iOS #48；未找到可确认的单一当日原因。",
}


def cards_for(current, previous, key, store):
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
            change_type = "up" if delta > 0 else "down"
            label = f"{'上升' if delta > 0 else '下降'} {abs(delta)} 位至 #{current_game['rank']}"
        game = current_game or previous_game
        cards.append({
            "store": store, "productId": product_id, "gameName": game["gameName"],
            "currentRank": current_game and current_game["rank"], "previousRank": previous_game and previous_game["rank"],
            "changeType": change_type, "changeLabel": label,
            "analysis": analysis.get(product_id, f"{game['gameName']}出现较大单日位移；未发现可确认的单一原因，先作为待验证信号。"),
            "iconKey": f"{store}:{product_id}", "assetRank": game["assetRank"],
        })
    return cards


google_cards = cards_for(google, old_google, "packageName", "googlePlay")
ios_cards = cards_for(ios, old_ios, "appId", "ios")
cards = google_cards + ios_cards


def asset_map(manifest_path):
    values = {}
    for filename in load(manifest_path)["files"]:
        values.update(load("assets/" + filename))
    return values


google_assets, ios_assets = asset_map("assets/manifest.json"), asset_map("assets/ios-manifest.json")
icon_values = {}
for card in cards:
    source = google_assets if card["store"] == "googlePlay" else ios_assets
    icon_values[card["iconKey"]] = source[f"{int(card['assetRank']):02d}_icon"]
bundles = []
for index in range(0, len(icon_values), 5):
    filename = f"market-icons-{STAMP}-{index // 5 + 1:02d}.json"
    save("assets/" + filename, dict(list(icon_values.items())[index:index + 5]))
    bundles.append("assets/" + filename)

news = [
    {"category":"全球收入 / 官方月榜纠错","date":"2026-12-11","title":"Sensor Tower 11月完整榜图确认策略子集仅Whiteout Survival","summary":"官方完整图表列Whiteout Survival全球收入总榜第9，较10月第5下降4位；Last War未进入该期TOP10。","impact":"本次修正仓库原有错误，不把榜位变化写成收入环比；单品同比仍未公开。","source":"Sensor Tower官方","url":revenue["sourceUrl"]},
    {"category":"战术RPG / 版本更新","date":"2026-12-10","title":"Limbus Company发布12月10日例行更新","summary":"Project Moon官方公告列出Spring Cultivation BokGak内容及相关维护安排。","impact":"产品同日进入iOS #21并回到Google #58，形成双端信号，但活动与榜位只能记为同窗。","source":"Project Moon官方","url":"https://store.steampowered.com/news/app/1973530/view/667255671771627755"},
    {"category":"战棋RPG / 二周年","date":"2026-12-08","title":"GIRLS' FRONTLINE 2公布Iliad后续内容预览","summary":"官方预览继续推进Iliad Part 1.5与Part 2，并处于全球二周年内容窗口。","impact":"产品Google升11位、iOS回榜#34；双端同步但仍需后续快照验证持续性。","source":"GIRLS' FRONTLINE 2官方","url":"https://www.youtube.com/watch?v=ej6Ix9LzRR4"},
    {"category":"策略IP / 年度节点","date":"2026-12-07","title":"Age of Empires年度回顾提及Mobile PC Edition扩展","summary":"World's Edge官方年度回顾确认Age of Empires Mobile PC Edition于年内扩展至Steam、Microsoft Store与Game Pass。","impact":"移动端今日Google回榜#60、iOS降至#49；平台扩展是可核验节点，但不能解释单日名次。","source":"Age of Empires官方","url":"https://www.ageofempires.com/news/age-of-empires-franchise-2026-update-a-look-back-and-a-look-forward"},
    {"category":"SLG新品 / 区域发行","date":"2026-12-01","title":"Qookka在亚洲八区发行三国志战棋版并联动FFT","summary":"产品获《三国志14》授权，融合SRPG战术战斗与SLG版图，并以FFT联动启动区域发行。","impact":"显示成熟三国SLG仍在尝试用战棋与IP联动扩大首发入口。","source":"GameMeca","url":"https://www.gamemeca.com/en/view.php?gid=1784501"},
    {"category":"并购 / 长线运营","date":"2026-12-09","title":"DECA Group以3000万美元收购Stillfront一组长线游戏资产","summary":"Embracer官方披露交易包含模拟、策略、RPG等长期社区产品，预计12月31日前完成。","impact":"交易延续以精细化买量和长线运营接管成熟产品组合的行业路径。","source":"Embracer Group官方","url":"https://embracer.com/releases/deca-group-acquires-bitlife-and-a-portfolio-of-established-games-from-stillfront/"},
    {"category":"战棋RPG / 新篇章","date":"2026-12-08","title":"Fire Emblem Heroes开启Book XI","summary":"Nintendo官方说明Book XI开放，并同步推出Chosen Veronica、Attuned与Rearmed Heroes召唤活动。","impact":"产品今日iOS下降10位至#43，内容窗口内仍呈波动，不能用单日名次判断活动成败。","source":"Nintendo官方","url":"https://fire-emblem-heroes.com/en/topics/index.html?id=detail-20261207"},
    {"category":"4X / 版本更新","date":"2026-12-11","title":"Infinity Kingdom 3.0.2进入上线日","summary":"官方论坛预告Warfront Breakthrough、队伍预设与活动调整于12月11日落地。","impact":"产品仍在iOS TOP60，后续两个有效快照才适合检验版本承接。","source":"Infinity Kingdom官方论坛","url":"https://forum.gtarcade.com/topic/264600"},
    {"category":"长线RPG / 开发者计划","date":"2026-12-10","title":"Summoners War公布12月更新方向","summary":"官方说明公布迷你游戏广场、部分内容减负和后续世界竞技场规则调整。","impact":"产品今日仍在iOS中段；计划尚未全部实装，不写成确定榜位原因。","source":"Summoners War官方","url":"https://www.summonerswar.com/de/skyarena/news/list/7184?category=event"},
    {"category":"IP联动 / 头部运营","date":"2026-11-23","title":"MONOPOLY GO!公布Avengers: Doomsday联动","summary":"Scopely宣布Thor、Iron Man、Deadpool、Wolverine、Spider-Man与X-Men等角色进入联动活动。","impact":"头部产品继续用高认知IP、限时收集与社交竞赛组合维持付费节点。","source":"Scopely官方","url":"https://www.scopely.com/en/news/scopely-partners-with-marvel-for-monopoly-go-and-avengers-doomsday-crossover"},
]
for rank, item in enumerate(news, 1): item["rank"] = rank

closing = [
    {"type":"判断","title":"Google波动仍集中在中后段","detail":"Google 2进2出，Limbus与Age of Empires Mobile均在#58以后；GFL2上升11位是唯一显著中段异动。"},
    {"type":"判断","title":"iOS轮换与内容窗口同时放大","detail":"iOS 5进5出；Limbus与GFL2回榜对应可核验更新窗口，但The Tower、SimCity和Draft Showdown快速掉榜显示榜尾承接脆弱。"},
    {"type":"判断","title":"跨端同步只出现在少数产品","detail":"Limbus和GFL2双端同向改善；Sea War双端走弱，Last Shelter则Google掉榜后iOS回榜，不能用单端替代另一端判断。"},
    {"type":"关注","title":"未来2个有效快照：验证Limbus与GFL2","detail":"若两款在双端继续留榜或脱离后段，内容窗口承接信号增强；否则仍按短期活动峰值处理。"},
    {"type":"关注","title":"未来1—2个有效快照：复核五款iOS回榜产品","detail":"重点看Last Fortress、Last Shelter、Top Heroes能否脱离#50以后，以及Limbus能否守住前30。"},
    {"type":"关注","title":"下个工作日：继续核验周末基准缺口","detail":"12月11日缺少9月12日精确90天快照，较老产品内部pending；到有精确基准的日期恢复飙升判断。"},
]


def status(rows):
    counts = {name: sum(x["comparison90d"]["status"] == name for x in rows) for name in ("new", "surge", "pending")}
    return {"top60":60, "newRelease90d":counts["new"], "surge90d":counts["surge"], "pending90d":counts["pending"], "baselineAvailable":False, "baselineDate":BASELINE}


brief = {
    "date":DATE, "timezone":"Asia/Shanghai", "title":f"{DATE} 美国区策略手游双端市场日报",
    "summary":f"Google 2进2出，iOS 5进5出；精确90天基准日{BASELINE}无快照，较老产品内部pending。Sensor Tower 11月策略子集纠正为Whiteout Survival全球#9。",
    "rankingSources":{"googlePlay":f"data/games-{STAMP}.json","ios":f"data/ios-games-{STAMP}.json"},
    "previousRankingSources":{"googlePlay":f"data/games-{PREV}.json","ios":f"data/ios-games-{PREV}.json"},
    "iconBundle":bundles[0], "iconOverrideBundles":bundles[1:],
    "rankingDynamics":{
        "googlePlay":{"label":"Google Play · Android","sourceTime":f"北京时间 {gh['sourceCapturedAt']} 直连抓取","anchors":"榜单锚点：#1 Kingshot · #25 The Grand Mafia · #60 Age of Empires Mobile","products":google_cards},
        "ios":{"label":"App Store · iPhone/iOS","sourceTime":f"Apple RSS 北京时间 2026-12-11 09:07:40（源更新：{ih['sourceUpdated']}）","anchors":"榜单锚点：#1 Whiteout Survival · #25 Forge Master – Idle RPG · #60 Top Heroes: Kingdom Saga","products":ios_cards},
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
    lines = [f"# {DATE} 美国区策略手游双端市场日报", "", value["summary"], "", "## 数据源与口径", "", f"- Google Play：`{gh['sourceCapturedAt']}`（北京时间直连抓取）", f"- Apple App Store：RSS `updated={ih['sourceUpdated']}`，对应北京时间榜单日期 `{ih['dataDate']}`", f"- 90天基准：{BASELINE}无完整快照；近90天新品照常识别，较老产品内部pending、页面按常规展示。", "", "## 1. 双榜当日异动产品", ""]
    for store in ("googlePlay", "ios"):
        section = value["rankingDynamics"][store]
        lines += [f"### {section['label']}", "", section["sourceTime"] + "。", ""]
        for item in section["products"]: lines += [f"#### {item['gameName']}｜{item['changeLabel']}", "", item["analysis"], ""]
    lines += ["## 2. 策略手游市场热点", "", value["newsMethod"], ""]
    for item in news: lines += [f"### {item['rank']}. [{item['title']}]({item['url']})", "", f"- 类别：{item['category']}｜发布日期：{item['date']}｜来源：{item['source']}", f"- 事实摘要：{item['summary']}", f"- 市场含义：{item['impact']}", ""]
    lines += ["## 3. 综合判断与后续关注", ""]
    for item in closing: lines += [f"### {item['type']}｜{item['title']}", "", item["detail"], ""]
    lines += ["## 4. Sensor Tower 全球收入榜中的策略产品", "", f"- 数据期：{revenue['periodLabel']}｜{revenue['strategyMatches']}款核心策略产品", ""]
    for item in revenue["rankings"]: lines += [f"- 全球总榜 #{item['rank']}｜{item['gameName']}｜{item['publisher']}｜{item['movementLabel']}｜{item['yoyRevenueLabel']}"]
    lines += ["", revenue["methodologyNote"], "", "## 下载与来源", "", f"- JSON：`{value['downloads']['json']}`", f"- Markdown：`{value['downloads']['markdown']}`", ""]
    return "\n".join(lines)


save(f"data/market-brief-{STAMP}.json", brief)
(ROOT / f"reports/{DATE}.md").write_text(markdown(brief), encoding="utf-8")
manifest = load("reports/manifest.json")
entry = {"date":DATE,"title":brief["title"],"summary":brief["summary"],"markdown":brief["downloads"]["markdown"],"json":brief["downloads"]["json"]}
manifest["updated"] = DATE
manifest["reports"] = sorted([entry] + [x for x in manifest["reports"] if x["date"] != DATE], key=lambda x:x["date"], reverse=True)
save("reports/manifest.json", manifest)
print(f"Wrote {len(cards)} product cards, {len(news)} news items and {len(bundles)} icon bundles")
