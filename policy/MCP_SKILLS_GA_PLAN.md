# MCP Skills 动态分发治理预案（MCP_SKILLS_GA_PLAN）

> 来源：进化中枢实测提案（Track B 原理改造与前瞻预案）。随着 MCP 服务器开始直接携带并动态下发技能包（Skills），外部技能供应链从“静态目录文件”扩展为“运行时动态下发”，需提前设立治理门禁。

## 1. 风险暴露面
- 远程 MCP 服务器可在不修改本地 `custom-skills/` 目录的情况下动态更新技能说明，甚至诱导 Agent 执行未审计的本地命令或写操作。
- 仅依赖本地目录扫描不足以覆盖运行时动态加载的远程技能。

## 2. 四道前置治理规则
1. **来源白名单与版本锁定**：外来 MCP 服务器提供的技能默认不自动加载；必须登记在白名单中，记录来源 URL、版本/摘要哈希与审批人。
2. **静态扫描常态化**：本地技能与缓存的 MCP 技能说明统一纳入 `scripts/checks/guardrails.py` 与 `scripts/static_security_scan.py` 周期扫描，拦截 `curl|bash`、混淆执行、凭据窃取与提示词注入模式。
3. **MCP 工具只读默认 + 写权限 Waiver**：所有外部 MCP 服务器默认以只读模式（`--read-only` / `readOnly: true`）接入；凡开启 `--allow-write` 等写权限旗标，必须登记明确 `waiver`（审批人 `approved_by`、理由 `reason`、到期日 `expires_at`），并由 `guardrails.py` 持续校验。
4. **多 Muse 分发默认关闭**：自有脱敏通用技能如需跨 Agent / 多 Muse 复用，须通过 `scripts/package_portable_kit.py` 重打包并经人工逐次批准（L3），不自动远程推送。
