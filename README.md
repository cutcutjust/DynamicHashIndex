# 动态散列索引 (Extendible Hashing)

Python实现的可扩充散列索引，用于数据库管理系统课程实验。

## 项目概述

本项目实现了可扩充散列（Extendible Hashing）索引结构，这是一种动态散列技术，能够通过桶的分裂和合并适应数据库大小的变化，在保持高效查询性能的同时维持良好的空间利用率。

### 核心特性

- ✅ **动态扩展机制**：通过全局深度和局部深度控制桶地址表的动态扩展
- ✅ **按需分配桶**：初始使用较少的桶，随数据插入动态创建新桶
- ✅ **高效查询**：通过散列函数和位运算快速定位，查询时间复杂度 O(1)
- ✅ **桶分裂与合并**：桶满时自动分裂，删除后可合并，保持空间利用率
- ✅ **可视化展示**：使用Graphviz生成索引结构图，直观展示算法过程

## 项目结构

```
DynamicHashIndex/
│
├── src/                          # 源代码目录
│   ├── __init__.py
│   ├── bucket.py                 # 桶类定义
│   ├── hash_index.py             # 可扩充散列索引主类
│   ├── hash_function.py          # 散列函数模块
│   └── visualizer.py             # Graphviz可视化模块
│
├── data/                         # 数据目录
│   ├── small_data.csv            # 小数据量测试数据（30条）
│   └── large_data.csv            # 大数据量测试数据（10,000条）
│
├── test/                         # 测试目录
│   ├── __init__.py
│   ├── test_basic.py             # 基础功能测试
│   ├── test_performance.py       # 性能测试
│   └── test_visualization.py     # 可视化测试
│
├── output/                       # 输出目录
│   ├── images/                   # 结构图输出
│   └── logs/                     # 日志文件
│
├── main.py                       # 主程序入口
├── requirements.txt              # 依赖包
└── README.md                     # 项目说明（本文件）
```

## 安装说明

### 1. 创建虚拟环境（使用Conda）

```bash
# 创建虚拟环境
conda create -n dhi python=3.8

# 激活虚拟环境
conda activate dhi
```

### 2. 环境要求

- Python 3.8 或更高版本
- Graphviz 系统工具（用于生成结构图）

### 3. 安装Graphviz

**Windows:**

1. 从 [Graphviz官网](https://graphviz.org/download/) 下载安装包
2. 安装后将 `bin` 目录添加到系统环境变量 PATH

**macOS:**

```bash
brew install graphviz
```

**Linux (Ubuntu/Debian):**

```bash
sudo apt-get update
sudo apt-get install graphviz
```

### 4. 安装Python依赖

```bash
conda install requirements.txt
```

## 使用说明

### 运行主程序

```bash
python main.py
```

主程序提供以下演示模式：

1. **Account表数据演示**：使用课堂讲义中的示例数据，桶容量为2
2. **小数据集演示**：使用30条测试数据，桶容量为3
3. **大数据集性能测试**：使用10,000条数据，桶容量为16
4. **交互模式**：手动输入键值对，实时查看索引结构变化
5. **全部演示**：依次执行上述所有演示

### 运行测试

**基础功能测试：**

```bash
python -m pytest test/test_basic.py -v
```

**性能测试：**

```bash
python -m pytest test/test_performance.py -v -s
```

**可视化测试：**

```bash
python -m pytest test/test_visualization.py -v -s
```

**所有测试：**

```bash
python -m pytest test/ -v -s
```

## 核心算法说明

### 1. 查找算法

```
时间复杂度：O(1) 平均情况

1. 计算 hash_value = hash(key)
2. 提取前 global_depth 位作为 prefix
3. 通过 directory[prefix] 定位桶
4. 在桶中线性搜索 key
```

### 2. 插入算法

```
时间复杂度：O(1) 无分裂；O(n) 分裂时（n为桶容量）

1. 定位目标桶
2. 如果桶未满，直接插入
3. 如果桶已满：
   a. 检查是否需要扩展目录（local_depth == global_depth）
   b. 创建新桶，增加局部深度
   c. 重新分配原桶记录
   d. 更新目录指针
   e. 递归插入新记录
```

### 3. 删除算法

```
时间复杂度：O(1) 无合并；O(n) 合并时

1. 定位目标桶并删除记录
2. 检查是否可以合并：
   a. 找到伙伴桶（buddy bucket）
   b. 如果两桶记录总数 ≤ 桶容量，则合并
   c. 减小局部深度
3. 检查是否可以缩减目录
```

## 性能分析

### 时间代价

- **查询**：O(1) - 一次散列计算 + 一次桶访问
- **插入**：O(1) 平均情况，O(n) 分裂时
- **删除**：O(1) 平均情况，O(n) 合并时

### 空间代价

- **目录空间**：2^(global_depth) × 指针大小
- **桶空间**：桶数量 × (桶容量 × 记录大小)
- **空间利用率**：实际记录数 / (桶数量 × 桶容量)

### I/O代价

- **查询**：1次I/O（读取目标桶）
- **插入**：1-2次I/O（读桶 + 可能的分裂写入）
- **删除**：1-2次I/O（读桶 + 可能的合并写入）

## 可视化示例

程序会在 `output/images/` 目录下生成以下内容：

1. **索引结构图**：显示目录、桶、记录的完整结构
2. **操作序列图**：展示每一步操作后的结构变化
3. **GIF动画**：将操作序列合成动画，直观展示动态过程
4. **性能图表**：插入/查询时间、空间利用率、目录增长曲线

## 代码示例

### 基本使用

```python
from src.hash_index import ExtendibleHash

# 创建索引（桶容量为3）
hash_index = ExtendibleHash(bucket_size=3)

# 插入记录
hash_index.insert('key1', 'value1')
hash_index.insert('key2', 'value2')

# 查询记录
result = hash_index.search('key1')  # 返回 'value1'

# 删除记录
hash_index.delete('key1')

# 获取统计信息
stats = hash_index.get_statistics()
print(f"全局深度: {stats['global_depth']}")
print(f"桶数量: {stats['num_buckets']}")
print(f"记录总数: {stats['total_records']}")
print(f"空间利用率: {stats['space_utilization']:.2%}")
```

### 可视化

```python
from src.visualizer import Visualizer

visualizer = Visualizer(output_dir="output/images")

# 生成结构图
visualizer.draw_structure(
    hash_index, 
    filename="my_structure",
    title="Current Hash Index State"
)

# 生成操作序列动画
operations = [
    ('insert', 'A', 1),
    ('insert', 'B', 2),
    ('insert', 'C', 3),
]
image_paths = visualizer.draw_operation_sequence(operations, bucket_size=2)
visualizer.generate_gif(image_paths, "animation.gif")
```

## 实验要求对应

本项目满足以下实验要求：

- ✅ **设计思想及实现方案**：详见 `doc/DHI具体实现方案.md`
- ✅ **程序实现**：Python语言实现完整功能
- ✅ **小数据量模拟**：提供30条小数据集和Account表示例
- ✅ **大数据量验证**：提供10,000条大数据集和性能测试
- ✅ **可视化展示**：Graphviz结构图 + Matplotlib性能图表 + GIF动画
- ✅ **效率分析**：完整的时间/空间代价分析和实测数据

## 参考资料

- 课堂讲义：`doc/DHI课堂讲义.md`
- 实验要求：`doc/DHI实验要求.md`
- 实现方案：`doc/DHI具体实现方案.md`
