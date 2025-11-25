# 具体实现(动态散列索引)

## 一、设计思想

本项目采用Python语言实现可扩充散列（Extendible Hashing）索引结构，核心思想如下：

1. **动态扩展机制**：通过全局深度（global depth）和局部深度（local depth）控制桶地址表的动态扩展
2. **按需分配桶**：初始使用较少的桶，随着数据插入动态创建新桶，避免空间浪费
3. **高效查询**：通过散列函数和位运算快速定位目标桶，查询时间复杂度O(1)
4. **分裂与合并**：桶满时进行分裂操作，删除后可进行合并操作，保持空间利用率
5. **可视化展示**：实时展示索引结构变化过程，便于理解算法原理

## 二、项目架构

### 2.1 核心模块划分

```
DynamicHashIndex/
│
├── src/                          # 源代码目录
│   ├── __init__.py
│   ├── bucket.py                 # 桶类定义
│   ├── hash_index.py             # 可扩充散列索引主类
│   ├── hash_function.py          # 散列函数模块
│   └── visualizer.py             # 可视化模块
│
├── data/                         # 数据目录
│   ├── small_data.csv            # 小数据量测试数据
│   └── large_data.csv            # 大数据量测试数据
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
└── README.md                     # 项目说明

```

### 2.2 核心数据结构

#### 2.2.1 Bucket（桶）类

```python
class Bucket:
    """
    桶类，存储实际的键值对记录
    """
    - bucket_id: int              # 桶编号
    - local_depth: int            # 局部深度
    - capacity: int               # 桶容量
    - records: list               # 存储的记录列表 [(key, value), ...]
    - overflow_bucket: Bucket     # 溢出桶指针（可选）
  
    方法:
    - is_full(): bool             # 判断桶是否已满
    - insert(key, value): bool    # 插入记录
    - delete(key): bool           # 删除记录
    - search(key): value          # 查找记录
```

#### 2.2.2 ExtendibleHash（可扩充散列）类

```python
class ExtendibleHash:
    """
    可扩充散列索引主类
    """
    - global_depth: int           # 全局深度
    - bucket_size: int            # 桶大小
    - directory: list             # 桶地址表（目录）
    - buckets: dict               # 所有桶的字典 {bucket_id: Bucket}
    - hash_bits: int              # 散列值总位数（默认32位）
  
    方法:
    - hash(key): int              # 散列函数
    - get_prefix(hash_value, depth): int  # 获取散列值前缀
    - search(key): value          # 查找操作
    - insert(key, value): bool    # 插入操作
    - delete(key): bool           # 删除操作
    - split_bucket(bucket_id)     # 分裂桶
    - merge_buckets()             # 合并桶
    - get_statistics(): dict      # 获取统计信息
```

#### 2.2.3 HashFunction（散列函数）类

```python
class HashFunction:
    """
    散列函数模块，提供多种散列方法
    """
    方法:
    - simple_hash(key): int       # 简单散列（取模）
    - python_hash(key): int       # Python内置hash
    - md5_hash(key): int          # MD5散列
    - custom_hash(key): int       # 自定义散列函数
```

### 2.3 文件结构设计

#### 2.3.1 索引文件结构

```
索引文件格式（可选，用于持久化）:
┌─────────────────────────────────┐
│ Header                          │
│ - magic_number: 4 bytes         │
│ - global_depth: 4 bytes         │
│ - bucket_size: 4 bytes          │
│ - num_buckets: 4 bytes          │
├─────────────────────────────────┤
│ Directory (桶地址表)             │
│ - entry[0]: bucket_id           │
│ - entry[1]: bucket_id           │
│ - ...                           │
├─────────────────────────────────┤
│ Bucket Data                     │
│ ┌─────────────────────────────┐ │
│ │ Bucket Header               │ │
│ │ - bucket_id: 4 bytes        │ │
│ │ - local_depth: 4 bytes      │ │
│ │ - record_count: 4 bytes     │ │
│ ├─────────────────────────────┤ │
│ │ Records                     │ │
│ │ - key_length: 4 bytes       │ │
│ │ - key: variable             │ │
│ │ - value_length: 4 bytes     │ │
│ │ - value: variable           │ │
│ │ - ...                       │ │
│ └─────────────────────────────┘ │
└─────────────────────────────────┘
```

## 三、实现方案

### 3.1 核心算法实现

#### 3.1.1 查找算法

```
算法：SEARCH(key)
输入：搜索键 key
输出：对应的值 value 或 None

1. hash_value ← hash(key)
2. prefix ← hash_value 的前 global_depth 位
3. bucket ← directory[prefix]
4. 在 bucket 中线性搜索 key
5. 如果找到，返回 value；否则返回 None

时间复杂度：O(1) 平均情况
```

#### 3.1.2 插入算法

```
算法：INSERT(key, value)
输入：键值对 (key, value)
输出：插入成功返回 True，失败返回 False

1. hash_value ← hash(key)
2. prefix ← hash_value 的前 global_depth 位
3. bucket ← directory[prefix]

4. 如果 key 已存在：
   4.1 更新 value
   4.2 返回 True

5. 如果 bucket 未满：
   5.1 将 (key, value) 插入 bucket
   5.2 返回 True

6. 如果 bucket 已满（需要分裂）：
   6.1 如果 local_depth == global_depth：
       6.1.1 扩展目录（directory 大小翻倍）
       6.1.2 global_depth ← global_depth + 1
   
   6.2 创建新桶 new_bucket
   6.3 local_depth ← local_depth + 1
   6.4 重新分配原桶中的记录到两个桶
   6.5 更新目录指针
   6.6 递归调用 INSERT(key, value)

7. 返回插入结果
```

#### 3.1.3 删除算法

```
算法：DELETE(key)
输入：搜索键 key
输出：删除成功返回 True，失败返回 False

1. hash_value ← hash(key)
2. prefix ← hash_value 的前 global_depth 位
3. bucket ← directory[prefix]

4. 从 bucket 中删除 key
5. 如果删除失败，返回 False

6. 检查是否可以合并桶：
   6.1 找到 buddy bucket（伙伴桶）
   6.2 如果两个桶可以合并（总记录数 ≤ bucket_size）：
       6.2.1 合并两个桶
       6.2.2 local_depth ← local_depth - 1
       6.2.3 更新目录指针
   
   6.3 如果所有桶的 local_depth < global_depth：
       6.3.1 可以缩减目录大小
       6.3.2 global_depth ← global_depth - 1

7. 返回 True
```

### 3.2 关键实现细节

#### 3.2.1 散列函数选择

- 使用Python内置hash函数作为基础
- 对字符串类型的key，先转换为整数
- 确保散列值为32位整数，范围 [0, 2^32-1]
- 通过位运算提取前缀：`hash_value >> (32 - depth)`

#### 3.2.2 桶分裂策略

- 当桶满且需要插入新记录时触发分裂
- 根据 local_depth 和 global_depth 的关系决定是否扩展目录
- 分裂后，原桶和新桶的 local_depth 都增加1
- 使用位运算重新分配记录到两个桶

#### 3.2.3 桶合并策略

- 删除操作后检查是否可以合并
- 找到伙伴桶（prefix 只有最后一位不同）
- 如果两桶记录总数不超过容量，则合并
- 合并后减小 local_depth

#### 3.2.4 溢出处理

- 主要通过桶分裂解决溢出
- 对于相同散列值的多条记录，可选择使用溢出桶链
- 溢出桶通过链表连接

## 四、可视化方案

### 4.1 可视化工具选择

- **Graphviz**：绘制桶地址表和桶的结构图
- **Matplotlib**：绘制性能分析图表（插入/查询时间、空间利用率）
- **Flask Web界面**（可选）：交互式动态演示

### 4.2 可视化内容

#### 4.2.1 索引结构图

```
展示内容：
┌─────────────────────────────────────┐
│ Global Depth: 2                     │
├─────────────────────────────────────┤
│ Directory (桶地址表)                 │
│                                     │
│  00 ──┐                            │
│  01 ──┼──→ Bucket 0 (LD:1)         │
│  10 ──┘    [A-101, A-217]          │
│                                     │
│  11 ────→ Bucket 1 (LD:2)          │
│           [A-110, A-215]           │
└─────────────────────────────────────┘

LD: Local Depth（局部深度）
```

#### 4.2.2 操作过程动画

- 插入操作：显示散列计算、定位桶、插入记录、可能的分裂过程
- 查询操作：显示散列计算、定位桶、搜索过程
- 删除操作：显示定位、删除、可能的合并过程

#### 4.2.3 性能分析图表

1. **插入性能图**：

   - X轴：记录数量
   - Y轴：平均插入时间
   - 对比不同桶大小的性能
2. **空间利用率图**：

   - X轴：记录数量
   - Y轴：空间利用率（实际记录数/总容量）
3. **查询性能图**：

   - X轴：数据库规模
   - Y轴：平均查询时间
4. **目录增长曲线**：

   - X轴：记录数量
   - Y轴：全局深度和桶数量

### 4.3 可视化实现方式

#### 方式一：静态图片生成（使用Graphviz）

```python
class Visualizer:
    """
    使用Graphviz生成索引结构图
    """
    方法:
    - draw_structure(hash_index, filename): 
        # 生成当前索引结构的DOT图并保存为PNG
  
    - draw_operation_sequence(operations, output_dir):
        # 生成一系列操作的结构图序列
  
    - generate_gif(image_list, output_file):
        # 将图片序列合成GIF动画
```

#### 方式二：交互式Web界面（使用Flask + D3.js）

```
功能模块：
1. 操作面板：插入、删除、查询按钮和输入框
2. 结构展示区：实时显示索引结构（使用D3.js绘制）
3. 统计信息面板：显示全局深度、桶数量、记录数等
4. 日志区域：显示操作历史和结果
```

#### 方式三：命令行动态展示

```python
使用ASCII字符在终端绘制简化的索引结构：

Global Depth: 2, Buckets: 3
Directory:
  [00] -> Bucket_0 (LD:1) [2/3] {A-217, A-101}
  [01] -> Bucket_0 (LD:1) [2/3] {A-217, A-101}
  [10] -> Bucket_1 (LD:2) [2/3] {A-110, A-215}
  [11] -> Bucket_2 (LD:2) [1/3] {A-102}
```

## 五、测试方案

### 5.1 小数据量测试

- 数据规模：20-100条记录
- 桶容量：2-4条记录
- 测试目标：
  - 验证插入、查询、删除功能的正确性
  - 观察桶分裂和合并过程
  - 生成详细的结构变化图

### 5.2 大数据量测试

- 数据规模：10,000 - 100,000条记录
- 桶容量：16-32条记录
- 测试目标：
  - 性能测试（插入、查询、删除的平均时间）
  - 空间利用率分析
  - 目录增长曲线
  - 与其他索引方法（B+树、静态散列）的对比

### 5.3 边界情况测试

- 重复键插入
- 删除不存在的键
- 连续插入相同散列值的键
- 大量删除后的空间回收

## 六、性能分析指标

### 6.1 时间代价

- **平均查询时间**：O(1)，只需一次散列计算和一次桶访问
- **平均插入时间**：O(1) 无分裂时；O(n) 分裂时（n为桶容量）
- **平均删除时间**：O(1) 无合并时；O(n) 合并时

### 6.2 空间代价

- **目录空间**：2^(global_depth) × 指针大小
- **桶空间**：桶数量 × (桶容量 × 记录大小)
- **空间利用率**：实际记录数 / (桶数量 × 桶容量)

### 6.3 I/O代价

- 查询：1次I/O（读取目标桶）
- 插入：1-2次I/O（读取桶，可能写入分裂后的桶）
- 删除：1-2次I/O（读取桶，可能写入合并后的桶）

## 七、实验演示流程

1. **基础功能演示**（5分钟）

   - 从空索引开始，逐步插入account表数据
   - 展示桶分裂过程的可视化
   - 演示查询和删除操作
2. **性能测试演示**（5分钟）

   - 展示大数据量插入的时间曲线
   - 展示空间利用率变化
   - 与其他索引方法的性能对比
3. **特殊情况处理**（3分钟）

   - 演示相同散列值记录的处理
   - 演示桶合并过程
   - 演示目录缩减
4. **交互式问答**（2分钟）

   - 现场测试指定数据
   - 回答实现细节问题

## 八、技术栈总结

- **开发语言**：Python 3.8+
- **核心库**：

  - `hashlib`：散列函数实现
  - `graphviz`：结构图绘制
  - `matplotlib`：性能图表
  - `pandas`：数据处理
  - `flask`（可选）：Web界面
  - `pillow`：图像处理（生成GIF）
- **测试框架**：

  - `unittest`：单元测试
  - `pytest`：集成测试
