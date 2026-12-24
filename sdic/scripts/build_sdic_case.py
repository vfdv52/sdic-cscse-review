#!/usr/bin/env python3
"""UCL MSc SDIC → 计算机科学与技术（科学与数据密集型计算）：由 student.yaml 生成 cscse-review 的 case.yaml、复核理由.txt、提交说明.txt。

用法：
  python build_sdic_case.py student.yaml            # 生成 case.yaml + 两个 txt
  python build_sdic_case.py student.yaml --check    # 另外跑 cscse-review 的 check_consistency

依赖：PyYAML；cscse-review 引擎（默认 ~/.claude/skills/cscse-review，可用环境变量 CSCSE_REVIEW_DIR 覆盖）。
正式 Word 仍由 cscse-review 的 build_review_docx.py 生成，命令见脚本最后的输出。
"""
import os, re, sys, subprocess, datetime
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent.parent          # sdic/
ENGINE = Path(os.environ.get("CSCSE_REVIEW_DIR", Path.home() / ".claude/skills/cscse-review"))
sys.path.insert(0, str(ENGINE / "scripts"))
import case_validate as cv  # noqa: E402

WB = "https://web.archive.org/web/"
CAT = "https://www.ucl.ac.uk/module-catalogue/modules/"
TARGET = "计算机科学与技术（科学与数据密集型计算）"
CN_DIGITS = "〇一二三四五六七八九"


def die(msg):
    print("ERROR:", msg, file=sys.stderr)
    sys.exit(2)


def cn_num(n):  # 1..31 → 一..三十一
    if n < 10:
        return CN_DIGITS[n]
    t, o = divmod(n, 10)
    return ("" if t == 1 else CN_DIGITS[t]) + "十" + ("" if o == 0 else CN_DIGITS[o])


def cn_date(iso):
    d = datetime.date.fromisoformat(iso)
    return "".join(CN_DIGITS[int(c)] for c in str(d.year)) + "年" + cn_num(d.month) + "月" + cn_num(d.day) + "日"


def zh_date(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.year}年{d.month}月{d.day}日"


def en_date(iso):
    d = datetime.date.fromisoformat(iso)
    suf = "th" if 11 <= d.day <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(d.day % 10, "th")
    return f"{d.day}{suf} {d.strftime('%B')} {d.year}"


def join(xs, last="和"):
    xs = list(xs)
    sp = " " if xs[-1][:1].isascii() and xs[-1][:1].isalpha() else ""  # 和 Python
    return xs[0] if len(xs) == 1 else "、".join(xs[:-1]) + last + sp + xs[-1]


def main():
    if len(sys.argv) < 2:
        die(__doc__)
    st = yaml.safe_load(Path(sys.argv[1]).read_text(encoding="utf-8"))
    lib = yaml.safe_load((HERE / "modules.yaml").read_text(encoding="utf-8"))
    dom = yaml.safe_load((HERE / "domestic.yaml").read_text(encoding="utf-8"))
    thu, ustc = dom["D_THU"], dom["D_USTC"]
    today = datetime.date.today().isoformat()
    session = st.get("academic_session", "2025/26")

    mods = []
    for code in st["modules"]:
        m = lib.get(code)
        if not m:
            die(f"{code} 不在 modules.yaml。先按 2025/26 课描补一条（kind/excerpt/desc/stmt/area/thu/ustc/overlap），再运行")
        if not m.get("verified"):
            die(f"{code} 课描未核（verified: false）。候选国内课：{m.get('candidates')}。先取 2025/26 课描原文，补 excerpt/desc/stmt/thu/ustc/overlap，并把对应国内课加入 domestic.yaml")
        mods.append(dict(m, code=code))
    taught = [m for m in mods if m["kind"] == "taught"]
    essay = next((m for m in mods if m["kind"] == "essay"), None)
    project = next((m for m in mods if m["kind"] == "project"), None)
    if not project:
        die("模块列表缺 PHAS0077（学位论文）")
    for m in taught:
        for col, d in (("thu", thu), ("ustc", ustc)):
            if m[col] != "—" and m[col] not in d["courses"]:
                die(f"{m['code']} 的 {col} 对应「{m[col]}」不在 domestic.yaml 的课表里")
    used = {}
    for m in taught:
        for col in ("thu", "ustc"):
            if m[col] != "—":
                if (col, m[col]) in used:
                    die(f"国内课「{m[col]}」同时对应 {used[(col, m[col])]} 和 {m['code']}：同一门国内课只用一次，改一格为 —")
                used[(col, m[col])] = m["code"]
    all_mapped = all(m["thu"] != "—" and m["ustc"] != "—" for m in taught)
    total = sum(m["credits"] for m in mods)
    taught_cr = sum(m["credits"] for m in taught)

    # ---------- evidence ----------
    ev = [
        dict(id="E01", type="certificate", source=st.get("cert_path", "留服认证书.pdf"), status="verified",
             issued_on=st["cert_date"], locator="认证书：编号、出具日期、专业领域",
             excerpt=f"伦敦大学学院；理学硕士；专业领域：科学与数据密集型计算；认证书编号 {st['cert_no']}；{cn_date(st['cert_date'])}"),
        dict(id="E02", type="transcript", source=st.get("transcript_path", "成绩单.pdf"), status="verified",
             locator="Award Information / Module Information", awarded_on=st["awarded_on"],
             excerpt=f"Qualification Awarded: Master of Science in Scientific and Data Intensive Computing; Date of Award: {en_date(st['awarded_on'])}; Total credits gained: {total:g}"),
        dict(id="E_CAT", type="catalogue", source="https://yz.chsi.com.cn/kyzx/jybzc/202209/20220913/2293267493.html",
             status="verified", locator="《研究生教育学科专业目录（2022年）》工学门类 0812",
             excerpt="0812 计算机科学与技术（可授工学、理学学位）", year_or_version="2022"),
        dict(id="P1", type="review_policy",
             source="https://zwfw.cscse.edu.cn/zwfw/lxfwzxwsfwdt2020/xlxwrz32/409891/rzbf/2026042823373762003/index.html",
             status="verified", locator="《国（境）外学历学位认证办法》第四十四条",
             excerpt="申请人对认证结果有异议的，可以自认证结果出具之日起 12 个月内向留服中心申请复核。复核仅能申请 1 次。", audience="internal"),
        dict(id="E_PROG", type="handbook", status="verified",
             source="https://www.ucl.ac.uk/study/prospective-students/graduate/courses/scientific-and-data-intensive-computing-msc",
             locator="About this course / Course structure", role="programme",
             excerpt="This MSc course offers an in-depth and rigorous training in computational and data intensive science ... Students will gain expertise in key areas such as high-performance computing, data analytics, and advanced numerical simulations ... The course is made up of modules to the value of 180 credits. Optional core modules cover topics in Advanced Programming, Model Building and Optimisation, Machine Learning and Data Statistics.",
             year_or_version="现行项目页（2027 入学）"),
    ]
    if st.get("thesis_path"):
        ev.append(dict(id="E_THESIS", type="user_upload", status="verified", source=st["thesis_path"], locator="封面与摘要", audience="internal",
                       excerpt=f"{st['thesis_title']}; Individual Research Project; Department of Physics and Astronomy; {st.get('thesis_month', '')}".rstrip("; ")))
    if essay and st.get("essay_path"):
        ev.append(dict(id="E_ESSAY", type="user_upload", status="verified", source=st["essay_path"], locator="封面", audience="internal",
                       excerpt=f"Research Essay: {st['essay_title']}; {st.get('essay_meta', '')}".rstrip("; ")))
    for m in mods:
        live = CAT + m["slug"]
        ev.append(dict(id="U_" + m["code"], type="handbook", source=(WB + m["wb"] + "/" + live) if m.get("wb") else live,
                       status="verified", role="course_content", course_code=m["code"], academic_session=session,
                       year_or_version=session, applicability=m["session_note"],
                       locator=f"UCL Module Catalogue · {m['en']} ({m['code']}) · Description", excerpt=m["excerpt"]))
    used_thu = [m["thu"] for m in taught if m["thu"] != "—"]
    used_ustc = [m["ustc"] for m in taught if m["ustc"] != "—"]
    ev.append(dict(id="D_THU", type="domestic_plan", school=thu["school"], status="verified", access="original",
                   source=thu["url"], local_copy="02_过程资料/" + thu["local_copy"], year_or_version=thu["year_or_version"],
                   applicability=thu["applicability"], student_scope="domestic_students", student_scope_locator=thu["student_scope_locator"],
                   locator=thu["locator"], role="programme",
                   excerpt=thu["plan_excerpt"] + "；".join(thu["courses"][k]["excerpt"] for k in used_thu),
                   domestic_course_titles={k: {kk: thu["courses"][k][kk] for kk in ("code", "excerpt", "locator")} for k in used_thu}))
    ev.append(dict(id="D_USTC", type="domestic_plan", school=ustc["school"], status="verified", access="original",
                   source=ustc["url"], local_copy="02_过程资料/" + ustc["local_copy"], year_or_version=ustc["year_or_version"],
                   applicability=ustc["applicability"], student_scope="domestic_students", student_scope_locator=ustc["student_scope_locator"],
                   locator=ustc["locator"], role="programme",
                   excerpt=ustc["plan_excerpt"] + ustc["credit_header"] + "；" + "；".join(ustc["courses"][k]["excerpt"] for k in used_ustc),
                   domestic_course_titles={k: dict(code=ustc["courses"][k]["code"], excerpt=ustc["courses"][k]["excerpt"],
                                                   locator=ustc["courses"][k]["locator"], credits=ustc["courses"][k]["credits"],
                                                   credit_header=ustc["credit_header"]) for k in used_ustc}))

    # ---------- courses & mappings ----------
    courses, mappings = [], []
    for m in mods:
        c = dict(code=m["code"], title_en=m["en"], title_zh=m["zh"], credits=m["credits"], academic_session=session)
        row = dict(code=m["code"], title_en=m["en"], title_zh=m["zh"], mode="国外修读", academic_session=session,
                   desc=m["desc"], evidence_ids=["E02", "U_" + m["code"]])
        if m["kind"] != "taught":
            c["record_kind"] = "dissertation"
            row.update(record_kind="dissertation", strength="无", domestic_0="—", domestic_1="—")
        else:
            row.update(strength="中", domestic_0=m["thu"], domestic_1=m["ustc"], domestic_evidence_ids={}, column_reviews={})
            for i, (d, evid) in enumerate([(m["thu"], "D_THU"), (m["ustc"], "D_USTC")]):
                if d != "—":
                    row["evidence_ids"].append(evid)
                    row["domestic_evidence_ids"][str(i)] = [evid]
                    row["column_reviews"][str(i)] = dict(kind="course", strength="中", basis="official_title", overlap=m["overlap"])
        courses.append(c)
        mappings.append(row)

    # ---------- text ----------
    cs_mods = [m["zh"] for m in taught if m["dept"] == "COMP"]
    areas = [m["area"] for m in taught]
    research_bits = []
    credit_bits = [f"授课课程 {taught_cr:g} 学分"]
    if essay:
        credit_bits.append(f"研究综述 {essay['credits']:g} 学分")
        research_bits.append(f"研究综述（{st['essay_title']}，{essay['credits']:g} 学分）" if st.get("essay_title") else f"研究综述（{essay['credits']:g} 学分）")
    credit_bits.append(f"个人研究项目 {project['credits']:g} 学分")
    research_bits.append(f"个人研究项目学位论文（{st['thesis_title']}，{project['credits']:g} 学分），含程序实现、论文与答辩")
    res_form = "文献综述和学位论文" if essay else "学位论文"
    coverage = "所修全部授课课程在两校方案中均能找到相近课程" if all_mapped else "所修主要授课课程在两校方案中能找到相近课程"

    goal = [
        ["开设单位", f"伦敦大学学院物理与天文系（数学与物理科学学院）；{len(taught)} 门授课课程中 {len(cs_mods)} 门由该校计算机科学系开设", thu["unit"], ustc["unit"]],
        ["培养目标", "提供计算科学与数据密集型科学的系统训练，使学生掌握高性能计算、数据分析与高级数值模拟能力，能够运用数值方法和数据密集型方法解决复杂科学与工程问题", thu["goal"], ustc["goal"]],
        ["专业方向", "核心课程覆盖高级程序设计、模型构建与优化、机器学习、数据统计", thu["directions"], ustc["directions"]],
        ["学分与学制", f"全日制一年；共 {total:g} UCL 学分（{total / 2:g} ECTS），其中" + "、".join(credit_bits), thu["credits"], ustc["credits"]],
        ["核心课程领域", "、".join(areas), "、".join(used_thu), "、".join(used_ustc)],
        ["实践与研究环节", "；".join(research_bits), thu["research"], ustc["research"]],
    ]
    goal_summary = ("对比可见，三方案均以系统掌握计算机科学与技术的基础理论和专门知识、具备科学研究与独立技术工作能力为培养目标；"
                    "原校核心课程集中在最优化、机器学习与深度学习、并行与高性能计算、软件工程等领域，与清华大学、中国科学技术大学计算机科学与技术学科的课程设置和研究方向（计算机系统结构、计算机软件与理论、计算机应用技术）相近；"
                    f"原校研究环节同样以{res_form}为主。主要差异在于原校为一年制授课型硕士，开设单位为物理与天文系，并更强调面向科学问题的计算应用。"
                    f"总体而言，本人{coverage}，核心课程领域与两校计算机科学与技术学科硕士培养方案相近程度较高，研究环节的形式亦相近。")

    award_sp = re.sub(r"(\d+)年(\d+)月", r"\1 年 \2 月", st["award_month"])
    para2_research = "研究环节方面，本人"
    if essay and st.get("essay_title"):
        para2_research += f"完成了研究综述《{st['essay_title']}》，并完成学位论文《{st['thesis_title']}》"
    else:
        para2_research += f"完成了学位论文《{st['thesis_title']}》"
    para2_research += (f"：{st['thesis_summary']}。" if st.get("thesis_summary") else "。")
    statement = f"""一、项目学科归属
本人于 {session} 学年在英国伦敦大学学院（University College London）全日制攻读 MSc Scientific and Data Intensive Computing 硕士项目，{award_sp}获理学硕士学位，留服中心认证专业领域为“科学与数据密集型计算”。该项目以计算科学与数据密集型计算为培养重点，旨在使学生掌握高性能计算、数据分析与数值模拟等计算机技术，并运用数值方法和数据密集型方法解决复杂的科学与工程问题，其核心内容属于计算机科学与技术学科范畴。

二、学习经历与主要内容
本人共修得 {total:g} UCL 学分，其中授课课程 {taught_cr:g} 学分{"；" + join(cs_mods) + "由该校计算机科学系开设" if cs_mods else ""}。所修课程包括{join([m["stmt"] for m in taught], "以及")}。{para2_research}

三、与国内培养方案的对照
对照{thu["school"]}{thu["statement_programme"]}，本人所修的{join([m["zh"] for m in taught if m["thu"] != "—"])}，与该方案中的{join(used_thu)}等课程在课程领域上相近。对照{ustc["school"]}{ustc["plan_title"]}，上述课程与{"、".join(used_ustc)}等课程相近。两校方案的培养目标和研究方向与本人所修项目在最优化、机器学习、并行与高性能计算、软件工程等核心领域相近程度较高，研究环节同样以{res_form}为主。
恳请留服中心结合上述学习经历，为本人的认证结果补充专业领域“计算机科学与技术”，并将专业名称调整为“{TARGET}”。

此致
敬礼！
"""
    pairs = [f"{m['area']}（{'、'.join(x for x in (m['thu'], m['ustc']) if x != '—')}）" for m in taught if (m["thu"], m["ustc"]) != ("—", "—")]
    cs_note = "，核心授课课程主要由该校计算机科学系开设" if len(cs_mods) * 2 > len(taught) else ""
    review_reason = (
        f"本人于{st['award_month']}获得英国伦敦大学学院（University College London）理学硕士学位（MSc Scientific and Data Intensive Computing），于{zh_date(st['cert_date'])}完成教育部留学服务中心学历认证，认证专业领域为科学与数据密集型计算，认证编号为{st['cert_no']}。\n\n"
        f"目前，本人拟{st.get('purpose_short', st['purpose'])}，需明确专业领域/专业名称表述。现有认证证书中专业领域表述为「科学与数据密集型计算」，未对应《研究生教育学科专业目录》中的一级学科名称，可能影响相关手续办理。为此，特申请贵中心复核，申请补充专业领域为「计算机科学与技术」，并申请将专业名称调整为「{TARGET}」。\n\n"
        f"该项目由伦敦大学学院物理与天文系开设，属硕士层次{cs_note}。本人对比了该项目课程与清华大学、中国科学技术大学计算机科学与技术学科硕士培养方案（详见附件），有据可比的实际学习内容包括{join(pairs)}，"
        f"{'所修全部授课课程在两校方案中均有相近课程' if all_mapped else '主要授课课程在两校方案中有相近课程'}；学位论文为{st['thesis_topic']}。恳请贵中心予以复核，衷心感谢！")

    root = Path(st.get("output_root", "./复核材料")).expanduser()
    case = {
        "schema_version": "3", "degree_level": "硕士", "delivery_status": "待确认",
        "catalogue_source": "《研究生教育学科专业目录（2022年）》（学位〔2022〕15号），研招网转载 https://yz.chsi.com.cn/kyzx/jybzc/202209/20220913/2293267493.html",
        "catalogue_year": "2022", "catalogue_evidence_id": "E_CAT", "confirmations": {},
        "applicant": {"name_zh": st["name_zh"], "name_en": st["name_en"], "cert_no": str(st["cert_no"]), "cert_date": st["cert_date"],
                      "original_major": "科学与数据密集型计算", "sign_date": st["sign_date"], "award_evidence_id": "E02", "awarded_on": st["awarded_on"]},
        "request": {"discipline": "计算机科学与技术", "foreign_major_zh_literal": "科学与数据密集型计算", "discipline_code": "0812",
                    "degree_type": "学硕", "target_major": TARGET, "purpose": st["purpose"], "cross_faculty": False},
        "foreign": {"school_zh": "伦敦大学学院", "school_en": "University College London", "program": "MSc Scientific and Data Intensive Computing",
                    "school_unit": "Department of Physics and Astronomy", "credit_unit": "UCL"},
        "domestic": [
            {"name": thu["school"], "level": "硕士", "plan_title": thu["plan_title"], "url": thu["url"], "version": thu["version"], "statement_programme": thu["statement_programme"]},
            {"name": ustc["school"], "level": "硕士", "plan_title": ustc["plan_title"], "url": ustc["url"], "version": ustc["version"], "statement_programme": ustc["statement_programme"]},
        ],
        "evidence": ev, "allowed_codes": [m["code"] for m in mods], "courses": courses, "mappings": mappings,
        "goal_comparison": goal, "goal_summary": goal_summary, "personal_statement": statement, "review_reason": review_reason,
        "credit_sum": float(total), "credit_required": 180.0,
        "eligibility": {"certificate_id": "E01", "policy_id": "P1", "previous_review": bool(st.get("previous_review")),
                        "history_source": "用户自述是否申请过复核", "checked_on": today},
        "attachments": [],
        "delivery_manifest": [
            {"role": "review_reason", "name": "复核理由", "path": "01_提交材料/复核理由.txt", "required": True, "phase": "post"},
            {"role": "statement", "name": "个人陈述申请及相关证明材料", "path": "01_提交材料/个人陈述申请及相关证明材料.docx", "required": True, "phase": "post"},
            {"role": "submit_guide", "name": "提交说明", "path": "01_提交材料/提交说明.txt", "required": True, "phase": "post"},
        ],
        "output_dirs": {"submit": "复核材料/01_提交材料", "work": "复核材料/02_过程资料"},
        "missing": [
            "国内两校公开资料仅有课表、无课程简介，课程对应均为课名型（basis=official_title）",
            "清华先进计算全英文项目课程简介面向留学生项目，按规则不作覆盖证据（sources/thu_ac/ 仅内部参考）",
            "中科大课程目录接口需校内认证（401），未取得课程简介",
        ],
    }
    if total != 180:
        print(f"WARNING: 学分合计 {total:g} ≠ 180，检查模块列表", file=sys.stderr)

    if st.get("confirm_a_reply"):
        a = {"confirmed": True, "summary": f"目标：{TARGET}，0812，学硕，用途{st['purpose']}", "at": today,
             "request_ref": "本会话：提出目标名称确认", "reply_ref": "本会话：用户回复目标名称", "user_reply": st["confirm_a_reply"]}
        case["confirmations"]["target"] = a
        a["fingerprint"] = cv.compute_target_fingerprint(case)
    if st.get("confirm_a_reply") and st.get("confirm_b_reply"):
        case["delivery_status"] = "已完成"
        b = {"confirmed": True, "at": today, "request_ref": "本会话：确认点 B 方案与风险摘要", "reply_ref": "本会话：用户回复",
             "summary": f"清华+中科大，{len(taught)} 门授课课程课名型对应，结语措辞为相近程度较高，风险摘要已告知", "user_reply": st["confirm_b_reply"]}
        case["confirmations"]["package_risk"] = b
        b["fingerprint"] = cv.compute_package_fingerprint(case)
    else:
        case["confirmations"]["package_risk"] = {"confirmed": False, "at": "", "summary": "", "fingerprint": "", "user_reply": "", "request_ref": "", "reply_ref": ""}

    (root / "01_提交材料").mkdir(parents=True, exist_ok=True)
    (root / "02_过程资料").mkdir(parents=True, exist_ok=True)
    case_path = root / "02_过程资料/case.yaml"
    case_path.write_text(yaml.safe_dump(case, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8")
    (root / "01_提交材料/复核理由.txt").write_text(review_reason + "\n", encoding="utf-8")
    guide = (HERE / "templates/提交说明.txt").read_text(encoding="utf-8").replace("{cert_no}", str(st["cert_no"]))
    (root / "01_提交材料/提交说明.txt").write_text(guide, encoding="utf-8")
    print("wrote", case_path)
    print(f"复核理由 {len(review_reason.replace(chr(10), ''))} 字；授课 {len(taught)} 门，学分合计 {total:g}")

    py = sys.executable
    if "--check" in sys.argv:
        stage = "final" if case["delivery_status"] == "已完成" else "prepare"
        subprocess.run([py, str(ENGINE / "scripts/check_consistency.py"), str(case_path), "--stage", stage])
    print("\n下一步：")
    print(f"  {py} {ENGINE}/scripts/check_consistency.py {case_path} --stage final")
    print(f"  {py} {ENGINE}/scripts/build_review_docx.py {case_path} --mode final -o {root}/01_提交材料/个人陈述申请及相关证明材料.docx")
    print(f"  {py} {ENGINE}/scripts/check_consistency.py {case_path} --stage package")


if __name__ == "__main__":
    main()
