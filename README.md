# Knit A20 · 20 路布局复用 / Reuse one PCB channel across twenty outputs

[下载完整工程 / Download ZIP](https://github.com/knitpcb/a20-channel-reuse/blob/main/a20-channel-reuse.zip?raw=true)　·　[Knit](https://knitpcb.com)

复制整个 `practice` 文件夹到工作目录，保留原件供校验。用 `result` 对照。打开 `compare.html`，默认已在第 11 路对齐。

Make a working copy of `practice`. Open `compare.html` offline. Both views start on channel 11. Compare the copy with `result`.

## 读数与范围 / What was checked

- `before`　原始板，11 个定位对象已放好，其余器件在板外。The starting file has seven connectors and four holes in place.
- `result`　配套布局。第 n 路按 K(500+n)、D(600+n)、R(600+n)、R(500+n)、D(620+n) 取数。第 11–20 路以各路继电器为原点，X、Y 相对量均取负，角度加 180° 再取模 360°。与第 1 路比较到 0.0001 mm 和 0.01°。20 组含样板全部符合。
- `practice`　录制时从 `result` 另制的练习工程，仅 D611 位置人为移开。保留角度及网络，验证其余 204 个器件的位置和角度不变。D611 在 X=9.7000、Y=86.5000，参考板为 X=8.8000、Y=82.0000。
- Output nets include K501 pin 5, D601 pin 2, J601 pin 1 on LOAD1 and the corresponding K511, D611 and J603 pins on LOAD11. A matching net name does not mean a trace has been routed. The original on-screen report counted 105 readback entries for a combined instruction. The saved placement was checked independently.
- All 20 groups match the channel-one pattern, including the template. The check inverts both local offsets and adds 180° modulo 360° to every top-row angle. Five footprints per group are compared at 0.0001 mm and 0.01°. Seven connectors and four holes kept their positions. The practice copy displaces D611 only.
- 仅核对布局。原录屏末次报告仍有 24 条丝印相关违规。布线、丝印整理和复查仍需进行。The recording ends with 24 outstanding silkscreen issues. Routing, silkscreen cleanup and final checks remain.


## 在副本试一次 / Try it on a copy

A20 · 20-channel placement / 20 路布局复用
before 为初始工程，result 为实录配套布局，practice 为另外制作的练习副本。每个目录独立解压或复制到工作目录后使用。不要覆盖原工程。在 practice 中人为移动 D611，位置题与结果分开放。只考察器件位置和朝向。先让 Knit 读位置，核对后再同意改动，检查其它位置没变，最后检查间距与网络。入口 knitpcb.com。R601 和 D621 在第 1 路属于同一灯支路，D601 是靠端子的另一颗二极管。
Open a copy of practice, link that board to Knit and try the prompts below. Only D611 has been displaced for the exercise. Check the answer against result before writing the change. The starting board lives in before. Recheck nets and clearances. Neither the lesson nor the exercise is a manufacturing release.

解压，复制 practice 文件夹。用 Altium Designer 打开副本的 A20-Practice.PrjPcb 和 Practice.PcbDoc，在 Knit 新对话输入框下方的工程选择器里选这个副本。确认启用了对应版本的 AD 插件。
先发「以 K501 为起点取 D601 的封装原点偏移向量，转 180° 后加到 K511 原点。D601 的角度也加 180°。只报 D611 相对 K511 的水平、垂直偏移（mm，说明左右上下）和 D611 的目标绝对角度，先别改板。」
对照 result。目标相对 K511 向左 0.0668 mm，向上 8.2535 mm，角度 180°。若不符，先停下查原点。
一致再发「记录所有器件当前位姿，然后只复位 D611。读回它的位置和角度，核对其余 204 个器件的位置与角度不变。」

Unzip, copy practice and open A20-Practice.PrjPcb and Practice.PcbDoc in Altium Designer. With the matching Altium plugin enabled, choose the copy in the project picker below the message box in a new Knit chat.
“Rotate the offset from the origin of K501 to D601 by 180 degrees. Apply it at K511 and add 180 degrees to D601’s angle. Report D611’s horizontal and vertical offsets from K511 in mm, with directions, and its target angle on the board. No edits yet.”
Check against result. Expect 0.0668 mm left and 8.2535 mm above K511, at 180°. If that differs, check the origins before proceeding.
“Record all current placements, then restore D611 only. Read its position and angle back and verify that the other 204 parts kept their positions and angles.”

使用前核对所需软件和账户 / Check software and access before opening the practice copy
https://knitpcb.com/compatibility.html
https://knitpcb.com/download.html
录屏为 AD 18。版本界面和执行结果可能不同，先看计划，发现目标不符先不要写入。Recorded with Altium Designer 18. Controls and results may differ by version. Review the plan before allowing a write.

## 离线复核 / Local verification

- 解压后双击 compare.html，按位号选择两个工程。可看全板、局部与底视。焊盘和板框按文件数据简化重画，只表示位姿，实际间隙与连线请在 AD 核实。
- data 文件夹包含逐件坐标、焊盘及本期复核表。顶视，原点取板框最小 X、Y，X 向右、Y 向上，单位 mm。角度为封装绝对角，AD 自定义原点可能不同。用位置差消除平移。
- Each folder has its own .PrjPcb and .PcbDoc. The offline viewer compare.html shows simplified pad shapes and placement only. Top view, X right and Y up in millimeters relative to minimum outline X and Y. Angles refer to the footprint. Check the origin in your CAD editor.
- Python 3.9+，无须额外依赖。脚本只读，直接从配套二进制 PcbDoc 读取器件、焊盘及网络，核对 CSV 和工程内文档引用。支持在解压目录或含 ZIP 及外部摘要的仓库目录运行。保持原件不变。第二行的路径换成你自己的工作副本。
- Run the first command in the extracted directory or cloned repository. The second command accepts a saved working copy. Replace the example path. The reader only covers the case file format. It cannot run AD's DRC.

    python verify.py
    python verify.py "path/to/work/Practice.PcbDoc"

## 来源和使用边界 / Source and scope

Knit 教学案例提供的 A20 工程快照。随包内含每个阶段的工程文件、六页原理图和板文件。清除了本机路径和临时文件，仅附原素材中可用的项目库。外部模板、全局库、器件模型及输出配置可能需要在本机重新关联。程序不修改原文件。第三方器件和库权利保留，未另授商业许可。

A20 snapshots supplied for this Knit tutorial. Each includes the project, six schematic sheets and a PCB document. Temporary files and local paths were removed. Reconnect any unavailable external libraries, templates, output jobs or models locally. No new license for third-party content is granted. Verify the schematic, polarity, spacing, routing, rules and mechanical details in your environment before any fabrication. No manufacturing sign-off or bench test is claimed.
