# 白艾莉的十二种颜色 · alice-calendar

基于 [v0.5 完整规范](references/design.md) 独立编写。可直接作为 Skill 目录，或单独使用 Python 日期与排版程序。适合将本目录内的文件直接提交到仓库根目录。安装到支持 SKILL.md 的客户端时，将整个目录命名为 alice-calendar，放入客户端的 skills 目录。

## 快速验证

使用 Python 3.11 或 3.12，在仓库根目录运行。建议独立虚拟环境。仅生成日期不需要字体。

```bash
python -m pip install -r requirements.txt
python scripts/alice.py --dates-only --out output/dates
python scripts/alice.py 3 --brief
```

渲染需要 [Noto CJK](https://github.com/notofonts/noto-cjk) 的 NotoSansCJK-Regular.ttc 和 NotoSerifCJK-Regular.ttc 标准集合，SC 为索引 2。Debian/Ubuntu 可安装 fonts-noto-cjk。其他系统将两文件放在同一目录并设置环境变量 ALICE_FONTS。Windows PowerShell 示例：

```powershell
$env:ALICE_FONTS = 'D:\Fonts\Noto'
python -m unittest discover -s tests
python scripts/alice.py 4 --out output/proof
```

无插画时输出明确标注的校样。每次使用新的输出路径，避免覆盖。默认输出 1080×1440 预览与可编辑 SVG。

## 正式合成

```bash
python scripts/alice.py 1 --art art/01.png --layout main --formats png svg pdf --out output/january
python scripts/alice.py --art art --layout main --copy copy.json --formats png --zip --out output/year
python scripts/alice.py 4 --art art/04.png --layout card --formats webp --out output/card
python scripts/alice.py --year 2028 --draft --out output/draft
```

全年输入目录按 01.png 到 12.png 命名。命令行负责排版，图像生成与角色审美判断由调用 Skill 的模型或美术执行，无 API 密钥、联网下载或自动发布步骤。插画等比完整放入，比例不合会留暖白边。主图建议横幅 1.5:1，手机约 1:1 至 0.84:1，桌面约 0.87:1，横册约 0.65:1，色卡约 0.86:1。手机顶部留约整页 18% 低细节空间。

可选 copy.json 按月份配置。字段均可省略，stamp 相对运行目录。字形缺失、过长或日期格超过两行时停止，请缩短文案或人工排版。SVG 嵌入插画，编辑时仍需本机字体。

```json
{"04":{"voice":"填写定稿独白","aside":"填写定稿蛐蛐","stamp":"art/stamp04.png"}}
```

| --layout | 输出像素 |
|---|---|
| main / light / preview | 3600×4800 / 2400×3200 / 1080×1440 |
| mobile / long | 2160×3840 / 2160×4800 |
| desktop / journal | 3840×2160 / 4800×3600 |
| card / a4 | 2400×3600 / 2480×3508 |

--formats 支持 png svg jpg webp pdf，PDF 为单页栅格。--zip 打包完整输出。dates.csv 和 dates.json 始终包含全年。--optional 加载可选节日。--draft 忽略休班文件，仅作预览。正式印刷需另行处理出血、ICC、转曲及合订。原生蛐蛐 UI、艺术印章绘制和封面封底由美术环节完成。

## 数据维护与验证

- [国务院通知转载](https://www.forestry.gov.cn/lyj/1/szxx/20261105/695102.html) 对应 data/2027.json。off 为月、首日、末日，跨月拆段。work 为 MMDD。extra 按 MMDD 映射当年额外事件。未预填未经核验的高考日期。其他年份复制结构并替换来源及日期，不得照搬休班。
- [香港天文台 2027](https://www.hko.gov.hk/tc/gts/time/calendar/pdf/files/2027.pdf) 对应 tests 中的节气及月首。data/events.json 的 moving 使用月份、第几个、ISO 星期、名称。竖线分隔同日节日。
- [色彩来源](https://alice.fans/fanart/) 与场景均在 data/themes.json。修改后同步规范及测试。2027 全年校样检查见 tests/test_calendar.py。

## 发布边界

包内含官方人物参考子集，不含私有手册、字体文件或密钥。公开二创许可不涵盖商业使用，发布前核对公司内部授权。字体选择 Noto CJK（SIL OFL 1.1），按实际文件保留许可证。Python 依赖由使用者安装，分别遵循各项目许可证。源码未代作者指定开源许可证。公开仓库前请决定授权范围，检查自加的素材、文案和导出文件。

## v0.6 · 本地角色参考

来源 [miyang-ai/alice_fanart](https://github.com/miyang-ai/alice_fanart/tree/main/refs/alice)。人物资料、三视图与表情、16 套衣柜位于 references/alice_fanart/refs/alice。可用 python scripts/assets.py 检查是否完整。未收录其他角色、案例、Logo 或上游脚本。

版权所有 © 2026 米羊科技（上海）有限公司。上述资料适用[上游二创许可全文](references/alice_fanart/LICENSE)，分发时保留许可与版权声明。公开非官方二创须清晰标注「Alice（白艾莉）/ 洛小山为米羊科技（上海）有限公司的角色形象，本作品为非官方二创。」商业用途需另获书面授权。此许可不作为月历代码的许可证。

## v0.7

月历隐藏色名、年份、HEX 与色样，独立色卡仍显示。

## v0.8 · 场景原创服装

每张插画按场景原创服装。禁止读取或使用官方衣柜图作垫图，禁止复刻、拼搭或仅换色改造官方套装。角色资料中的穿搭描述不作为服装指令。先根据地点、气温、室内外和动作确定衣长、袖型、面料与层次，再用月色点缀。绘制前写一句具体穿搭说明并检查动作是否方便、发带与星星项链是否可见、与相邻月份是否雷同。原有衣柜文件仅作存档，不参与生成和必需素材检查。
