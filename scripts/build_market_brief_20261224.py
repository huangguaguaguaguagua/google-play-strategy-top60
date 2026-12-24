#!/usr/bin/env python3
"""Publish the reviewed December 24 market editorial and validate all release assets."""

from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import base64
import io
import json
import re

from PIL import Image

DATE, STAMP, PREV, BASELINE = "2026-12-24", "20261224", "20261223", "2026-09-25"


def load(path):
    return json.loads(Path(path).read_text())


def save(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


news_values = [
    ("城建4X / 节日运营","2026-12-22","Kingshot开放节日活动与冬日兑换","官方预告圣诞主题活动，并确认 Winter Gift Shop 开放至 12 月 29 日 UTC。","Kingshot双端仍为#1；需要观察兑换结束后的榜首稳定性，现有排名不支持拆分活动贡献。","Century Games","https://www.centurygames.com/kingshot-event-preview/"),
    ("联盟4X / 社区活动与赛季","2026-12-08","万国觉醒的圣诞社区活动与联盟赛季相接","RoK Builder 12月22日更新汇编并核对莉莉丝公告：主题摄影征集已开启，March of the Legions 正式剧情定于12月25日上线。","本日该作 Android #22、iOS #21，两个渠道均上涨且发生在剧情正式上线之前，不能写成上线后的效果。","RoK Builder（汇编并附莉莉丝原始公告）","https://rokbuilder.com/news/december-2026-event-rotation/"),
    ("塔防 / 集成战略","2026-12-21","明日方舟公布 Black Flow of the Drowning Seekers 预告","悠星全球服官方预告确认新一轮集成战略于12月23日开放。","本日iOS压线回榜、Google也上涨，值得核验新内容能否将iOS带离#60；同窗不等于已证实驱动力。","Arknights Official – Yostar","https://www.youtube.com/watch?v=JwmIRZAW1VQ"),
    ("IP策略 / 节日活动","2026-12-18","Dragonfire公布 Great Winter Feast","官方列出12月24日至31日的节日安排，限定市场可用 Winter’s Charms 兑换。","活动日历与 Conquest 不同；两个权游产品应分开观察，不用共用IP解释当天榜位。","Game of Thrones: Dragonfire 官方","https://news.gotdragonfire.com/great-winter-feast-holiday-special-events/"),
    ("IP策略 / 节日活动","2026-12-17","DC: Dark Legion 节日活动已进入开放期","Infinite Holidays 于12月22日开启，活动持续至1月1日；发行商同时介绍 Hypertime Chronicle 叙事PvE。","节日奖励和叙事PvE是两个不同运营入口，活动中段的连续榜位比昨日一次回榜更能说明承接。","FunPlus","https://funplus.com/dc-dark-legion-infinite-holidays-event-and-new-storytelling-experience/"),
    ("城建策略 / 节日进度","2026-12-10","Clash of Clans 的 Craft Event 进入收尾对照窗","Supercell公告列出12月22日08:00 UTC的 Craft Event 结束时间，玩家此前可在活动内推进制作。","iOS从#15到#8发生在公告结束时间之后，不将这次反弹归为 Craft Event 当日峰值。","Supercell","https://supercell.com/en/games/clashofclans/blog/news/fire-up-the-forge-its-time-for-the-craft-event/"),
    ("塔防新品 / 赛季","2026-12-22","Plants on Fire 推出 Game of Ice & Fire","美国商店版本说明列有 Ice Queen、新单位和赛季目标。","iOS从#38回落至#46但尚未掉榜，节日内容之后应先观察能否稳住前50。","Plants on Fire 官方 App Store","https://apps.apple.com/us/app/plants-on-fire/id6776076449"),
    ("塔防长线 / 角色活动","2026-12-14","The Battle Cats 节日活动开放到12月28日","GameMeca报道 PONOS 限时开放 Working Nyantaclaus 与圣诞角色活动。","iOS #36→#27 与活动窗口重叠，可以对照活动结束后连续快照；不能直接归因为角色销售。","GameMeca","https://www.gamemeca.com/en/view.php?gid=1785531"),
    ("生存SLG / IP联动","2026-12-15","State of Survival 联动 Dead by Daylight","官方确认联动幸存者、专题小队和小游戏。","与权游和DC的节日活动相比，这是用不同IP扩展成熟SLG的角色内容；榜位判断仍按商店独立。","FunPlus","https://funplus.com/state-of-survival-x-dead-by-daylight-crossover-event/"),
    ("卡牌对战 / 回流窗口","2026-12-14","Clash Royale 提醒年底前领取回流金币","官方视频公告在12月31日前回归可领取符合条件的金币奖励。","这是期限明确的存量回流触点，适合跨年追踪，不能只靠商店排名识别回流规模。","Clash Royale 官方","https://www.youtube.com/watch?v=hgzoNhTVJdY"),
]
news = [dict(zip(("category","date","title","summary","impact","source","url"), vals), rank=i) for i, vals in enumerate(news_values, 1)]

card_notes = {
    "googlePlay": {
        "com.farlightgames.samo.gp":"Call of Dragons 返回 #58；立体地形、飞行单位和联盟巨兽是成熟产品的长线内容，本次仍是截线回榜，未确认新的驱动节点。",
        "com.plarium.vikings":"Vikings 前一日仅 #55，本次跌出可见范围；不能从截线退出推断超出 TOP60 的具体名次或收入降幅。",
        "com.lilithgame.roc.gp":"万国觉醒 #29→#22，同时 iOS #39→#21。12月25日的 March of the Legions 尚未正式上线，这一轮双端改善不能写成赛季正式启动后的效果。",
        "com.wb.goog.got.conquest":"昨日压线回榜后升至 #54，但 iOS 由 #32 回落至 #47；IP相同而商店方向相反，Android能否离开榜尾仍待确认。",
    },
    "ios": {
        "6447612873":"Sea War 回到 #51；潜艇射击（前端玩法）承接海军基地建设，但没有证据表明哪种入口推动了这次回榜。",
        "1464872022":"明日方舟回到 #60，Google 上升到 #31。悠星公布 Black Flow of the Drowning Seekers 预告，iOS仍未证明活动能带来持续留榜。",
        "1540557475":"Last Fortress 回到 #59，Google 也在 #60；两端都贴近截线，与持续回到中段仍有差别。",
        "6805006706":"Age of Spirits 回到 #58；iOS本次只观察到截线回归，Google 仍有同名产品在榜，不能据此判断付费或买量同步。",
        "1274354704":"Guns of Glory 回到 #52，Android 继续在榜；较 #59–60 多一点留榜空间，但没有可确认的单一活动推力。",
        "1619254071":"Honor of Kings 从 #59 掉榜，新赛季此前已上线；昨日回榜未连续维持，也不能把榜尾退出直接写成赛季失效。",
        "1181774280":"Fire Emblem Heroes 从 #60 掉榜；成熟战棋的卡池运营没有因一次截线退出而被证实出现长期变动。",
        "6755173751":"Evo Defense 从 #57 掉榜；合并塔防产品暂失本次可见名次，后续要区分短期退出和持续不在榜。",
        "1529067679":"Warpath 从 #53 掉榜，Android仍留榜；iOS从昨日下移到今日出界是两次同向信号，但不能外推Android。",
        "1480616990":"Wild Rift 从 #55 掉榜，而Android仍在榜；Patch 8.0在运营窗口，不足以证明它导致下滑或未产生效果。",
        "1354260888":"万国觉醒 #39→#21，Android同步涨至 #22。圣诞社区活动与未来赛季节点提供观察窗口，不能确认是内容或买量带来的涨幅。",
        "1035712810":"Conquest 从 #32 降到 #47，Google却升至 #54；与 Dragonfire 的节日活动属于不同产品，不能合并归因。",
        "1575590830":"The Tower 从 #25 回到 #40，仍好于两份快照前的 #46；v30有可核验功能变更，走势却还不支持持稳前30。",
        "1071744151":"War and Order 由 #42 升至 #33，Android 同步上行但幅度较小；尚无证据分离联盟活跃与新增付费的贡献。",
        "850057092":"The Battle Cats #36→#27，恰逢 PONOS 圣诞角色活动开放期；活动后若仍高于此前区间，再评估是否持续承接。",
        "6776076449":"Plants on Fire #38→#46，昨日进榜后仍留在前50；现阶段只能验证短期留榜，不能确认赛季带来了稳定名次。",
        "6746636289":"Forge Master 继昨日上涨15位后又由 #34 升至 #26；已有两次同向变化，但尚无公开付费结构或明确运营节点解释。",
        "529479190":"Clash of Clans #15→#8，Google仍在前列；Craft Event 在采样前已经结束，暂按节日窗口后的单次反弹记录。",
        "1662335371":"Raid Rush #31→#25，反向于同店的 The Tower；同属塔防但玩法与付费节奏不同，不能视为品类整体抬升。",
    },
}

company_overrides = {
    "com.farlightgames.samo.gp": ("FARLIGHT / Farlight Games / Lilith Games","莉莉丝（Farlight Games 全球发行品牌）","已确认","Google Play列FARLIGHT；Farlight官方披露其为莉莉丝全球发行品牌，并将Call of Dragons列作2023年发行产品。","https://www.farlightgames.com/about/"),
    "6447612873": ("江锋 聂（Apple店铺）/ Tap4fun（疑似产品体系）","疑似成都尼毕鲁科技（Tap4fun）产品体系","疑似","Apple美国店铺显示江锋 聂；既有线索指向Tap4fun，但没有同等强度公开证据把当前苹果卖家与集团直接连结。","https://apps.apple.com/us/app/id6447612873"),
    "1540557475": ("LIFE GAME PTE. LTD. / IM30","LIFE GAME PTE. LTD.（海外发行）/ 北京龙创悦动（IM30产品体系）","已确认","Apple Lookup核对Life Game发行端；IM30官网 Our Games 产品列表明确收录 Last Fortress Underground。","https://www.im30.net/index.html"),
    "com.more.lastfortress.gp": ("LIFE GAME PTE. LTD. / IM30","LIFE GAME PTE. LTD.（海外发行）/ 北京龙创悦动（IM30产品体系）","已确认","Google Play开发者资料列 LIFE GAME PTE. LTD.；IM30官网 Our Games 列出 Last Fortress Underground。","https://www.im30.net/index.html"),
    "1274354704": ("FunPlus International AG / FunPlus / KingsGroup","趣加游戏（FunPlus发行，KingsGroup研发体系）","已确认","Apple Lookup核对FunPlus International AG；趣加官方产品页以及Lost Island公告均点名Guns of Glory为FunPlus产品。","https://funplus.com/games/guns-of-glory/"),
}


def assets(path):
    combined = {}
    for name in load(path)["files"]:
        combined.update(load("assets/" + name))
    return combined


def image_check(data):
    assert data.startswith("data:image/webp;base64,")
    with Image.open(io.BytesIO(base64.b64decode(data.split(",", 1)[1], validate=True))) as img:
        img.verify()


def build_platform(store, prefix, key, directory, asset_path):
    games = load(f"data/{prefix}games-{STAMP}.json")
    previous = load(f"data/{prefix}games-{PREV}.json")
    history = load(f"data/history/{directory}/{DATE}.json")
    baseline = load(f"data/history/{directory}/{BASELINE}.json")
    assert len(games) == len(history["rankings"]) == len(baseline["rankings"]) == 60
    assert [g["rank"] for g in games] == list(range(1, 61))
    now, old = ({str(g[key]): g for g in dataset} for dataset in (games, previous))
    assert len(now) == 60 and list(now) == [str(g[key]) for g in history["rankings"]]
    assert baseline["store"] == directory and baseline["country"] == "US"
    ranks90 = {str(g[key]):g["rank"] for g in baseline["rankings"]}
    assert len(ranks90) == 60
    trends = load(f"data/{prefix}trends-{STAMP}.json")
    earlier = load(f"data/{prefix}trends-20261222.json")
    earlier_ranks = {str(r[key]):str(r["rank"]) for r in load(f"data/{prefix}games-20261222.json")}
    enrichment = load(f"data/{prefix}enrichment-{STAMP}.json")
    imgs = assets(asset_path)
    icons, cards = {}, []
    for g in games:
        pid, rank = str(g[key]), str(g["rank"])
        for suffix in ("icon","store"):
            image_check(imgs[f"{int(g['assetRank']):02d}_{suffix}"])
        c = g["comparison90d"]
        is_new = BASELINE <= g["releaseDateIso"] <= DATE
        expected = "new" if is_new else "surge" if ranks90.get(pid,0)-g["rank"] > 5 else "normal"
        assert c["status"] == expected and c["baselineDate"] == BASELINE and c["evidence"], (g["gameName"], c)
        if is_new:
            assert c["classificationBasis"] == "releaseDate" and c["evidenceUrl"]
        for audit in ("sourceAudit","lifecycleAudit"):
            assert trends[rank][audit]["reviewedAt"] == DATE and trends[rank][audit]["sources"]
        sections = trends[rank]["sections"]
        if re.search(r"(本日(?:由|进入|回到)|前日双端回榜)", sections["turningPoints"]):
            old_turn = earlier.get(earlier_ranks.get(pid),{}).get("sections",{}).get("turningPoints","")
            if old_turn and not re.search(r"(本日|昨日|今日|本次回榜)", old_turn):
                sections["turningPoints"] = old_turn
            else:
                sections["turningPoints"] = "未发现可确认的新增重大转折。"
            trends[rank]["summary"] = "\n".join(f"{label}：{sections[field]}" for label,field in (("趋势","development"),("关键转折","turningPoints"),("主力素材","creative")))
        assert trends[rank]["summary"].count("\n") == 2
        if pid in company_overrides:
            en, cn, confidence, basis, url = company_overrides[pid]
            enrichment["productCompaniesByRank"][rank].update(en=en, cn=cn, confidence=confidence, basis=basis, source=url)
        if pid not in old or pid in company_overrides:
            company = enrichment["productCompaniesByRank"][rank]
            company.update(reviewedAt=DATE, storePublisher=g["developer"])
            company["sources"] = list(dict.fromkeys([g["storeUrl"], company["source"]]))
    for pid, note in card_notes[store].items():
        cur, prev = now.get(pid), old.get(pid)
        assert cur or prev, (store,pid)
        if not prev:
            kind, label = "entry", f"进入/回榜 #{cur['rank']}"
        elif not cur:
            kind, label = "exit", f"从 #{prev['rank']} 掉榜｜当前不在TOP60"
        else:
            delta = prev["rank"] - cur["rank"]
            assert delta
            kind, label = ("up","上升") if delta > 0 else ("down","下降")
            label += f" {abs(delta)} 位至 #{cur['rank']}"
        g = cur or prev
        ik = f"{store}:{pid}"
        icons[ik] = imgs[f"{int(g['assetRank']):02d}_icon"]
        image_check(icons[ik])
        cards.append(dict(store=store,productId=pid,gameName=g["gameName"],currentRank=cur and cur["rank"],previousRank=prev and prev["rank"],changeType=kind,changeLabel=label,analysis=note,iconKey=ik,assetRank=g["assetRank"]))
    assert {c["productId"] for c in cards if c["changeType"]=="entry"} == now.keys()-old.keys()
    assert {c["productId"] for c in cards if c["changeType"]=="exit"} == old.keys()-now.keys()
    for kind, stem in ((games,"games"),(enrichment,"enrichment"),(trends,"trends")):
        save(f"data/{prefix}{stem}-{STAMP}.json", kind)
        save(f"data/{prefix}{stem}.json", kind)
    counts = Counter(x["comparison90d"]["status"] for x in games)
    print(store, counts, "cards:", len(cards))
    return history, games, cards, icons, dict(top60=60,newRelease90d=counts["new"],surge90d=counts["surge"],normal90d=counts["normal"],pending90d=counts["pending"],baselineAvailable=True,baselineDate=BASELINE,unchangedRanks=sum(now[k]["rank"]==old[k]["rank"] for k in now.keys() & old.keys()))


gh, google, gc, gi, gs = build_platform("googlePlay","","packageName","google-play","assets/manifest.json")
ih, ios, ic, ii, ins = build_platform("ios","ios-","appId","ios","assets/ios-manifest.json")
assert gh["sourceMethod"].startswith("Google Play PlayStoreUi / vyAe2") and gh["crossCheck"]["sourceRole"] == "audit-only"
assert ih["dataDate"] == gh["dataDate"] == DATE
revenue = load("data/sensortower-global-strategy-revenue-latest.json")
assert revenue == load("data/sensortower-global-strategy-revenue-202611.json")
icons = list((gi | ii).items())
bundles = []
for idx in range(0,len(icons),5):
    name=f"assets/market-icons-{STAMP}-{idx//5+1:02d}.json"
    save(name,dict(icons[idx:idx+5]))
    bundles.append(name)

summary = (f"相比12月23日，Google Play 1进1出、{gs['unchangedRanks']}款同位；iOS 5进5出、{ins['unchangedRanks']}款同位。"
           f"万国觉醒双端上涨至#22/#21；Conquest在Google回升、iOS回落。"
           f"精确90天基准为{BASELINE}：Google新品{gs['newRelease90d']}、飙升{gs['surge90d']}；iOS新品{ins['newRelease90d']}、飙升{ins['surge90d']}。"
           "Google 的 Warpath 与 iOS 的 Tiles Survive! 按各店当前官方上架字段归为新品；同一商店早期快照已见相同ID，已记录冲突，不视为首次上线。")
closing = [
    {"type":"判断","title":"节前波动主要集中在iOS，头部并未一起换位","detail":"双端都由 Kingshot 居首，iOS却有5进5出；Kingshot的冬日兑换仍在开放，但 Google 同位产品更多，不能把两端都描述为节日集体拉升。"},
    {"type":"判断","title":"联盟4X出现有分辨力的双端信号","detail":"万国觉醒双端上行发生在 March of the Legions 正式剧情开始前；权游 Conquest 一升一降，而另一款 Dragonfire 才公告了 Great Winter Feast，品牌共性不能代替按产品核验。"},
    {"type":"判断","title":"塔防活动并未带来同向榜面","detail":"The Battle Cats 与 Raid Rush 上行，The Tower 和新品 Plants on Fire 回落；圣诞活动、既有版本和榜位方向不同，不能把它们归成同一波品类增长。"},
    {"type":"关注","title":"未来两个有效快照：验证iOS回榜深度","detail":"重点看明日方舟、Last Fortress 和 Age of Spirits 能否脱离 #58–#60；同时记录 Warpath 和 Wild Rift 是否回榜。"},
    {"type":"关注","title":"12月25–29日：拆分联盟节点与节日活动","detail":"对照万国觉醒剧情上线后的双端快照、Kingshot兑换窗口和 Dragonfire 节庆活动；只有多个连续观测方向一致时才提高判断置信度。"},
    {"type":"关注","title":"12月28日后首两次有效快照：复查塔防承接","detail":"看 The Battle Cats 活动结束后能否留在前30，以及 The Tower 是否重回前30、Plants on Fire 是否连续留在前50。"},
]

def section(label,time,rows,cards):
    return {"label":label,"sourceTime":time,"anchors":"榜单锚点："+ " · ".join(f"#{i} {rows[i-1]['gameName']}" for i in (1,25,60)),"products":cards}

apple_bj = datetime.fromisoformat(ih["sourceUpdated"]).astimezone(ZoneInfo("Asia/Shanghai"))
method = "编辑热度：综合时效、厂商/IP体量、双榜关联度和品类影响；不是第三方阅读量或舆情指数。"
brief = {
    "date":DATE,"timezone":"Asia/Shanghai","title":f"{DATE} 美国区策略手游双端市场日报","summary":summary,
    "rankingSources":{"googlePlay":f"data/games-{STAMP}.json","ios":f"data/ios-games-{STAMP}.json"},
    "previousRankingSources":{"googlePlay":f"data/games-{PREV}.json","ios":f"data/ios-games-{PREV}.json"},
    "iconBundle":bundles[0],"iconOverrideBundles":bundles[1:],
    "rankingDynamics":{"googlePlay":section("Google Play · Android",f"北京时间 {gh['capturedAt']} 直连抓取",google,gc),
                       "ios":section("App Store · iPhone/iOS",f"Apple RSS updated={ih['updated']}（北京时间 {apple_bj.isoformat()}，源已更新）",ios,ic)},
    "marketNews":news,"newsMethod":method,"closing":closing,"globalStrategyRevenue":{k:v for k,v in revenue.items() if k != "sourceTop10Archive"},
    "status":{"googlePlay":gs,"ios":ins},
    "sources":[{"label":"Google Play PlayStoreUi","url":gh["sourceUrl"],"sourceEndpoint":gh["sourceEndpoint"],"capturedAt":gh["capturedAt"],"dataDate":gh["dataDate"],"crossCheck":gh["crossCheck"]},
               {"label":"Apple官方美国区iPhone策略畅销RSS","url":ih["sourceUrl"],"updated":ih["updated"],"sourceDateBeijing":ih["dataDate"],"stale":False},
               {"label":"Sensor Tower全球收入榜中的策略产品","url":revenue["sourceUrl"],"period":revenue["period"]}],
    "downloads":{"markdown":f"reports/{DATE}.md","json":f"data/market-brief-{STAMP}.json"},
}
save(brief["downloads"]["json"],brief)
lines=[f"# {brief['title']}","",summary,"","## 1. 双榜当日异动产品",""]
for store, detail in brief["rankingDynamics"].items():
    lines += [f"### {detail['label']}","",detail["sourceTime"]+"。",detail["anchors"]+"。",""]
    lines += [f"- **{c['gameName']}｜{c['changeLabel']}**：{c['analysis']}" for c in detail["products"]]
    lines += [""]
lines += ["## 2. 策略手游市场热点","",method,""]
for n in news:
    lines += [f"### {n['rank']}. [{n['title']}]({n['url']})","",f"{n['category']}｜{n['date']}｜{n['source']}","",f"{n['summary']} 市场含义：{n['impact']}",""]
lines += ["## 3. 综合判断与后续关注",""]
for c in closing:
    lines += [f"- **{c['type']}｜{c['title']}**：{c['detail']}"]
lines += ["","## Sensor Tower 全球收入榜中的策略产品","",f"[{revenue['periodLabel']}官方来源]({revenue['sourceUrl']})｜{revenue['strategyMatches']}款核心策略产品。",revenue["methodologyNote"],"",revenue["marketSummary"]["yearOverYearCalculationNote"],""]
for g in revenue["rankings"]:
    lines += [f"- 全球总榜 #{g['rank']}｜{g['gameName']}｜{g['publisher']}｜上月 #{g['previousPeriodRank']}｜{g['movementLabel']}｜{g['yoyRevenueLabel']}"]
lines += ["",f"[全球策略子集 JSON](../data/sensortower-global-strategy-revenue-202611.json) · [双端日报 JSON](../{brief['downloads']['json']})",""]
Path(brief["downloads"]["markdown"]).write_text("\n".join(lines))
manifest = load("reports/manifest.json")
entry = {"date":DATE,"title":brief["title"],"summary":summary,**brief["downloads"]}
manifest.update(updated=DATE,reports=sorted([entry]+[e for e in manifest["reports"] if e["date"]!=DATE],key=lambda e:e["date"],reverse=True))
assert len({e["date"] for e in manifest["reports"]}) == len(manifest["reports"])
save("reports/manifest.json",manifest)

audit = gh["crossCheck"]
assert audit.get("overlapCount") is not None
methods = iter((
    f"直接请求 Google Play 美国区 GAME_STRATEGY / topgrossing TOP60。北京时间抓取 {gh['capturedAt']}；AppBrain 仅作审计（源标注 {audit['sourceLastUpdated']}，重合{audit['overlapCount']}款、同位{audit['sameRankCount']}款、最大位差{audit['maxAbsRankDifference']}位）。",
    f"Apple 美国区 iPhone Games > Strategy 官方畅销 RSS：updated={ih['updated']}（北京时间 {apple_bj.isoformat()}），数据源已更新；上架时间使用美国区 Apple Lookup。",
))
baselines = iter(f"<strong>状态窗口：</strong>{BASELINE} → {DATE}。精确同口径TOP60基准可用；新品{s['newRelease90d']}款、飙升{s['surge90d']}款，pending {s['pending90d']}款。" for s in (gs,ins))
app_path = Path("app-20260819d.js")
app = app_path.read_text().replace(PREV,STAMP).replace("2026-12-23",DATE).replace("2026-09-24",BASELINE)
app = re.sub(r'(?m)^    method: ".*",$',lambda _:f'    method: {json.dumps(next(methods),ensure_ascii=False)},',app,count=2)
app = re.sub(r'(?m)^    baselineCopy: ".*",$',lambda _:f'    baselineCopy: {json.dumps(next(baselines),ensure_ascii=False)},',app,count=2)
app_path.write_text(app)
index_path = Path("index.html")
index_path.write_text(index_path.read_text().replace(PREV,STAMP))
assert len(news) == 10 and len(gc)+len(ic)==len(icons)
print("GOOGLE",gh["capturedAt"],"APPLE",ih["updated"],"CARDS",len(gc),len(ic),"NEWS",len(news))
