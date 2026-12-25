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

DATE, STAMP, PREV, BASELINE = "2026-12-25", "20261225", "20261224", "2026-09-26"


def load(path):
    return json.loads(Path(path).read_text())


def save(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


news_values = [
    ("生存城建 / 节日活动","2026-12-24","Whiteout Survival 发布 Starlight Dreamer","Century Games 发布圣诞主题活动预告，主题为向星星许愿；公开页未披露收入数据。","产品仍为双端#2。可用后续连续快照验证节日内容与头部稳定是否同窗，不能把当前榜位拆成活动贡献。","Century Games 官方","https://www.centurygames.com/whiteout-survival-starlight-dreamer/"),
    ("IP策略 / 限时兑换","2026-12-18","Dragonfire 开启 Great Winter Feast","WB Games 给出的活动期为12月24日至31日，限时市场使用 Winter’s Charms。","iOS #29→#18，Android #43持平；与同IP Conquest 双端下行形成对照。","Game of Thrones: Dragonfire 官方","https://news.gotdragonfire.com/great-winter-feast-holiday-special-events/"),
    ("回合制战术 / 更新","2026-12-24","Limbus Company 发布圣诞签到更新通知","Project Moon 的 Steam 公告公开12月24日更新，修订圣诞签到活动的解锁与计时说明。","更新窗口内iOS回到#36；Steam能确认产品活动节点，但不证明美国iOS付费涨幅由此造成。","Project Moon 官方 Steam 公告","https://store.steampowered.com/news/app/1973530?emclan=103582791473108638&emgid=667256672057558031"),
    ("新品 / 放置策略","2026-12-17","Skyblade 开启正式服务器与首发奖励","发行方确认12月17日开服，并公布预注册奖励、首周抽取资源及连续登录奖励。","iOS首次在本项目可见快照入榜#54，仍处首发验证；观察首发奖励窗口之后是否留榜。","Skyblade／Boltray 官方","https://skyblade.boltray.com/news/249"),
    ("城建4X / 节日兑换","2026-12-22","Kingshot 冬日礼品商店延续至12月29日","Century Games 将 Winter Gift Shop 的截止时间写为12月29日23:59 UTC，并列出12月22日起的节日玩法。","Kingshot双端仍居首；后续更值得对照兑换结束前后的名次，以及 Whiteout Survival 的头部表现。","Century Games 官方","https://www.centurygames.com/kingshot-event-preview/"),
    ("联盟4X / 跨服赛季","2026-12-08","万国觉醒 March of the Legions 进入计划开启日","RoK Builder 12月22日更新汇编，引用莉莉丝官方预告列出12月25日正式剧情开启，实际王国安排以游戏内通知为准。","iOS从#21退至#25，Android #22不变；只能等待赛季开启后连续观测，不能借计划日期归因。","RoK Builder（附官方预告）","https://rokbuilder.com/news/december-2026-event-rotation/"),
    ("IP策略 / 阵容运营","2026-12-14","Transformers: Eternal War 更新至12月14日维护版本","Apple Lookup 记录最近版本于12月14日更新，说明只列修复问题；商店持续突出汽车人与霸天虎共同对付新势力。","美国iOS回榜#42，仍在上架后的90天窗口；版本说明不能解释回榜，也不能视同大型IP活动。","Transformers: Eternal War 美国区 App Store","https://apps.apple.com/us/app/transformers-eternal-war/id6772922295"),
    ("塔防新品 / 节日赛季","2026-12-22","Plants on Fire 的冰火赛季叠加新年活动","美国区商店版本说明列出 Ice Queen、两名新单位及赛季目标。","入榜#38后先降至#46、再到#58，验证任务已从冲进前50转为能否守榜。","Plants on Fire 美国区 App Store","https://apps.apple.com/us/app/plants-on-fire/id6776076449"),
    ("IP策略 / 节日活动","2026-12-17","DC: Dark Legion 的 Infinite Holidays 仍在开放","FunPlus 公布12月22日至1月1日节日窗口，同时介绍另一个叙事PvE玩法 Hypertime Chronicle。","iOS从#53掉榜，线上有活动和实际榜位承接是两件事，需观察是否再次回榜。","FunPlus 官方","https://funplus.com/dc-dark-legion-infinite-holidays-event-and-new-storytelling-experience/"),
    ("生存SLG / IP联动","2026-12-15","State of Survival 与 Dead by Daylight 的联动窗口","FunPlus 公布三名联动幸存者、专题小队和两项玩法活动。","与圣诞签到或兑换不同，这类联动以角色与专属玩法运营成熟用户，排名不能代替付费构成。","FunPlus 官方","https://funplus.com/state-of-survival-x-dead-by-daylight-crossover-event/"),
]
news = [dict(zip(("category","date","title","summary","impact","source","url"), vals), rank=i) for i, vals in enumerate(news_values, 1)]

card_notes = {
    "googlePlay": {
        "com.more.dayzsurvival.gp":"回到#60，取代昨日同样压线的 Last Fortress；同属IM30产品体系，但没有证据证明两款产品间存在付费迁移。",
        "com.more.lastfortress.gp":"从#60退出；iOS也从#59掉出。双端各一份样本同向，但两端昨日都贴近截线，无法推断跌幅。",
        "com.YoStarEN.Arknights":"Android从#31退至#42，iOS同时从#60掉出；新集成战略已公开，公开资料不足以分离玩法活动和付费节奏。",
        "com.riotgames.league.wildrift":"由#30降至#38，iOS仍在榜外；系统版本已上线，但当前快照不支持把系统改版写成回升。",
        "com.im30.ROE.gp":"从#27退至#35。同体系其他产品既有回榜也有掉榜，不把产品家族的单日变化合并为一个原因。",
        "com.camelgames.superking":"从#38升至#32；与前一个快照也同向，但未核实到足以解释上涨的新增运营节点。",
    },
    "ios": {
        "6444112366":"回榜#36，明显高于截线；Project Moon公告存在同窗的圣诞签到更新，但跨平台公告不能证实iOS收入归因。",
        "6772922295":"回榜#42。IP角色和自动编队是当前商店入口；仍在11月11日上架后的验证期，不因修复版本就认定增长。",
        "6450953550":"回榜#49，同时Android #45→#40；两店都改善，未证实回榜来自具体活动还是尾部流动。",
        "6760406772":"回到#51；这是 LAST ORIGIN 店铺版本，不与 Google 的 Last Shelter: Survival 共用身份或上架日期。",
        "6761033889":"12月17日正式开服后进入#54；御剑、离线修炼与十日登录奖励是已公开的首发承接，投放作用和持续留榜仍未知。",
        "1611722542":"回到#56；中世纪兵种编队与自动战斗的榜尾回归，在连续留榜前不视为走强。",
        "1071673198":"2017年已上架的联盟策略老作压线回到#60；商店资料没有给出能解释本次回榜的重大新节点。",
        "1274354704":"由#52掉榜，Android却#36→#31；同一产品的双店方向相反，不能据此判断整体彩量变化。",
        "6479020757":"Infinite Holidays仍在窗口，但从#53掉出；需要下一份iOS有效快照判断节日中段能否回榜。",
        "1118115766":"从#54掉榜；付费塔防与免费长线产品的变现结构不同，不能将掉榜写成免费IAP表现。",
        "6743368869":"从#57退出，Google仍在榜；昨日已接近截线，退出只作观察。",
        "6805006706":"昨天回到#58后即掉榜；Google仍留榜，本次仅确认iOS再次跌出。",
        "1540557475":"从#59退出，Google同时退出；这验证了上一快照的截线风险，未证明长线衰退。",
        "1464872022":"昨日压线回到#60、今天再掉出，Android也退到#42；短窗口内未形成iOS持续承接。",
        "6741568655":"美国发行版本由#56跳到#28，幅度最大；未确认版本、买量或活动中哪一项解释跳升，也不并入全球版本。",
        "1575590830":"#25→#40→#55，连续两个快照各退15位；下一份数据待看能否守住截线，不能把回撤写成已验证版本影响。",
        "6776076449":"#46→#58，冰火赛季期仍在榜、但已临截线；新品留榜比一次上冲更重要。",
        "1642607669":"节日市场公告窗口内由#29升至#18，Google #43持平；只记录同窗，并与Conquest分别处理。",
        "1662335371":"#25→#35；同店 The Tower 也下滑，但两种塔防的资源节奏不同，不能以同一天判定品类整体走弱。",
        "6738469826":"#38→#48，Android仍在TOP25；iOS下滑与跨端差距同时扩大，后续看该差距是否延续。",
        "6751086804":"从#48回到#38；未找到足以解释10位变化的公开运营节点，暂记单日反弹。",
        "852912420":"由#37回到#27，重回前30；没有把单日变化归因于特定角色或礼包。",
        "1035712810":"iOS #47→#53、Android #54→#59；这与同IP Dragonfire 的iOS上涨方向相反，不能共用一个节日归因。",
    },
}

company_overrides = {
    "6761033889": ("Boltray Games / BOLTRAY PTE. LTD. / Leiting / G-bits","Boltray Games（香港雷霆信息旗下发行；吉比特／雷霆体系）","已确认","Apple Lookup列BOLTRAY PTE. LTD.为法律销售主体；吉比特年度报告列其为香港雷霆信息全资子公司，Boltray官方产品站确认Skyblade。","https://static.cninfo.com.cn/finalpage/2026-03-27/1225034642.PDF"),
    "com.more.dayzsurvival.gp": ("IM30 / Beijing Longchuang Yuetong","北京龙创悦动（IM30产品体系）","已确认","Google Play产品页与IM30官方游戏列表对应，且IM30官方隐私政策明确覆盖Last Shelter: Survival；不把结论自动外推到不同App ID的War Z。","https://www.im30.net/index.html"),
    "6444112366": ("Project Moon Co., Ltd.","Project Moon（月亮计划；韩国独立研发与发行）","已确认","美国区Apple Lookup列Project Moon；Project Moon官方独立运营产品网站及更新公告。","https://limbuscompany.com/"),
    "1071673198": ("KOOFEI LIMITED / Lightning Studios Limited (possible product operator)","KOOFEI LIMITED（Apple发行）；疑似Lightning Studios产品体系","疑似","Apple Lookup列KOOFEI LIMITED，商品版权及产品隐私政策保留Lightning Studios线索；未找到足以确认股权或最终集团的披露。","https://gameofkings-app.com/privacypolicy.html"),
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
    assert not Path(f"data/history/{directory}/{BASELINE}.json").exists()
    assert len(games) == len(history["rankings"]) == 60
    assert [g["rank"] for g in games] == list(range(1, 61))
    now, old = ({str(g[key]): g for g in dataset} for dataset in (games, previous))
    assert len(now) == 60 and list(now) == [str(g[key]) for g in history["rankings"]]
    assert history["store"] == directory and history["country"] == "US" and history["dataDate"] == DATE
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
        expected = "new" if is_new else "pending"
        assert c["status"] == expected and c["baselineDate"] == BASELINE and c["evidence"], (g["gameName"], c)
        if is_new:
            assert c["classificationBasis"] == "releaseDate" and c["evidenceUrl"]
        if pid == "6761033889":
            sec = trends[rank]["sections"]
            sec["turningPoints"] = "官方12月17日开服公告明确首周资源和十日签到；本次#54是首发验证样本，尚未找到转入成熟阶段的重大转折。"
            trends[rank]["summary"] = "\n".join(f"{label}：{sec[field]}" for label,field in (("趋势","development"),("关键转折","turningPoints"),("主力素材","creative")))
            for audit in ("sourceAudit","lifecycleAudit"):
                link = {"label":"Boltray官方开服公告","url":"https://skyblade.boltray.com/news/249","type":"primary"}
                if link not in trends[rank][audit]["sources"]:
                    trends[rank][audit]["sources"].append(link)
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
    notes = card_notes[store]
    assert all(k in notes for k in now.keys() ^ old.keys())
    for pid, note in notes.items():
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
    return history, games, cards, icons, dict(top60=60,newRelease90d=counts["new"],surge90d=counts["surge"],normal90d=counts["normal"],displayedRegular90d=counts["normal"]+counts["pending"],pending90d=counts["pending"],baselineAvailable=False,baselineDate=BASELINE,unchangedRanks=sum(now[k]["rank"]==old[k]["rank"] for k in now.keys() & old.keys()))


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

summary = (f"相比12月24日，Google Play 1进1出、{gs['unchangedRanks']}款同位；iOS 7进7出、{ins['unchangedRanks']}款同位，两端榜首均为Kingshot。"
           f"Dragonfire iOS升至#18而Google持平#43；Conquest双端回落。"
           f"缺少各店{BASELINE}精确90天基准：Google与iOS按本店官方上架字段分别识别{gs['newRelease90d']}、{ins['newRelease90d']}款新品；旧作内部待判定，页面照常展示。"
           "Google Warpath、iOS Tiles Survive! 前后上架字段与更早同ID在榜记录冲突，已留证，不等于首次上线。")
closing = [
    {"type":"判断","title":"iOS换位显著多于Google，头部两款仍不变","detail":"iOS七进七出、仅8款同位，Google一进一出、23款同位。Kingshot、Whiteout Survival双端维持#1/#2；冬日兑换与Starlight Dreamer是同窗官方信息，不能得出节日拉动整个榜面的结论。"},
    {"type":"判断","title":"同一权游IP的两款策略产品走出不同轨迹","detail":"Great Winter Feast处公告活动窗口，Dragonfire在iOS进前20而Google持平；Conquest两端下滑。节日运营和IP共性不能作为跨产品或跨店的因果解释。"},
    {"type":"判断","title":"首发与回榜都有亮点，但承接不只看活动上线","detail":"Skyblade开服后iOS首次入榜、Limbus在圣诞签到窗口回到中段；反过来，Plants on Fire连退至#58、DC在节日窗口掉榜。两组对照说明需要分别验证留榜。"},
    {"type":"关注","title":"未来两份有效快照：核对新进与节日回榜","detail":"优先确认Skyblade能否守住TOP60、Limbus能否留在前45，以及DC是否在1月1日节日窗口结束前回榜。"},
    {"type":"关注","title":"截至12月29–31日：按端观察权游和创意活动","detail":"对照Dragonfire限定市场与Kingshot冬日兑换截止前后快照；看Dragonfire iOS能否连续停留TOP25，以及Google是否出现同向变化。"},
    {"type":"关注","title":"下一份和再下一份有效快照：确认塔防榜尾风险","detail":"The Tower与Plants on Fire均在#55–#58；若继续退榜，则记录连续下行，不凭单日推断入口失效。同步观察2026年12月25日计划开启的万国觉醒剧情是否在两店出现连续同向信号。"},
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
baselines = iter(f"<strong>状态窗口：</strong>{BASELINE} → {DATE}。缺少精确同口径 9 月 26 日基准；新品{s['newRelease90d']}款，其余按常规在榜样式展示，暂不统计飙升。" for s in (gs,ins))
app_path = Path("app-20260819d.js")
app = app_path.read_text().replace(PREV,STAMP).replace("2026-12-24",DATE).replace("2026-09-25",BASELINE)
app = re.sub(r'(?m)^    method: ".*",$',lambda _:f'    method: {json.dumps(next(methods),ensure_ascii=False)},',app,count=2)
app = re.sub(r'(?m)^    baselineCopy: ".*",$',lambda _:f'    baselineCopy: {json.dumps(next(baselines),ensure_ascii=False)},',app,count=2)
app_path.write_text(app)
index_path = Path("index.html")
index_path.write_text(index_path.read_text().replace(PREV,STAMP))
assert len(news) == 10 and len(gc)+len(ic)==len(icons)
print("GOOGLE",gh["capturedAt"],"APPLE",ih["updated"],"CARDS",len(gc),len(ic),"NEWS",len(news))
