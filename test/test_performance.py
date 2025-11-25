"""
性能测试
测试不同数据规模下的插入、查询、删除性能
"""

import unittest
import sys
import os
import time
import csv
import random

# 添加项目根目录到路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.hash_index import ExtendibleHash
from src.visualizer import Visualizer


class TestPerformance(unittest.TestCase):
    """性能测试"""
    
    def test_insert_performance_small(self):
        """测试小规模插入性能"""
        hash_index = ExtendibleHash(bucket_size=4)
        
        num_records = 100
        records = [(f'key{i}', f'value{i}') for i in range(num_records)]
        
        start_time = time.time()
        for key, value in records:
            hash_index.insert(key, value)
        end_time = time.time()
        
        elapsed = end_time - start_time
        avg_time = (elapsed / num_records) * 1000  # 毫秒
        
        print(f"\n插入 {num_records} 条记录:")
        print(f"  总耗时: {elapsed:.4f} 秒")
        print(f"  平均插入时间: {avg_time:.4f} ms")
        
        stats = hash_index.get_statistics()
        print(f"  全局深度: {stats['global_depth']}")
        print(f"  桶数量: {stats['num_buckets']}")
        print(f"  空间利用率: {stats['space_utilization']:.2%}")
        
        self.assertEqual(stats['total_records'], num_records)
    
    def test_insert_performance_medium(self):
        """测试中等规模插入性能"""
        hash_index = ExtendibleHash(bucket_size=8)
        
        num_records = 1000
        records = [(f'key{i}', f'value{i}') for i in range(num_records)]
        
        start_time = time.time()
        for key, value in records:
            hash_index.insert(key, value)
        end_time = time.time()
        
        elapsed = end_time - start_time
        avg_time = (elapsed / num_records) * 1000
        
        print(f"\n插入 {num_records} 条记录:")
        print(f"  总耗时: {elapsed:.4f} 秒")
        print(f"  平均插入时间: {avg_time:.4f} ms")
        
        stats = hash_index.get_statistics()
        print(f"  全局深度: {stats['global_depth']}")
        print(f"  桶数量: {stats['num_buckets']}")
        print(f"  空间利用率: {stats['space_utilization']:.2%}")
        print(f"  分裂次数: {stats['num_splits']}")
        
        self.assertEqual(stats['total_records'], num_records)
    
    def test_search_performance(self):
        """测试查询性能"""
        hash_index = ExtendibleHash(bucket_size=8)
        
        # 先插入数据
        num_records = 1000
        for i in range(num_records):
            hash_index.insert(f'key{i}', f'value{i}')
        
        # 测试查询性能
        test_size = 500
        test_keys = [f'key{i}' for i in range(test_size)]
        
        start_time = time.time()
        for key in test_keys:
            result = hash_index.search(key)
            self.assertIsNotNone(result)
        end_time = time.time()
        
        elapsed = end_time - start_time
        avg_time = (elapsed / test_size) * 1000
        
        print(f"\n查询 {test_size} 条记录:")
        print(f"  总耗时: {elapsed:.4f} 秒")
        print(f"  平均查询时间: {avg_time:.4f} ms")
    
    def test_delete_performance(self):
        """测试删除性能"""
        hash_index = ExtendibleHash(bucket_size=8)
        
        # 先插入数据
        num_records = 500
        for i in range(num_records):
            hash_index.insert(f'key{i}', f'value{i}')
        
        # 测试删除性能
        delete_size = 200
        delete_keys = [f'key{i}' for i in range(delete_size)]
        
        start_time = time.time()
        for key in delete_keys:
            result = hash_index.delete(key)
            self.assertTrue(result)
        end_time = time.time()
        
        elapsed = end_time - start_time
        avg_time = (elapsed / delete_size) * 1000
        
        print(f"\n删除 {delete_size} 条记录:")
        print(f"  总耗时: {elapsed:.4f} 秒")
        print(f"  平均删除时间: {avg_time:.4f} ms")
        
        stats = hash_index.get_statistics()
        print(f"  剩余记录: {stats['total_records']}")
        print(f"  合并次数: {stats['num_merges']}")
    
    def test_mixed_operations_performance(self):
        """测试混合操作性能"""
        hash_index = ExtendibleHash(bucket_size=8)
        
        num_operations = 1000
        
        # 50% 插入, 30% 查询, 20% 删除
        operations = []
        keys_inserted = []
        
        for i in range(num_operations):
            rand = random.random()
            
            if rand < 0.5:  # 插入
                operations.append(('insert', f'key{i}', f'value{i}'))
                keys_inserted.append(f'key{i}')
            elif rand < 0.8:  # 查询
                if keys_inserted:
                    key = random.choice(keys_inserted)
                    operations.append(('search', key, None))
                else:
                    operations.append(('insert', f'key{i}', f'value{i}'))
                    keys_inserted.append(f'key{i}')
            else:  # 删除
                if keys_inserted:
                    key = random.choice(keys_inserted)
                    operations.append(('delete', key, None))
                    keys_inserted.remove(key)
                else:
                    operations.append(('insert', f'key{i}', f'value{i}'))
                    keys_inserted.append(f'key{i}')
        
        start_time = time.time()
        for op_type, key, value in operations:
            if op_type == 'insert':
                hash_index.insert(key, value)
            elif op_type == 'search':
                hash_index.search(key)
            elif op_type == 'delete':
                hash_index.delete(key)
        end_time = time.time()
        
        elapsed = end_time - start_time
        avg_time = (elapsed / num_operations) * 1000
        
        print(f"\n执行 {num_operations} 次混合操作:")
        print(f"  总耗时: {elapsed:.4f} 秒")
        print(f"  平均操作时间: {avg_time:.4f} ms")
        
        stats = hash_index.get_statistics()
        print(f"  最终记录数: {stats['total_records']}")
        print(f"  全局深度: {stats['global_depth']}")
        print(f"  桶数量: {stats['num_buckets']}")
        print(f"  空间利用率: {stats['space_utilization']:.2%}")
    
    def test_different_bucket_sizes(self):
        """测试不同桶大小的性能"""
        num_records = 500
        records = [(f'key{i}', f'value{i}') for i in range(num_records)]
        bucket_sizes = [2, 4, 8, 16, 32]
        
        print(f"\n不同桶大小的性能对比 ({num_records} 条记录):")
        print(f"{'桶大小':<8} {'插入时间(ms)':<15} {'全局深度':<10} {'桶数量':<10} {'空间利用率':<12} {'分裂次数':<10}")
        print("-" * 75)
        
        for bucket_size in bucket_sizes:
            hash_index = ExtendibleHash(bucket_size=bucket_size)
            
            start_time = time.time()
            for key, value in records:
                hash_index.insert(key, value)
            elapsed = time.time() - start_time
            avg_time = (elapsed / num_records) * 1000
            
            stats = hash_index.get_statistics()
            
            print(f"{bucket_size:<8} {avg_time:<15.4f} {stats['global_depth']:<10} "
                  f"{stats['num_buckets']:<10} {stats['space_utilization']:<12.2%} "
                  f"{stats['num_splits']:<10}")
    
    def test_scalability(self):
        """测试可扩展性"""
        bucket_size = 16
        test_sizes = [100, 500, 1000, 2000, 5000]
        
        print(f"\n可扩展性测试 (桶大小={bucket_size}):")
        print(f"{'记录数':<10} {'插入时间(ms)':<15} {'查询时间(ms)':<15} {'全局深度':<10} {'桶数量':<10} {'空间利用率':<12}")
        print("-" * 80)
        
        results = {
            'sizes': [],
            'insert_times': [],
            'search_times': [],
            'global_depths': [],
            'num_buckets': [],
            'utilizations': []
        }
        
        for size in test_sizes:
            hash_index = ExtendibleHash(bucket_size=bucket_size)
            records = [(f'key{i}', f'value{i}') for i in range(size)]
            
            # 插入性能
            start_time = time.time()
            for key, value in records:
                hash_index.insert(key, value)
            insert_elapsed = time.time() - start_time
            avg_insert_time = (insert_elapsed / size) * 1000
            
            # 查询性能
            test_size = min(100, size)
            test_keys = [f'key{i}' for i in range(test_size)]
            start_time = time.time()
            for key in test_keys:
                hash_index.search(key)
            search_elapsed = time.time() - start_time
            avg_search_time = (search_elapsed / test_size) * 1000
            
            stats = hash_index.get_statistics()
            
            print(f"{size:<10} {avg_insert_time:<15.4f} {avg_search_time:<15.4f} "
                  f"{stats['global_depth']:<10} {stats['num_buckets']:<10} "
                  f"{stats['space_utilization']:<12.2%}")
            
            results['sizes'].append(size)
            results['insert_times'].append(avg_insert_time)
            results['search_times'].append(avg_search_time)
            results['global_depths'].append(stats['global_depth'])
            results['num_buckets'].append(stats['num_buckets'])
            results['utilizations'].append(stats['space_utilization'])
        
        # 生成性能对比图
        try:
            visualizer = Visualizer(output_dir="output/images/performance")
            visualizer.draw_comparison_chart(results, "scalability_test")
            print(f"\n性能对比图已生成")
        except Exception as e:
            print(f"\n无法生成性能对比图: {e}")


def run_performance_tests():
    """运行性能测试"""
    suite = unittest.TestLoader().loadTestsFromTestCase(TestPerformance)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_performance_tests()
    sys.exit(0 if success else 1)

