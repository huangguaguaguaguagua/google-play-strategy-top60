#!/usr/bin/env python3
"""Build the 2026-12-22 market brief, archive and local icon bundles."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE, STAMP, PREV, BASELINE = "2026-12-22", "20261222", "20261221", "2026-09-23"


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def save(path, value):
    (ROOT / path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


google, old_google = load(f"data/games-{STAMP}.json"), load(f"data/games-{PREV}.json")
ios, old_ios = load(f"data/ios-games-{STAMP}.json"), load(f"data/ios-games-{PREV}.json")
gh, ih = load(f"data/history/google-play/{DATE}.json"), load(f"data/history/ios/{DATE}.json")
revenue = load("data/sensortower-global-strategy-revenue-latest.json")


trend_patches = {
    "googlePlay": {
        "com.a3.topgirl.gplay": "本日由#39升至#32，连续回补到中段；未发现可确认的同日版本或活动节点，因此只记录为待验证的榜位改善。",
        "com.diandian.gog": "本日由#30降至#37。圣诞运营仍在窗口内，但活动在线并未自动转化为当日排名支撑；单日回落不延伸为长期判断。",
        "com.wondergames.warpath.gp": "本日回到Google Play #50，iOS也回到#43。双端同时回榜值得观察，官方版本内容提供运营背景，但没有证据把回榜直接归因于单一活动。",
    },
    "ios": {
        "6756989323": "本日由#19升至#6，进入头部；尚未取得足以单独解释十三位上涨的官方节点，因此只作为高位付费集中信号。",
        "6744812012": "本日由#28升至#19。未发现可确认的同日重大节点，先按中段回补信号处理。",
        "6738109752": "本日由#32升至#25；12月15日至31日节日活动仍在进行，属于可核验同窗节点，但不能据此确认因果。",
        "1035712810": "12月Aegon's Conquest及12月18日版本更新仍在运营窗口，本日由#60升至#28；官方内容与上涨同窗，但三十二位反弹仍需后续快照确认承接。",
        "1599937506": "本日由#30降至#37。IP长线角色收集仍处成熟运营，未找到足以确认的单一原因。",
        "1529067679": "本日回到iOS #43，Google Play也回到#50。官方版本说明显示军备箱、Warbound与BattleFest等成熟内容仍在运转，但双端回榜原因尚未被直接确认。",
        "1575590830": "v30加入The Dome、Perk Presets和双线路运行，本日回到iOS #46；版本更新是可核验同窗节点，但产品仍位于榜尾区，需下一快照验证。",
        "1480616990": "官方2027产品规划已发布，本日却由#36降至#47；沟通窗口未维持前次回升，单日下降仍只作待验证信号。",
        "1510997559": "本日由#38降至#48，进入榜尾风险区；未发现可确认的同日重大节点。",
        "1570095804": "本日回到iOS #50；精确90天基准为#59，当前较基准提高9位，按近三个月飙升展示，但本次回榜原因仍未确认。",
        "1241932094": "本日由#44降至#51，接近截线；长期稳定运营背景未变，未发现可确认的同日重大转折。",
        "6755173751": "本日由#45降至#52，进入榜尾风险区；产品仍处较短上线周期，未取得能解释当日回落的官方节点。",
        "1611722542": "本日回到iOS #53，仍处截线附近；未发现可确认的同日重大转折。",
        "6741568655": "本日由#48降至#55，进入榜尾风险区；成熟MOBA的一次回落不足以推断长期走势。",
        "1181774280": "Book XI限时内容于12月21日结束，本日回到iOS #58；可能属于活动尾部波动，但没有证据确认直接因果。",
        "1411917616": "本日回到iOS #59，而Google Play位于#20；跨端差距明显，先按商店独立的截线回榜信号处理。",
        "6738469826": "本日由#51降至#60，落到截线；未发现可确认的同日重大节点，下一有效快照决定是否掉榜。",
    },
}


def patch_trends(path, rows, key, store):
    trends = load(path)
    patches = trend_patches[store]
    for row in rows:
        item = trends[str(row["rank"])]
        if str(row[key]) in patches:
            item["sections"]["turningPoints"] = patches[str(row[key])]
        sections = item["sections"]
        item["summary"] = f"趋势：{sections['development']}\n关键转折：{sections['turningPoints']}\n主力素材：{sections['creative']}"
    save(path, trends)
    return {str(row[key]): trends[str(row["rank"])] for row in rows}


gt = patch_trends(f"data/trends-{STAMP}.json", google, "packageName", "googlePlay")
it = patch_trends(f"data/ios-trends-{STAMP}.json", ios, "appId", "ios")


def trend_map(prefix, rows, key, stamp):
    by_rank = load(f"data/{prefix}trends-{stamp}.json")
    return {str(row[key]): by_rank[str(row["rank"])] for row in rows}


ogt = trend_map("", old_google, "packageName", PREV)
oit = trend_map("ios-", old_ios, "appId", PREV)

analyses = {
    "com.a3.topgirl.gplay": "Top Girl由Google #39升至#32，连续回补到中段；未发现可确认的同日运营节点，先按待验证信号处理。",
    "com.diandian.gog": "Guns of Glory由Google #30降至#37；圣诞运营仍在窗口内，但活动在线并未自动形成当日排名支撑。",
    "com.wondergames.warpath.gp": "Warpath回到Google #50，iOS也回到#43；双端同时回榜值得观察，官方版本内容提供运营背景，但原因尚未被直接确认。",
    "com.wb.goog.got.conquest": "Game of Thrones: Conquest从Google #59掉榜，却在iOS升32位至#28；12月官方内容窗口无法替代商店独立结果，跨端分化需继续验证。",
    "6756989323": "Last Asylum由iOS #19升至#6，进入头部；未取得能单独解释十三位上涨的官方节点，只作为高位付费集中信号。",
    "6744812012": "X-Clash由iOS #28升至#19；未发现可确认的同日重大节点，先按中段回补信号处理。",
    "6738109752": "Tiles Survive!由iOS #32升至#25；12月15日至31日节日活动仍在进行，属于同窗节点但不是已证实因果。",
    "1035712810": "Game of Thrones: Conquest由iOS #60升至#28；Aegon's Conquest与12月18日版本更新仍在窗口，三十二位反弹仍需后续快照确认。",
    "1599937506": "Tacticus由iOS #30降至#37；IP长线角色收集仍处成熟运营，未找到足以确认的单一原因。",
    "1529067679": "Warpath回到iOS #43，Google同时回到#50；双端同时回榜强于单端轮换，但仍需连续留榜验证。",
    "1575590830": "The Tower回到iOS #46；v30新增The Dome、Perk Presets和双线路运行，是可核验同窗节点，但位置仍在榜尾区。",
    "1480616990": "Wild Rift由iOS #36降至#47；2027规划沟通窗口未维持前次回升，一次下降不能直接写成长线转弱。",
    "1510997559": "Supremacy: World War 3由iOS #38降至#48，进入榜尾风险区；未发现可确认的同日重大节点。",
    "1570095804": "Kingdom Guard回到iOS #50；精确90天基准#59、当前提高9位，状态为近三个月飙升，但回榜原因尚未确认。",
    "1241932094": "Last Day on Earth由iOS #44降至#51，接近截线；长期稳定运营背景未变，本次只记为待验证回落。",
    "6755173751": "Evo Defense由iOS #45降至#52，进入榜尾风险区；产品上线时间较短，尚无官方节点可解释当日回落。",
    "6447612873": "Sea War从iOS #52掉榜；前次已贴近截线，本次只确认榜尾退出，不外推长期趋势。",
    "1611722542": "Kingdom Clash回到iOS #53，仍处截线附近；未发现可确认的同日重大转折。",
    "1479198816": "Top War从iOS #53掉榜；成熟4X位于榜尾轮换区，本次退出尚不足以判断长期衰退。",
    "6741568655": "Mobile Legends美国版由iOS #48降至#55，进入榜尾风险区；成熟MOBA的一次回落不足以推断长期走势。",
    "1274354704": "Guns of Glory从iOS #56掉榜，Google也降至#37；圣诞活动仍在进行，但双端当日结果没有形成同步支撑。",
    "6772922295": "Transformers: Eternal War从iOS #57掉榜；近90天新品身份不被隐藏，但连续处于截线附近，榜尾风险升高。",
    "6482291732": "Lucky Defense从iOS #58掉榜；合作塔防前次仅压线进入，本次未形成连续留榜。",
    "1181774280": "Fire Emblem Heroes回到iOS #58；Book XI内容于12月21日结束，可能是活动尾部波动，但未确认直接因果。",
    "6740232087": "Aliens vs Zombies从iOS #59掉榜；塔防/肉鸽产品此前仅压线留榜，本次退出属于截线轮换。",
    "1411917616": "Rise of Castles回到iOS #59，而Google位于#20；跨端差距明显，先按商店独立信号处理。",
    "6738469826": "Lands of Jail由iOS #51降至#60，落到截线；下一有效快照将验证是否继续掉榜。",
}


def cards_for(current, previous, key, store, current_trends, previous_trends):
    now, old = {str(x[key]): x for x in current}, {str(x[key]): x for x in previous}
    chosen = set(now) ^ set(old)
    chosen |= {x for x in set(now) & set(old) if abs(old[x]["rank"] - now[x]["rank"]) >= 7}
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
    {"category":"新品 / 版本更新","date":"2026-12-22","title":"Overgeared Hero发布1.46.0版本","summary":"官方更新说明列出新内容、平衡与修复；产品本日iOS #41。","impact":"产品处精确90天基准后的飙升组，版本上线提供可核验节点，但排名承接仍要看后续快照。","source":"Overgeared Hero官方","url":"https://overgeared.app/en/notice/update-notice-version-1-46-0/"},
    {"category":"IP策略 / 节日活动","date":"2026-12-20","title":"DC: Dark Legion开启Infinite Holidays","summary":"官方公布12月22日至1月1日节日内容与新叙事体验。","impact":"节日活动进入实际窗口，需观察活动期与结束后的付费榜承接，不能预先断言增长。","source":"FunPlus官方","url":"https://funplus.com/dc-dark-legion-infinite-holidays-event-and-new-storytelling-experience/"},
    {"category":"厂商运营 / 节日活动","date":"2026-12-19","title":"FunPlus集中公布策略产品圣诞运营安排","summary":"官方汇总DC: Dark Legion、State of Survival、Foundation、Tiles Survive!与King of Avalon等节日活动。","impact":"多个SLG同时争夺活跃和付费，需结合活动结束后的留榜率判断。","source":"FunPlus官方","url":"https://funplus.com/funplus-spreads-holiday-cheer-with-festive-updates/"},
    {"category":"IP 4X / 版本更新","date":"2026-12-18","title":"Game of Thrones: Conquest发布12月版本说明","summary":"官方更新与Aegon's Conquest月度内容同窗，iOS本日由#60升至#28。","impact":"内容窗口与大幅回升同时出现，但Google掉榜，跨端分化否定了简单的单因果叙事。","source":"Game of Thrones: Conquest官方","url":"https://www.gotconquest.com/news/2026/12/18/release-notes-2026_12/"},
    {"category":"MOBA / 产品规划","date":"2026-12-17","title":"Wild Rift发布2027产品规划","summary":"官方讨论英雄更新、玩法演化、排位改进与新游玩方式。","impact":"产品Google #29、iOS降至#47；规划沟通与双端排名并不同步，需独立观察。","source":"Wild Rift官方","url":"https://wildrift.leagueoflegends.com/en-us/news/game-updates/"},
    {"category":"塔防RPG / 限时活动","date":"2026-12-17","title":"Arknights的Bolívar Diagnosed活动仍在进行","summary":"故事集、寻访与战斗内容持续开放。","impact":"产品Google #34、iOS未进榜；活动窗口不能替代商店独立判断。","source":"Arknights官方","url":"https://www.arknights.global/news/5338"},
    {"category":"塔防 / 大版本","date":"2026-12-15","title":"The Tower v30加入The Dome与预设系统","summary":"官方App Store版本说明列出The Dome、Perk Presets与双线路运行等内容。","impact":"产品本日回到iOS #46，是可核验同窗节点，但仍处榜尾风险区。","source":"Tech Tree Games官方App Store","url":"https://apps.apple.com/us/app/the-tower-idle-tower-defense/id1575590830"},
    {"category":"长线IP / 活动收尾","date":"2026-12-21","title":"Fire Emblem Heroes Book XI活动结束","summary":"官方活动日历显示Book XI相关内容于12月21日结束，产品本日回到iOS #58。","impact":"可列为活动尾部候选解释，但截线回榜不能直接证明活动带动。","source":"Fire Emblem Heroes官方","url":"https://fire-emblem-heroes.com/en/include/topics_detail.html"},
    {"category":"公司战略 / 产品组合","date":"2026-12-09","title":"Stillfront结束战略审查并收缩北美与软启动项目","summary":"公司出售北美资产，并决定不将软启动中的Supremacy: Warhammer 40,000推向全球。","impact":"题材和IP不足以替代软启动留存、付费与规模化获量验证。","source":"Stillfront官方","url":"https://www.stillfront.com/en/stillfront-divests-its-north-american-games-and-concludes-the-strategic-review/"},
]
for rank, item in enumerate(news, 1):
    item["rank"] = rank

closing = [
    {"type":"判断","title":"iOS当日波动显著高于Google","detail":"Google 1进1出，iOS 6进6出；iOS同时出现Game of Thrones: Conquest +32、Last Asylum +13等大位移，单日变化仍只作待验证信号。"},
    {"type":"判断","title":"跨端分化比统一方向更突出","detail":"Game of Thrones: Conquest在Google掉榜却在iOS升至#28；Warpath双端回榜；Rise of Castles则Google #20、iOS #59。两端必须继续独立观察。"},
    {"type":"判断","title":"精确90天基准恢复后状态可直接计算","detail":"Google为0款近90天新品、11款飙升；iOS为1款新品、13款飙升，双方均无pending，避免把基准缺口误写成常规。"},
    {"type":"关注","title":"未来1—2个有效快照：验证Game of Thrones与Wild Rift","detail":"Game of Thrones: Conquest需观察iOS能否守住TOP40及Google能否回榜；Wild Rift若iOS继续落到TOP50外，前次回升更接近短期波动。"},
    {"type":"关注","title":"截至12月25日至31日：跟踪节日活动承接","detail":"重点记录Tiles Survive!、DC: Dark Legion及FunPlus策略产品在活动中后段与结束后的榜位，区分活动峰值和持续留榜。"},
    {"type":"关注","title":"未来2个有效快照：检查Warpath双端留榜与新品尾部风险","detail":"Warpath若双端继续留榜，双端回归信号才增强；Transformers等近90天产品即使掉榜仍保留新品事实，并继续记录再入榜情况。"},
]


def status(rows):
    return {
        "top60": 60,
        "newRelease90d": sum(x["comparison90d"]["status"] == "new" for x in rows),
        "surge90d": sum(x["comparison90d"]["status"] == "surge" for x in rows),
        "pending90d": sum(x["comparison90d"]["status"] == "pending" for x in rows),
        "baselineAvailable": True,
        "baselineDate": BASELINE,
    }


brief = {
    "date": DATE, "timezone": "Asia/Shanghai", "title": f"{DATE} 美国区策略手游双端市场日报",
    "summary": "相较12月21日有效快照，Google 1进1出、iOS 6进6出。iOS波动显著更大；Game of Thrones: Conquest跨端反向，Warpath双端回榜。2026-09-23精确90天基准可用，Google 11款、iOS 13款被识别为近三个月飙升。",
    "rankingSources": {"googlePlay":f"data/games-{STAMP}.json","ios":f"data/ios-games-{STAMP}.json"},
    "previousRankingSources": {"googlePlay":f"data/games-{PREV}.json","ios":f"data/ios-games-{PREV}.json"},
    "iconBundle": bundles[0], "iconOverrideBundles": bundles[1:],
    "rankingDynamics": {
        "googlePlay": {"label":"Google Play · Android","sourceTime":f"北京时间 {gh['sourceCapturedAt']} 直连抓取","anchors":"榜单锚点：#1 Kingshot · #25 Tiles Survive! · #60 Last Shelter: Survival","products":google_cards},
        "ios": {"label":"App Store · iPhone/iOS","sourceTime":f"Apple RSS updated={ih['sourceUpdated']}（北京时间榜单日期 {ih['dataDate']}）","anchors":"榜单锚点：#1 Whiteout Survival · #25 Tiles Survive! · #60 Lands of Jail","products":ios_cards},
    },
    "newsMethod": "编辑热度：按时效、厂商/IP体量、双榜关联度与品类影响综合排序；不是第三方阅读量或舆情指数。",
    "marketNews": news, "closing": closing, "globalStrategyRevenue": revenue,
    "status": {"googlePlay":status(google),"ios":status(ios)},
    "sources": [
        {"label":"Google Play美国区策略畅销榜直连","url":gh["sourceUrl"],"capturedAt":gh["sourceCapturedAt"]},
        {"label":"Apple官方美国区iPhone策略畅销RSS","url":ih["sourceUrl"],"updated":ih["sourceUpdated"],"sourceDateBeijing":ih["dataDate"]},
        {"label":"Sensor Tower全球收入榜中的策略产品","url":revenue["sourceUrl"],"period":revenue["period"],"estimateAsOf":revenue["estimateAsOf"]},
    ],
    "downloads": {"markdown":f"reports/{DATE}.md","json":f"data/market-brief-{STAMP}.json"},
}


def markdown(value):
    lines = [f"# {DATE} 美国区策略手游双端市场日报", "", value["summary"], "", "## 数据源与口径", "", f"- Google Play：`{gh['sourceCapturedAt']}`（北京时间直连抓取）", f"- Apple App Store：RSS `updated={ih['sourceUpdated']}`，北京时间榜单日期 `{ih['dataDate']}`", f"- 90天基准：{BASELINE}完整同口径TOP60快照可用；三类状态按上架日期、新品、飙升、常规顺序互斥计算。", "", "## 1. 双榜当日异动产品", ""]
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
print(f"Wrote {len(google_cards)} Google cards, {len(ios_cards)} iOS cards, {len(news)} news items and {len(bundles)} icon bundles")
