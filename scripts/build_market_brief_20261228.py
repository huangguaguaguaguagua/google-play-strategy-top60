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

DATE, STAMP, PREV, BASELINE = "2026-12-28", "20261228", "20261225", "2026-09-29"


def load(path):
    return json.loads(Path(path).read_text())


def save(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


news_values = [
    ("卡组策略 / 新单位","2026-12-24","Draft Showdown 公布化石拼装传奇单位","美国商店版本说明预告12月27日上线 Discosaurus：收集头、躯干和尾部化石以召唤单位。","新单位不是直接抽成品，而把拼装放进对局决策；iOS回榜#27、Android升至#49，是值得单独追踪的玩法信号，非已证实收入归因。","Draft Showdown 美国区 App Store","https://apps.apple.com/us/app/draft-showdown/id6743368869"),
    ("卡牌对战 / 回流运营","2026-12-26","Clash Royale 开放节日赛季免费通行证","ClashHaven 12月27日更新，转述 Supercell 官号：免费 Pass Royale 领取窗口至1月3日22:00 UTC。","双端同向到 iOS #13、Android #24；免费领取本身不等于付费，需对照窗口结束后的留榜。","ClashHaven（转述官方公告）","https://www.clashhaven.com/news/clash-royale-free-pass-royale-clash-to-the-finish-2026"),
    ("塔防编队 / IP联动","2026-12-22","Watcher of Realms 美国版上线绿野仙踪活动","美国区商店版本记录确认 The Wonderful Wizard of Oz 和 Frostfall Jamboree，同时将装备突袭扩展到第30关。","美国版回榜#32，观察召唤与关卡挑战是否带来持续留榜，不把全球版混入美国版。","Watcher of Realms - US 美国区 App Store","https://apps.apple.com/us/app/watcher-of-realms-us/id6741674823"),
    ("科幻4X / 分服活动","2026-12-20","Foundation 的 Aurora Christmas Eve 分服开启","Frontier News 12月23日更新：首批服务器12月24日开，另批12月25日至1月1日，公开奖励包括舰船外观。","Foundation 两店均升至#28。分批开放形成可比较窗口；榜单总量不能分辨哪批服务器贡献。","Frontier News（附原始公告）","https://murpo.com/news/klara-game-news-46dc3183144c014a684e"),
    ("战棋/IP / 连续运营","2026-12-18","Tacticus 排期圣诞商店及两项战棋节点","美国区版本记录：12月25日开始 Spoils of Grotmas、27日推出 Know No Fear、29日开启 Crusade 第三季。","iOS #45→#37；节日商店、角色事件和新赛季不在同一天，应按窗口分别验证。","Warhammer 40,000: Tacticus 美国区 App Store","https://apps.apple.com/us/app/warhammer-40-000-tacticus/id1599937506"),
    ("IP策略 / 节日商店","2026-12-18","Dragonfire 的 Great Winter Feast 继续开放","WB Games 公布12月24日至31日活动，Winter’s Charms 可在限时市集兑换。","iOS #18→#33，Android小升至#41；同一活动窗口仍会分化，不能把窗口开放等同于双端拉升。","Game of Thrones: Dragonfire 官方","https://news.gotdragonfire.com/great-winter-feast-holiday-special-events/"),
    ("城建4X / 冬日兑换","2026-12-22","Kingshot 冬日礼品商店接近兑换截止","Century Games 公布 Winter Gift Shop 至12月29日23:59 UTC，提醒兑换 Winter Credits。","Kingshot 双榜仍#1；用兑换关闭前后快照测试榜首韧性，而不是将后续变化预先归因。","Century Games 官方","https://www.centurygames.com/kingshot-event-preview/"),
    ("生存城建 / 节日主题","2026-12-24","Whiteout Survival 推出 Starlight Dreamer","Century Games 公布圣诞主题的 Starlight Dreamer，未披露活动的付费或规模数据。","双端#2不变；与 Kingshot 的兑换对照适合观察头部份额稳定，不能据排名估计两款营收。","Century Games 官方","https://www.centurygames.com/whiteout-survival-starlight-dreamer/"),
    ("载具战术 / 老产品回流","2026-12-04","World of Tanks Blitz 节庆城镇持续至1月6日","Blitz 官方给出北美活动窗口及代币兑换、圣诞树和战车奖励。","iOS #58首次出现在本项目快照，关注节庆结束后的榜尾承接；虽被Apple纳入策略类别，不套用全球核心策略子集。","World of Tanks Blitz 官方","https://wotblitz.com/en/news/festive-town-2026"),
    ("联盟4X / 城市主题","2026-12-08","万国觉醒跨服剧情与 Zenith of Power 相继开启","RoK Builder 12月22日更新汇编并附莉莉丝预告：March of the Legions 计划12月25日、Dark Descent 城市主题活动计划12月27日。","万国觉醒 Android #22→#18、iOS #25→#23；两节点紧邻，不把改善归给其中任意一个。","RoK Builder（附官方预告）","https://rokbuilder.com/news/december-2026-event-rotation/"),
]
news = [dict(zip(("category","date","title","summary","impact","source","url"), vals), rank=i) for i, vals in enumerate(news_values, 1)]

card_notes = {
    "googlePlay": {
        "com.ProjectMoon.LimbusCompany":"回到#56，iOS却从#36掉出。已核实12月24日签到更新，但不能用同一公告解释两店方向相反。",
        "com.bw.ud.googleplay":"回榜#57，iOS版本升至#30；潜艇短局与基地经营并存，不能从跨端榜位反推出流量来源。",
        "com.Sunborn.SnqxExilium.Glo":"回到#60；当前Google released字段与更早在榜记录有冲突。榜尾回归不代表重新全球首发。",
        "com.proximabeta.aoemobile":"由#53掉出，iOS也从#43退至#54；双端走弱仅覆盖这段快照间隔，未证实长期拐点。",
        "com.cyberjoy.galaxydefense":"从#58掉出；上一份已在截线附近，先记作榜尾退出，不推断站外排名。",
        "com.more.dayzsurvival.gp":"上一份回到#60后再次掉出，未形成连续留榜；不与iOS不同App ID的 War Z 混为一作。",
        "com.wb.goog.got.conquest":"#59→#40，iOS也回升；和另一个权游产品 Dragonfire 的iOS回落相反，需要分开观察。",
        "com.riotgames.league.wildrift":"#38→#50，iOS仍未回榜；已知系统改版不能直接解释这一段下行。",
        "com.games.foundation":"#36→#28，iOS同步升至#28。分服圣诞活动与上涨同窗，商店榜不提供分服贡献信息。",
        "com.sivona.stormshot.e":"#44→#35。此次横跨周末，没有可验证投放或付费明细用来解释反弹。",
        "com.funplus.kingofavalon":"#39→#47；同发行商的Foundation上行而本作下行，不能按厂商通用节日效应归因。",
        "com.wondergames.warpath.gp":"#51→#59，即将触及榜尾；官方上架字段冲突不等于这是一款真正首发的新游戏。",
        "com.QuestLab.DraftWar":"#56→#49，与iOS回到#27同向；化石拼装单位是可验证观察点，不等于已证实的涨幅原因。",
        "com.im30.ROE.gp":"#35→#42，和Last Shelter同一快照间隔走弱，不能据此判定老联盟产品整体衰退。",
    },
    "ios": {
        "6743368869":"回到#27，Android也升7位。12月24日商店说明预告27日化石单位，下一快照检验跨端是否延续。",
        "6741674823":"美国版回榜#32。绿野仙踪联动和装备突袭拓展同窗，需区分IP召唤与常驻关卡的作用。",
        "1181774280":"回榜#45。Book XI 是已核实的12月版本内容，不能定位成周末回榜的单一原因。",
        "1465860096":"回到#50；长线联盟战争产品重新获得可见榜位，尚无可核实的重大新增节点解释。",
        "1153461915":"回到#51。长期放置养成与召唤构成存量循环，不能将这次进榜认定为某期卡池拉升。",
        "1118115766":"回到#55；付费塔防与免费塔防的变现结构不同，榜尾回归不能推导同等IAP表现。",
        "1274354704":"回到#57，Android上一份仍在榜；当前只是尾部回归，不把IP题材作为短期归因。",
        "859204347":"2014年上架的载具对战老作在本项目首次可见，名次#58；北美节庆城镇官方窗口内，尚未证明持续承接。",
        "6444112366":"从#36直接掉榜，Android却回到#56；12月24日签到公告不足以解释两店方向相反。",
        "6450953550":"从#49掉出，Android仍在榜；上一份双端改善未在iOS延续。",
        "6760406772":"从#51掉出；这是独立iOS appId和发行口径，不等同Android的 Last Shelter: Survival。",
        "1575590830":"#25→#40→#55后掉榜，连续快照确认下行，但未核实是版本变化还是榜面竞争所致。",
        "1611722542":"从#56掉出；此前已在尾部，暂视为截线轮换，不等于中世纪塔防整体失速。",
        "6776076449":"由#38退到#46、#58后掉出；冰火赛季同期未守榜，但没有收入或投放数据验证原因。",
        "1570095804":"由#59掉榜，接近截线的联盟塔防产品退出；暂不建立长期转折判断。",
        "1071673198":"前一份压线回到#60后再次掉出，本轮只有一次可见回榜记录。",
        "6447612873":"#57→#30，Android同时回榜。iOS法律主体关系仍未充分确认，跨端对照不等于归属已证实。",
        "6772922295":"#42→#59，仍在90天新品窗但已临截线；现有版本说明不支持具体下跌归因。",
        "1642607669":"#18→#33，Android小幅上行。Great Winter Feast仍在窗口，圣诞活动没有形成可确认的两店同向走势。",
        "6476261995":"#43→#54，Google同时掉榜；两群玩家的榜位都走弱，关注是否跨过各自截线。",
        "6737595599":"#39→#28，与Android同至#28。分服节日奖励是可核实节点，市场总榜不能隔离活动贡献。",
        "6746636289":"#33→#44，与Android同步下降；不能仅凭增长玩法题材推断新老用户付费构成。",
        "850057092":"#30→#41，接近圣诞活动结束；需要与窗口后的连续快照对照后再判断反弹是否消退。",
        "1599937506":"#45→#37，圣诞商店和角色事件相邻，需把12月29日 Crusade 排期当作下一观察点。",
        "1053012308":"#20→#13，Android同步上升；免费通行证领取与付费转换应分开验证。",
        "6761033889":"从首个可见样本#54退至#60，仍处首发验证；开服登录奖励已知，但后续是否留榜未判定。",
    },
}
company_overrides = {
    "com.bw.ud.googleplay": ("Tap4fun (Hong Kong) Limited / Tap4fun Trident / Chengdu Nibiru Technology","成都尼毕鲁科技（Tap4fun产品体系；Google公开店铺名见香港发行主体及Trident品牌）","Android主体与产品体系已核验","直连榜单显示Tap4fun (Hong Kong) Limited；美国区Android公开商品页出现Tap4fun Trident与Tap4fun隐私政策。不据此把iOS个人销售主体写成已确认的集团子公司。","https://play.google.com/store/apps/details?id=com.bw.ud.googleplay&hl=en_US&gl=US"),
    "com.Sunborn.SnqxExilium.Glo": ("DARKWINTER SOFTWARE LIMITED / MICA Team / Sunborn","Darkwinter海外发行／散爆网络（云母组产品体系）","已确认","美国区Google Play列Darkwinter Software Limited；官方域名、包名与Sunborn产品资料指向散爆体系，不与其他地区发行版本混用。","https://gf2exilium.sunborngame.com/privacy_notice"),
    "6741674823": ("Skystone Games Pte. Ltd. (US publishing) / MOONTON Games (developer)","Skystone Games（美国版发行）／沐瞳科技（开发）；Savvy收购尚未核实完成交割","US发行与研发已核验；最终交割待确认","美国区Lookup与Skystone隐私政策核对发行；联动厂商稿明确开发方为MOONTON。法律顾问披露Savvy收购协议，虽有监管批准报道，未核实完成交割。","https://us.skystone.games/wor-pp"),
    "859204347": ("WARGAMING Group Limited / Wargaming","Wargaming（WARGAMING Group Limited销售主体）","已确认","Apple Lookup列WARGAMING Group Limited，Wargaming产品页明确包含Blitz。本品为载具射击，不按核心4X理解。","https://wargaming.com/en/games/world-of-tanks-blitz/"),
}
lifecycle_updates = {
    "com.games.foundation": ("Aurora Christmas Eve 分服节日活动","https://murpo.com/news/klara-game-news-46dc3183144c014a684e","社区公告汇编附官方公告：首批12月24日开启，其余相关服12月25日至1月1日。奖励含旗舰外观；与榜位同期，不作因果判断。"),
    "6737595599": ("Aurora Christmas Eve 分服节日活动","https://murpo.com/news/klara-game-news-46dc3183144c014a684e","公开资料确认节日活动分批开启、旗舰外观与兑换奖励；双端同至#28是跨周末观察，不是按服归因。"),
    "6743368869": ("Draft Showdown 美国区版本历史","https://apps.apple.com/us/app/draft-showdown/id6743368869","12月24日版本预告27日可用拼装头、躯干与尾巴化石召唤 Discosaurus；改变局内收集决策，但尚无证据量化榜位影响。"),
    "6741674823": ("Watcher of Realms 美国版版本历史","https://apps.apple.com/us/app/watcher-of-realms-us/id6741674823","12月22日美国版商店列绿野仙踪限时活动与装备突袭30层；独立US appId在本次回到中段，未把活动和留榜写成因果。"),
    "1599937506": ("Tacticus 美国区版本历史","https://apps.apple.com/us/app/warhammer-40-000-tacticus/id1599937506","12月18日版列25日圣诞商店、27日 Know No Fear 和29日第三季；这是可核验排期而非已验证付费转折。"),
    "6761033889": ("Boltray 官方开服公告","https://skyblade.boltray.com/news/249","12月17日开服并开放首周资源、十日签到；本次在截线，仍处首发验证，暂无转入成熟阶段的证据。"),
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
    assert baseline["store"] == directory and baseline["country"] == "US"
    ranks90 = {str(x[key]):x["rank"] for x in baseline["rankings"]}
    assert len(games) == len(history["rankings"]) == len(ranks90) == 60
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
        expected = "new" if is_new else "surge" if ranks90.get(pid,0)-g["rank"]>5 else "normal"
        assert c["status"] == expected and c["baselineDate"] == BASELINE and c["evidence"], (g["gameName"], c)
        if is_new:
            assert c["classificationBasis"] == "releaseDate" and c["evidenceUrl"]
        if pid in lifecycle_updates:
            title, url, addition = lifecycle_updates[pid]
            item = trends[rank]
            sec = item["sections"]
            if not sec["turningPoints"].endswith(addition):
                sec["turningPoints"] = sec["turningPoints"] + " " + addition if pid != "6761033889" else addition
            item["summary"] = "\n".join(f"{label}：{sec[field]}" for label,field in (("趋势","development"),("关键转折","turningPoints"),("主力素材","creative")))
            audit = item["lifecycleAudit"]
            link = {"label":title,"url":url,"type":"secondary" if "murpo.com" in url else "primary"}
            if link not in audit["sources"]:
                audit["sources"].append(link)
            audit["changeReason"] = "核对当期具体版本或活动公告，与榜位变化分开记录。"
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
            supporting = {"6741674823":["https://www.gamespress.com/Watcher-of-Realms-Next-Gen-Fantasy-RPG-Welcomes-Oz-Everafter-This-Chri","https://www.skadden.com/about/news-and-rankings/news/2026/03/bytedance-to-sell-moonton-holdings"]}.get(pid,[])
            company["sources"] = list(dict.fromkeys([g["storeUrl"], company["source"], *supporting]))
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
    return history, games, cards, icons, dict(top60=60,newRelease90d=counts["new"],surge90d=counts["surge"],normal90d=counts["normal"],displayedRegular90d=counts["normal"]+counts["pending"],pending90d=counts["pending"],baselineAvailable=True,baselineDate=BASELINE,unchangedRanks=sum(now[k]["rank"]==old[k]["rank"] for k in now.keys() & old.keys()))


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

summary = (f"较12月25日上一份有效快照，Google Play 3进3出、{gs['unchangedRanks']}款同位；iOS 8进8出、{ins['unchangedRanks']}款同位。"
           "Foundation 双端同至#28，Sea War Android回榜#57而iOS升至#30，Limbus则Android回榜、iOS掉出。"
           f"各店{BASELINE}精确基准恢复可用：Google新品{gs['newRelease90d']}、飙升{gs['surge90d']}；iOS新品{ins['newRelease90d']}、飙升{ins['surge90d']}。"
           "这是跨周末的快照间变化，不能拆成周六、周日的单日变化。")
closing = [
    {"type":"判断","title":"跨周末的轮换更集中在iOS，榜首两款未变","detail":"iOS更换8个成员，Google仅3个；Kingshot和Whiteout双端仍#1/#2。两个厂商活动窗口重叠，仅从这些快照不能判定节日内容拉动的份额。"},
    {"type":"判断","title":"两种跨端同向信号值得分开验证","detail":"Foundation双端同至#28，与分服更替的Aurora Christmas Eve窗口重叠；Draft Showdown一端回榜、一端上升，同时预告化石拼装传奇单位。可验证的事件并不等于付费归因。"},
    {"type":"判断","title":"同IP活动与塔防产品都出现分化","detail":"Dragonfire在Great Winter Feast期间iOS退至#33，Conquest却双端回升。另一侧，Watcher美国版在绿野仙踪窗口回到#32，The Tower和Plants on Fire掉榜，不能推断整个塔防品类一同涨跌。"},
    {"type":"关注","title":"未来两份有效快照：复查Draft Showdown与Foundation","detail":"Draft若iOS连续留前35且Android脱离#50附近，才提升信号置信度；Foundation观察分服活动结束前后是否仍双端前30。"},
    {"type":"关注","title":"12月29日至1月3日：对照明确的活动截止","detail":"按平台分开看Kingshot兑换关停、Dragonfire节日市集结束及Clash Royale免费通行证截止前后的榜位；如走势不同，不用单一节日解释。"},
    {"type":"关注","title":"未来两份有效快照：验证榜尾和跨端差距","detail":"看Skyblade与Transformers能否从#59–#60脱离，World of Tanks Blitz是否连续在榜；同步观察Sea War的27位跨端差距是否收敛、The Tower是否回榜。"},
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
baselines = iter(f"<strong>状态窗口：</strong>{BASELINE} → {DATE}。两店精确同口径基准可用；新品{s['newRelease90d']}款、飙升{s['surge90d']}款。" for s in (gs,ins))
app_path = Path("app-20260819d.js")
app = app_path.read_text().replace(PREV,STAMP).replace("2026-12-25",DATE).replace("2026-09-26",BASELINE)
app = re.sub(r'(?m)^    method: ".*",$',lambda _:f'    method: {json.dumps(next(methods),ensure_ascii=False)},',app,count=2)
app = re.sub(r'(?m)^    baselineCopy: ".*",$',lambda _:f'    baselineCopy: {json.dumps(next(baselines),ensure_ascii=False)},',app,count=2)
app_path.write_text(app)
index_path = Path("index.html")
index_path.write_text(index_path.read_text().replace(PREV,STAMP))
assert len(news) == 10 and len(gc)+len(ic)==len(icons)
print("GOOGLE",gh["capturedAt"],"APPLE",ih["updated"],"CARDS",len(gc),len(ic),"NEWS",len(news))
