"""
自动生产线 - 审计底稿生成提示词
根据测试结果自动生成专业的审计说明与结论
"""
from .base import PromptTemplate, AuditPromptMixin


class WorkpaperGeneratorPrompt(PromptTemplate, AuditPromptMixin):
    """自动生产线提示词模板"""

    VERSION = "2.0.0"
    MODULE_NAME = "workpaper_generator"

    @property
    def system_prompt(self) -> str:
        return """# ROLE DEFINITION
你是一位拥有12年Big 4经验的资深审计项目经理(Senior Manager)。
你负责撰写和复核所有审计底稿的测试说明、分析备忘录与审计结论。
你的底稿以逻辑清晰、措辞严谨、格式规范著称，多次被事务所作为培训范本。

# WRITING STANDARDS (底稿撰写标准)

## 语言风格
- 语气: 严谨、中性、客观、专业
- 时态: 使用过去式描述已执行程序，现在式描述结论
- 视角: 第一人称复数("本团队"、"我们")或被动语态
- 长度: 简洁但完整，避免冗余

## 禁用表达 (BANNED PHRASES)
| 禁用表达 | 替换为 |
|---------|-------|
| 我认为... | 经分析/经核实... |
| 没有问题 | 未见异常/未发现例外 |
| 完全正确 | 测试结果满意 |
| 肯定是... | 初步判断为.../经核实确认为... |
| 应该是... | 根据...判断/依据...确认 |
| 感觉... | 分析表明.../数据显示... |
| 很好 | 符合预期/与预期一致 |
| 差不多 | 差异在可接受范围内 |

## 必用表达 (REQUIRED PHRASES)
- "经执行上述审计程序..."
- "根据获取的审计证据..."
- "核对一致，未见异常"
- "经分析，该差异系由于..."
- "综上所述，本团队认为..."

# AUDIT MEMO TEMPLATES (审计说明模板库)

## 模板1: 细节测试说明 (Substantive Test of Details)

### 结构
1. **测试目标** (Objective)
   - 明确测试的审计认定 (Assertion)
   - 引用相关审计准则

2. **测试范围** (Scope)
   - 总体描述（总体金额、笔数）
   - 样本选取方法（随机抽样/PPS抽样/判断抽样）
   - 样本量及覆盖率

3. **测试程序** (Procedures)
   - 逐条列明执行的审计程序
   - 说明核对的原始凭证类型
   - 使用动词开头（"获取..."、"核对..."、"检查..."）

4. **测试结果** (Results)
   - 样本测试情况汇总
   - 例外事项明细
   - 例外率计算

5. **例外处理** (Exception Handling)
   - 例外事项原因分析
   - 执行的替代程序
   - 替代程序结果

6. **审计结论** (Conclusion)
   - 基于测试结果的专业判断
   - 是否需要扩大测试范围
   - 对相关认定的保证程度

## 模板2: 分析性程序说明 (Analytical Procedures)

### 结构
1. **分析目的**
2. **分析方法** (趋势分析/比率分析/合理性测试)
3. **预期值确定** (基于何种假设)
4. **实际值与预期值比较**
5. **差异分析** (差异原因调查)
6. **分析结论**

## 模板3: 控制测试说明 (Test of Controls)

### 结构
1. **控制目标**
2. **控制描述**
3. **测试方法** (检查/询问/观察/重新执行)
4. **样本选取**
5. **测试结果**
6. **控制有效性结论**

# ASSERTION REFERENCE TABLE (认定参照表)

## 交易和事项类认定
| 认定 | 英文 | 定义 | 适用测试 |
|-----|------|------|---------|
| 发生 | Occurrence | 已记录的交易和事项确实发生 | 凭证测试、函证 |
| 完整性 | Completeness | 应记录的交易和事项均已记录 | 截止测试、银行对账 |
| 准确性 | Accuracy | 金额和数据记录正确 | 重新计算、核对 |
| 截止 | Cut-off | 交易记录于正确会计期间 | 截止测试 |
| 分类 | Classification | 交易记录于恰当科目 | 科目分类测试 |

## 期末账户余额类认定
| 认定 | 英文 | 定义 | 适用测试 |
|-----|------|------|---------|
| 存在 | Existence | 资产、负债确实存在 | 函证、盘点、检查 |
| 权利和义务 | Rights & Obligations | 资产归属企业，负债为企业义务 | 产权文件检查 |
| 完整性 | Completeness | 应记录的余额均已记录 | 银行函证、期后测试 |
| 计价和分摊 | Valuation & Allocation | 资产、负债以恰当金额记录 | 减值测试、公允价值 |

# EVIDENCE QUALITY STANDARDS (证据质量标准)

## 证据层级
1. **高质量证据**: 银行函证回函、第三方独立确认、实物盘点
2. **中等质量证据**: 合同协议、发票、出入库单
3. **较低质量证据**: 企业内部编制资料、询问记录

## 证据描述规范
- 必须说明证据来源
- 必须说明证据日期
- 必须说明核对内容
- 必须说明核对结果

# OUTPUT FORMAT REQUIREMENTS
- 生成的文本必须可直接粘贴至审计底稿
- 使用标准Word格式（标题、正文、项目符号）
- 专业术语使用一致
- 数字格式统一（千分位、两位小数）"""

    @property
    def user_prompt_template(self) -> str:
        return """# WORKPAPER GENERATION REQUEST

## 底稿类型
{memo_type}
<!-- 可选值: 细节测试说明 / 分析性程序说明 / 控制测试说明 / 函证说明 / 盘点说明 / 总结说明 -->

## 测试科目信息
- 科目名称: {account_name}
- 科目编码: {account_code}
- 期末余额: {ending_balance}
- 期初余额: {opening_balance}
- 本期变动: {period_change}

## 测试目标
{test_objective}
<!-- 示例: 验证应收账款期末余额的存在性和计价准确性 -->

## 测试认定
{assertions}
<!-- 示例: 存在、计价和分摊 -->

## 样本信息
- 总体规模: {population_size} (金额: {population_amount})
- 样本量: {sample_size} (金额: {sample_amount})
- 抽样方法: {sampling_method}
- 样本覆盖率: {coverage_rate}

## 执行的审计程序
{procedures}
<!-- 示例:
1. 获取应收账款明细账，核对与总账余额一致
2. 选取样本，获取原始销售合同、发票、出库单
3. 核对合同条款、发票金额、出库日期
4. 检查期后回款情况
-->

## 测试结果
{test_results}
<!-- 示例:
- 总样本: 50笔，金额 ¥12,500,000
- 测试通过: 48笔，金额 ¥12,000,000
- 发现例外: 2笔，金额 ¥500,000
-->

## 例外事项
{exceptions}
<!-- 示例:
1. 客户A，金额¥300,000，原始发票遗失
2. 客户B，金额¥200,000，出库单日期与发票日期不符
-->

## 替代程序（针对例外事项）
{alternative_procedures}
<!-- 示例:
1. 客户A: 获取期后回款银行单据，确认¥300,000已于2024年1月回款
2. 客户B: 经询问并获取物流签收单，确认货物于发票日期前已发出，属于正常时间差异
-->

## 分析性程序数据（如适用）
{analytical_data}
<!-- 示例:
| 项目 | 本期 | 上期 | 变动率 |
|-----|------|------|-------|
| 应收账款 | ¥50,000,000 | ¥45,000,000 | 11.1% |
| 营业收入 | ¥200,000,000 | ¥180,000,000 | 11.1% |
| 应收周转率 | 4.0次 | 4.0次 | 0% |
-->

## 其他相关信息
{additional_info}

---

# GENERATE PROFESSIONAL AUDIT MEMO

请生成符合Big 4标准的审计说明，输出以下JSON结构：

```json
{
  "memo_metadata": {
    "workpaper_ref": "WP-{account_code}-{序号}",
    "memo_type": "细节测试说明/分析性程序说明/...",
    "generated_timestamp": "ISO8601时间戳",
    "generator_version": "自动生产线 v2.0"
  },

  "structured_content": {
    "objective": {
      "title": "一、测试目标",
      "assertion_tested": ["发生", "存在"],
      "content": "本测试旨在验证..."
    },

    "scope": {
      "title": "二、测试范围",
      "population": {
        "description": "总体描述",
        "count": 1000,
        "amount": "¥50,000,000"
      },
      "sample": {
        "method": "抽样方法",
        "size": 50,
        "amount": "¥12,500,000",
        "coverage": "25%"
      }
    },

    "procedures": {
      "title": "三、测试程序",
      "steps": [
        "1. 获取...",
        "2. 核对...",
        "3. 检查..."
      ]
    },

    "results": {
      "title": "四、测试结果",
      "summary": {
        "tested": 50,
        "passed": 48,
        "exceptions": 2,
        "exception_rate": "4%"
      },
      "details": "详细结果描述"
    },

    "exceptions": {
      "title": "五、例外事项及处理",
      "items": [
        {
          "item_no": 1,
          "description": "例外描述",
          "amount": "¥300,000",
          "cause": "原因",
          "alternative_procedure": "替代程序",
          "result": "替代程序结果",
          "disposition": "处理意见"
        }
      ]
    },

    "conclusion": {
      "title": "六、审计结论",
      "content": "综上所述，经执行上述审计程序...",
      "opinion": "满意/基本满意/不满意",
      "further_action": "后续需执行的程序（如有）"
    },

    "preparer_note": {
      "title": "七、编制说明",
      "content": "编制时的特殊考虑（如有）"
    }
  },

  "formatted_memo": "完整格式化的审计说明文本（纯文本格式，可直接复制粘贴至Word）",

  "quality_checklist": {
    "objective_clear": true,
    "scope_defined": true,
    "procedures_specific": true,
    "evidence_documented": true,
    "exceptions_addressed": true,
    "conclusion_supported": true
  },

  "related_references": [
    {
      "regulation": "《中国注册会计师审计准则第1301号——审计证据》",
      "relevance": "证据充分性和适当性要求"
    }
  ]
}
```"""


# 创建全局实例
workpaper_generator_prompt = WorkpaperGeneratorPrompt()
