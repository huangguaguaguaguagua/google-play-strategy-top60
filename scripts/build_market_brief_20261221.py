#!/usr/bin/env python3
"""Build the 2026-12-18 market brief, archive and local icon bundles."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE, STAMP, PREV, BASELINE = "2026-12-21", "20261221", "20261218", "2026-09-22"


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
    "com.riotgames.league.wildrift": "Wild Rift由Google #58升至#32，iOS同时回到#36；12月17日官方发布2027规划，双端同步回升可列为内容沟通窗口信号，但周末累计变化不能直接等同于收入趋势。",
    "com.YoStarEN.Arknights": "Arknights回到Google #37、同时退出iOS TOP60；Bolívar Diagnosed活动仍在，但跨端方向相反，活动存在不等于双端付费榜同步抬升。",
    "com.a3.topgirl.gplay": "Top Girl回到Google #39，修复12月18日由#33掉榜后的席位；未发现可确认的新增版本节点，先按周末回补信号处理。",
    "com.Sunborn.SnqxExilium.Glo": "GIRLS' FRONTLINE 2由Google #48掉榜；12月18日已出现23位回吐，本次继续退出说明二周年窗口后的承接转弱，但仍需下一有效快照确认。",
    "aliens.zombies.invasion": "Aliens vs Zombies由Google #56掉榜、iOS回到#59；塔防/肉鸽产品仅在iOS压线，暂按商店轮换而非整体衰退。",
    "com.proximabeta.aoemobile": "Age of Empires Mobile回到Google #58，iOS由#58升至#35；双端同时改善，但没有可核验的当日重大节点，先记为周末累计回补。",
    "com.farlightgames.samo.gp": "Call of Dragons由Google #59掉榜；成熟4X仍依靠巨兽战场、自由行军与联盟战争，本次只确认截线退出。",
    "1330123889": "PUBG MOBILE由iOS #15升至#6，进入头部；当前未取得能单独解释本次九位上涨的官方节点，因此只作为高位付费集中信号。",
    "1371565796": "RAID由iOS #37升至#24；成熟RPG的活动与礼包周期可能影响付费，但本次没有足够证据锁定单一原因。",
    "1599937506": "Warhammer 40,000: Tacticus由iOS #46升至#30；IP长线角色收集出现阶段性回补，尚不能据此判断持续上行。",
    "850057092": "The Battle Cats回到iOS #31；12月16日版本更新与圣诞卡池同窗，属于可核验运营窗口，但一次回榜仍按待验证信号。",
    "6476261995": "Age of Empires Mobile由iOS #58升至#35，并回到Google #58；双端同步改善比单端回补更值得关注，但原因尚未被官方节点直接确认。",
    "1480616990": "Wild Rift回到iOS #36，Google同时升至#32；12月17日2027规划提供内容沟通窗口，下一有效快照需验证能否双端留在TOP40。",
    "6450099588": "BrownDust2由iOS #36掉榜；3.5周年活动回榜未延续到周一，短期峰值特征增强。",
    "1464872022": "Arknights由iOS #38掉榜、Google却回到#37；Bolívar Diagnosed仍在进行，跨端反向再次说明不能用一端替代另一端。",
    "1592081003": "MARVEL SNAP由iOS #49升至#39；IP卡牌回到中段，未发现可确认的当日重大转折。",
    "6751086804": "Dragon Traveler由iOS #22降至#41；12月17日限定活动带来的高位未完全承接，先按活动峰值回吐观察。",
    "6746636289": "Forge Master由iOS #29降至#43；放置锻造产品回到中后段，单次14位回落不足以推断买量收缩。",
    "6741568655": "Mobile Legends美国版由iOS #35降至#48；成熟MOBA进入榜尾风险区，未找到足以确认的单一原因。",
    "6743368869": "Draft Showdown由iOS #59升至#50；仍处截线附近，本次九位回补只按榜尾风险缓解处理。",
    "1181774280": "Fire Emblem Heroes由iOS #50掉榜；Book XI活动期内继续走弱，说明活动在线与即时付费榜承接并不同步。",
    "1118115766": "Bloons TD 6回到iOS #54；买断制塔防长期由版本内容与核心用户支撑，本次仍属于截线轮换。",
    "1274354704": "Guns of Glory回到iOS #56；官方圣诞活动月与礼包内容是可核验同窗节点，但回榜仍贴近截线。",
    "1540557475": "Last Fortress由iOS #56掉榜，Google同期降至#51；成熟末日4X双端都靠近尾部，需要观察是否形成连续退出。",
    "6772922295": "Transformers: Eternal War由iOS #43降至#57；近90天新品仍保留新品状态，但当前已进入榜尾风险区。",
    "6740189002": "Galaxy Defense由iOS #57掉榜、Google升至#53；双端轮换明显，尚无证据确认整体需求变化。",
    "6482291732": "Lucky Defense回到iOS #58；合作塔防仅压线进入，未发现可确认的重大转折。",
    "6740232087": "Aliens vs Zombies回到iOS #59、同时退出Google；两端反向更像截线轮换，暂不判断长期走势。",
    "1529067679": "Warpath由iOS #60掉榜；军事4X上次仅压线进入，本次未形成连续留榜。",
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
    {"category":"厂商运营 / 节日活动","date":"2026-12-19","title":"FunPlus集中公布策略产品圣诞运营安排","summary":"官方汇总DC: Dark Legion、State of Survival、Foundation、Tiles Survive!与King of Avalon等节日活动。","impact":"节日期间多个SLG同时争夺活跃和付费，单日榜位需结合活动结束后的留存再判断。","source":"FunPlus官方","url":"https://funplus.com/funplus-spreads-holiday-cheer-with-festive-updates/"},
    {"category":"城建生存 / 节日活动","date":"2026-12-19","title":"Tiles Survive!开启两周圣诞内容","summary":"12月15日至31日包含荒野寻礼、圣诞树升级、弹珠与灯光小游戏、许愿池及限定外观。","impact":"产品Google #25、iOS #32；活动窗口与双端中高位同窗，但暂不宣称确定因果。","source":"FunPlus官方","url":"https://funplus.com/funplus-spreads-holiday-cheer-with-festive-updates/"},
    {"category":"MOBA / 产品规划","date":"2026-12-17","title":"Wild Rift发布2027产品规划","summary":"官方讨论英雄更新、玩法演化、排位改进与新游玩方式；7.3h此前也调整英雄、装备与传送。","impact":"产品Google升至#32、iOS回到#36；双端同步回升值得继续验证，但不能直接写成规划带动收入。","source":"Wild Rift官方","url":"https://wildrift.leagueoflegends.com/en-us/news/game-updates/"},
    {"category":"塔防RPG / 限时活动","date":"2026-12-17","title":"Arknights的Bolívar Diagnosed活动仍在进行","summary":"故事集、Deterministic Chaos寻访、Holographic Combat Matrix Batch#2及自动作战优化持续开放。","impact":"产品Google回到#37、iOS掉榜，跨端反向说明活动窗口不能替代商店独立判断。","source":"Arknights官方","url":"https://www.arknights.global/news/5338"},
    {"category":"塔防 / 版本更新","date":"2026-12-16","title":"The Battle Cats更新并承接圣诞卡池","summary":"官方商店页显示12月16日更新；圣诞限定卡池同期可核验。","impact":"产品回到iOS #31，是版本与节日内容同窗的回榜信号，仍需下一有效快照确认承接。","source":"PONOS官方","url":"https://ponosgames.com/dl/index.html"},
    {"category":"长线4X / 节日运营","date":"2026-12","title":"Guns of Glory进入圣诞主题活动月","summary":"官方更新说明包含圣诞树、拼图、姜饼屋等节日活动，并调整联盟与商店奖励。","impact":"产品回到iOS #56，节日内容提供候选解释，但位置仍在截线附近。","source":"FunPlus官方","url":"https://funplus.com/updates/guns-of-glory-8-6-details/"},
    {"category":"头部SLG / 双榜","date":"2026-12-21","title":"Kingshot保持Google榜首，iOS仍居前列","summary":"官方定位持续强调城镇发展、防御、资源与联盟竞争；本次Google #1、iOS #2。","impact":"类Thronefall塔防获量层承接城镇经营和联盟4X的头部稳定性仍然突出。","source":"Century Games官方","url":"https://www.centurygames.com/games/kingshot/"},
    {"category":"跨平台 / IP策略","date":"2026-12-07","title":"Age of Empires回顾移动版PC跨端扩展","summary":"官方年度回顾确认Age of Empires Mobile PC版已进入Steam、Microsoft Store与Game Pass，并支持跨端体验。","impact":"产品本日Google回榜、iOS升23位；跨平台拓展是长期背景，不能直接解释单日上涨。","source":"Age of Empires官方","url":"https://www.ageofempires.com/news/age-of-empires-franchise-2026-update-a-look-back-and-a-look-forward"},
    {"category":"公司战略 / 软启动","date":"2026-12-09","title":"Stillfront结束战略审查并收缩北美与软启动项目","summary":"公司出售北美资产，并决定不将软启动中的Supremacy: Warhammer 40,000推向全球。","impact":"题材和IP不足以替代软启动留存、付费与规模化获量验证。","source":"Stillfront官方","url":"https://www.stillfront.com/en/stillfront-divests-its-north-american-games-and-concludes-the-strategic-review/"},
]
for rank, item in enumerate(news, 1):
    item["rank"] = rank

closing = [
    {"type":"判断","title":"周末累计变化让iOS显著比Google更活跃","detail":"Google 3进3出，iOS 6进6出；iOS同时出现Age of Empires +23、Dragon Traveler -19等大幅位移，不能把三天变化当成单日趋势。"},
    {"type":"判断","title":"内容活动对双端榜位的承接继续分化","detail":"Wild Rift双端改善，Arknights则Google回榜而iOS掉榜；同一活动或规划窗口必须分别观察两家商店。"},
    {"type":"判断","title":"节日运营开始集中影响中腰部竞争","detail":"Tiles Survive!、Guns of Glory、The Battle Cats等都处节日内容窗口，但只有部分产品同步改善，榜面仍由产品自身付费结构决定。"},
    {"type":"关注","title":"下个有效快照：验证Wild Rift与Age of Empires双端承接","detail":"若Wild Rift双端守住TOP40、Age of Empires iOS守住TOP40且Google留榜，才把本次周末回补视为较强连续信号。"},
    {"type":"关注","title":"未来2个有效快照：检查Arknights与Dragon Traveler活动回吐","detail":"Arknights需观察iOS能否回榜；Dragon Traveler若继续跌出TOP45，则12月17日限定活动更接近短期峰值。"},
    {"type":"关注","title":"截至12月31日：跟踪节日活动结束后的留榜率","detail":"重点记录Tiles Survive!、Guns of Glory与State of Survival在节日内容结束后是否维持当前区间，避免把活动期峰值写成长期增长。"},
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
    "summary": "相较12月18日有效快照，Google 3进3出、iOS 6进6出；2026-09-22精确90天基准缺失，较老产品内部pending。周末累计变化中，Wild Rift与Age of Empires双端改善，Arknights与Dragon Traveler的活动承接则出现分化。",
    "rankingSources": {"googlePlay": f"data/games-{STAMP}.json", "ios": f"data/ios-games-{STAMP}.json"},
    "previousRankingSources": {"googlePlay": f"data/games-{PREV}.json", "ios": f"data/ios-games-{PREV}.json"},
    "iconBundle": bundles[0], "iconOverrideBundles": bundles[1:],
    "rankingDynamics": {
        "googlePlay": {"label":"Google Play · Android","sourceTime":f"北京时间 {gh['sourceCapturedAt']} 直连抓取","anchors":"榜单锚点：#1 Kingshot · #25 Tiles Survive! · #60 Raid Rush","products":google_cards},
        "ios": {"label":"App Store · iPhone/iOS","sourceTime":f"Apple RSS updated={ih['sourceUpdated']}（北京时间榜单日期 {ih['dataDate']}）","anchors":"榜单锚点：#1 Pokémon GO · #25 Game of Thrones: Dragonfire · #60 Game of Thrones: Conquest","products":ios_cards},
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
