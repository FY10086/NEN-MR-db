开发过程请遵循：
    第一性原理
    奥卡姆剃刀原则

目标：
    参考/home/charles/MR/visualization/cellxgene项目（2GB内存服务器架设百万单细胞图谱展示）和scMR_streaming_MVP_技术设计文档v3.md，用于为约 **20 万细胞** 的单细胞数据提供低内存、近即时响应的可视化与 MR 证据联动展示能力。展示页面为纯英文。



环境管理：
    默认python环境为conda activate spatial



必须遵守：
    先做 MVP，再做扩展（模块化，可拓展）；不要先设计全量方案。
    每次迭代只引入一个主要变化点。


变更前后检查：
    功能变更后同步更新 README.md 与 TEST.md。
    推进一个阶段后，同步更新 README 中的“当前进度 / 当前里程碑”。
    提交前至少执行：CLI --help 检查 + workflow dry-run 回归。

提交规则：
    commit 信息必须写清楚“为什么做”，不要只写“改了什么”。
    commit message 必须包含完整背景，至少覆盖以下四点：
        1. Why：为什么要改，当前问题/目标是什么。
        2. What changed：具体改了哪些模块、页面、接口、脚本或测试。
        3. Scope/Impact：这次改动影响的范围、入口或用户路径是什么。
        4. Validation/Notes：提交前做了哪些验证；如果有未执行测试或环境限制，也要明确写出。
    禁止使用只有一句话的模糊 commit 信息，例如“update”、“fix bug”、“调整样式”。
    每次提交只聚焦一个主题。
    不回退或覆盖未明确授权的改动；遇到异常先确认。


当前项目的核心对象不是通用单细胞 atlas，而是 **MR 命中基因的单细胞证据视图**。目标是让用户能够：
- 检索一个基因
- 查看其 MR 证据摘要
- 查看其在单细胞 UMAP 中的表达分布
- 查看其在 cell type / state / comparison 维度上的表达与差异证据




应包含：
我希望用户进入首页可以看到：
    - 项目介绍
    - 肿瘤数据集选择框：home/charles/MR/MR_analysis/results，这里除外前缀带filter。其它文件中命名包含‘C3’的命名为“finngen-cancertype”，剩下的是“GWAScatalog-{提取"eQTL_" 后，到"_cancer"为结尾，"Mix_cancer"替换为"Pan-cancer"}”。
    - MR方法筛选（ALL或5种方法多选）
        ALL
        /home/charles/MR/MR_analysis/results/eQTL_GCST004746_Lung_cancer.csv结果中method列的5中方法作为选项
        
    - 显著性（单选）

        p< {0-1的范围}
        fdr< {0-1的范围}
        否

    当用户选择完成上述选择后，首先进行显著性选择：
    如果进行显著性选择：则使用home/charles/MR/MR_analysis/results下非filter结果按照列名pval/fdr进行过滤；若不选择，则直接以非filter结果作为result1
    基于result1按照列名method进行方法筛选；若选择ALL，则直接输出result1

    最后进入界面，基于result进行可视化展示表格及可视化eqtl结果（森林图等）可供下载。

    表格中每个gene设置超链接，对应该基因在单细胞数据中的分布情况。
    单细胞数据来源：/home/charles/MR/MR-scdata/four_organ_atlas/human/reanno/04reanno_r2_counts_only_v3.h5ad
    
    以organ进行癌种选择（对应器官），ALL则展示全体对象；如果MR的癌种对应单细胞结果不存在，则输出：暂时缺少该癌种单细胞数据，敬请期待。
    
    单细胞可视化选择可以参考项目cellxgene。

    单细胞展示界面应该有选定基因的featureplot和densityplot，我希望这个界面拥有一个大画布作为展示框，默认两列（左右两张图，最多四张图（2*2））；下方是选项框：包括第一类为obs信息，包括organ，condition_group, celltype；第二类为输出选项框save（pdf，png）用于输出图片下载。
