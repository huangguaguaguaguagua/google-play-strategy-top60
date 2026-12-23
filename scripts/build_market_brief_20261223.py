#!/usr/bin/env python3
"""Build the 2026-12-23 market brief, archive and local icon bundles."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE, STAMP, PREV, BASELINE = "2026-12-23", "20261223", "20261222", "2026-09-24"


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
        "com.funplus.kingofavalon": "本日由#28降至#39，圣诞运营仍处活动窗口，但单日十一位回落不能直接归因于活动表现，先按待验证信号记录。",
        "com.justgame.jails": "本日由#33升至#27，与iOS由#60升至#33同时出现；双端同向改善值得继续观察，但未发现可确认的单一因果节点。",
        "com.wb.goog.got.conquest": "本日回到Google Play #60，而iOS由#28降至#32；12月版本内容仍在运营窗口，截线回榜只作待验证信号。",
    },
    "ios": {
        "6776076449": "本日进入iOS #38；12月22日上线Game of Ice & Fire赛季与新角色，是可核验同窗节点，但一次入榜不足以确认持续承接。",
        "6479020757": "本日回到iOS #49；Infinite Holidays于12月22日开启，是可核验同窗活动，但榜尾回归仍需连续快照验证。",
        "1619254071": "本日回到iOS #59；Season 17 Unbound于12月22日上线并加入Meowsen，属于可核验同窗节点，但仍处截线。",
        "6738469826": "本日由#60升至#33，Google也升至#27；双端同向改善强于单店波动，但原因尚未被直接确认。",
        "1575590830": "本日由#46升至#25；v30的The Dome、Perk Presets和双线路运行仍是近期可核验节点，二十一位上涨需后续快照确认留存。",
        "6746636289": "本日由#49升至#34；未发现可确认的同日重大节点，十五位回升只作待验证信号。",
        "1599937506": "本日由#37降至#47；IP长线角色收集仍处成熟运营，未找到足以解释十位回落的单一节点。",
        "1529067679": "本日由#43降至#53，Google仍在#50；前日双端回榜未转化为iOS中段承接，下一快照验证是否再次掉榜。",
        "6755585789": "本日由#41降至#50；1.46.0版本已发布，但版本上线与当日回落同窗，不能把更新简单等同于增长。",
        "6476261995": "本日由#33降至#41；未发现可确认的同日重大转折，单次回落不延伸为长线判断。",
        "6751086804": "本日由#40降至#48；未发现可确认的同日重大节点，进入榜尾风险区。",
        "1480616990": "本日由#47降至#55；Patch 8.0与2027规划均已公开，但沟通窗口没有阻止当日继续回落，仍只作待验证信号。",
        "6759788962": "本日由#15升至#8，进入TOP10；未取得足以单独解释七位上涨的官方节点，先记录为高位付费集中信号。",
    },
}


def patch_trends(path, rows, key, store):
    trends = load(path)
    for row in rows:
        item = trends[str(row["rank"])]
        patch = trend_patches[store].get(str(row[key]))
        if patch:
            item["sections"]["turningPoints"] = patch
        sections = item["sections"]
        item["summary"] = f"趋势：{sections['development']}\n关键转折：{sections['turningPoints']}\n主力素材：{sections['creative']}"
    save(path, trends)
    return {str(row[key]): trends[str(row["rank"])] for row in rows}


gt = patch_trends(f"data/trends-{STAMP}.json", google, "packageName", "googlePlay")
it = patch_trends(f"data/ios-trends-{STAMP}.json", ios, "appId", "ios")


def prior_trends(prefix, rows, key):
    by_rank = load(f"data/{prefix}trends-{PREV}.json")
    return {str(row[key]): by_rank[str(row["rank"])] for row in rows}


ogt, oit = prior_trends("", old_google, "packageName"), prior_trends("ios-", old_ios, "appId")

analyses = {
    "com.funplus.kingofavalon": "Frost & Flame由Google #28降至#39；圣诞运营仍在窗口，但活动在线不等于排名支撑，先按待验证回落处理。",
    "com.wb.goog.got.conquest": "Game of Thrones: Conquest回到Google #60，iOS则由#28降至#32；版本内容提供运营背景，截线回榜原因仍未确认。",
    "com.more.dayzsurvival.gp": "Last Shelter: Survival从Google #60掉榜；前次仅压线进入，本次属于截线轮换，不外推长期趋势。",
    "6776076449": "Plants on Fire进入iOS #38；12月22日Game of Ice & Fire赛季和新角色上线，是可核验同窗节点，但一次入榜不足以确认持续承接。",
    "6479020757": "DC: Dark Legion回到iOS #49；Infinite Holidays已于12月22日开启，活动与回榜同窗但不构成已证实因果。",
    "1619254071": "Honor of Kings回到iOS #59；Season 17 Unbound和新英雄Meowsen已上线，仍需观察能否脱离截线。",
    "6760406772": "Last Shelter: War Z从iOS #57掉榜；前次位于榜尾，本次只确认截线退出。",
    "1611722542": "Kingdom Clash从iOS #53掉榜；前日回榜未形成连续留榜，仍属于尾部轮换信号。",
    "1411917616": "Rise of Castles从iOS #59掉榜，而Google位于#23；跨端差距继续说明两店必须独立观察。",
    "6738469826": "Lands of Jail由iOS #60升至#33，Google也升至#27；双端同向改善值得关注，但原因尚未被直接确认。",
    "1575590830": "The Tower由iOS #46升至#25；v30的The Dome和预设系统是近期节点，二十一位上涨仍要看连续留榜。",
    "6746636289": "Forge Master由iOS #49升至#34；未发现可确认的同日重大节点，十五位回升只作待验证信号。",
    "1599937506": "Tacticus由iOS #37降至#47；成熟IP角色收集运营背景未变，十位回落原因未确认。",
    "1529067679": "Warpath由iOS #43降至#53，Google仍为#50；前日双端回榜未形成iOS中段承接。",
    "6755585789": "Overgeared Hero由iOS #41降至#50；1.46.0版本已发布，但更新与回落同窗，不能简单写成版本拉升。",
    "6476261995": "Age of Empires Mobile由iOS #33降至#41；未发现可确认的同日重大节点。",
    "6751086804": "Dragon Traveler由iOS #40降至#48，进入榜尾风险区；单日变化只作待验证信号。",
    "1480616990": "Wild Rift由iOS #47降至#55；Patch 8.0与2027规划均已公开，但当日结果仍回落。",
    "6759788962": "Lordrush由iOS #15升至#8进入TOP10；未取得能单独解释上涨的官方节点，只记录为高位付费集中信号。",
}


def cards_for(current, previous, key, store, current_trends, previous_trends):
    now, old = {str(x[key]): x for x in current}, {str(x[key]): x for x in previous}
    chosen = (set(now) ^ set(old)) | {x for x in set(now) & set(old) if abs(old[x]["rank"] - now[x]["rank"]) >= 7}
    result = []
    for pid in sorted(chosen, key=lambda x: ((now.get(x) or old[x])["rank"], x)):
        cur, prev = now.get(pid), old.get(pid)
        if cur and not prev:
            kind, label = "entry", f"进入/回榜 #{cur['rank']}"
        elif prev and not cur:
            kind, label = "exit", f"从 #{prev['rank']} 掉榜"
        else:
            delta = prev["rank"] - cur["rank"]
            kind, label = ("up" if delta > 0 else "down"), f"{'上升' if delta > 0 else '下降'} {abs(delta)} 位至 #{cur['rank']}"
        game = cur or prev
        trend = (current_trends if cur else previous_trends).get(pid, {})
        fallback = trend.get("sections", {}).get("turningPoints", "未发现可确认的近期重大转折。")
        result.append({"store":store,"productId":pid,"gameName":game["gameName"],"currentRank":cur and cur["rank"],"previousRank":prev and prev["rank"],"changeType":kind,"changeLabel":label,"analysis":analyses.get(pid, f"{game['gameName']}{label}；{fallback} 本次仅作待验证信号。"),"iconKey":f"{store}:{pid}","assetRank":game["assetRank"]})
    return result


google_cards = cards_for(google, old_google, "packageName", "googlePlay", gt, ogt)
ios_cards = cards_for(ios, old_ios, "appId", "ios", it, oit)
cards = google_cards + ios_cards


def asset_map(path):
    values = {}
    for filename in load(path)["files"]:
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
    {"category":"塔防新品 / 赛季更新","date":"2026-12-22","title":"Plants on Fire上线Game of Ice & Fire赛季","summary":"官方App Store版本说明加入Ice Queen、两名新单位、赛季目标及新年活动。","impact":"产品本日进入iOS #38；赛季上线是同窗节点，但需后续快照验证持续留榜。","source":"Plants on Fire官方App Store","url":"https://apps.apple.com/us/app/plants-on-fire/id6776076449"},
    {"category":"MOBA / 新赛季","date":"2026-12-22","title":"Honor of Kings开启Season 17 Unbound","summary":"官方发布新英雄Meowsen、Silver Knell Kaizer皮肤与英雄平衡调整。","impact":"产品本日回到iOS #59；新赛季是可核验节点，但仍处截线风险区。","source":"Honor of Kings官方","url":"https://www.honorofkings.com/global-en/news-detail.html?content_id=816e8fa2aa38ca4550ab076a54e8750ce058&father_content_id=816e8fa2aa38ca4550ab076a54e8750ce058&sid=576"},
    {"category":"策略经营 / 版本更新","date":"2026-12-23","title":"Lands of Jail发布1.0.56更新","summary":"官方App Store版本历史确认当日客户端更新。","impact":"产品双端同向上升至Google #27、iOS #33；更新与上涨同窗，但简略说明不足以确认具体因果。","source":"Lands of Jail官方App Store","url":"https://apps.apple.com/us/app/lands-of-jail/id6738469826"},
    {"category":"城建4X / 大版本","date":"2026-12-21","title":"Kingshot加入Hall of Glory与Popularity","summary":"官方更新同时加入Ancient Trial、外观与联盟等系统优化。","impact":"产品继续位居双端#1，更新重点落在收藏、社交展示与联盟运营，而非单一首发获量层。","source":"Kingshot官方","url":"https://kingshot.net/game-announcements/60-notice-12212026-update"},
    {"category":"IP策略 / 节日活动","date":"2026-12-17","title":"DC: Dark Legion开启Infinite Holidays","summary":"官方活动于12月22日至1月1日开放，并预告Hypertime Chronicle叙事PvE。","impact":"产品本日回到iOS #49，活动提供同窗背景，但榜尾回归仍需连续验证。","source":"FunPlus官方","url":"https://funplus.com/dc-dark-legion-infinite-holidays-event-and-new-storytelling-experience/"},
    {"category":"生存SLG / IP联动","date":"2026-12-15","title":"State of Survival联动Dead by Daylight","summary":"官方加入三名联动幸存者、专属小队与两项小游戏。","impact":"IP联动继续承担成熟SLG的内容与角色付费入口，但榜位变化仍需按商店独立观察。","source":"FunPlus官方","url":"https://funplus.com/state-of-survival-x-dead-by-daylight-crossover-event/"},
    {"category":"MOBA / 系统更新","date":"2026-12-14","title":"Wild Rift Patch 8.0推出Treasure Mall","summary":"官方整合日常、周常与月度奖励，并加入每月免费稀有皮肤轨道。","impact":"产品本日iOS降至#55、Google #30，系统更新没有自动形成当日双端同步支撑。","source":"Wild Rift官方","url":"https://wildrift.leagueoflegends.com/en-gb/news/game-updates/wild-rift-patch-8-0-treasure-mall-launch/"},
    {"category":"塔防 / 大版本","date":"2026-12-15","title":"The Tower v30加入The Dome与预设系统","summary":"官方版本说明列出The Dome、Perk Presets和双线路运行。","impact":"产品本日由iOS #46升至#25；大版本是近期节点，但二十一位反弹仍需后续承接。","source":"Tech Tree Games官方App Store","url":"https://apps.apple.com/us/app/the-tower-idle-tower-defense/id1575590830"},
    {"category":"新品 / 版本更新","date":"2026-12-22","title":"Overgeared Hero发布1.46.0版本","summary":"官方更新说明列出新内容、平衡与修复。","impact":"产品本日iOS由#41降至#50、Google #47，版本在线不等于即时榜位增长。","source":"Overgeared Hero官方","url":"https://overgeared.app/en/notice/update-notice-version-1-46-0/"},
]
for rank, item in enumerate(news, 1):
    item["rank"] = rank

closing = [
    {"type":"判断","title":"iOS仍比Google更易出现大位移","detail":"Google 1进1出且仅King of Avalon出现两位数回落；iOS 3进3出，并有Lands of Jail +27、The Tower +21、Forge Master +15。单日异动只作为待验证信号。"},
    {"type":"判断","title":"双端同向与跨端分化同时存在","detail":"Lands of Jail双端上升，Game of Thrones在Google截线回榜而iOS回落，Rise of Castles则Google #23、iOS掉榜；两套榜不能共享结论。"},
    {"type":"判断","title":"节日与版本节点密集，但榜面承接不一致","detail":"Plants on Fire、Honor of Kings与DC均有可核验节点；Wild Rift和Overgeared Hero却在更新窗口回落，不能把上线活动直接写成增长原因。"},
    {"type":"关注","title":"未来1—2个有效快照：验证三款iOS回榜产品","detail":"观察Plants on Fire能否守住TOP45，以及DC: Dark Legion、Honor of Kings能否脱离截线；否则仍应视为尾部轮换。"},
    {"type":"关注","title":"截至12月25日至1月1日：跟踪节日活动承接","detail":"记录DC: Dark Legion、State of Survival及FunPlus策略产品在活动中后段的榜位，区分活动峰值与持续留榜。"},
    {"type":"关注","title":"未来2个有效快照：检查The Tower与Lands of Jail","detail":"The Tower需验证能否维持TOP30；Lands of Jail若双端继续改善，才可把本日同向位移升级为更强信号。"},
]


def status(rows):
    return {"top60":60,"newRelease90d":sum(x["comparison90d"]["status"]=="new" for x in rows),"surge90d":sum(x["comparison90d"]["status"]=="surge" for x in rows),"pending90d":sum(x["comparison90d"]["status"]=="pending" for x in rows),"baselineAvailable":True,"baselineDate":BASELINE}


brief = {
    "date":DATE,"timezone":"Asia/Shanghai","title":f"{DATE} 美国区策略手游双端市场日报",
    "summary":"相较12月22日有效快照，Google 1进1出、iOS 3进3出。iOS大位移更集中；Lands of Jail双端同向上升，Game of Thrones与Rise of Castles呈现跨端分化。2026-09-24精确90天基准可用，Google 12款、iOS 12款被识别为近三个月飙升，iOS另有1款近90天新品。",
    "rankingSources":{"googlePlay":f"data/games-{STAMP}.json","ios":f"data/ios-games-{STAMP}.json"},"previousRankingSources":{"googlePlay":f"data/games-{PREV}.json","ios":f"data/ios-games-{PREV}.json"},
    "iconBundle":bundles[0],"iconOverrideBundles":bundles[1:],
    "rankingDynamics":{
        "googlePlay":{"label":"Google Play · Android","sourceTime":f"北京时间 {gh['sourceCapturedAt']} 直连抓取","anchors":"榜单锚点：#1 Kingshot · #25 Tiles Survive! · #60 Game of Thrones: Conquest","products":google_cards},
        "ios":{"label":"App Store · iPhone/iOS","sourceTime":f"Apple RSS updated={ih['sourceUpdated']}（北京时间榜单日期 {ih['dataDate']}）","anchors":"榜单锚点：#1 Kingshot · #25 The Tower · #60 Fire Emblem Heroes","products":ios_cards},
    },
    "newsMethod":"编辑热度：按时效、厂商/IP体量、双榜关联度与品类影响综合排序；不是第三方阅读量或舆情指数。","marketNews":news,"closing":closing,"globalStrategyRevenue":revenue,
    "status":{"googlePlay":status(google),"ios":status(ios)},
    "sources":[{"label":"Google Play美国区策略畅销榜直连","url":gh["sourceUrl"],"capturedAt":gh["sourceCapturedAt"]},{"label":"Apple官方美国区iPhone策略畅销RSS","url":ih["sourceUrl"],"updated":ih["sourceUpdated"],"sourceDateBeijing":ih["dataDate"]},{"label":"Sensor Tower全球收入榜中的策略产品","url":revenue["sourceUrl"],"period":revenue["period"],"estimateAsOf":revenue["estimateAsOf"]}],
    "downloads":{"markdown":f"reports/{DATE}.md","json":f"data/market-brief-{STAMP}.json"},
}


def markdown(value):
    lines=[f"# {DATE} 美国区策略手游双端市场日报","",value["summary"],"","## 数据源与口径","",f"- Google Play：`{gh['sourceCapturedAt']}`（北京时间直连抓取）",f"- Apple App Store：RSS `updated={ih['sourceUpdated']}`，北京时间榜单日期 `{ih['dataDate']}`",f"- 90天基准：{BASELINE}完整同口径TOP60快照可用；三类状态按上架日期、新品、飙升、常规顺序互斥计算。","","## 1. 双榜当日异动产品",""]
    for store in ("googlePlay","ios"):
        section=value["rankingDynamics"][store]; lines += [f"### {section['label']}","",section["sourceTime"]+"。",""]
        for item in section["products"]: lines += [f"#### {item['gameName']}｜{item['changeLabel']}","",item["analysis"],""]
    lines += ["## 2. 策略手游市场热点","",value["newsMethod"],""]
    for item in news: lines += [f"### {item['rank']}. [{item['title']}]({item['url']})","",f"- 类别：{item['category']}｜发布日期：{item['date']}｜来源：{item['source']}",f"- 事实摘要：{item['summary']}",f"- 市场含义：{item['impact']}",""]
    lines += ["## 3. 综合判断与后续关注",""]
    for item in closing: lines += [f"### {item['type']}｜{item['title']}","",item["detail"],""]
    lines += ["## 4. Sensor Tower 全球收入榜中的策略产品","",f"- 数据期：{revenue['periodLabel']}｜{revenue['strategyMatches']}款核心策略产品",""]
    for item in revenue["rankings"]: lines += [f"- 全球总榜 #{item['rank']}｜{item['gameName']}｜{item['publisher']}｜{item['movementLabel']}｜{item['yoyRevenueLabel']}"]
    lines += ["",revenue["methodologyNote"],"","## 下载与来源","",f"- JSON：`{value['downloads']['json']}`",f"- Markdown：`{value['downloads']['markdown']}`",""]
    return "\n".join(lines)


save(f"data/market-brief-{STAMP}.json",brief)
(ROOT/f"reports/{DATE}.md").write_text(markdown(brief),encoding="utf-8")
manifest=load("reports/manifest.json")
entry={"date":DATE,"title":brief["title"],"summary":brief["summary"],"markdown":brief["downloads"]["markdown"],"json":brief["downloads"]["json"]}
manifest["updated"]=DATE
manifest["reports"]=sorted([entry]+[x for x in manifest["reports"] if x["date"]!=DATE],key=lambda x:x["date"],reverse=True)
save("reports/manifest.json",manifest)
for stable,versioned in (("data/games.json",f"data/games-{STAMP}.json"),("data/ios-games.json",f"data/ios-games-{STAMP}.json"),("data/enrichment.json",f"data/enrichment-{STAMP}.json"),("data/ios-enrichment.json",f"data/ios-enrichment-{STAMP}.json"),("data/trends.json",f"data/trends-{STAMP}.json"),("data/ios-trends.json",f"data/ios-trends-{STAMP}.json")):
    save(stable,load(versioned))
print(f"Wrote {len(google_cards)} Google cards, {len(ios_cards)} iOS cards, {len(news)} news items and {len(bundles)} icon bundles")
