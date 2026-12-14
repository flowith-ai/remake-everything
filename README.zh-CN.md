# Remake Everything · 重制一切

**任何名场面，用 3D 重制一遍；然后重拍、去玩、拿去用。**

把电影、动画或游戏里的一段视频交给你的编程 Agent，它会用 3D 把这个镜头逐帧重建出来，并把原片放在重制版上面同步播放来证明。之后这个场景就是你的了：飞到原片机位去不了的地方，把 2D 动画变成 3D 世界（或者把 3D 电影变成水墨），做成能玩的小游戏，或者在 Blender、Unity、Unreal、Godot 里打开。

<sub>[English](README.md) · **简体中文**</sub>

<p align="center"><img src="docs/media/wall.webp" alt="上面原作，下面 3D 重制：NEOWISE 彗星、月球旅行记、牛奶皇冠、皮拉内西《监狱幻想》、好奇号火星沙丘、北斋的浪流进千里江山图" width="100%"></p>

<p align="center"><b><a href="https://flowith-ai.github.io/remake-everything/zh.html">▶ 看画廊</a></b> · <b><a href="#让你的-agent-重制一个镜头">装 Skill</a></b> · <b><a href="https://flowith.io/?utm_source=github&utm_medium=readme&utm_campaign=remake-everything&utm_content=hero_zh">在 Flowith 上重制你的</a></b></p>

## 重制作品

<!-- gallery:start -->
| # | 重制 | 原作 | 转换 | 状态 |
| --- | --- | --- | --- | --- |
| 000 | [《1984》广告 · 整支重建](remakes/000-rebuilding-1984) · [▶](https://github.com/flowith-ai/rebuilding-1984/raw/main/docs/media/hero.webp) | Apple’s 1984 commercial (1984) | 逐帧复刻 + 换风格 | 已发布 |
| 001 | [NASA 载人龙飞船对接空间站](remakes/001-iss-dm2-docking) | NASA DM-2 docking (2020) | 逐帧复刻 + 离开原机位 + 电影 → 可玩 | 已发布 |
| 003 | [北斋的浪，一口气流进《千里江山图》](remakes/003-wave-to-mountains) | The Great Wave off Kanagawa (Katsushika Hokusai, c.1831) → A Thousand Li of Rivers and Mountains (Wang Ximeng, 1113) | 跨作品衔接 + 2D → 3D | 已发布 |
| 004 | [好奇号在 Dingo Gap · 飞过火星沙丘](remakes/004-mars-dunes) | Curiosity's view of the dune at Dingo Gap (NASA PIA17944, 2014) | 2D → 3D + 离开原机位 | 已发布 |
| 005 | [Big Buck Bunny · 伸懒腰，然后变成水墨](remakes/005-big-buck-bunny-ink) | Big Buck Bunny (Blender Foundation, 2008) | 3D → 2D + 换风格 | 已发布 |
| 006 | [皮拉内西《监狱幻想》· 飞进不可能的建筑](remakes/006-piranesi-prisons) | The Drawbridge, Carceri d'invenzione VII (Giovanni Battista Piranesi, 1761) | 2D → 3D + 离开原机位 | 已发布 |
| 008 | [一滴牛奶的皇冠 · 0.15 秒，冻住，绕一圈](remakes/008-milk-crown) | Milk crown HighSpeedPhoto (Phonon.b, 2019) | 离开原机位 + 逐帧复刻 | 已发布 |
| 009 | [芳年《玉兔 孙悟空》· 绕到孙悟空侧面](remakes/009-yoshitoshi-son-goku) | Jade Rabbit: Sun Wukong (Tsukioka Yoshitoshi, 1889) | 2D → 3D + 离开原机位 | 已发布 |
| 010 | [NEOWISE 彗星 · 从湖边飞过去](remakes/010-neowise-comet) | Comet NEOWISE over Lake Mead (NPS photo, 2020) | 2D → 3D + 离开原机位 | 已发布 |
| 011 | [《月球旅行记》（1902）· 火箭扎进月亮眼睛](remakes/011-melies-moon) | A Trip to the Moon (Georges Méliès, 1902) | 逐帧复刻 + 离开原机位 | 已发布 |
| 012 | [《神奈川冲浪里》· 走进浪里](remakes/012-great-wave) | The Great Wave off Kanagawa (Katsushika Hokusai, c.1831) | 2D → 3D | 已发布 |
| 013 | [《千里江山图》· 飞进画里](remakes/013-qianli-jiangshan) | A Thousand Li of Rivers and Mountains (Wang Ximeng, 1113) | 2D → 3D + 离开原机位 | 已发布 |
| 015 | [谁手机里的一段都行 · 窝里的猫](remakes/015-phone-cat) | Housecat Grooming Itself (Thebombzen, 2016) | 逐帧复刻 + 离开原机位 | 已发布 |
| 017 | [广重《大桥安宅骤雨》· 走进那场雨](remakes/017-hiroshige-sudden-shower) | Sudden Shower over Shin-Ōhashi Bridge and Atake (Utagawa Hiroshige, 1857) | 2D → 3D + 离开原机位 | 已发布 |
<!-- gallery:end -->

新作品一批一批上。点 Watch 可以第一时间看到，也可以[告诉我们下一个重制哪个镜头](../../issues/new?labels=suggestion&title=Remake%3A%20)。

## 让你的 Agent 重制一个镜头

把 skill 装进 Codex、Claude Code 或任何支持 skill 的 Agent：

```sh
npx skills add flowith-ai/remake-everything
```

然后给它视频和一句话：

```text
按 remake-everything skill 来做。
把 my-clip.mp4 的第 0–240 帧用 3D 逐帧重制，
然后镜头离开原机位，飞进空间站。
```

Agent 会裁出参考片段并测量，先在原机位把最难的那一拍对上，再按原帧率渲完整个镜头，出白模和线框两层，剪出 4:5、9:16、16:9 三种上原片、下重制的对比片，最后做你要的转换。

本机不想装环境？[在 Flowith 上跑](docs/run-on-flowith.md)：开一张 Codex 卡选 GPT-6.3 Astra，附上视频，云端机器负责渲染。

## 一次重制会得到什么

| 产出 | 用途 |
| --- | --- |
| 对比片 | 上原片、下重制，逐帧锁定；白模和线框层扫过重制画面 |
| 重制成片 | 全分辨率，由代码渲染 |
| 能玩的场景 | `play/index.html` 离线打开，从原机位开始，拖动即可离开 |
| 场景文件 | `scene/scene.glb` 加机位轨迹，可用于 Blender、Unity、Unreal、Godot 或 3D 打印 |
| 新镜头 | 一个很小的 `remix.json` 记录新的机位、光、风格或画幅 |

## 工具

`tools/remake.py` 只需要 Python 3.9+ 和 FFmpeg，其余交给 Agent。

| 命令 | 作用 |
| --- | --- |
| `ingest clip.mp4 --out work/ref --start S --end E` | 裁出一个镜头，保留原帧率，算哈希，导出带帧号的静帧和拼图 |
| `diff ref.mp4 remake.mp4 --out work/diff` | 逐帧 SSIM 加边缘叠图：红是原片，青是重制，重合处为白 |
| `compare --ref ref.mp4 --remake remake.mp4 --out cmp.mp4` | 对比片。`--aspect 4:5 / 9:16 / 1:1 / 16:9`、`--layout wipe`、`--pass clay.mp4@3@1`、`--end-card` / `--no-end-card`（默认在结尾加一张简短的署名卡） |
| `sheet video.mp4 --every 12` | 任意视频的带帧号拼图 |
| `new 004 my-shot` · `validate` · `gallery` | 新建重制目录、检查、重建本页列表 |
| `site --out site` | 生成画廊网站（中英各一页，可玩场景一起放进去），用于 GitHub Pages |

帧率或帧数和参考片对不上时，`diff` 和 `compare` 会直接拒绝，错位在给人看之前就被拦住。

## 镜头是怎么对上的

1. **先对机位。** 稳定的边（地平线、船体、门框）要牢牢压在原片上。它们一漂，别的都先不用看。
2. **再依次对布局、运动、光、材质，** 一次只改一个原因。
3. **先证明最难的一拍**（一两秒），再做其余部分。
4. **过「调包测试」：** 全速播放时，看的人分辨不出哪一半动得不对。

完整流程见 [skill](skills/remake-everything/SKILL.md)，[已经走通的路径](skills/remake-everything/references/paths.md)，以及[对上之后做什么](skills/remake-everything/references/conversions.md)。目录格式见 [spec/remake-pack.md](spec/remake-pack.md)。

## 参与

重制一个镜头，在 `remakes/` 下提交一个能通过 `python3 tools/remake.py validate` 的目录；或者开 issue 写下镜头、时间码和你想看的转换。见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 版权

代码采用 [MIT](LICENSE)，我们渲染的画面采用 CC BY 4.0；作品文件夹另有说明的除外（用 CC BY-SA 素材做的渲染沿用 CC BY-SA 4.0）。电影、动画、游戏及其角色、设计和配乐归原权利人所有，本仓库不包含、也不授权这些内容。参考片由你自备，只留在你自己的电脑上。每个重制都是独立研究，与原权利人无关。如果你是这里展示作品的权利人，希望修改或撤下，请开带 `takedown` 标签的 issue，或写信到 support@flowith.cc。见 [NOTICE.md](NOTICE.md)。

由 [Flowith](https://flowith.io/?utm_source=github&utm_medium=readme&utm_campaign=remake-everything&utm_content=zh) 制作。
