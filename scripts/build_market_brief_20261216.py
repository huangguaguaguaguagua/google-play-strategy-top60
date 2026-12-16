#!/usr/bin/env python3
"""Build the 2026-12-16 market brief, archive and local icon bundles."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE, STAMP, PREV, BASELINE = "2026-12-16", "20261216", "20261215", "2026-09-17"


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
    "com.plarium.vikings": "Vikings回到Google #58；这是2015年上线的成熟4X，不属于新品。当前只确认榜尾回榜，未发现足以解释本次进入的单一新节点。",
    "com.farlightgames.samo.gp": "Call of Dragons从Google #60掉榜；产品仍以奇幻自由行军、巨兽围猎和战宠承接联盟4X，本次属于截线附近轮换。",
    "1181774280": "Fire Emblem Heroes回到iOS #31；Book XI与新召唤活动是可核验节点，但一次回榜只能列为活动峰值候选。",
    "6450953550": "Top Heroes回到iOS #47，Google同期位于#20；双端差距仍大，本次先按iOS中后段回榜信号处理。",
    "1570095804": "Kingdom Guard回到iOS #52；成熟塔防+联盟产品位于截线附近，未发现可确认的新增重大转折。",
    "6447612873": "Sea War回到iOS #53；连续在榜稳定性不足，当前按榜尾回榜信号处理，不推断长期恢复。",
    "6741674823": "Watcher of Realms美国专属客户端从iOS #45掉榜；迁移后的长线承接仍待验证，不能用前一日入榜直接判断稳定盘。",
    "1411917616": "Rise of Castles从iOS #50掉榜，而Google仍在#22，跨端分化继续；不能用Android表现替代iOS判断。",
    "6740232087": "Aliens vs Zombies从iOS #59掉榜；其Google版本仍在#56，属于榜尾跨端轮换，未发现明确运营转折。",
    "1479198816": "Top War从iOS #60掉榜，Google仍在#44；昨日触及截线后退出，先记为连续榜尾风险信号。",
    "1241932094": "Last Day on Earth由iOS #58升至#44；成熟生存产品单日回升14位，但缺少可确认的单一节点，仍需后续快照验证。",
    "1611722542": "Kingdom Clash由iOS #43降至#57，昨日回榜后快速回落至截线附近，更接近短期峰值而非稳定上升。",
    "1592081003": "MARVEL SNAP由iOS #51降至#60，触及截线；卡组环境与赛季内容可能影响付费，但本次没有充分因果证据。",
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
    {"category":"头部SLG / 双榜","date":"2026-12-16","title":"Kingshot升至iOS榜首，Google保持前列","summary":"Kingshot本日升至iOS #1、Google #2；官方产品定位继续强调城镇发展、资源与联盟竞争。","impact":"头部位置反映当日付费强度，但仍需连续快照区分日波动与稳定领先。","source":"Century Games官方","url":"https://www.centurygames.com/games/kingshot/"},
    {"category":"战棋RPG / 新篇章","date":"2026-12-08","title":"Fire Emblem Heroes以Book XI节点回到iOS #31","summary":"Nintendo已开启Book XI并同步推出新召唤活动；产品本日回榜。","impact":"内容节点与回榜同窗，只能先列为活动峰值候选，不能据此断言长期复苏。","source":"Nintendo官方","url":"https://fire-emblem-heroes.com/en/topics/index.html?id=detail-20261207"},
    {"category":"末日SLG / 版本更新","date":"2026-12-15","title":"Doomsday: Last Survivors 1.64调整Rustwaste Conquest","summary":"版本追踪显示征服活动时长、自动集结和冬季内容发生调整。","impact":"成熟SLG继续通过缩短活动周期与自动化降低联盟参与门槛，榜位影响仍待后续验证。","source":"MaxCrit行业追踪","url":"https://maxcrit.com/"},
    {"category":"4X / 联盟活动","date":"2026-12-08","title":"Infinity Kingdom 3.0.2加入Warfront Breakthrough","summary":"官方列出联盟活动、队伍预设及既有活动调整。","impact":"产品两端保持中段，版本承接需用连续榜位而非单日变化判断。","source":"Infinity Kingdom官方论坛","url":"https://forum.gtarcade.com/topic/264600"},
    {"category":"并购 / 长线运营","date":"2026-12-09","title":"DECA Group收购Stillfront成熟游戏资产组合","summary":"Embracer披露DECA以3000万美元收购BitLife及一组成熟移动与在线游戏资产。","impact":"专业团队接管成熟产品、延长生命周期的行业路径继续强化。","source":"Embracer Group官方","url":"https://embracer.com/releases/deca-group-acquires-bitlife-and-a-portfolio-of-established-games-from-stillfront/"},
    {"category":"公司战略 / 软启动","date":"2026-12-09","title":"Stillfront结束战略审查并调整产品组合","summary":"Stillfront披露北美资产处置与产品组合调整，包含对软启动项目的取舍。","impact":"强IP与策略标签仍须通过软启动期留存、付费和规模化发行验证。","source":"Stillfront官方","url":"https://www.stillfront.com/en/stillfront-divests-its-north-american-games-and-concludes-the-strategic-review/"},
    {"category":"战术策略 / 区域发行","date":"2026-12-01","title":"三国战棋产品在八个亚洲地区发行","summary":"Qookka的三国战棋产品结合大地图SLG与Final Fantasy Tactics联动。","impact":"战棋SLG继续借成熟IP与区域发行降低获量门槛，但不能外推至美国榜表现。","source":"Inven Global","url":"https://labs.invenglobal.com/articles/28766/romance-of-the-three-kingdoms-strategy-edition-launches-in-8-asian-regions-on-december-1"},
    {"category":"策略IP / 平台扩展","date":"2026-12-07","title":"Age of Empires年度回顾确认Mobile PC Edition扩展","summary":"World’s Edge确认Age of Empires Mobile PC Edition扩展至Steam、Microsoft Store与Game Pass。","impact":"平台扩展是长期运营节点；本日iOS降至#52，不能据此判断扩展成败。","source":"Age of Empires官方","url":"https://www.ageofempires.com/news/age-of-empires-franchise-2026-update-a-look-back-and-a-look-forward"},
    {"category":"长线策略 / IP联动","date":"2026-11-17","title":"Supremacy: World War 3启动首个G.I. Joe联动","summary":"十年长线现代战争产品以Hasbro IP进入新赛季包装。","impact":"成熟硬核策略通过高认知IP扩大回流入口，但实际收入承接仍需榜面验证。","source":"Inven Global","url":"https://labs.invenglobal.com/articles/28717/gi-joe-joins-supremacy-world-war-3-in-first-ip-collaboration-with-hasbro"},
]
for rank, item in enumerate(news, 1):
    item["rank"] = rank

closing = [
    {"type":"判断","title":"Google稳定、iOS继续在榜尾高换位","detail":"Google仅1进1出且共同产品最大位移7位；iOS四进四出，并出现Last Day +14、Kingdom Clash −14，平台波动明显更高。"},
    {"type":"判断","title":"Kingshot与Whiteout继续占据双端头部","detail":"Kingshot升至iOS #1且Google #2，Whiteout为Google #3、iOS #2；头部城建生存双雄仍明显领先多数传统4X。"},
    {"type":"判断","title":"昨日iOS榜尾回榜承接迅速分化","detail":"Kingdom Clash降至#57，Rise of Castles与Top War掉榜；Last Fortress则升至#49，说明同批榜尾回榜并未形成统一持续性。"},
    {"type":"关注","title":"下个有效快照：验证Fire Emblem回榜","detail":"若Book XI节点后仍保持TOP40，可提高活动承接判断；若重新掉榜则按短期峰值处理。"},
    {"type":"关注","title":"未来1—2个有效快照：检查Kingdom Clash与MARVEL SNAP","detail":"两款已分别降至#57与#60；若继续退出，确认当前下滑为连续榜尾风险。"},
    {"type":"关注","title":"未来两个有效快照：观察Kingshot榜首稳定性","detail":"只有iOS连续保持前二且Google维持前三，才把本日榜首升级为稳定头部判断。"},
]


def status(rows):
    return {"top60":60,"newRelease90d":sum(x["comparison90d"]["status"] == "new" for x in rows),"surge90d":sum(x["comparison90d"]["status"] == "surge" for x in rows),"pending90d":sum(x["comparison90d"]["status"] == "pending" for x in rows),"baselineAvailable":True,"baselineDate":BASELINE}


brief = {
    "date":DATE,"timezone":"Asia/Shanghai","title":f"{DATE} 美国区策略手游双端市场日报",
    "summary":"相较12月15日有效快照，Google 1进1出、iOS 4进4出；2026-09-17精确90天基准可用。Kingshot升至iOS榜首，iOS榜尾回榜承接出现明显分化。",
    "rankingSources":{"googlePlay":f"data/games-{STAMP}.json","ios":f"data/ios-games-{STAMP}.json"},"previousRankingSources":{"googlePlay":f"data/games-{PREV}.json","ios":f"data/ios-games-{PREV}.json"},
    "iconBundle":bundles[0],"iconOverrideBundles":bundles[1:],
    "rankingDynamics":{
        "googlePlay":{"label":"Google Play · Android","sourceTime":f"北京时间 {gh['sourceCapturedAt']} 直连抓取","anchors":"榜单锚点：#1 Evony · #25 Lands of Jail · #60 Arknights","products":google_cards},
        "ios":{"label":"App Store · iPhone/iOS","sourceTime":f"Apple RSS updated={ih['sourceUpdated']}（北京时间榜单日期 {ih['dataDate']}）","anchors":"榜单锚点：#1 Kingshot · #25 Infinity Kingdom · #60 MARVEL SNAP","products":ios_cards}},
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
