# OrangePi 3B 外壳 · Ric 风格（逆向 CAD 源码复刻）

CAD 源码驱动的 3D 打印外壳，适配 **OrangePi 3B V2.1**（RK3566，板卡 89 × 56 × 1.6 mm）。
设计语言逆向自 Ric 的「OrangePi 4 Pro Case」，几何全部由 CadQuery 参数 + 特征生成——
**改参数即可移动接口窗口**，不是网格修补。

> CAD source for an OrangePi 3B V2.1 case in the Ric (OrangePi 4 Pro) style.
> Fully parametric: sketches → extrude → booleans → fillets/patterns.
> Move a port window by changing one number, then regenerate STL + STEP.

![半包装配](images/01-half-assembly.png)

---

## 一分钟

| 文件 | 版本 | 总高 | 体积 |
|---|---|---|---|
| [`stl/opi3b_case_bottom.stl`](stl/opi3b_case_bottom.stl) | 底壳（四款盖通用） | 10.45 | 9.52 cm³ |
| [`stl/opi3b_case_top_half.stl`](stl/opi3b_case_top_half.stl) | **紧凑版**（半包，接口微探出） | 21.6 | 10.21 cm³ |
| [`stl/opi3b_case_top_full.stl`](stl/opi3b_case_top_full.stl) | **包裹版**（全包 + 2×3010 风扇孔） | 29.6 | 17.39 cm³ |
| [`stl/opi3b_case_top_half_noant.stl`](stl/opi3b_case_top_half_noant.stl) | 紧凑版 · **无天线架** | 21.6 | 9.45 cm³ |
| [`stl/opi3b_case_top_full_noant.stl`](stl/opi3b_case_top_full_noant.stl) | 包裹版 · **无天线架** | 29.6 | 16.63 cm³ |

外形 94 × 61（紧凑、无天线架版为完整 94×61；带天线架版后沿外凸到 68.4）。
STEP（解析曲面）见 [Releases](../../releases)。

| 紧凑版（半包） | 包裹版（全包） |
|---|---|
| ![](images/03-half-lid.png) | ![](images/04-full-lid.png) |
| ![](images/05-noant-half.png) | ![](images/06-noant-full.png) |

## 打印

| 项 | 建议 |
|---|---|
| 材料 | PETG 优先（PLA 可用） |
| 喷嘴 / 层高 | 0.4 / 0.2 |
| 壁数 | 5 圈（= 2.0 mm 壁厚） |
| 顶/底 | 4 层 |
| 填充 | 15–25% |
| 支撑 | **不需要** |
| 摆放 | 底壳正放；上盖倒扣（顶面贴床） |

## 五金

| 件 | 规格 | 数量 |
|---|---|---|
| 内六角**圆柱头**螺丝（DIN 912 / SHCS） | **M2.5 × 12** | 4 |
| （可选）3010 5 V 风扇 | 包裹版 8×φ3.2 孔，24×24 距 | 0–2 |

> 3B 定位孔 φ2.7，**M3 穿不过**。底壳是原版 φ6.0×3.1 圆柱沉窝，配 M2.5 杯头正合适（平头锥面会压在孔口棱上）。

## 重新生成

```bash
uv run --with cadquery python src/opi3b_case.py all     # 全部 5 件（STL + STEP）
uv run --with cadquery python src/opi3b_case.py half    # 只出紧凑版
uv run --with cadquery python src/opi3b_case.py noant   # 无天线架两件
```

源码结构：`src/opi3b_case.py` 顶部是**参数区**（外形 / 六角格栅 / 螺丝 / 接口位置 / 天线架开关），
下面 `build_bottom()` 与 `build_top(kind)` 是特征建模。`src/cavity_bottom.json` 是逆向提取的
底壳内腔轮廓（含支撑柱与贴墙圆角，用于生成内腔草图）。

### 接口参数（改这里 = 移动窗口）

```python
BAY    = [(4.45, 21.20, 72.20), (24.20, 38.95, 76.45), (41.95, 56.45, 76.45)]
         # +X 三梳齿槽：(y0, y1, 顶板槽内端 x)
WIN_Y  = [("TypeC", 12.94, 22.84, ...), ("HDMI", ...), ("Audio", ...)]   # −Y 三矮窗
SWITCH = (10.50, 16.20, SPLIT - 0.5, 15.20)      # −X 电源开关窗
TF     = (16.40, 29.35, 5.45, 10.50)             # −X TF 侧窗（与 4 Pro 的唯一结构差异）
WITH_ANTENNA = True                               # 天线抱持夹开关
```

## 逆向进 CAD 的几何（均为原版 STL 实测）

| 特征 | 值 |
|---|---|
| 外形 / 外立角 / 外缘圆角 | 94 × 61 / R3.327 / R1.0 |
| 分模面 / 底板 / 顶板 | z = 10.45（PCB 顶 +0.05）/ 2.0 / 2.0 |
| 内腔 | 90 × 57，R1.0 |
| 六角格栅 | 对边 3.0 / 晶格 3.5 / 筋 0.5 / 相位 (2.5, 1.75)（拟合残差 0.04 mm）/ 贴边 0.55 |
| 螺丝 | 沉窝 φ6.0×3.1 + 过孔 φ3.4（原版）；本设计自攻孔 φ2.1 |
| 支撑柱 / 盖柱 | OD5.0 / OD6.0 |
| 接口区三角斜撑 | (94, 10.45) – (94, 19.6) – (73, 19.6) |
| 梳齿槽顶板内端 | RJ45 72.20 / USB 76.45 / 2×USB 76.45 |
| 天线抱持夹 | 椭圆管（外 7.39 × 9.0）+ φ5.8 穿线孔，沿 X 贯通 |
| 窗口圆角 | R0.5；窗底直接开到底平面（无薄唇） |

## 验证

- 三件（含 4 款盖）均**水密、单壳体**；
- 体积对照原版：底壳 −2.9%、紧凑版 −3.1%、包裹版 −3.8%（省略了原版风扇凹腔）；
- 接口区梳齿槽、天线夹、三角斜撑、六角相位与原版逐截面一致；
- 板卡元件干涉检查：与官方 DXF 实测壳体口径 0 干涉（详见开发记录 §验证）。

## 许可与署名

- 本模型：**CC BY-NC-SA 4.0**（署名 + 相同协议共享 + 禁止商用）。
- 设计语言与尺寸基准：Ric「OrangePi 4 Pro Case」— <https://www.printables.com/model/1560609>（CC BY-NC-SA 4.0）。
- 板卡尺寸：OrangePi 官方 V2.1 DXF / 手册；装配验证使用 Rasul Ismailov 的板卡 3D 模型（CC BY-SA 4.0，未再分发）。
  详见 [NOTICE.md](NOTICE.md)。
