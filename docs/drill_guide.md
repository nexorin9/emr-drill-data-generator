# 病历演练数据生成器 - 演练使用指南

## 场景一：质控规则测试

### 目标
验证质控规则引擎能否正确检测各类病历缺陷

### 操作步骤
1. 生成一批含预设缺陷的演练病历
2. 将演练病历导入质控系统
3. 对比演练病历的预设缺陷与质控系统检测结果
4. 记录漏检和误检，优化规则配置

### 推荐配置
```bash
python src/main.py -c 50 -p intensive --report
```

---

## 场景二：新员工培训

### 目标
让新入职医生/护士熟悉病历书写规范

### 操作步骤
1. 生成若干演练病历（含轻度缺陷）
2. 让学员找出病历中的缺陷
3. 对照整改建议讨论正确写法
4. 生成完全合规的参考病历作为范文

### 推荐配置
```bash
python src/main.py -c 10 -p light --report
```

---

## 场景三：等级评审/飞检演练

### 目标
在正式检查前进行自查演练

### 操作步骤
1. 按评审标准配置缺陷类型权重
2. 生成大量演练病历（覆盖各科室）
3. 组织相关人员限时查找缺陷
4. 统计各科室发现率和整改完成率

### 推荐配置
```bash
python src/main.py -c 30 -p intensive --report
```

---

## 演练预设对比

| 预设 | 缺陷数 | 适用场景 | 严重程度 |
|------|--------|----------|----------|
| Light | 1-3 | 新员工入门 | 轻度 60% |
| Standard | 3-6 | 常规培训 | 中等 50% |
| Intensive | 6-10 | 考核/演练 | 严重 40% |

---

## 自定义演练配置

编辑 `data/drill_config.json` 创建自定义演练配置：

```json
{
  "preset_name": "自定义演练",
  "defect_count_range": [2, 5],
  "severity_weights": {
    "critical": 0.3,
    "major": 0.5,
    "minor": 0.2
  },
  "type_weights": {
    "MISSING_SIGNATURE": 0.2,
    "DATE_INCONSISTENCY": 0.3,
    "TIME_SEQUENCE_ERROR": 0.2,
    "DELAYED_RECORDING": 0.15,
    "MISSING_FIELD": 0.15
  },
  "field_defect_probability": 0.5
}
```