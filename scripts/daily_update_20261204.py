#!/usr/bin/env python3
"""Build the Beijing 2026-12-04 dual-store snapshots from official sources."""

import daily_update_20261203 as prior
from daily_update_20260820 import comparison, data_uri


updater = prior.updater
editorial = prior.editorial
editorial.DATE = "2026-12-04"
editorial.STAMP = "20261204"
editorial.PREV = "20261203"
editorial.BASELINE = "2026-09-05"
updater.CAPTURE = updater.GOOGLE_DATE = updater.IOS_DATE = "2026-12-04"
updater.STAMP = "20261204"
updater.PREVIOUS_STAMP = "20261203"
updater.GOOGLE_BASELINE = updater.IOS_BASELINE = "2026-09-05"
updater.GOOGLE_DATES = ("20261203",) + updater.GOOGLE_DATES
updater.IOS_DATES = ("20261203",) + updater.IOS_DATES
_load = prior.updater.load


def load_with_missing_weekend_baseline(path):
    if path in (
        "data/history/google-play/2026-09-05.json",
        "data/history/ios/2026-09-05.json",
    ):
        return {"rankings": []}
    return _load(path)


updater.load = load_with_missing_weekend_baseline


def exact_comparison_for(_baseline_rank, rank, release_date, _store_label):
    return comparison(None, rank, "2026-12-04", "2026-09-05", True, release_date)


def exact_status_text(game, store_label, basis):
    comp = game["comparison90d"]
    if comp["status"] == "new":
        text = f"按{basis}{game.get('releaseDateIso','')}计算，归类为近三个月新上榜。"
        if comp.get("releaseDateConflict"):
            text += "当前官方上架字段与更早历史在榜记录冲突；标签仅反映当前字段，不代表首次全球上线。"
        return text
    return (
        f"上架早于90天窗口；缺少2026-09-05{store_label}同口径完整TOP60基准，"
        "内部保留pending并按常规在榜展示。"
    )


editorial.comparison_for = exact_comparison_for
editorial.status_text = exact_status_text


# Preserve the product-specific Morimens editorial seed introduced on Dec. 3,
# and add BrownDust2 after reviewing Apple Lookup and official product sources.
_source_records = editorial.source_records


def source_records_with_morimens(prefix, id_key):
    current, historical = _source_records(prefix, id_key)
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
        trends_path = f"data/{prefix}trends-20261204.json"
        trends = updater.load(trends_path)
        for trend in trends.values():
            for key in ("sourceAudit", "lifecycleAudit"):
                audit = trend.get(key, {})
                audit["reviewedAt"] = "2026-12-04"
                if key == "sourceAudit":
                    audit["changeReason"] = "按12月4日官方榜单、商店元数据与缺失的周末90天基准复核；单日位移仅作待验证信号。"
        updater.save(trends_path, trends)

        enrichment_path = f"data/{prefix}enrichment-20261204.json"
        enrichment = updater.load(enrichment_path)
        enrichment["comparisonPolicy"].update(
            baselineDate="2026-09-05",
            currentDate="2026-12-04",
            baselineAvailable=False,
            pending="缺少2026-09-05精确同口径完整TOP60基准；上架更早的产品内部保留pending，页面按常规展示。",
        )
        updater.save(enrichment_path, enrichment)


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
    manifest["date"] = "2026-12-04"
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


if __name__ == "__main__":
    updater.main()
    ensure_assets("data/games-20261204.json", "assets/manifest.json", "google-assets-refresh-20261204.json")
    ensure_assets("data/ios-games-20261204.json", "assets/ios-manifest.json", "ios-assets-refresh-20261204.json")
    refresh_entry_assets("data/games-20261204.json", "data/games-20261203.json", "packageName", "assets/manifest.json", "google-entry-assets-20261204.json")
    refresh_entry_assets("data/ios-games-20261204.json", "data/ios-games-20261203.json", "appId", "assets/ios-manifest.json", "ios-entry-assets-20261204.json")
    finalize_audits()
