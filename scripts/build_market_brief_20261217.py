#!/usr/bin/env python3
"""Build the 2026-12-17 market brief, archive and local icon bundles."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE, STAMP, PREV, BASELINE = "2026-12-17", "20261217", "20261216", "2026-09-18"


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def save(path, value):
    (ROOT / path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


google, old_google = load(f"data/games-{STAMP}.json"), load(f"data/games-{PREV}.json")
ios, old_ios = load(f"data/ios-games-{STAMP}.json"), load(f"data/ios-games-{PREV}.json")
gh = load(f"data/history/google-play/{DATE}.json")
ih = load(f"data/history/ios/{DATE}.json")
revenue = load("data/sensortower-global-strategy-revenue-latest.json")


def trend_map(prefix, rows, key, stamp):
    by_rank = load(f"data/{prefix}trends-{stamp}.json")
    return {str(row[key]): by_rank[str(row["rank"])] for row in rows}


gt = trend_map("", google, "packageName", STAMP)
ogt = trend_map("", old_google, "packageName", PREV)
it = trend_map("ios-", ios, "appId", STAMP)
oit = trend_map("ios-", old_ios, "appId", PREV)

overrides = {
    "com.riotgames.league.wildrift": "Wild Rift回到Google #60；它是成熟MOBA，并非核心策略收入口径产品。本次只确认榜尾回榜，未发现可确认的单一新增节点。",
    "com.ProjectMoon.LimbusCompany": "Limbus Company从Google #51掉榜；产品仍依赖核心用户与角色/章节更新，本次位于截线轮换，不能据此判断长期走弱。",
    "1479198816": "Top War回到iOS #50，Google同期为#45；两端都处于中后段，本次先按成熟合成SLG回榜信号处理。",
    "1411917616": "Rise of Castles回到iOS #53，而Google位于#20；跨端差距仍大，不能用Android稳定度替代iOS判断。",
    "1554247785": "Yu-Gi-Oh! Master Duel回到iOS #55；12月卡表与内容更新可核验，但一次榜尾回归只能列为活动承接候选。",
    "1058528141": "War Machines回到iOS #58；成熟坦克对战产品仍在截线附近轮换，未发现足以解释本次进入的确定性新节点。",
    "6450953550": "Top Heroes从iOS #47掉榜，而Google为#39；昨日回榜未形成连续留榜，属于跨端分化与榜尾风险信号。",
    "1540557475": "Last Fortress从iOS #49掉榜，Google仍在#46；本次为截线附近退出，未发现可确认的重大运营转折。",
    "1570095804": "Kingdom Guard从iOS #52掉榜；昨日回榜仅维持一个有效快照，暂按短期榜尾峰值处理。",
    "1611722542": "Kingdom Clash从iOS #57掉榜；它已连续从#43降至#57再退出，榜尾风险由单日信号升级为连续信号。",
    "1025120568": "Mobile Legends美国客户端由iOS #48升至#33；它是MOBA而非核心策略收入口径产品，单日+15只作分类榜内波动记录。",
    "921022358": "Star Wars: Galaxy of Heroes由iOS #20升至#7；12月16日更新与General Draven预告是可核验节点，但仍需后续快照确认活动承接。",
    "1035712810": "Game of Thrones: Conquest由iOS #35降至#48；官方同期公布War for the Throne解锁安排，榜位却回落，不能简单把活动公告等同于收入提升。",
    "1592081003": "MARVEL SNAP由iOS #60回升至#49，暂时离开截线；仍需连续快照确认是短期回补还是稳定恢复。",
    "1071976327": "Lords Mobile由iOS #58升至#47；成熟4X出现榜尾回补，但缺少可确认的单一新节点，暂不推断长期复苏。",
    "6742513653": "Galaxy Defense由iOS #50降至#59，已接近截线；本次只确认榜尾风险，不能据单日位移断言产品衰退。",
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
        analysis = overrides.get(product_id, f"{game['gameName']}{label}；{signal} 本次仅作待验证信号。")
        result.append({
            "store": store,
            "productId": product_id,
            "gameName": game["gameName"],
            "currentRank": cur and cur["rank"],
            "previousRank": prev and prev["rank"],
            "changeType": change_type,
            "changeLabel": label,
            "analysis": analysis,
            "iconKey": f"{store}:{product_id}",
            "assetRank": game["assetRank"],
        })
    return result


google_cards = cards_for(google, old_google, "packageName", "googlePlay", gt, ogt)
ios_cards = cards_for(ios, old_ios, "appId", "ios", it, oit)
cards = google_cards + ios_cards


def assets(path):
    values = {}
    for filename in load(path)["files"]:
        values.update(load("assets/" + filename))
    return values


ga, ia = assets("assets/manifest.json"), assets("assets/ios-manifest.json")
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
    {"category":"全球收入 / 官方月榜","date":"2026-12","title":"Sensor Tower最新官方月榜仍为2026年11月期","summary":"官方博客最新完整Worldwide Top 10仍为11月期；本次工作日检查未发现新一期。","impact":"继续保留真实月份与策略子集，不用第三方12月中途榜替代官方月榜。","source":"Sensor Tower官方","url":revenue["sourceUrl"]},
    {"category":"战棋RPG / 版本更新","date":"2026-12-16","title":"Star Wars: Galaxy of Heroes更新后升至iOS #7","summary":"12月16日更新加入General Draven预告、Jaxxon可刷取调整及一组玩法和修复内容。","impact":"更新与+13位同窗，但单个有效快照只能作为活动承接候选，不能直接确认因果。","source":"SWGOH.GG版本追踪","url":"https://swgoh.gg/patches/2026-12-16/"},
    {"category":"IP策略 / 官方活动","date":"2026-12-16","title":"Game of Thrones: Conquest公布王座战争解锁安排","summary":"官方公布12月War for the Throne与Rebellion Weekends的SOP解锁时间。","impact":"产品本日iOS反而下降13位，说明活动公告与即时付费榜表现并非简单同向。","source":"Game of Thrones: Conquest官方","url":"https://www.gotconquest.com/news/2026/12/16/upcoming-sop-unlocks-december-war-for-the-throne-and-rebellion-weekends/"},
    {"category":"头部SLG / 双榜","date":"2026-12-17","title":"Kingshot同时登顶Google与iOS策略畅销榜","summary":"Kingshot由Google #2升至#1，并继续保持iOS #1；官方定位仍强调城镇发展、资源、防御与联盟竞争。","impact":"双端同日榜首强化了头部付费强度信号，但仍需连续快照确认稳定性。","source":"Century Games官方","url":"https://www.centurygames.com/games/kingshot/"},
    {"category":"战棋RPG / 新篇章","date":"2026-12-08","title":"Fire Emblem Heroes继续承接Book XI内容节点","summary":"Nintendo已开启Book XI并同步推出新召唤活动；产品本日仍留在iOS TOP40。","impact":"连续留榜提高了活动承接可信度，但尚不足以判断长期收入复苏。","source":"Nintendo官方","url":"https://fire-emblem-heroes.com/en/topics/index.html?id=detail-20261207"},
    {"category":"卡牌策略 / 规则更新","date":"2026-12","title":"Yu-Gi-Oh! Master Duel以12月卡表和内容更新回榜","summary":"12月禁限卡表与月初内容更新已生效，产品本日回到iOS #55。","impact":"规则环境重置可带来回流，但当前仍处榜尾，承接强度需要后续快照验证。","source":"Yugipedia资料汇总","url":"https://yugipedia.com/wiki/December_2026_Lists_(Master_Duel)"},
    {"category":"末日SLG / 版本更新","date":"2026-12-15","title":"Doomsday: Last Survivors 1.64调整Rustwaste Conquest","summary":"版本追踪显示征服活动时长、自动集结和冬季内容发生调整。","impact":"成熟SLG继续通过缩短活动周期与自动化降低联盟参与门槛，榜位影响仍待验证。","source":"MaxCrit行业追踪","url":"https://maxcrit.com/"},
    {"category":"4X / 联盟活动","date":"2026-12-08","title":"Infinity Kingdom 3.0.2加入Warfront Breakthrough","summary":"官方列出联盟活动、队伍预设及既有活动调整。","impact":"产品Google升至#26、iOS处于中段，版本承接需用连续榜位判断。","source":"Infinity Kingdom官方论坛","url":"https://forum.gtarcade.com/topic/264600"},
    {"category":"并购 / 长线运营","date":"2026-12-09","title":"DECA Group收购Stillfront成熟游戏资产组合","summary":"Embracer披露DECA以3000万美元收购BitLife及一组成熟移动与在线游戏资产。","impact":"专业团队接管成熟产品、延长生命周期的行业路径继续强化。","source":"Embracer Group官方","url":"https://embracer.com/releases/deca-group-acquires-bitlife-and-a-portfolio-of-established-games-from-stillfront/"},
    {"category":"公司战略 / 软启动","date":"2026-12-09","title":"Stillfront结束战略审查并调整产品组合","summary":"Stillfront披露北美资产处置与产品组合调整，包含对软启动项目的取舍。","impact":"强IP与策略标签仍须通过软启动期留存、付费和规模化发行验证。","source":"Stillfront官方","url":"https://www.stillfront.com/en/stillfront-divests-its-north-american-games-and-concludes-the-strategic-review/"},
]
for rank, item in enumerate(news, 1):
    item["rank"] = rank

closing = [
    {"type":"判断","title":"Google继续稳定，iOS波动集中于中后段","detail":"Google仅1进1出且共同产品最大位移5位；iOS四进四出，并出现Mobile Legends +15、Star Wars +13与GOT Conquest −13。"},
    {"type":"判断","title":"Kingshot实现双端同日榜首","detail":"Kingshot为Google #1、iOS #1，Whiteout Survival为Google #3、iOS #2；城建生存头部仍显著领先传统4X。"},
    {"type":"判断","title":"活动节点与榜位反应明显分化","detail":"Star Wars在更新同窗升至#7，GOT Conquest在官方活动公告同窗降至#48；两者都只能作为待验证信号，不能直接归因。"},
    {"type":"关注","title":"未来两个有效快照：验证Star Wars活动峰值","detail":"若继续保持iOS TOP15，可提高12月16日更新承接判断；若快速回落则按短期活动峰值处理。"},
    {"type":"关注","title":"下个有效快照：检查四款iOS回榜产品","detail":"Top War、Rise of Castles、Master Duel与War Machines均位于#50以后；继续留榜才说明回流承接超过单日。"},
    {"type":"关注","title":"未来1—2个有效快照：观察跨端榜尾分化","detail":"Top Heroes、Last Fortress、Kingdom Guard与Kingdom Clash已退出iOS但部分仍在Google留榜，需要分别判断，禁止串用另一商店趋势。"},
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
    "date": DATE,
    "timezone": "Asia/Shanghai",
    "title": f"{DATE} 美国区策略手游双端市场日报",
    "summary": "相较12月16日有效快照，Google 1进1出、iOS 4进4出；2026-09-18精确90天基准可用。Kingshot实现双端榜首，Star Wars与GOT Conquest呈现相反活动窗口信号。",
    "rankingSources": {"googlePlay": f"data/games-{STAMP}.json", "ios": f"data/ios-games-{STAMP}.json"},
    "previousRankingSources": {"googlePlay": f"data/games-{PREV}.json", "ios": f"data/ios-games-{PREV}.json"},
    "iconBundle": bundles[0],
    "iconOverrideBundles": bundles[1:],
    "rankingDynamics": {
        "googlePlay": {"label":"Google Play · Android","sourceTime":f"北京时间 {gh['sourceCapturedAt']} 直连抓取","anchors":"榜单锚点：#1 Kingshot · #25 GIRLS' FRONTLINE 2 · #60 Wild Rift","products":google_cards},
        "ios": {"label":"App Store · iPhone/iOS","sourceTime":f"Apple RSS updated={ih['sourceUpdated']}（北京时间榜单日期 {ih['dataDate']}）","anchors":"榜单锚点：#1 Kingshot · #25 Summoners War · #60 Guns of Glory","products":ios_cards},
    },
    "newsMethod": "编辑热度：按时效、厂商/IP体量、双榜关联度与品类影响综合排序；不是第三方阅读量或舆情指数。",
    "marketNews": news,
    "closing": closing,
    "globalStrategyRevenue": revenue,
    "status": {"googlePlay": status(google), "ios": status(ios)},
    "sources": [
        {"label":"Google Play美国区策略畅销榜直连","url":gh["sourceUrl"],"capturedAt":gh["sourceCapturedAt"]},
        {"label":"Apple官方美国区iPhone策略畅销RSS","url":ih["sourceUrl"],"updated":ih["sourceUpdated"],"sourceDateBeijing":ih["dataDate"]},
        {"label":"Sensor Tower全球收入榜中的策略产品","url":revenue["sourceUrl"],"period":revenue["period"],"estimateAsOf":revenue["estimateAsOf"]},
    ],
    "downloads": {"markdown":f"reports/{DATE}.md","json":f"data/market-brief-{STAMP}.json"},
}


def markdown(value):
    lines = [f"# {DATE} 美国区策略手游双端市场日报", "", value["summary"], "", "## 数据源与口径", "", f"- Google Play：`{gh['sourceCapturedAt']}`（北京时间直连抓取）", f"- Apple App Store：RSS `updated={ih['sourceUpdated']}`，北京时间榜单日期 `{ih['dataDate']}`", f"- 90天基准：{BASELINE}两端同口径完整快照可用。", "", "## 1. 双榜当日异动产品", ""]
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
