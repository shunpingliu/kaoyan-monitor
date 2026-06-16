#!/usr/bin/env python3
import requests
import json
import os
import time
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
from config import SHOPS, HISTORY_FILE, PUSHPLUS_TOKEN
from notify import send_notify

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9",
}

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_history(data):
    os.makedirs("data", exist_ok=True)
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def fetch_shop_products(shop):
    """抓取店铺商品列表"""
    url = shop["url"]
    print(f"[抓取] {shop['name']}: {url}")
    
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.encoding = "utf-8"
        soup = BeautifulSoup(resp.text, "html.parser")
        
        products = []
        # 多选择器尝试
        items = soup.select(".item") or soup.select("[data-category]") or soup.select(".J_MouserOnverReq") or soup.select(".product")
        
        for item in items[:20]:
            try:
                title_elem = item.select_one(".item-title a") or item.select_one("a[title]") or item.select_one("a")
                price_elem = item.select_one(".c-price") or item.select_one(".price") or item.select_one(".tm-price") or item.select_one(".tm-promo-price")
                
                title = title_elem.get("title", "") or title_elem.get_text(strip=True) if title_elem else "未知"
                price = price_elem.get_text(strip=True) if price_elem else "未知"
                link = title_elem.get("href", "") if title_elem else ""
                if link and not link.startswith("http"):
                    link = "https:" + link
                
                products.append({
                    "title": title,
                    "price": price,
                    "link": link,
                    "time": datetime.now().isoformat()
                })
            except:
                continue
        
        return products
    except Exception as e:
        print(f"[错误] {shop['name']} 抓取失败: {e}")
        return []

def calc_changes(current, history, shop_name):
    """计算1天/7天/15天变化"""
    now = datetime.now()
    changes = {"1d": [], "7d": [], "15d": []}
    curr_titles = {p["title"] for p in current}
    
    for days, key in [(1, "1d"), (7, "7d"), (15, "15d")]:
        past_time = now - timedelta(days=days)
        past_products = []
        
        for t_str, prods in sorted(history.get(shop_name, {}).items(), reverse=True):
            t = datetime.fromisoformat(t_str)
            if t <= past_time:
                past_products = prods
                break
        
        if not past_products:
            continue
        
        past_titles = {p["title"] for p in past_products}
        new = [p for p in current if p["title"] not in past_titles]
        removed = [p for p in past_products if p["title"] not in curr_titles]
        
        price_changed = []
        curr_dict = {p["title"]: p["price"] for p in current}
        past_dict = {p["title"]: p["price"] for p in past_products}
        for title in curr_dict:
            if title in past_dict and curr_dict[title] != past_dict[title]:
                price_changed.append({
                    "title": title,
                    "old_price": past_dict[title],
                    "new_price": curr_dict[title]
                })
        
        if new or removed or price_changed:
            changes[key] = {"new": new, "removed": removed, "price_changed": price_changed}
    
    return changes

def generate_report(all_changes):
    """生成变化报告"""
    lines = [f"# 考研店铺监控报告 {datetime.now().strftime('%Y-%m-%d %H:%M')}", ""]
    has_change = False
    
    for shop_name, changes in all_changes.items():
        shop_lines = []
        for period, label in [("1d", "一天内"), ("7d", "一周内"), ("15d", "半个月内")]:
            c = changes.get(period, {})
            if not c:
                continue
            
            new = c.get("new", [])
            removed = c.get("removed", [])
            price = c.get("price_changed", [])
            
            if new or removed or price:
                has_change = True
                shop_lines.append(f"### {label}")
                if new:
                    shop_lines.append(f"**上新 {len(new)} 件：**")
                    for p in new[:5]:
                        shop_lines.append(f"- {p['title']} | {p['price']}")
                if removed:
                    shop_lines.append(f"**下架 {len(removed)} 件**")
                if price:
                    shop_lines.append(f"**价格变动 {len(price)} 件：**")
                    for p in price[:5]:
                        shop_lines.append(f"- {p['title']}: {p['old_price']} → {p['new_price']}")
        
        if shop_lines:
            lines.append(f"## {shop_name}")
            lines.extend(shop_lines)
            lines.append("")
    
    return "\n".join(lines), has_change

def main():
    print(f"=== 监控开始 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===")
    
    history = load_history()
    now = datetime.now().isoformat()
    all_changes = {}
    
    for shop in SHOPS:
        print(f"\n[处理] {shop['name']}")
        current = fetch_shop_products(shop)
        print(f"  抓到 {len(current)} 个商品")
        
        if shop["name"] not in history:
            history[shop["name"]] = {}
        history[shop["name"]][now] = current
        
        # 清理30天前数据
        cutoff = (datetime.now() - timedelta(days=30)).isoformat()
        history[shop["name"]] = {k: v for k, v in history[shop["name"]].items() if k > cutoff}
        
        all_changes[shop["name"]] = calc_changes(current, history, shop["name"])
        time.sleep(2)
    
    save_history(history)
    
    report, has_change = generate_report(all_changes)
    
    if has_change:
        print("\n[报告] 检测到变化，发送通知...")
        send_notify("考研店铺有变化", report)
    else:
        print("\n[报告] 无变化")
    
    # 保存报告
    report_file = f"data/report_{datetime.now().strftime('%Y%m%d_%H%M')}.md"
    with open(report_file, "w", encoding="utf-8") as f:
        f.write(report)
    
    print("=== 监控完成 ===")

if __name__ == "__main__":
    main()
