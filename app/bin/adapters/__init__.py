"""适配器注册表：每个应用一个适配器，负责健康检查 URL 与 webhook 事件解析。"""

from . import changedetection, gitea, notify, pocketbase, uptime_kuma, wekan

ADAPTERS = {
    "changedetection": changedetection,
    "gitea": gitea,
    "notify": notify,
    "pocketbase": pocketbase,
    "uptime-kuma": uptime_kuma,
    "wekan": wekan,
}

DEFAULT_ADAPTER = wekan


def load_adapter(name: str):
    return ADAPTERS.get(str(name or "").strip().lower(), DEFAULT_ADAPTER)
