#!/usr/bin/env python3
"""Build the Beijing 2026-12-10 dual-store snapshots from official sources."""

import daily_update_20261209 as prior
from daily_update_20260820 import data_uri, trend
from daily_update_20260821 import play_metadata
from daily_update_20261118 import exact_comparison


updater = prior.updater
editorial = prior.editorial
editorial.DATE = "2026-12-10"
editorial.STAMP = "20261210"
editorial.PREV = "20261209"
editorial.BASELINE = "2026-09-11"
updater.CAPTURE = updater.GOOGLE_DATE = updater.IOS_DATE = "2026-12-10"
updater.STAMP = "20261210"
updater.PREVIOUS_STAMP = "20261209"
updater.GOOGLE_BASELINE = updater.IOS_BASELINE = "2026-09-11"
updater.GOOGLE_DATES = ("20261209", "20261208") + updater.GOOGLE_DATES
updater.IOS_DATES = ("20261209", "20261208") + updater.IOS_DATES


def exact_comparison_for(baseline_rank, rank, release_date, store_label):
    return exact_comparison(
        baseline_rank, rank, "2026-12-10", "2026-09-11", release_date, store_label
    )


def exact_status_text(game, store_label, basis):
    comp = game["comparison90d"]
    if comp["status"] == "new":
        text = f"按{basis}{game.get('releaseDateIso','')}计算，归类为近三个月新上榜。"
        if comp.get("releaseDateConflict"):
            text += "当前官方上架字段与更早历史在榜记录冲突；标签仅反映当前字段，不代表首次全球上线。"
        return text
    if comp["status"] == "surge":
        return f"精确90天基准#{comp['baselineRank']}，当前提升{comp['delta']}位，归类为近三个月飙升。"
    if comp.get("baselineRank") is not None:
        return f"精确90天基准#{comp['baselineRank']}，baselineRank-currentRank={comp['delta']}，按常规在榜展示。"
    return f"上架早于窗口且2026-09-11{store_label}同口径基准未在榜，不满足飙升条件，按常规在榜展示。"


editorial.comparison_for = exact_comparison_for
editorial.status_text = exact_status_text


# Preserve the product-specific Morimens editorial seed introduced on Dec. 3,
# and add BrownDust2 after reviewing Apple Lookup and official product sources.
_source_records = editorial.source_records


def source_records_with_morimens(prefix, id_key):
    current, historical = _source_records(prefix, id_key)
    if not prefix:
        historical = dict(historical)
        metadata = play_metadata("com.lavalabs.horderush")
        release = metadata.get("released") or ""
        if release != "2026-10-16":
            raise RuntimeError(f"Horde Rush Google released date requires review: {release!r}")
        game = {
            "rank": 58,
            "packageName": "com.lavalabs.horderush",
            "gameName": "Horde Rush",
            "developer": "LAVA LABS OYUN YAZILIM VE PAZARLAMA ANONİM ŞİRKETİ",
            "totalInstalls": metadata.get("downloads", ""),
            "recentInstalls30d": "",
            "dailyChange": "NEW",
            "rankIconUrl": metadata["icon"],
            "store": "googlePlay",
            "storeUrl": metadata["url"],
            "iconUrl": metadata["icon"],
            "screenshotUrl": metadata["screenshot"],
            "shortDescription": metadata.get("description", ""),
            "description": "峡谷中持续涌入成群兽人；玩家按路径与狭口布置战士、弓箭手、法师等单位，用击杀所得金币扩军并释放陨石、龙卷风等主动技能。多地图改变敌群分流方式，Prestige与永久升级承接离线成长。",
            "releaseDate": release,
            "releaseDateIso": release,
            "updatedDate": metadata.get("updated", ""),
            "assetRank": 85,
            "genre": "塔防 / 放置策略 / Roguelite",
            "keywords": "兽人潮；峡谷防线；军队布阵；主动技能；Prestige；永久升级；离线成长",
            "note": "Google美国区商品页序列化released为2026-10-16；90天状态只使用Google本店日期。",
        }
        company = {
            "en": "Lava Labs / LAVA LABS OYUN YAZILIM VE PAZARLAMA A.Ş.",
            "cn": "Lava Labs（土耳其法律主体；未发现已确认的更上层集团）",
            "confidence": "已确认",
            "basis": "Google Play美国区商品页及同一开发者页均列示LAVA LABS OYUN YAZILIM VE PAZARLAMA ANONİM ŞİRKETİ；与Auto Drill使用同一法律主体。公开资料未披露更上层集团，因此不继续外推。",
            "source": metadata["url"],
        }
        analysis = trend(
            "趋势：2026年10月上线后以峡谷狭口、密集兽人潮和即时扩军切入，再由Prestige、单位升级与离线收益承接；关键转折：本次首次进入项目Google榜#58，按本店10月16日released归类为近三个月新上榜，仍处首发验证；主力素材：兽人洪流、峡谷防线、军队规模增长、陨石与龙卷风技能。",
            "2026年10月Google美国区上线。获量入口是兽人如洪流般穿过峡谷，玩家用少量士兵在狭口建立防线，并通过击杀金币快速扩军；正式玩法加入多兵种、六类主动技能、不同分流地图、Prestige永久成长和离线收益。",
            "本次首次进入项目保存的Google Play美国策略畅销TOP60，位列第58名；Google本店released日期2026-10-16处于当前榜单日前90天窗口内，独立归类为近三个月新上榜。",
            "可确认节点为10月16日上架和12月1日商品页更新；公开版本说明仅写错误修复与改进，没有证据把本次进榜归因于重大版本或活动。",
            "当前Google商店图和说明集中展示密集兽人潮、峡谷地形、军队规模扩张、陨石与龙卷风等技能；只有单一商店素材证据，可信度为中。",
            "观察未来两个有效快照能否脱离#55以后；上线时间短，当前仅写仍处首发验证，不推演长期走势。",
            metadata["url"],
            [{"label":"Google Play开发者页","url":"https://play.google.com/store/apps/developer?id=LAVA+LABS+OYUN+YAZILIM+VE+PAZARLAMA+ANON%C4%B0M+%C5%9E%C4%B0RKET%C4%B0","type":"company-audit"}],
        )
        analysis["sourceAudit"].update(
            reviewedAt="2026-12-10", status="已复核", confidence="中",
            basis="上架日、版本日期、玩法、图标和商店图来自Google美国区商品页；法律主体由商品页与同一开发者页交叉确认。当前素材仅有单一商店证据，不标高可信度。",
            changeReason="首次进入项目Google榜，按Google US released建立独立档案；未借用Apple日期或第三方榜位。",
            evidenceNote="12月1日仅为错误修复与改进，不能写成本次进榜的确定原因。",
        )
        analysis["lifecycleAudit"].update(
            reviewedAt="2026-12-10", status="已复核", confidence="中",
            scope="从2026年10月Google上架、玩法承接到12月1日商品页更新与本次首次进入TOP60。",
            changeReason="首次进榜建立生命周期基线。",
            evidenceNote="官方资料支持玩法、上架日期与当前素材；缺少公开收入或广告素材库交叉证据。",
        )
        historical["com.lavalabs.horderush"] = (game, company, analysis)
    if prefix == "ios-":
        historical = dict(historical)
        historical["6447354150"] = ({
            "rank": 57,
            "appId": "6447354150",
            "packageName": "6447354150",
            "gameName": "Morimens",
            "developer": "Qookka Entertainment Limited",
            "totalInstalls": "",
            "recentInstalls30d": "",
            "dailyChange": "NEW",
            "storeUrl": "https://apps.apple.com/us/app/id6447354150",
            "iconUrl": "",
            "rankIconUrl": "",
            "screenshotUrl": "",
            "shortDescription": "Lovecraftian gaslamp-fantasy deck-building RPG with Awakener team decks, roguelite expeditions and strategic PvP.",
            "description": "在克苏鲁与煤气灯幻想世界中，以角色携带卡牌共同组成队伍牌库，通过路线选择、随机事件、理智压力和流派协同推进轻度Roguelite探索，并参与策略PvP。",
            "releaseDate": "2024-12-18",
            "releaseDateIso": "2024-12-18",
            "updatedDate": "2026-11-02",
            "genre": "克苏鲁卡牌 / Roguelite",
            "keywords": "克苏鲁；煤气灯幻想；角色牌组；Roguelite；回合策略；PvP",
            "note": "",
            "assetRank": 110,
            "comparison90d": {},
            "store": "ios",
        }, {
            "en": "Qookka Entertainment Limited / Qookka Games / Alibaba Group",
            "cn": "Qookka Games（阿里巴巴游戏体系）/ 阿里巴巴集团",
            "confidence": "已确认",
            "basis": "Apple美国区店铺发行名为Qookka Entertainment Limited；Qookka用户协议确认该主体即Qookka Games；港交所文件披露Qookka Entertainment Limited曾名Ejoy.com Limited并由Alibaba Group最终持有。",
            "source": "https://www1.hkexnews.hk/listedco/listconews/sehk/2021/1206/2021120600013.pdf#page=155",
        }, {
            "summary": "趋势：2024年移动端上线后，以克苏鲁煤气灯幻想、角色自带卡牌组队和轻度Roguelite路线探索形成差异化，长期处于小众卡牌运营阶段；关键转折：2026年11月30日V2.7.0与三周年活动开启，次日首次进入本项目iOS TOP60至#57，活动与进榜同窗但仅属待验证信号；主力素材：诡谲角色立绘、觉醒者队伍卡牌、迷雾探索、理智危机、技能演出与联动视觉。",
            "sections": {
                "development": "2024年移动端上线后，以克苏鲁煤气灯幻想、角色自带卡牌组队和轻度Roguelite路线探索形成差异化；后续以章节、觉醒者、牌组流派和PvP维持小众长线运营。",
                "rankPath": "本次首次进入本项目iOS美国策略畅销榜TOP60，位于#57；处于榜尾风险区。",
                "turningPoints": "官方于2026年11月30日上线V2.7.0，并开启三周年The Sleepless Oath活动；次日进入#57与活动同窗，但没有公开收入归因数据证明活动直接造成榜位变化。",
                "creative": "当前官方商店图与官网突出诡谲角色立绘、觉醒者队伍卡牌、迷雾探索、理智危机、技能演出与联动视觉。",
                "watch": "观察未来两个有效快照能否脱离#55以后榜尾，以及三周年活动后是否仍能留榜。",
            },
            "sourceAudit": {
                "reviewedAt": "2026-12-04", "status": "已复核", "confidence": "中",
                "basis": "核心玩法以Apple Lookup、官方站点与版本公告为主；主力素材仅由官方商店图和官网交叉判断，未标高可信度。",
                "changeReason": "首次进入榜单，完成产品玩法、当前素材和发行主体审查。",
                "evidenceNote": "V2.7.0/三周年活动与进榜仅为时间同窗，不写成确定因果。",
                "sources": [
                    {"label":"Apple App Store美国区商品页","url":"https://apps.apple.com/us/app/id6447354150","type":"primary"},
                    {"label":"Morimens官方站点","url":"https://www.morimens.com/","type":"primary"},
                    {"label":"Morimens V2.7.0官方公告","url":"https://store.steampowered.com/news/app/3052450","type":"primary"},
                ],
            },
            "lifecycleAudit": {
                "reviewedAt": "2026-12-04", "status": "已复核", "confidence": "中",
                "scope": "从移动端上架、核心牌组结构到V2.7.0与三周年节点；不推演未来。",
                "changeReason": "首次进榜建立生命周期基线。",
                "evidenceNote": "公开材料支持产品结构、上架时间与当前活动；缺少长期买量素材数据库交叉证据。",
                "sources": [
                    {"label":"Apple Lookup","url":"https://itunes.apple.com/lookup?id=6447354150&country=us","type":"primary"},
                    {"label":"Morimens官方站点","url":"https://www.morimens.com/","type":"primary"},
                    {"label":"三周年官方公告","url":"https://store.steampowered.com/news/app/3052450/view/699907769355993168","type":"primary"},
                ],
            },
        })
        historical["6450099588"] = ({
            "rank": 22,
            "appId": "6450099588",
            "packageName": "6450099588",
            "gameName": "BrownDust2 - Full Burst RPG",
            "developer": "NEOWIZ",
            "totalInstalls": "",
            "recentInstalls30d": "",
            "dailyChange": "NEW",
            "storeUrl": "https://apps.apple.com/us/app/id6450099588",
            "iconUrl": "https://is1-ssl.mzstatic.com/image/thumb/Purple211/v4/3d/8f/0d/3d8f0d8c-ef64-1d39-5ced-76920a8b56fd/AppIcon-0-0-1x_U007emarketing-0-8-0-85-220.png/512x512bb.jpg",
            "rankIconUrl": "https://is1-ssl.mzstatic.com/image/thumb/Purple211/v4/3d/8f/0d/3d8f0d8c-ef64-1d39-5ced-76920a8b56fd/AppIcon-0-0-1x_U007emarketing-0-8-0-85-220.png/512x512bb.jpg",
            "screenshotUrl": "https://is1-ssl.mzstatic.com/image/thumb/PurpleSource211/v4/87/88/56/87885688-e7ce-96f5-af56-f678d5da8b65/250909_BD2__Uc2a4_Ud06c_Ub9b0_Uc0f701_EN_2208x1242.jpg/406x228bb.jpg",
            "shortDescription": "Console-style adventure RPG with character-pack stories and positional turn-based tactical combat.",
            "description": "以多世界角色包推进剧情，在横竖屏场景中探索，并通过九宫格式站位、攻击顺序、击退和服装技能成本组织回合制战斗。",
            "releaseDate": "2023-06-20",
            "releaseDateIso": "2023-06-20",
            "updatedDate": "2026-12-02",
            "genre": "战术RPG / 角色经营",
            "keywords": "角色包剧情；九宫格站位；回合战术；服装技能；Live2D；周年活动",
            "note": "",
            "assetRank": 111,
            "comparison90d": {},
            "store": "ios",
        }, {
            "en": "NEOWIZ Corporation / GAMFS N",
            "cn": "NEOWIZ（发行）/ GAMFS N（开发）",
            "confidence": "已确认",
            "basis": "Apple美国区Lookup列示卖方NEOWIZ Corporation、发行名NEOWIZ；产品官网版权页同时署名NEOWIZ与GAMFS N，支持发行与开发分工。",
            "source": "https://www.browndust2.com/en-us/",
        }, {
            "summary": "趋势：2023年上线时以主机式角色包叙事、Live2D与九宫格站位回合战斗切入，随后依靠角色服装、季节活动和核心玩家长线运营；关键转折：2026年12月3日3.5周年更新上线圣诞角色包、领地防御及八周1200+抽奖励，次日首次进入本项目iOS TOP60至#22，属于周年活动峰值待验证；主力素材：圣诞服装与角色特写、1200+抽奖励、角色包剧情、九宫格站位和技能演出。",
            "sections": {
                "development": "2023年上线时以主机式角色包叙事、Live2D角色呈现与九宫格站位回合战斗建立识别度；后续由服装收集、季节故事、竞技与核心玩家持续运营支撑。",
                "rankPath": "本次首次进入本项目iOS美国策略畅销榜TOP60，直接到#22；与3.5周年更新同窗，但仍需后续有效快照确认能否维持。",
                "turningPoints": "官方于2026年12月3日上线3.5周年更新，新增Operation Christmas角色包、领地防御、季节活动和八周1200+抽奖励；进榜时间与该节点重合，未发现可证明收入因果的公开数据。",
                "creative": "当前Apple商店图与官方周年页集中展示圣诞服装、角色特写、1200+抽奖励、角色包剧情、九宫格站位和技能演出。",
                "watch": "观察未来两个有效快照是否仍处TOP30，以及周年奖励周期结束后是否出现明显回落。",
            },
            "sourceAudit": {
                "reviewedAt": "2026-12-04", "status": "已复核", "confidence": "中",
                "basis": "玩法与当前活动来自Apple Lookup、官方产品页和官方3.5周年页；素材仅以官方商店图和周年页交叉判断，未标高可信度。",
                "changeReason": "首次进入榜单，完成玩法、当前素材、周年节点与发行开发主体审查。",
                "evidenceNote": "周年更新与进榜为时间同窗，只写活动峰值待验证，不断言长期趋势或确定收入归因。",
                "sources": [
                    {"label":"Apple Lookup","url":"https://itunes.apple.com/lookup?id=6450099588&country=us","type":"primary"},
                    {"label":"BrownDust2官方站点","url":"https://www.browndust2.com/en-us/","type":"primary"},
                    {"label":"3.5周年官方页","url":"https://www.browndust2.com/3-5-anniversary/en/","type":"primary"},
                ],
            },
            "lifecycleAudit": {
                "reviewedAt": "2026-12-04", "status": "已复核", "confidence": "中",
                "scope": "从2023年上架、角色包与战斗结构到2026年12月3日3.5周年节点；不推演未来。",
                "changeReason": "首次进榜建立生命周期基线。",
                "evidenceNote": "官方材料支持上架时间、产品结构和当前更新；缺少公开买量素材库的多源交叉证据。",
                "sources": [
                    {"label":"Apple Lookup","url":"https://itunes.apple.com/lookup?id=6450099588&country=us","type":"primary"},
                    {"label":"BrownDust2官方站点","url":"https://www.browndust2.com/en-us/","type":"primary"},
                    {"label":"3.5周年官方页","url":"https://www.browndust2.com/3-5-anniversary/en/","type":"primary"},
                ],
            },
        })
    return current, historical


editorial.source_records = source_records_with_morimens


def finalize_audits():
    for prefix in ("", "ios-"):
        trends_path = f"data/{prefix}trends-20261210.json"
        trends = updater.load(trends_path)
        for trend in trends.values():
            for key in ("sourceAudit", "lifecycleAudit"):
                audit = trend.get(key, {})
                audit["reviewedAt"] = "2026-12-10"
                if key == "sourceAudit":
                    audit["changeReason"] = "按12月10日官方榜单、商店元数据与2026-09-11精确90天基准复核；单日位移仅作待验证信号。"
        updater.save(trends_path, trends)

        enrichment_path = f"data/{prefix}enrichment-20261210.json"
        enrichment = updater.load(enrichment_path)
        enrichment["comparisonPolicy"].update(
            baselineDate="2026-09-11",
            currentDate="2026-12-10",
            baselineAvailable=True,
            pending="精确90天基准可用，不使用pending。",
        )
        updater.save(enrichment_path, enrichment)


def curate_entry_trends():
    """Apply product-specific, source-backed notes to today's entrants."""
    updates = {
        "": {
            "com.Sunborn.SnqxExilium.Glo": {
                "turningPoints": "可核验节点为11月19日至12月9日的ILIAD限时活动；本次在活动末段回榜#56，但单日同窗不构成收入因果。",
                "watch": "观察ILIAD于12月9日结束后的1—2个有效快照；若再次掉榜，只记录为活动末段的榜尾轮换。",
                "sources": [{"label":"ILIAD官方活动页","url":"https://store.steampowered.com/news/app/3347400/view/716795632988194385","type":"primary"}],
            },
            "com.innogames.foeandroid": {
                "turningPoints": "2012年浏览器版、2015年移动版之后，产品逐步加入公会远征、战场与量子入侵。2026冬季活动于12月1日至1月1日开放，本次回榜#60与活动同窗，但不能确认单一因果。",
                "watch": "观察冬季活动窗口内能否连续留榜并脱离#60；若下一快照退出，按成熟产品的节日榜尾回补处理。",
                "sources": [{"label":"2026冬季活动官方说明","url":"https://support.innogames.com/kb/ForgeOfEmpires/en_DK/7026/Winter-Event-2026-Mechanics","type":"primary"}],
            },
        },
        "ios-": {
            "6805006706": {
                "turningPoints": "2026年9月15日上架后仍处首发验证。12月8日1.1.1版加入Shaman俘获、额外装备/集结槽及成长节奏调整，与本次回榜#58同窗，但不直接归因。",
                "watch": "未来1—2个有效快照观察1.1.1版后能否脱离后十名；若再次退出，仍按首发验证期榜尾轮换记录。",
                "sources": [{"label":"Apple美国区版本记录","url":"https://apps.apple.com/us/app/id6805006706","type":"primary"}],
            },
            "1411917616": {
                "turningPoints": "可确认的长期变化是产品由Rise of Empires逐步更名为Rise of Castles，并持续强化城建、英雄与联盟战争；本次回榜#59未发现可确认的近期重大转折。",
                "watch": "未来1—2个有效快照观察能否守住TOP60；若迅速退出，只记录为成熟4X的榜尾波动。",
                "sources": [{"label":"Apple美国区商品页","url":"https://apps.apple.com/us/app/id1411917616","type":"primary"}],
            },
        },
    }
    for prefix, products in updates.items():
        games = updater.load(f"data/{prefix}games-20261210.json")
        id_key = "appId" if prefix else "packageName"
        ranks = {str(game[id_key]): str(game["rank"]) for game in games}
        trends_path = f"data/{prefix}trends-20261210.json"
        trends = updater.load(trends_path)
        for product_id, values in products.items():
            trend = trends[ranks[product_id]]
            trend["sections"]["turningPoints"] = values["turningPoints"]
            trend["sections"]["watch"] = values["watch"]
            summary = trend["summary"]
            start = summary.split("关键转折：", 1)[0]
            creative = summary.split("主力素材：", 1)[1]
            trend["summary"] = f"{start}关键转折：{values['turningPoints']}；主力素材：{creative}"
            audit = trend["lifecycleAudit"]
            seen = {source.get("url") for source in audit.get("sources", [])}
            audit.setdefault("sources", []).extend(source for source in values["sources"] if source["url"] not in seen)
            audit["changeReason"] = "新进榜逐产品复核当期版本/活动节点并修正观察项；不把单日同窗写成确定因果。"
        updater.save(trends_path, trends)


def ensure_assets(games_path, manifest_path, filename):
    manifest = updater.load(manifest_path)
    assets = {}
    for bundle in manifest["files"]:
        assets.update(updater.load("assets/" + bundle))
    additions = {}
    for game in updater.load(games_path):
        for suffix, url, size in (
            ("icon", game.get("rankIconUrl") or game.get("iconUrl"), (256, 256)),
            ("store", game.get("screenshotUrl"), (720, 960)),
        ):
            key = f"{int(game['assetRank']):02d}_{suffix}"
            if key not in assets:
                additions[key] = data_uri(url, size)
    if additions:
        updater.save("assets/" + filename, additions)
        manifest["files"].append(filename)
    manifest["date"] = "2026-12-10"
    updater.save(manifest_path, manifest)


def refresh_entry_assets(games_path, previous_path, id_key, manifest_path, filename):
    previous_ids = {str(game[id_key]) for game in updater.load(previous_path)}
    additions = {}
    for game in updater.load(games_path):
        if str(game[id_key]) in previous_ids:
            continue
        rank = int(game["assetRank"])
        additions[f"{rank:02d}_icon"] = data_uri(game.get("rankIconUrl") or game.get("iconUrl"), (256, 256))
        additions[f"{rank:02d}_store"] = data_uri(game["screenshotUrl"], (720, 960))
    if additions:
        updater.save("assets/" + filename, additions)
        manifest = updater.load(manifest_path)
        if filename not in manifest["files"]:
            manifest["files"].append(filename)
        updater.save(manifest_path, manifest)


def curate_dec10_trends():
    """Refresh only products with a verified Dec. 9 lifecycle or version signal."""
    updates = {
        "": {
            "com.bw.ud.googleplay": {
                "turningPoints": "未发现可确认的近期重大转折；本次回榜#60直接触及截线，只能记录为成熟海战SLG的榜尾轮换。",
                "watch": "观察未来两个有效快照能否连续留榜并脱离#55以后；若立即退出，不把单次回榜写成长线复苏。",
                "sources": [{"label":"Sea War美国区商品页","url":"https://play.google.com/store/apps/details?id=com.bw.ud.googleplay&hl=en_US&gl=US","type":"primary"}],
            },
            "com.nvsgames.snap": {
                "turningPoints": "Doomsday: Unleashed赛季在12月8日加入新卡、专辑与限时活动，但产品今日Google下降19位至#58、iOS也下降；内容上线与榜位没有形成同向拉升。",
                "watch": "观察Grand Arena于12月11日结束后的两个有效快照；只有双端止跌并持续留榜，才增强赛季承接判断。",
                "sources": [{"label":"Doomsday赛季官方页","url":"https://marvelsnap.com/new-season-doomsday-unleashed/","type":"primary"}],
            },
        },
        "ios-": {
            "1575590830": {
                "turningPoints": "12月7日v30大型更新加入防御型终极武器The Dome等内容；本次回榜#28与版本同窗，但没有公开收入数据证明直接因果。",
                "watch": "未来两个有效快照观察能否守住TOP40；若快速回吐，则更接近大版本首日脉冲。",
                "sources": [{"label":"v30开发者公告","url":"https://www.reddit.com/r/TheTowerGame/comments/1yf5m44/v30_patch_notes_december_7_2026/","type":"primary"}],
            },
            "6450953550": {
                "turningPoints": "未发现可确认的当日重大转折；本次回榜#58仍处后3名，不能把成熟期联动或常规运营笼统写成回榜原因。",
                "watch": "观察下一至两个有效快照能否脱离后十名；若再次退出，按榜尾轮换记录。",
                "sources": [{"label":"Apple美国区商品页","url":"https://apps.apple.com/us/app/id6450953550","type":"primary"}],
            },
            "6760406772": {
                "turningPoints": "12月初26.1201.001版本以集结满员后立即出发及问题修复为主；本次回榜#59没有足够证据支持重大运营转折。",
                "watch": "观察下一有效快照是否仍在TOP60；若退出，只记录为修复版本窗口内的榜尾回补。",
                "sources": [{"label":"Apple美国区商品页","url":"https://apps.apple.com/us/app/id6760406772","type":"primary"}],
            },
            "1181774280": {
                "turningPoints": "Nintendo于12月8日开启Book XI，并同步推出Chosen Veronica、Attuned与Rearmed Heroes召唤活动；今日上升24位至#30与新篇章首日同窗，但仍需连续快照验证。",
                "watch": "未来两个有效快照观察是否守住TOP40；若迅速回落，则将本次上升记录为Book XI首日内容峰值。",
                "sources": [{"label":"Book XI官方公告","url":"https://fire-emblem-heroes.com/en/topics/index.html?id=detail-20261207","type":"primary"}],
            },
            "1487451427": {
                "turningPoints": "官方于12月8日预告3.0.2将在12月11日上线，包含Warfront Breakthrough、队伍预设与活动调整；今日上升11位发生在上线前，只记版本预热信号。",
                "watch": "观察12月11日更新落地后的两个有效快照；若继续上升，才增强预热与版本承接判断。",
                "sources": [{"label":"3.0.2官方预告","url":"https://forum.gtarcade.com/topic/264600","type":"primary"}],
            },
        },
    }
    for prefix, products in updates.items():
        games = updater.load(f"data/{prefix}games-20261210.json")
        id_key = "appId" if prefix else "packageName"
        ranks = {str(game[id_key]): str(game["rank"]) for game in games}
        trends_path = f"data/{prefix}trends-20261210.json"
        trends = updater.load(trends_path)
        for product_id, values in products.items():
            trend = trends[ranks[product_id]]
            trend["sections"]["turningPoints"] = values["turningPoints"]
            trend["sections"]["watch"] = values["watch"]
            trend["summary"] = (
                f"趋势：{trend['sections']['development']}；"
                f"关键转折：{values['turningPoints']}；"
                f"主力素材：{trend['sections']['creative']}"
            )
            for audit_key in ("sourceAudit", "lifecycleAudit"):
                audit = trend[audit_key]
                audit["reviewedAt"] = "2026-12-10"
                seen = {source.get("url") for source in audit.get("sources", [])}
                audit.setdefault("sources", []).extend(source for source in values["sources"] if source["url"] not in seen)
                audit["changeReason"] = "按12月9日官方榜位与可核验版本/活动节点逐产品复核；不把单日同窗写成确定因果。"
        updater.save(trends_path, trends)


def curate_dec10_products():
    """Refresh products with a verified Dec. 10 entry, exit-adjacent or version signal."""
    updates = {
        "": {
            "com.lavalabs.horderush": {
                "turningPoints": "本次首次进入项目Google榜#58，按本店10月16日released归类为近三个月新上榜。12月1日版本记录仅为错误修复与改进，没有证据将进榜归因于重大版本或活动。",
                "watch": "观察未来两个有效快照能否连续留榜并脱离#55以后；上线时间短，当前只写仍处首发验证。",
                "sources": [{"label":"Horde Rush美国区商品页","url":"https://play.google.com/store/apps/details?id=com.lavalabs.horderush&hl=en_US&gl=US","type":"primary"}],
            },
        },
        "ios-": {
            "1035712810": {
                "turningPoints": "12月Aegon's Conquest活动于12月2日至25日运行并加入新装备与龙装；本次回榜#51与活动同窗，但后十名位置不足以证明持续收入改善。",
                "watch": "观察下一至两个有效快照能否脱离后十名；若再次退出，按月度活动窗口内的榜尾轮换记录。",
                "sources": [{"label":"Aegon's Conquest官方预告","url":"https://www.gotconquest.com/news/2026/12/02/december-preview-aegons-conquest-7/","type":"primary"}],
            },
            "913292932": {
                "turningPoints": "未发现可确认的当日重大转折；本次回榜#53只记录为成熟城建产品的榜尾轮换。",
                "watch": "观察未来两个有效快照是否连续留榜并脱离#50以后。",
                "sources": [{"label":"SimCity BuildIt美国区商品页","url":"https://apps.apple.com/us/app/id913292932","type":"primary"}],
            },
            "1071976327": {
                "turningPoints": "本次回榜#57，距上一快照掉榜仅一天；没有足够证据把常规活动或Dune内容写成直接回榜原因。",
                "watch": "观察下一有效快照是否仍在TOP60；若退出，按后4名截线反复记录。",
                "sources": [{"label":"Lords Mobile美国区商品页","url":"https://apps.apple.com/us/app/id1071976327","type":"primary"}],
            },
            "6743368869": {
                "turningPoints": "本次回榜#60，前一快照刚从#60退出；未发现可核验的当日重大节点，属于截线反复。",
                "watch": "观察下一有效快照是否留榜；在脱离后十名前不写成持续增长。",
                "sources": [{"label":"Draft Showdown美国区商品页","url":"https://apps.apple.com/us/app/id6743368869","type":"primary"}],
            },
            "1575590830": {
                "turningPoints": "12月7日v30加入The Dome、Perk Presets与双实例功能；产品回榜#28后的下一快照下降12位至#40，说明首日位置明显回吐，但仍不能据两日榜位确认长期承接。",
                "watch": "未来两个有效快照观察能否守住TOP40；若继续下行，则将#28记录为大版本首日脉冲。",
                "sources": [{"label":"v30开发者公告","url":"https://www.reddit.com/r/TheTowerGame/comments/1yf5m44/v30_patch_notes_december_7_2026/","type":"primary"}],
            },
            "852912420": {
                "turningPoints": "12月10日官方开发者说明公布迷你游戏广场、内容减负和计划于2027年1月生效的竞技场调整；今日上升8位至#36与说明发布同窗，但相关内容尚未实装。",
                "watch": "观察正式更新落地后的两个有效快照；当前不把开发者说明直接写成收入拉升原因。",
                "sources": [{"label":"12月更新开发者说明","url":"https://www.summonerswar.com/de/skyarena/news/list/7184?category=event","type":"primary"}],
            },
            "6446389130": {
                "turningPoints": "未发现可确认的当日重大转折；今日上升9位至#26只记录为中前段待验证信号。",
                "watch": "未来两个有效快照观察是否守住TOP30；没有版本或活动证据前不作因果归因。",
                "sources": [{"label":"Puzzles & Chaos美国区商品页","url":"https://apps.apple.com/us/app/id6446389130","type":"primary"}],
            },
            "6447612873": {
                "turningPoints": "今日iOS上升8位至#39，而Google仍处榜尾附近；未发现可确认的当日重大节点，只记录为跨端分化。",
                "watch": "观察未来两个有效快照iOS能否守住TOP40，以及Google是否同步改善。",
                "sources": [{"label":"Sea War美国区商品页","url":"https://apps.apple.com/us/app/id6447612873","type":"primary"}],
            },
        },
    }
    for prefix, products in updates.items():
        games = updater.load(f"data/{prefix}games-20261210.json")
        id_key = "appId" if prefix else "packageName"
        ranks = {str(game[id_key]): str(game["rank"]) for game in games}
        trends_path = f"data/{prefix}trends-20261210.json"
        trends = updater.load(trends_path)
        for product_id, values in products.items():
            trend_item = trends[ranks[product_id]]
            trend_item["sections"]["turningPoints"] = values["turningPoints"]
            trend_item["sections"]["watch"] = values["watch"]
            development = trend_item["sections"]["development"].rstrip("；。 ")
            creative = trend_item["sections"]["creative"].rstrip("；。 ")
            trend_item["summary"] = (
                f"趋势：{development}；"
                f"关键转折：{values['turningPoints']}；"
                f"主力素材：{creative}"
            )
            for audit_key in ("sourceAudit", "lifecycleAudit"):
                audit = trend_item[audit_key]
                audit["reviewedAt"] = "2026-12-10"
                seen = {source.get("url") for source in audit.get("sources", [])}
                audit.setdefault("sources", []).extend(source for source in values["sources"] if source["url"] not in seen)
                audit["changeReason"] = "按12月10日官方榜位与可核验版本/活动节点逐产品复核；不把单日同窗写成确定因果。"
        updater.save(trends_path, trends)


if __name__ == "__main__":
    updater.main()
    ensure_assets("data/games-20261210.json", "assets/manifest.json", "google-assets-refresh-20261210.json")
    ensure_assets("data/ios-games-20261210.json", "assets/ios-manifest.json", "ios-assets-refresh-20261210.json")
    refresh_entry_assets("data/games-20261210.json", "data/games-20261209.json", "packageName", "assets/manifest.json", "google-entry-assets-20261210.json")
    refresh_entry_assets("data/ios-games-20261210.json", "data/ios-games-20261209.json", "appId", "assets/ios-manifest.json", "ios-entry-assets-20261210.json")
    finalize_audits()
    curate_dec10_products()
    
