# SDIC 留服认证复核

本仓库是一份留服（教育部留学服务中心）国外学历学位认证「专业领域复核」的实务指南，以 Agent Skill 形式提供，可在 Claude Code、Codex、Gemini CLI 等客户端中加载使用。内容整理自一次通过的复核：UCL MSc Scientific and Data Intensive Computing（SDIC）的认证结果，由「科学与数据密集型计算」复核为「计算机科学与技术（科学与数据密集型计算）」。

> 本仓库为个人经验整理，并非留服中心官方材料，不对复核结果作任何保证。申请材料须由申请人本人核对、签名并提交。

## 两个版本

| 版本 | 适用对象 | 内容 |
|---|---|---|
| **SDIC 专业版** | UCL MSc Scientific and Data Intensive Computing 毕业生 | 已核实的 UCL 课程描述原文；清华大学、中国科学技术大学 0812 硕士培养方案课表及课程对应表；复核理由、个人陈述与提交说明的生成脚本。填写一份申请人信息，即可生成整套材料 |
| **通用版** | 其他院校、其他专业的申请人 | 基于开源工具 [cscse-review](https://github.com/ZephyrFZS/cscse-review) 的流程，补充本次复核中验证有效的做法：对照学校的选取、课程对应口径、措辞尺度与材料结构 |

Agent 会根据申请人的就读项目自动选择版本，无需手动指定。

## 快速开始

### 1. 安装

```text
git clone https://github.com/vfdv52/sdic-cscse-review ~/.claude/skills/sdic-cscse-review
git clone https://github.com/ZephyrFZS/cscse-review ~/.claude/skills/cscse-review
pip install pyyaml python-docx
```

第二行安装的 cscse-review 是材料校验与 Word 生成所依赖的引擎。使用 Codex 或 Gemini CLI 时，将两个目录放到对应客户端的 skills 目录下即可。

### 2. 一键开始

安装完成后，在 Agent 中输入：

```text
帮我做留服专业复核
```

Agent 将依次确认学位层次与认证信息、复核目标、原校课程描述与国内对照方案，并在两个确认点征得申请人同意后生成正式材料。

### 3. SDIC 专业版的脚本用法

也可以不经对话，直接运行脚本：

```text
cp sdic/student.example.yaml ~/my-review/student.yaml   # 按成绩单填写
python sdic/scripts/build_sdic_case.py ~/my-review/student.yaml --check
```

脚本生成 case.yaml、复核理由.txt 与提交说明.txt，并给出生成 Word 与验收的后续命令。成绩单中含有模块库尚未收录的课程时，脚本会中止，并提示需要补充的课程描述与国内对应课程。详见 [sdic/README.md](sdic/README.md)。

## 本次复核的经验要点

1. 国内方案只有课表、没有课程简介时，按课程名称对应即可，配合原校课程描述原文足以支撑复核。
2. 选两所 985 高校同层次、同一级学科的学术学位培养方案作为对照即可。
3. 原校的专业相似证明不是必需材料。
4. 结语采用「相近程度较高」一类表述即可，不必过于保守，也不宜使用「完全一致」等绝对化措辞。
5. 本次从提交到出具新认证书约 3 天。

## 目录

| 路径 | 内容 |
|---|---|
| [SKILL.md](SKILL.md) | Skill 入口：版本选择、成功案例要点、共用规则 |
| [general.md](general.md) | 通用版流程 |
| [sdic/](sdic/) | SDIC 专业版：流程说明、模块库、对照方案库、生成脚本、原始资料 |
| [reference/cityu-ec-upstream/](reference/cityu-ec-upstream/) | 香港城市大学 MSc EC 复核成功案例（第三方资料） |

## 许可

1. 本仓库原创内容（SKILL.md、general.md、sdic/ 下的文档、YAML 与脚本）采用 [MIT](LICENSE) 许可。
2. `reference/cityu-ec-upstream/` 来自 [YongzeYang/CSCSE-Certification-Review-CityU-EC-to-CS](https://github.com/YongzeYang/CSCSE-Certification-Review-CityU-EC-to-CS)，沿用原作者的 CC BY-NC 4.0 许可，仅限非商业使用。
3. `sdic/sources/` 中的培养方案、课程目录页面及其文本，版权归清华大学、中国科学技术大学、中国科学院大学、University College London 及教育部留学服务中心所有，仅用于复核申请的证据留档与核对。来源链接见 `sdic/domestic.yaml` 与 `sdic/sources/ucl/manifest.json`。
