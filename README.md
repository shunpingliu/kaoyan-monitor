# 考研店铺监控

监控淘宝考研店铺的商品变化（上新、价格变动）。

## 监控店铺

| 店铺 | 平台 |
|------|------|
| 研途 | 天猫 |
| 圣才 | 天猫 |
| 新东方在线 | 天猫 |
| 店铺1 | 淘宝 |
| 店铺2 | 淘宝 |
| 店铺3 | 淘宝 |

## 使用方法

1. Fork 或 Clone 本仓库
2. 在 Settings -> Secrets -> Actions 中添加 `PUSHPLUS_TOKEN`
3. GitHub Actions 每天自动运行 3 次（8点/12点/18点）
4. 有变化时，微信收到 PushPlus 通知

## 本地测试

```bash
pip install requests beautifulsoup4 lxml
python scripts/monitor.py

---

## 文件2：.github/workflows/monitor.yml

```bash
mkdir -p .github/workflows

cat > .github/workflows/monitor.yml << 'EOF'
name: 考研店铺监控

on:
  schedule:
    - cron: '0 0,4,10 * * *'  # UTC时间 0/4/10 = 北京时间 8/12/18点
  workflow_dispatch:

jobs:
  monitor:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      
      - name: 安装依赖
        run: pip install requests beautifulsoup4 lxml
      
      - name: 运行监控
        env:
          PUSHPLUS_TOKEN: ${{ secrets.PUSHPLUS_TOKEN }}
        run: python scripts/monitor.py
      
      - name: 提交历史数据
        run: |
          git config user.name "github-actions"
          git config user.email "actions@github.com"
          git add data/
          git diff --cached --quiet || git commit -m "update: $(date +%Y-%m-%d-%H:%M)"
          git push
