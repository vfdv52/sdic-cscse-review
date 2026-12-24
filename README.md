# cscse-review-playbook

留服（CSCSE）国外学历学位认证「专业领域复核」实战手册，Agent Skill 格式（Claude Code / Codex / Gemini CLI 均可加载）。

1. **专业版**：面向 UCL MSc Scientific and Data Intensive Computing（SDIC）毕业生，把认证结果从「科学与数据密集型计算」复核为「计算机科学与技术（科学与数据密集型计算）」。2026 年 12 月已有同专业成功案例。附 UCL 课描原文、清华与中科大 0812 硕士方案课表、国内课程对应表，以及一键生成复核材料的脚本。
2. **通用版**：面向其他学校和专业，在开源引擎 [cscse-review](https://github.com/ZephyrFZS/cscse-review) 之上补充本案例验证过的做法。

> 本项目为个人整理的经验分享，不是教育部留学服务中心官方材料，不保证复核结果。材料须由申请人本人核对、签名并提交。

## 安装

```text
git clone https://github.com/vfdv52/cscse-review-playbook ~/.claude/skills/cscse-review-playbook
git clone https://github.com/ZephyrFZS/cscse-review ~/.claude/skills/cscse-review   # 执行引擎
pip install pyyaml python-docx
```

然后对 Agent 说「帮我做留服专业复核」，或直接读 [SKILL.md](SKILL.md)。

## 专业版快速使用

```text
cp sdic/student.example.yaml ~/my-review/student.yaml   # 按成绩单填写
python sdic/scripts/build_sdic_case.py ~/my-review/student.yaml --check
```

详细步骤见 [sdic/README.md](sdic/README.md)。成绩单上有模块库以外的课时，脚本会停下并提示需要补的课描与国内对应。

## 目录

| 路径 | 内容 |
|---|---|
| SKILL.md | 入口：成功案例要点、两版共用规则 |
| general.md | 通用版流程 |
| sdic/ | 专业版：流程、模块库、对照方案库、生成脚本、原始资料 |
| reference/cityu-ec-upstream/ | 香港城市大学 MSc EC 复核成功案例（第三方，见下方许可） |

## 许可

1. 本仓库原创内容（SKILL.md、general.md、sdic/ 下的文档、YAML 与脚本）采用 [MIT](LICENSE)。
2. `reference/cityu-ec-upstream/` 来自 [YongzeYang/CSCSE-Certification-Review-CityU-EC-to-CS](https://github.com/YongzeYang/CSCSE-Certification-Review-CityU-EC-to-CS)，按原作者的 CC BY-NC 4.0 许可保留，仅限非商业使用。
3. `sdic/sources/` 中的培养方案 PDF、课程目录网页及其文本版权归清华大学、中国科学技术大学、中国科学院大学、University College London 及教育部留学服务中心所有，仅作复核申请的证据留档与核对用途，来源链接见各文件与 `sdic/domestic.yaml`、`sdic/sources/ucl/manifest.json`。
