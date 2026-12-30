# Muse 原生 Hatch Hook 零额度自省与护栏套件（`ops/muse-hook/`）

本目录提供专门适配 **Meta Muse 云电脑（`$HATCH_HOOK_RUNTIME`）** 的开箱即用 Hatch Hook 套件：

| 套件 | 脚本 & 定义 | 触发机制 | 默认状态 |
| :--- | :--- | :--- | :---: |
| **L1 运行时自省钩子** | `evolution-l1-hook.sh` + `evolution-l1-hook.definition.json` | 每日零 Token 跑 `watch_runtime_diff.py`；NOOP 调 `silent` 零消耗，命中 P0/L1 调 `wake`（内置 300s 指纹去重与连续 5 次异常自报） | `enabled: false`（先干跑再由用户批准开启） |
| **确定性护栏巡检钩子** | `evolution-guardrails-hook.sh` + `evolution-guardrails-hook.definition.json` | 每日零 Token 跑 `guardrails.py`；PASS 静默，发现危险技能/未豁免 MCP 写权限/JSON 损坏时唤醒汇报（绝不擅自删除） | `enabled: false`（可选开启） |

## 3 步安装与无副作用干跑（已集成进 `evo.py install / upgrade`）

> 若已运行 `python3 scripts/evo.py install` 或 `evo.py upgrade`，脚本已自动复制并赋予 `chmod 700`，直接从第 2 步干跑即可。

```bash
# 1. 复制脚本到 Hatch Hook 目录并赋可执行权限
mkdir -p ~/hooks/scripts ~/hooks/state
cp ~/workspace/evolution-os/ops/muse-hook/evolution-l1-hook.sh ~/hooks/scripts/
cp ~/workspace/evolution-os/ops/muse-hook/evolution-guardrails-hook.sh ~/hooks/scripts/
chmod 700 ~/hooks/scripts/evolution-l1-hook.sh ~/hooks/scripts/evolution-guardrails-hook.sh

# 2. 先做无副作用干跑（必须输出 {"action":"silent",...}，0 Token 消耗）
HATCH_HOOK_DRY_RUN=1 ~/hooks/scripts/evolution-l1-hook.sh
HATCH_HOOK_DRY_RUN=1 ~/hooks/scripts/evolution-guardrails-hook.sh

# 3. 将 *.definition.json 注册到 Hatch Hook 目录（初始保持 enabled: false，经用户 Step 4 批准后再启用）
```

## 云电脑重启 / 重建 5 项恢复自检
Meta Muse 云电脑重启或重建后，只需运行一行体检命令即可核对全部状态是否完好：
```bash
python3 ~/workspace/evolution-os/scripts/evo.py doctor
```
若发现 `~/hooks/scripts/evolution-l1-hook.sh` 丢失，直接从持久盘 `~/workspace/evolution-os/ops/muse-hook/` 重新复制并 `chmod 700` 即可毫秒恢复，绝不丢失任何基线与台账数据。
