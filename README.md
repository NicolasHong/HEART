# HEART · Hydrogen Economy Assessment & Resource Tool

[中文](#中文) · [English](#english) · [相关论文 / Publications](#publications)

## 中文

HEART（氢能经济评估与资源工具）是一个用于氢能经济研究与供应链规划的 Python 工具。项目源于 Xiaodong Hong 在新加坡国立大学（NUS）开展的博士后研究，最初面向东盟（ASEAN）的氢能路线图研究。工具涵盖氢需求预测、制氢和储运路径的成本与排放评估，以及多时期氢供应链优化。

这个版本写于生成式 AI 编程工具普及之前。代码由研究者手工编写，技术选型和开发方式反映了当时的研究工作流。

回国工作后，Xiaodong Hong 与合作者开展了中国氢能经济的后续研究，关注风电、光伏和电网供电条件下的制氢成本与碳排放，以及氢气运输对区域供应的影响。相关分析和绘图笔记本位于 `paper_fig/H2_China/`。

### 仓库结构

| 路径 | 内容 |
| --- | --- |
| [`bin/HEART.py`](bin/HEART.py) | 原始 Tkinter 桌面工具入口 |
| [`core/`](core/) | 氢需求、制氢、储运、优化接口和绘图模块 |
| [`paper_fig/H2_transport/`](paper_fig/H2_transport/) | 氢储运路径的分析和论文绘图笔记本 |
| [`paper_fig/H2_economy/`](paper_fig/H2_economy/) | 新加坡氢能经济案例的分析和绘图笔记本 |
| [`paper_fig/H2_China/`](paper_fig/H2_China/) | 中国后续研究的资源、制氢成本与碳排放分析和地图绘制 |

可先用 Jupyter 浏览各专题的笔记本。[`environment.yml`](environment.yml) 和 [`requirements.txt`](requirements.txt) 记录了原开发环境的部分依赖。运行原桌面工具还需要本地数据模板、应用资源和登录配置，供应链优化另需 GAMS 与相应求解器。部分笔记本依赖独立的输入表格、原始数据或中间结果，复现时需按所选笔记本准备输入。

引用 HEART 时，请引用下方第一篇工具论文。使用具体案例或研究结论时，也请引用对应的论文或章节。

### 版权与许可

[`LICENSE.md`](LICENSE.md) 载明 National University of Singapore、ExxonMobil 和 Singapore Energy Center 保留所有权利。目前仓库尚未授予开源许可。第三方数据和图表适用各自的使用条款。

## English

HEART (Hydrogen Economy Assessment & Resource Tool) is a Python research tool for hydrogen economy assessment and supply chain planning. It grew out of Xiaodong Hong's postdoctoral research at the National University of Singapore (NUS) and was originally developed for hydrogen roadmap studies in ASEAN. It covers hydrogen demand projections, cost and emissions assessment for production, storage and transport pathways, and multi-period hydrogen supply chain optimization.

The researchers wrote this version by hand before generative AI coding tools became widely used. Its technology choices and development practices reflect the research workflow of that period.

After returning to China, Xiaodong Hong and collaborators carried out a follow-on study of China's hydrogen economy. It examined hydrogen production costs and carbon emissions under wind, solar and grid electricity supply, as well as the effect of hydrogen transport on regional supply. Related analysis and plotting notebooks are in `paper_fig/H2_China/`.

### Repository layout

| Path | Contents |
| --- | --- |
| [`bin/HEART.py`](bin/HEART.py) | Entry point for the original Tkinter desktop application |
| [`core/`](core/) | Demand, production, storage and transport, optimization interfaces, and plotting modules |
| [`paper_fig/H2_transport/`](paper_fig/H2_transport/) | Analysis and publication notebooks for hydrogen storage and transport pathways |
| [`paper_fig/H2_economy/`](paper_fig/H2_economy/) | Analysis and plotting notebooks for the Singapore hydrogen economy case studies |
| [`paper_fig/H2_China/`](paper_fig/H2_China/) | Resource, production cost, and carbon emissions analyses and maps for the follow-on study in China |

Use Jupyter to browse the notebooks. [`environment.yml`](environment.yml) and [`requirements.txt`](requirements.txt) record part of the original development environment. The desktop application also requires local data templates, application assets, and login configuration. Supply chain optimization requires GAMS and a solver. Some notebooks use separate input spreadsheets, raw data, or intermediate results. Check the inputs for the notebook you want to reproduce.

Please cite the first paper below when referencing HEART. Cite the corresponding paper or chapter when using a specific case study or research result.

### Copyright and licensing

[`LICENSE.md`](LICENSE.md) states that the National University of Singapore, ExxonMobil, and Singapore Energy Center reserve all rights. The repository currently has no open-source license. Third-party data and figures are subject to their respective terms.

## Publications

### 新加坡国立大学博士后期间 / NUS postdoctoral research

1. Hong et al. (2022). [Hydrogen Economy Assessment & Resource Tool (HEART): A python-based tool for ASEAN H₂ roadmap study](https://doi.org/10.1016/j.ijhydene.2022.05.036). *International Journal of Hydrogen Energy*, 47(52), 21897–21907.
2. Hong et al. (2023). [Decarbonizing Singapore via local production of H₂ from natural gas](https://doi.org/10.1016/j.ijhydene.2022.12.069). *International Journal of Hydrogen Energy*, 48(24), 8743–8755.
3. Hong et al. (2021). [Techno-enviro-economic analyses of hydrogen supply chains with an ASEAN case study](https://doi.org/10.1016/j.ijhydene.2021.07.138). *International Journal of Hydrogen Energy*, 46(65), 32914–32928.

### 回国后的后续研究 / Follow-on research in China

4. Hong, Liao, Yang, Wang, and Yang (2023). [Techno-enviro-economic analysis of H₂ economy in China from H₂ production to utilization](https://doi.org/10.1016/B978-0-443-15274-0.50471-6). *Computer Aided Chemical Engineering*, 52, 2959–2964. Chapter in *33rd European Symposium on Computer Aided Process Engineering*.
