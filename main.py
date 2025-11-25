"""
动态散列索引主程序
演示可扩充散列的基本功能和可视化
"""

import csv
import time
import os
from src.hash_index import ExtendibleHash
from src.visualizer import Visualizer


def demo_account_data():
    """
    演示account表数据的插入过程（来自课堂讲义）
    """
    print("=" * 60)
    print("演示：Account表数据插入过程")
    print("=" * 60)
    
    # account表数据
    account_data = [
        ('A-217', 'Brighton', 750),
        ('A-101', 'Downtown', 500),
        ('A-110', 'Downtown', 600),
        ('A-215', 'Mianus', 700),
        ('A-102', 'Perryridge', 400),
        ('A-201', 'Perryridge', 900),
        ('A-218', 'Perryridge', 700),
        ('A-222', 'Redwood', 700),
        ('A-305', 'Round Hill', 350),
    ]
    
    # 创建索引（桶容量为2，与讲义一致）
    hash_index = ExtendibleHash(bucket_size=2)
    visualizer = Visualizer(output_dir="output/images/demo_account")
    
    print(f"\n初始状态：")
    print(hash_index)
    
    # 记录操作序列用于生成动画
    operations = []
    
    # 逐条插入记录
    for i, (account_no, branch_name, balance) in enumerate(account_data, 1):
        print(f"\n--- 步骤 {i}: 插入 ({account_no}, {branch_name}, {balance}) ---")
        
        # 使用account_no作为键（账号是唯一的）
        hash_index.insert(account_no, (branch_name, balance))
        operations.append(('insert', account_no, (branch_name, balance)))
        
        print(hash_index)
        
        stats = hash_index.get_statistics()
        print(f"全局深度: {stats['global_depth']}, "
              f"桶数量: {stats['num_buckets']}, "
              f"记录数: {stats['total_records']}, "
              f"空间利用率: {stats['space_utilization']:.2%}")
    
    # 生成操作序列图
    print(f"\n正在生成操作序列图...")
    image_paths = visualizer.draw_operation_sequence(
        operations, 
        output_prefix="account_step", 
        bucket_size=2
    )
    print(f"生成了 {len(image_paths)} 张图片")
    
    # 生成GIF动画
    print(f"\n正在生成GIF动画...")
    visualizer.generate_gif(image_paths, "account_animation.gif", duration=1500)
    
    # 演示查询操作
    print(f"\n{'=' * 60}")
    print("演示：查询操作")
    print("=" * 60)
    
    test_keys = ['A-217', 'A-101', 'A-215', 'NonExistent']
    for key in test_keys:
        result = hash_index.search(key)
        if result:
            print(f"查询 '{key}': Branch={result[0]}, Balance={result[1]}")
        else:
            print(f"查询 '{key}': 未找到")
    
    # 演示删除操作
    print(f"\n{'=' * 60}")
    print("演示：删除操作")
    print("=" * 60)
    
    delete_key = 'A-222'  # 删除Redwood分行的账户
    print(f"\n删除前：")
    print(hash_index)
    
    success = hash_index.delete(delete_key)
    print(f"\n删除 '{delete_key}': {'成功' if success else '失败'}")
    print(f"\n删除后：")
    print(hash_index)
    
    return hash_index


def demo_small_data(csv_file: str = "data/small_data.csv"):
    """
    使用小数据集演示
    """
    print("\n" + "=" * 60)
    print("演示：小数据集测试")
    print("=" * 60)
    
    if not os.path.exists(csv_file):
        print(f"文件 {csv_file} 不存在，跳过小数据集演示")
        return None
    
    # 创建索引
    hash_index = ExtendibleHash(bucket_size=3)
    visualizer = Visualizer(output_dir="output/images/small_data")
    
    # 读取数据
    records = []
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)  # 跳过标题行
        for row in reader:
            if len(row) >= 2:
                key, value = row[0], row[1]
                records.append((key, value))
    
    print(f"从 {csv_file} 读取了 {len(records)} 条记录")
    
    # 插入数据
    print(f"\n开始插入数据...")
    for key, value in records:
        hash_index.insert(key, value)
    
    # 显示最终状态
    print(f"\n最终状态：")
    print(hash_index)
    
    stats = hash_index.get_statistics()
    print(f"\n统计信息：")
    print(f"  全局深度: {stats['global_depth']}")
    print(f"  目录大小: {stats['directory_size']}")
    print(f"  桶数量: {stats['num_buckets']}")
    print(f"  记录总数: {stats['total_records']}")
    print(f"  空间利用率: {stats['space_utilization']:.2%}")
    print(f"  分裂次数: {stats['num_splits']}")
    print(f"  合并次数: {stats['num_merges']}")
    
    # 生成结构图
    visualizer.draw_structure(
        hash_index, 
        filename="small_data_final",
        title=f"Small Data Final State (Records: {stats['total_records']})"
    )
    
    return hash_index


def demo_large_data(csv_file: str = "data/large_data.csv"):
    """
    使用大数据集进行性能测试
    """
    print("\n" + "=" * 60)
    print("演示：大数据集性能测试")
    print("=" * 60)
    
    if not os.path.exists(csv_file):
        print(f"文件 {csv_file} 不存在，跳过大数据集演示")
        return None
    
    # 创建索引
    hash_index = ExtendibleHash(bucket_size=16)
    visualizer = Visualizer(output_dir="output/images/large_data")
    
    # 读取数据
    print(f"正在读取 {csv_file}...")
    records = []
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)  # 跳过标题行
        for row in reader:
            if len(row) >= 2:
                key, value = row[0], row[1]
                records.append((key, value))
    
    print(f"读取了 {len(records)} 条记录")
    
    # 插入数据并记录性能
    print(f"\n开始插入数据...")
    start_time = time.time()
    
    milestone_interval = max(1, len(records) // 10)
    for i, (key, value) in enumerate(records, 1):
        hash_index.insert(key, value)
        
        if i % milestone_interval == 0:
            elapsed = time.time() - start_time
            avg_time = (elapsed / i) * 1000  # 毫秒
            print(f"  已插入 {i}/{len(records)} 条记录, 平均插入时间: {avg_time:.4f} ms")
    
    total_time = time.time() - start_time
    print(f"\n插入完成，总耗时: {total_time:.2f} 秒")
    
    # 查询性能测试
    print(f"\n开始查询性能测试...")
    test_size = min(1000, len(records))
    test_keys = [key for key, _ in records[:test_size]]
    
    start_time = time.time()
    for key in test_keys:
        hash_index.search(key)
    query_time = time.time() - start_time
    avg_query_time = (query_time / test_size) * 1000
    
    print(f"查询 {test_size} 条记录，总耗时: {query_time:.4f} 秒")
    print(f"平均查询时间: {avg_query_time:.4f} ms")
    
    # 统计信息
    stats = hash_index.get_statistics()
    print(f"\n统计信息：")
    print(f"  全局深度: {stats['global_depth']}")
    print(f"  目录大小: {stats['directory_size']}")
    print(f"  桶数量: {stats['num_buckets']}")
    print(f"  记录总数: {stats['total_records']}")
    print(f"  空间利用率: {stats['space_utilization']:.2%}")
    print(f"  分裂次数: {stats['num_splits']}")
    print(f"  合并次数: {stats['num_merges']}")
    
    # 生成结构图（大数据量可能图太大）
    print(f"\n正在生成结构图...")
    visualizer.draw_structure(
        hash_index, 
        filename="large_data_final",
        title=f"Large Data Final State (Records: {stats['total_records']})"
    )
    
    return hash_index


def interactive_mode():
    """
    交互模式
    """
    print("\n" + "=" * 60)
    print("交互模式")
    print("=" * 60)
    
    bucket_size = int(input("请输入桶容量 (默认3): ") or "3")
    hash_index = ExtendibleHash(bucket_size=bucket_size)
    visualizer = Visualizer(output_dir="output/images/interactive")
    
    step = 0
    
    while True:
        print(f"\n--- 当前状态 ---")
        print(hash_index)
        
        print(f"\n操作菜单：")
        print("  1. 插入 (insert)")
        print("  2. 查询 (search)")
        print("  3. 删除 (delete)")
        print("  4. 显示统计信息 (stats)")
        print("  5. 生成结构图 (visualize)")
        print("  0. 退出 (quit)")
        
        choice = input("\n请选择操作: ").strip()
        
        if choice == '1':
            key = input("请输入键: ").strip()
            value = input("请输入值: ").strip()
            hash_index.insert(key, value)
            print(f"插入成功: ({key}, {value})")
            step += 1
            visualizer.draw_structure(hash_index, f"interactive_step_{step:03d}", 
                                    title=f"Step {step}: Insert ({key}, {value})")
        
        elif choice == '2':
            key = input("请输入键: ").strip()
            result = hash_index.search(key)
            print(f"查询结果: {result}")
        
        elif choice == '3':
            key = input("请输入键: ").strip()
            success = hash_index.delete(key)
            print(f"删除{'成功' if success else '失败'}: {key}")
            if success:
                step += 1
                visualizer.draw_structure(hash_index, f"interactive_step_{step:03d}", 
                                        title=f"Step {step}: Delete {key}")
        
        elif choice == '4':
            stats = hash_index.get_statistics()
            print(f"\n统计信息：")
            for key, value in stats.items():
                if isinstance(value, float):
                    print(f"  {key}: {value:.4f}")
                else:
                    print(f"  {key}: {value}")
        
        elif choice == '5':
            filename = input("请输入文件名（默认interactive）: ").strip() or "interactive"
            visualizer.draw_structure(hash_index, filename, title="Current State")
            print(f"结构图已保存")
        
        elif choice == '0':
            print("退出交互模式")
            break
        
        else:
            print("无效选择，请重新输入")


def main():
    """
    主函数
    """
    print("=" * 60)
    print("动态散列索引 (Extendible Hashing) 演示程序")
    print("=" * 60)
    
    # 创建输出目录
    os.makedirs("output/images", exist_ok=True)
    os.makedirs("output/logs", exist_ok=True)
    
    while True:
        print("\n请选择演示模式：")
        print("  1. Account表数据演示（课堂讲义示例）")
        print("  2. 小数据集演示")
        print("  3. 大数据集性能测试")
        print("  4. 交互模式")
        print("  5. 全部演示")
        print("  0. 退出")
        
        choice = input("\n请输入选择 (0-5): ").strip()
        
        if choice == '1':
            demo_account_data()
        
        elif choice == '2':
            demo_small_data()
        
        elif choice == '3':
            demo_large_data()
        
        elif choice == '4':
            interactive_mode()
        
        elif choice == '5':
            demo_account_data()
            demo_small_data()
            demo_large_data()
        
        elif choice == '0':
            print("\n感谢使用！再见！")
            break
        
        else:
            print("无效选择，请重新输入")


if __name__ == "__main__":
    main()

