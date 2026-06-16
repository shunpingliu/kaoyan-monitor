import os

# 监控店铺配置
SHOPS = [
    {"name": "研途", "url": "https://ytcsts.tmall.com/search.htm"},
    {"name": "圣才", "url": "https://shengcaits.tmall.com/search.htm"},
    {"name": "新东方在线", "url": "https://xdfzx.tmall.com/search.htm"},
    {"name": "店铺1", "url": "https://shop570348762.taobao.com/search.htm"},
    {"name": "店铺2", "url": "https://shop58046166.taobao.com/search.htm"},
    {"name": "店铺3", "url": "https://shop501686235.taobao.com/search.htm"},
]

# PushPlus Token
PUSHPLUS_TOKEN = os.getenv("PUSHPLUS_TOKEN", "")

# 历史数据文件
HISTORY_FILE = "data/history.json"
