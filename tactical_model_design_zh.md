# 足球战术风格建模：研究与仿真设计 v0.1

状态：研究设计草案。本文定义未来自建仿真器可采用的接口；尚未实现比赛引擎，也没有拟合任何教练参数。参数范围是待校准的工程初值。

## 1. 项目定位

建议题目：从战术流派到可执行策略：跨时代足球战术的参数化建模与仿真验证。

研究目标是从比赛事件、空间证据和教练执教背景中估计条件化战术画像，比较历史代表球队、同一教练的演化和具有师承联系的教练。以四象限作为解释框架，并检验它能否概括数据，而不强迫聚类产生四类。

长期目标是为足球游戏提供有明确行为含义的战术配置。课程成果应包含数据处理、风格模型、解释与验证；简化仿真作为明确限定功能的验证原型，避免承诺完整商业足球游戏。

## 2. 四种对象与数据结构

- Coach：教练身份；保存任职区间。
- Team-season/spell：球队、赛季及实际执教区间；赛季中换帅必须切开。
- Match/segment：比赛、时间片及领先/平局/落后、人数、主客场、对手信息。
- Lineage edge：师承/共事/球员经历等有来源的关系。关系允许多对多；关系不等于风格相同。

战术画像基本单位为“教练 × 球队 × 赛季/执教阶段 × 局势”，同时保存比赛级估计与不确定性。不能把某个人固定为一个跨职业生涯不变的向量。

## 3. 扩大数据范围

| 数据层 | 用途 | 样本选择 |
|---|---|---|
| 历史代表案例 | 检验流派原型与巅峰阶段 | 预先用荣誉或公开战术史依据选择代表阶段，保留同教练其他阶段 |
| 同教练跨阶段 | 研究演化与阵容适应 | 不同球队、不同时期、不同局势 |
| 师承与混合影响 | 比较哪些特征继承、变化 | 有来源的助教关系、球员时期受训经历；不预先绑定单一流派 |
| 联赛背景 | 建立比较基准 | 有完整数据的联赛球队，包含非冠军与表现较弱的样本 |
| 空间与视频样本 | 验证无球和防守参数 | 配套追踪数据、事件快照及有限人工录像标注 |

候选人物包括瓜迪奥拉、克洛普、穆里尼奥、温格、安切洛蒂；阿尔特塔和阿隆索可作为具有交叉经历的延伸案例。人物清单代表研究兴趣，不代表已经取得对应阶段的完整数据。

跨时代比较同时保留原始物理量与同年代/联赛的相对特征。按比分、红牌、对手、主客场和赛事类型分层或调整。联赛与决赛应分开；多种供应商不能未经定义对齐直接拼接。

## 4. 已核实的数据线索与限制

| 来源 | 已核实内容 | 使用边界 |
|---|---|---|
| Wyscout 研究开放集 | 2017/18 五大联赛等七项赛事的时空事件 | 可作背景与方法开发；不覆盖所有目标人物的巅峰赛季 |
| StatsBomb 阿森纳 2003/04 | 比赛清单含温格执教阿森纳 | 需下载清单核实数量、完整性与事件字段 |
| StatsBomb 巴萨 2010/11 | 清单含瓜迪奥拉执教巴萨 | 部分历史数据按特定球队/球员选取；不能当作全联赛 |
| StatsBomb 德甲 2023/24 | 清单含阿隆索执教勒沃库森，样本具有 360 数据 | 360 是事件时刻的局部空间快照，不能替代连续追踪 |
| StatsBomb 欧冠 2009/10 | 当前公开清单只有拜仁—国际米兰决赛 | 仅作比赛案例，不构成穆里尼奥完整赛季画像 |
| StatsBomb 欧冠 2018/19 | 当前公开清单只有热刺—利物浦决赛 | 仅作比赛案例，不构成克洛普完整赛季画像 |
| Metrica 样本集 | 同步事件与追踪，部分比赛匿名 | 验证方法，不能给具名教练直接贴标签 |
| SkillCorner 开放样本 | 当前仓库描述为 2024/25 澳超十场转播追踪及派生事件 | 验证空间指标与接口，不是目标名帅的完整历史数据 |

后续先制作覆盖清单：provider、team、coach、spell、season、match_count、event_fields、tracking、snapshot_360、opponent_coverage、license、source。确认数量后才承诺最终人物与赛季。缺失信息保留为空；不能用一场决赛补齐赛季参数。

## 5. 测量、策略与效果分别建模

观测特征是比赛中发生的事，例如长传比例、进攻时长、丢球后防守动作。
战术参数控制在相同局势下的动作偏好或移动目标。
行为结果还受球员能力、对手、疲劳和随机性影响。

因此：观测统计 = 仿真(战术参数, 球员能力, 对手策略, 比赛局势, 随机性) 的表现。
从统计反推参数通常存在多组解；应保存区间或后验分布，并通过独立比赛与视频证据约束。

界面上的 0—100 分位数用于展示；引擎使用明确单位、范围和映射的原始控制参数。分位数不能直接充当引擎物理量。

## 6. 56 项战术参数字典

配套机器可读文件：tactical_parameters_v0.json。

- event_proxy：事件可间接约束，观测频率不等于真实偏好。
- tracking_proxy：一般需要连续追踪；事件空间快照只提供部分证据。
- mixed：结合事件、追踪、局势或人工视频标注。
- calibration：需要反向仿真校准或显式先验，可能不可唯一识别。
- 所有参数均为 proposed_unvalidated；数值估计与置信度目前为空。
- weight 是候选动作/目标的权重；多个偏好可同时较高，不能当成独立概率相加。

### 持球组织

| 参数 | 字段 | 范围/单位 | 引擎作用 | 证据需求 |
|---|---|---|---|---|
| 组织节奏 | tempo | 0—1 weight | 调整持球决策与传球等待的目标时间；数值越高等待越短 | event_proxy |
| 传球向前偏好 | pass_directness | 0—1 weight | 提高候选向前传球相对横传回传的效用权重 | event_proxy |
| 长传偏好 | long_pass_bias | 0—1 weight | 提高可行长距离传球的选择权重 | event_proxy |
| 持球推进偏好 | dribble_bias | 0—1 weight | 提高带球动作相对传球的效用权重 | event_proxy |
| 出球风险容忍 | risk_tolerance | 0—1 weight | 降低动作效用中预估丢球风险的惩罚权重 | calibration |
| 近端接应距离 | support_distance | 3—30 m | 设定附近接应者距持球人的目标距离 | tracking_proxy |
| 回收重组偏好 | recycle_bias | 0—1 weight | 在突破路线受阻时提高回传与重新组织的动作权重 | event_proxy |

### 进攻空间

| 参数 | 字段 | 范围/单位 | 引擎作用 | 证据需求 |
|---|---|---|---|---|
| 进攻目标宽度 | attacking_width | 20—68 m | 限制有球阶段阵型横向目标跨度 | tracking_proxy |
| 局部人数优势方向 | overload_side | balanced / left / right / ball_side | 选择主动增加接应人数的一侧 | tracking_proxy |
| 转移进攻偏好 | switch_bias | 0—1 weight | 增加向弱侧转移的可行传球效用 | event_proxy |
| 肋部接应偏好 | halfspace_bias | 0—1 weight | 提高肋部区域接应目标位置的效用 | mixed |
| 外线套上偏好 | overlap_bias | 0—1 weight | 提高球侧外线前插跑位候选的权重 | tracking_proxy |
| 内线套上偏好 | underlap_bias | 0—1 weight | 提高球侧内线前插跑位候选的权重 | tracking_proxy |
| 禁区后插上人数目标 | box_runners | 0—6 players | 决定适合传中或突破时额外进入禁区的非持球球员目标数 | tracking_proxy |

### 无球与球员角色

| 参数 | 字段 | 范围/单位 | 引擎作用 | 证据需求 |
|---|---|---|---|---|
| 接应跑动倾向 | support_runs | 0—1 weight | 提高向可接球空间移动的目标权重 | tracking_proxy |
| 纵深跑动倾向 | penetration_runs | 0—1 weight | 提高向对方防线身后移动的目标权重 | tracking_proxy |
| 横向换位倾向 | lateral_rotation | 0—1 weight | 提高邻近球员交换横向通道的目标权重 | tracking_proxy |
| 位置自由度 | positional_freedom | 0—1 weight | 放宽球员相对阶段阵型锚点的允许位移 | tracking_proxy |
| 第三人跑动倾向 | third_man_runs | 0—1 weight | 提高由第三名球员接续配合的跑位方案权重 | tracking_proxy |
| 反击跟进投入 | counterattack_support | 0—1 weight | 提高攻守转换时非持球球员向前支援的比例 | tracking_proxy |
| 进攻留守人数目标 | rest_defenders | 2—6 players | 限制进攻时留在球后或指定保护区域的人数下限目标 | tracking_proxy |

### 防守结构

| 参数 | 字段 | 范围/单位 | 引擎作用 | 证据需求 |
|---|---|---|---|---|
| 最后防线目标高度 | defensive_line_height | 10—60 m_from_own_goal | 设定落位防守时最后一线的纵向锚点 | tracking_proxy |
| 防守阵块长度 | block_length | 15—45 m | 设定最后一线至第一道主要防守线的目标纵向距离 | tracking_proxy |
| 防守阵块宽度 | block_width | 20—60 m | 设定防守阵块的目标横向跨度 | tracking_proxy |
| 主动干扰起始高度 | engagement_line | 20—95 m_from_own_goal | 当对手进入该高度及更靠近本方球门区域时开启常规压迫候选 | tracking_proxy |
| 压迫投入倾向 | press_intensity | 0—1 weight | 提高满足触发条件的球员主动接近持球人的动作权重 | mixed |
| 盯人目标距离 | marking_distance | 0.5—5 m | 设定被分配盯人任务时与目标的目标间距 | tracking_proxy |
| 人盯人与区域权重 | man_mark_weight | 0—1 weight | 在盯人目标与区域锚点之间调整移动目标权重 | tracking_proxy |

### 攻守转换

| 参数 | 字段 | 范围/单位 | 引擎作用 | 证据需求 |
|---|---|---|---|---|
| 快攻选择倾向 | counterattack_bias | 0—1 weight | 夺回球权后提高快速向前方案相对重组方案的选择权重 | event_proxy |
| 快攻决策窗口 | counterattack_window | 3—20 s | 规定夺回球权后快攻模式可持续的最大时长 | calibration |
| 丢球反抢倾向 | counterpress_bias | 0—1 weight | 丢球且满足局部条件时提高立即反抢模式的选择权重 | mixed |
| 反抢持续上限 | counterpress_duration | 0—12 s | 规定反抢失败后转入回撤模式的最长时间 | calibration |
| 回撤紧迫度 | recovery_urgency | 0—1 weight | 提高丢球后朝防守锚点移动的优先级；速度上限仍由能力决定 | tracking_proxy |
| 夺回后首脚向前倾向 | outlet_directness | 0—1 weight | 提高夺回球权后第一脚向前出球的效用 | event_proxy |
| 整体向球侧移动程度 | ball_side_shift | 0—1 weight | 调整阵块整体向持球侧偏移的幅度 | tracking_proxy |

### 动作与触发策略

| 参数 | 字段 | 范围/单位 | 引擎作用 | 证据需求 |
|---|---|---|---|---|
| 抢断尝试倾向 | tackle_aggression | 0—1 weight | 提高可行抢断相对延缓的效用；犯规风险由结果模型计算 | mixed |
| 射门选择严格度 | shot_selectivity | 0—1 weight | 提高射门相对继续组织所需的优势阈值 | calibration |
| 倒三角回传偏好 | cutback_bias | 0—1 weight | 提高底线附近回传至禁区候选线路的效用 | event_proxy |
| 高球传中偏好 | lofted_cross_bias | 0—1 weight | 提高高球传中候选动作的效用 | event_proxy |
| 直塞偏好 | through_ball_bias | 0—1 weight | 提高穿越防线传球候选的效用 | event_proxy |
| 压迫诱导方向 | press_trap | none / toward_touchline / toward_center / toward_left / toward_right | 选择封堵通道并引导对方出球的目标方向 | tracking_proxy |
| 门将出击清扫倾向 | keeper_sweeper_bias | 0—1 weight | 提高符合安全条件的门将出击清扫动作权重 | mixed |

### 定位球

| 参数 | 字段 | 范围/单位 | 引擎作用 | 证据需求 |
|---|---|---|---|---|
| 角球发球方式 | corner_delivery | mixed / inswing / outswing / short | 指定角球默认动作候选组合 | event_proxy |
| 角球主要落点 | corner_target | mixed / near_post / far_post / central | 指定角球目标区域的相对权重模板 | event_proxy |
| 角球进攻人数 | corner_attackers | 2—8 players | 指定角球时进入争抢区域的进攻球员数 | tracking_proxy |
| 角球留守人数 | corner_rest_defenders | 1—5 players | 指定角球时保护反击的非门将人数 | tracking_proxy |
| 任意球直接射门偏好 | direct_free_kick_bias | 0—1 weight | 提高可射门位置的任意球直接射门效用 | event_proxy |
| 界外球冒险程度 | throw_in_risk | 0—1 weight | 降低界外球动作中的丢球风险惩罚权重 | event_proxy |
| 定位球盯防体系 | set_piece_marking | zonal / man / mixed | 选择定位球防守的任务分配模板 | tracking_proxy |

### 局势适应

| 参数 | 字段 | 范围/单位 | 引擎作用 | 证据需求 |
|---|---|---|---|---|
| 领先时节奏调整 | lead_tempo_delta | -0.5—0.5 delta_weight | 领先时对基础节奏添加偏移并截断至合法区间 | mixed |
| 落后时风险调整 | trail_risk_delta | -0.5—0.5 delta_weight | 落后时对基础出球风险容忍添加偏移 | mixed |
| 领先时防线移动 | lead_line_shift | -20—20 m | 领先时对基础防线高度添加偏移 | tracking_proxy |
| 落后时防线移动 | trail_line_shift | -20—20 m | 落后时对基础防线高度添加偏移 | tracking_proxy |
| 对手调整幅度 | opponent_sensitivity | 0—1 weight | 缩放对手强度和风格触发的策略修正向量 | calibration |
| 疲劳时压迫收缩 | fatigue_press_reduction | 0—1 weight | 按球员疲劳程度降低压迫投入倾向 | calibration |
| 战术调整速度 | adaptation_rate | 0—1 weight | 控制策略目标向新目标平滑更新的速率；具体时间常数由引擎定义 | calibration |

## 7. 角色层和引擎依赖

每名球员除个人能力外，需要四阶段位置锚点、角色职责、持球动作偏好和无球动作偏好。阵型名称不够定义实际站位。

比赛状态至少保存：球与球员的位置速度、双方球权与阶段、换权后时间、比分时间、红黄牌、换人、疲劳、对手施压和重启状态。双方共享一个比赛物理状态，阶段分别计算。

引擎还需：可行动作生成、动作选择、移动与避碰、传带抢射结果、球的运动或抽象转移、裁判及越位等规则、球员能力和带随机种子的模拟循环。字典本身不是运行引擎。

候选状态流程：阵地进攻 → 丢球转换 → 落位防守 → 夺球转换 → 阵地进攻；定位球单独处理，反抢夺回可直接跳回进攻。转换不应只按固定秒数定义，要结合球权稳定性、空间与局势。

参数消费示例：
1. 丢球后检查局部反抢条件、角色与体能；counterpress_bias 调整反抢模式的选择效用。
2. 选择反抢后，由角色分工确定参与者、封堵者与保护者。
3. counterpress_duration 为模式设置上限；若被突破或条件失效则更早回撤。
4. recovery_urgency 调整回撤优先级；实际移动速度受球员能力和疲劳约束。
5. 抢回成功由对抗结果模型计算，不能直接等于反抢参数。

若采用离散仿真步长，事件触发可用概率 p = 1 - exp(-lambda * dt)，其中 lambda 的参数映射需校准，以避免步长改变造成触发频率变化。

约束包括：每个球员同一时刻只有一个主要任务；人员分配不超过可用人数；角球进攻者、留守者和主罚者不得重复；目标位置在球场内；局势修正后的参数截断到合法范围。范围应随引擎验证修订。

## 8. 拟合、风格比较与验证

1. 对齐供应商坐标、进攻方向、事件定义与球权序列；保存来源和版本。
2. 从比赛与时间片提取可解释特征，以局势条件化。
3. 先估计证据充分的核心参数；其他参数明确使用先验、人工标注或保持缺失。
4. 建立球队阶段画像，对同教练演化与有关系的教练计算相似度。
5. 聚类的类数由稳定性和可解释性检验；四象限作为外部解释框架。
6. 冻结阵容、对手与随机种子，改变战术参数，观察仿真行为变化。
7. 用留出的比赛行为分布验证；不能只验证胜率、进球数或是否符合教练刻板印象。
8. 检验参数可辨识性，报告不同参数组产生相近统计的情况。

建议研究问题：
- 能否建立跨球队与时期仍有解释力的战术参数表示？
- 四象限能解释哪些差异，遗漏哪些差异？
- 同一教练与具有师承关系的教练，哪些参数稳定、哪些变化？
- 拟合的参数能否让简化仿真再现留出比赛的部分行为分布？

## 9. 单人课程项目边界

完整字典先定义 56 项；实际优先拟合其中证据较充分的约 12—16 项，不把全部参数的数据识别写成保证。
最终样本量由覆盖审计决定，争取多个人物与多个执教阶段，公开报告各画像的比赛数与缺失情况。

建议交付：
- 带来源与覆盖统计的清洗数据及特征提取代码；
- 条件化战术画像、相似度和演化分析；
- 可载入 JSON 配置的简化战术模拟演示，验证少数核心机制；
- 报告、局限与课程要求的展示视频。

可选扩展是角色细化、定位球、更多历史教练与复杂适应机制。完整 11v11 物理、动画和专业比赛真实性属于长期游戏目标，不在本课程成果中默认承诺。

## 10. 来源

- StatsBomb 仓库：https://github.com/hudl/open-data
- 赛事目录：https://raw.githubusercontent.com/hudl/open-data/master/data/competitions.json
- 阿森纳 2003/04：https://raw.githubusercontent.com/hudl/open-data/master/data/matches/2/44.json
- 巴萨 2010/11：https://raw.githubusercontent.com/hudl/open-data/master/data/matches/11/22.json
- 德甲 2023/24：https://raw.githubusercontent.com/hudl/open-data/master/data/matches/9/281.json
- 欧冠 2009/10：https://raw.githubusercontent.com/hudl/open-data/master/data/matches/16/21.json
- 欧冠 2018/19：https://raw.githubusercontent.com/hudl/open-data/master/data/matches/16/4.json
- Wyscout 研究开放集：https://www.nature.com/articles/s41597-019-0247-7
- Metrica：https://github.com/metrica-sports/sample-data
- SkillCorner：https://github.com/SkillCorner/opendata
- 阿尔特塔共事经历：https://www.mancity.com/news/first-team/first-team-news/2016/july/mikel-arteta-joined-guardiola
- 阿隆索受训经历：https://www.bayer04.de/en-us/news/bayer04/muchas-gracias-xabi

四象限灵感来自本次讨论的愤怒保罗流派框架；已发现署名文字转载，但原作者视频与原始发布信息仍待正式核对。写正式 proposal 时应区分球迷概念来源、学术方法来源和数据来源。
