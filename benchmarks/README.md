# Fixed-image benchmark

## 数据与复算边界

对话样本使用六张固定图，共 1,232 个有效参考字符。字幕样本使用四张固定图，共 649 个。均跳过公共的视频处理，只比较转写环节。未将早期输入条件不同的探索轮次混入对照。

results.json 记录按展示顺序排列的宽高、参考字符数、三种输出与参考稿的编辑距离、文本用量估计及分段计时。raw 是 Tesseract 原稿，vision 是直接转写，ocr 是对照原图校正后的结果。seconds.ocr 已含 Tesseract，勿重复相加。计时沿用实验记录的操作区间，没有计入两阶段之间的无关等待。

对话组两种最终输出与参考稿均匹配，原始 OCR 有 11 处编辑。字幕组对应为 3、2 和 136 处。参考稿未独立盲标，后运行的路径可能受前一次转写影响。对话组参考稿由直接转写复核而来，字幕组来自先前的部分核验稿。没有独立的 API usage 或可靠的运行模型快照。

## 计量

- 仅保留 Unicode 字母和数字，转小写。逐图算 Levenshtein 距离，再用 1 减去总距离除以总参考字符数。
- 采用实验时 GPT-5.4 high 的[图片计量规则](https://developers.openai.com/api/docs/guides/images-vision)和[价格权重](https://developers.openai.com/api/docs/models/gpt-5.4)。仅支持最长边 ≤ 2,048 且不超过 2,500 个 patch 的样本。每图用 ceil(ceil(w/32) × ceil(h/32) × 1.2)。
- 等价输入 token ≈ 图片 + Skill 说明 + OCR 底稿（仅 OCR 路径）+ 6 × 最终输出。ASCII 字符按 0.25，其余按 1。历史文本统计保留当时的格式开销，包括对话样本 ID 和换行。每百字用量以未取整总量计算。
- 共同任务提示词、历史会话、工具包装、缓存、隐藏推理和本地计算均不计。估算用于同口径比较，不能推导实付账单或 GPU 用量。

## 用自己的数据试验

1. 固定一批图片和一份单独校对的参考稿。每条路径用全新会话，保持模型、图像精度与输出格式一致。交替顺序，重复多次。两路完成前均不提供参考稿。
2. 在两套 Skill 的普通工作流上加同一条约束：每张正文图只提交一次，保持输入尺寸，不额外读图，逐字转写。如有 OCR 底稿，逐字对照原图。
3. OCR 示例命令为 `tesseract input.png stdout -l chi_sim+eng --oem 1 --psm 6`。记录识别、校对、保存的时间和可用的 API usage。原字幕复测使用 Tesseract 5.5.0，单线程。
4. 仿照 example.json，在仓库根目录的 private/ 下创建 samples.json，每图一项，按顺序提供尺寸、参考、底稿和两份转写。运行 `python3 benchmarks/score.py --samples private/samples.json`。脚本按所填文字估算，格式开销需自行包含；不会推算耗时。自定义样本使用当前 SKILL.md，历史数据使用冻结的 Skill 估值。
