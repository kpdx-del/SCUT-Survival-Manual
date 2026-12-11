# 华南理工大学学生生存手册

写给刚到华工、还在摸索大学生活的本科生。课程、身体与情绪、升学、科研、比赛和校园生活，都可以在这里讨论和补充。

这是一份学生经验手册，欢迎华工同学一起修订。

## 阅读与修订

- [在线阅读中文版](手册.md)：可直接在 GitHub 阅读全文。
- [下载 PDF](docs/handbook.pdf)
- [网页文件](docs/index.html)：下载后用浏览器打开。
- [怎么提交修改](CONTRIBUTING.md)：纠正一句话、补充一次经历，都可以。
- [交大手册引用与出处](SOURCES.md)
- [待核实内容与编辑说明](EDITORIAL-NOTES.md)

## 章节目录

正文按校训分为博学、慎思、明辨、笃行。点击下面的章节，在 GitHub 文件页面选择编辑按钮；改文字后提交 Pull Request，由维护者审阅合并。

- [本科生三十问：开学前先问问自己](book/chapters/01-thirty.html)
- [我以为大学也像高三](book/chapters/02-preface.html)
- [我们是否在重蹈日本硕博扩招一代的覆辙](book/chapters/03-graduate-commentary.html)
- [哪些课可以逃，哪些课平时分好拿](book/chapters/04-class.html)
- [微积分，从哪一节开始补](book/chapters/05-math.html)
- [想考高分，开学先翻一套卷](book/chapters/06-study.html)
- [大学英语可以免修](book/chapters/07-english.html)
- [上大学先学会怎样用 AI](book/chapters/08-ai.html)
- [信息素养：信息差背后的真本事](book/chapters/09-infoliteracy.html)
- [大一的时间，要自己安排](book/chapters/10-welcome.html)
- [那些凌晨醒来的夜晚](book/chapters/11-lost.html)
- [把课表以外的时间留给什么](book/chapters/12-time.html)
- [考完试，哪些本事能留下](book/chapters/13-workvalue.html)
- [我们身处的时代](book/chapters/14-era.html)
- [别被绩点和“拔尖班”标签 PUA 了](book/chapters/15-antipua.html)
- [研究生扩招，我要不要读研](book/chapters/16-outlook.html)
- [别用“悲壮”感动自己，把时间投在高价值处](book/chapters/17-antiheroic.html)
- [学分和平均绩点怎么读](book/chapters/18-gpa.html)
- [想转专业，先看清这几条](book/chapters/19-transfer.html)
- [毕业学分缺哪几项](book/chapters/20-credits.html)
- [综测怎么算，先查自己的细则](book/chapters/21-comprehensive.html)
- [保研和港深申请各看什么](book/chapters/22-paths.html)
- [想留学，低分专业课能重修吗](book/chapters/23-abroad.html)
- [申请出国留学，按这条时间线准备](book/chapters/24-applyabroad.html)
- [推荐信，怎样向老师开口](book/chapters/25-future.html)
- [交换、保研加分与专利，硬通货怎么用](book/chapters/26-exchange.html)
- [港硕还是直博，新加坡两所怎么选](book/chapters/27-hksg.html)
- [大一想做科研，第一月怎么开始](book/chapters/28-research.html)
- [数模、赛元杯、机甲杯怎么选](book/chapters/29-competitions.html)
- [数模用 AI，练的是解决实际问题](book/chapters/30-modeling.html)
- [华南虎招新，三个组怎么选](book/chapters/31-teams.html)
- [Formax合肥赛，新人怎么参与](book/chapters/32-formula.html)
- [班级活动和团支部活动怎么组织](book/chapters/33-activities.html)
- [想入党，整条流程要尽早走](book/chapters/34-joinparty.html)
- [体测什么时候测，引体向上怎么练](book/chapters/35-sport.html)
- [搬进宿舍，哪些东西值得买](book/chapters/36-home.html)
- [油皮怎么护肤，我会先买什么](book/chapters/37-skin.html)
- [开学办什么卡，周末怎么出门](book/chapters/38-transit.html)
- [上学和研究，其实是两回事](book/chapters/39-schoolvsresearch.html)
- [实习怎么找，辅修要不要读](book/chapters/40-internminor.html)
- [怎样选导师，判断一个项目值不值得做](book/chapters/41-advisorpick.html)
- [选调生和考公，体制内这条路怎么走](book/chapters/42-civilcareer.html)
- [机汽大一，怎么联系五山的老师](book/chapters/43-researchcontact.html)
- [我在机汽当团支书和学委](book/chapters/44-roles.html)
- [机汽学院的活动分，20分怎么计](book/chapters/45-c2.html)
- [一起把这本手册写下去](book/chapters/46-contribute.html)

## 本地生成

复用现有 A4 排版工具；源文件是 `book/chapters/` 中的 HTML，正文写在 `<p>…</p>` 里。每段独占一行，便于查看修改差异。

```sh
python -m pip install -r requirements.txt
python scripts/build.py
python scripts/build_pdf.py
```

第一条生成命令更新网页；第二条更新 PDF。PDF 生成脚本沿用 Windows 的宋体、等线与黑体，需在安装这些字体的 Windows 环境运行。仓库不包含字体文件。其他系统可生成网页，使用浏览器打印为 PDF。

当前 PDF 是 2026-12-11 的 33 页审阅版。正文修改后，维护者须重新生成并检查 PDF，再更新阅读版。
