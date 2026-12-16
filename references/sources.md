# 方法论来源与核对要点

本 skill 的规则来自公开的裸K/价格行为体系与交易所官方合约文档，均为方法框架，不构成任何收益承诺。

## 价格行为 / 裸K
- 许佳聪《裸K线交易法：价格行为（Price Action）全面详解》，上海财经大学出版社，2019。本 skill 中"合线原理、左眼/右眼、关键位强弱三准则、2+5 研判、金字塔加仓、复盘四要素、九大失败特征"的原始出处。（书籍内容已蒸馏入本地 skill `naked-k-price-action`，本 skill 取其与合约执行相关的部分）
- 裸K线技术分析（清华大学出版社样章）：图表只用K线 + 支撑/阻力/趋势线三条线；"三等二算"——等价格进区间、等信号K线、等离场信号；算单笔风险、算盈亏比；核心口令"看见了再交易"（信号K线收定）。https://www.tup.tsinghua.edu.cn/upload/books/yz/102400-01.pdf
- Radex Markets 价格行为指南：趋势回踩 / 区间边缘拒绝 / Fakey 三种剧本的入场与止损对照表；信号只在关键位有效、只承认已收盘K线。https://www.radexmarkets.co.uk/en-gb/News/FinancialNews/NewsDetail/price-action-trading
- PipTrend：支撑阻力是"区"不是"线"；干净测试 / 扫单 / 假突破 / 角色反转四类触达行为；级别随测试次数衰减。https://piptrend.com/price-action-trading/
- Elirox：Pin Bar 尾巴≥2/3、Inside Bar 与 Fakey 的入场/止损/过滤条件。https://elirox.com/strategies/price-action-forex-strategy-guide/
- Capital.com：多周期价格行为流程（高周期定方向、低周期找信号），突破与回踩进场。http://www.shturl.cc/c384137e764bbb4cd55840252b5333ee
- Trading With Ishaan：真突破三要素——build-up、实体收在外侧、回踩确认；长影线收回一律视为假突破。https://www.tradingwithishaan.com/2026/04/real-breakout-vs-fakeout-guide.html

## 合约机制
- 资金费率与标记价计算、维持保证金分档、强平流程（OKX / Bybit / Bitget / BingX 官方帮助中心）：强平看标记价不看最新价；触发条件是维持保证金率 100%；仓位越大档位越高、可用杠杆越低。
  - https://testnet.bybit.global/zh-MY/help-center/article/Maintenance-Margin-USDT-Contract
  - http://www.shturl.cc/445f51bf692c8f490ac6b32a3e513409
  - http://www.shturl.cc/5579a580a053b29264d172020c6a64a4
- CoinGlass 爆仓热图说明：亮度≈该价位潜在清算量估算值；被扫过的带会变暗消失；大玩家会推价穿越密集带去取流动性。https://www.coinglass.com/LiquidationHeatMap/BTC
- 衍生品市场结构（OI 与价格四象限、资金费率极端值 0.1%/8h 为过热信号、不要止损放在明显清算位）：http://www.shturl.cc/10e2824b12b860806f23a3c37e2aea89
- 微观结构手册（资金费率极端阈值、清算密集带作为目标、CVD 与价格背离）：https://coinxsight.com/blog/strategy/derivatives-microstructure-trading-playbook-coinxsight

## 使用提醒
- 清算热图、OI、资金费率都是估算或聚合数据，只能当环境参数，不能当入场信号；入场信号永远来自K线与位置。
- 所有阈值（0.04%/0.03% 费率、3 倍清算缓冲、0.5–1% 单笔风险）是保守起点，按自己账户与回测结果调整，调整前不得放宽风控。
