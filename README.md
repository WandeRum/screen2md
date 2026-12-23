# Screen2MD

Two agent skills for turning scrolling screen recordings into Markdown. Compare direct vision with local OCR followed by visual verification.

从手机录屏或按顺序排列的截图中提取文字，保留原文、说话者和可见的节目时间戳。项目包含两套 Agent Skill 和一组独立运行的评测脚本。

| Skill | 识别方式 | 依赖 |
| --- | --- | --- |
| [screen2md-vision](skills/screen2md-vision/SKILL.md) | 多模态模型直接转写图片 | 支持视觉和文件操作的 Agent |
| [screen2md-ocr](skills/screen2md-ocr/SKILL.md) | Tesseract 生成底稿，模型对照原图校对 | 同上，另需 Tesseract 与 chi_sim、eng 语言包 |

## 使用

把 skills 下所需的子目录复制到 Agent 的技能目录。以使用 ~/.codex/skills 的本地环境为例，在项目根目录执行以下命令。已有同名目录会被跳过。

```sh
mkdir -p "$HOME/.codex/skills"
for skill in screen2md-vision screen2md-ocr; do
  target="$HOME/.codex/skills/$skill"
  if [ ! -e "$target" ]; then cp -R "skills/$skill" "$target"; fi
done
```

重新加载技能，附上有权处理的素材。处理视频时，环境还需有抽帧、裁剪和拼接工具，例如 FFmpeg 和 OpenCV。OCR 路径可先用 `tesseract --list-langs` 检查语言包。只要文字转写时，可直接给 Agent 这样的指令：

> 用 $screen2md-vision 把录屏转成 Markdown，保留原文。看不清的字标为 [待核]，不要猜。

> 用 $screen2md-ocr 处理同一段录屏，保存 OCR 底稿和校对后的 Markdown。

这是两套工作流说明。实际识别由你的 Agent 和本地工具执行。下面的 Python 脚本仅评分，不调用模型或上传文件。

## Benchmark

两条路径各看同一批正文图一次。表中的 token 按输入单价折算并取整。耗时只覆盖识别和保存阶段，含工具开销。

| 样本 | 方法 | 字符匹配率 | 秒 | 估算等价 token | 每百参考字符 |
| --- | --- | ---: | ---: | ---: | ---: |
| 对话 · 6 图 | Vision | 100% | 17.15 | 9,773 | 793 |
| 对话 · 6 图 | OCR + Vision | 100% | 18.87 | 11,158 | 906 |
| 字幕 · 4 图 | Vision | 99.54% | 17.06 | 6,907 | 1,064 |
| 字幕 · 4 图 | OCR + Vision | 99.69% | 21.28 | 7,636 | 1,177 |

运行下面的命令复算两组汇总或测试自己的样本。只需 Python 3.9+ 标准库。

```sh
python3 benchmarks/score.py
python3 benchmarks/score.py --samples benchmarks/example.json
python3 -m unittest discover -s benchmarks
```

[逐图数据](benchmarks/results.json) · [实验协议与局限](benchmarks/README.md) · [评分脚本](benchmarks/score.py)

两组各测一次，同一会话先转写再校对。对话组的参考稿来自 Vision 输出的目视复核，100% 不能当作独立准确率。未公开私人对话、节目字幕、截图或录屏，公开数据可复算统计，无法独立重跑原始识别。
