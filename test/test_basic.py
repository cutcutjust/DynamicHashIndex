"""
基础功能测试
测试可扩充散列的插入、查询、删除等基本操作
"""

import unittest
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.bucket import Bucket
from src.hash_index import ExtendibleHash
from src.hash_function import HashFunction


class TestBucket(unittest.TestCase):
    """测试桶类"""
    
    def setUp(self):
        """每个测试前的设置"""
        self.bucket = Bucket(capacity=3, local_depth=1)
    
    def test_bucket_creation(self):
        """测试桶的创建"""
        self.assertEqual(self.bucket.capacity, 3)
        self.assertEqual(self.bucket.local_depth, 1)
        self.assertEqual(self.bucket.size(), 0)
        self.assertTrue(self.bucket.is_empty())
        self.assertFalse(self.bucket.is_full())
    
    def test_bucket_insert(self):
        """测试插入操作"""
        self.assertTrue(self.bucket.insert('key1', 'value1'))
        self.assertEqual(self.bucket.size(), 1)
        self.assertFalse(self.bucket.is_empty())
        
        self.assertTrue(self.bucket.insert('key2', 'value2'))
        self.assertTrue(self.bucket.insert('key3', 'value3'))
        self.assertTrue(self.bucket.is_full())
        
        # 桶已满，插入失败
        self.assertFalse(self.bucket.insert('key4', 'value4'))
    
    def test_bucket_search(self):
        """测试查询操作"""
        self.bucket.insert('key1', 'value1')
        self.bucket.insert('key2', 'value2')
        
        self.assertEqual(self.bucket.search('key1'), 'value1')
        self.assertEqual(self.bucket.search('key2'), 'value2')
        self.assertIsNone(self.bucket.search('key3'))
    
    def test_bucket_delete(self):
        """测试删除操作"""
        self.bucket.insert('key1', 'value1')
        self.bucket.insert('key2', 'value2')
        
        self.assertTrue(self.bucket.delete('key1'))
        self.assertIsNone(self.bucket.search('key1'))
        self.assertEqual(self.bucket.size(), 1)
        
        self.assertFalse(self.bucket.delete('key3'))
    
    def test_bucket_update(self):
        """测试更新操作"""
        self.bucket.insert('key1', 'value1')
        self.assertEqual(self.bucket.search('key1'), 'value1')
        
        # 更新值
        self.bucket.insert('key1', 'value1_updated')
        self.assertEqual(self.bucket.search('key1'), 'value1_updated')
        self.assertEqual(self.bucket.size(), 1)  # 数量不变


class TestHashFunction(unittest.TestCase):
    """测试散列函数"""
    
    def test_python_hash(self):
        """测试Python内置hash"""
        hash1 = HashFunction.python_hash('test')
        hash2 = HashFunction.python_hash('test')
        self.assertEqual(hash1, hash2)
        
        # 确保是32位
        self.assertLessEqual(hash1, 0xFFFFFFFF)
    
    def test_md5_hash(self):
        """测试MD5散列"""
        hash1 = HashFunction.md5_hash('test')
        hash2 = HashFunction.md5_hash('test')
        self.assertEqual(hash1, hash2)
        
        # 不同的键应该产生不同的散列值
        hash3 = HashFunction.md5_hash('test2')
        self.assertNotEqual(hash1, hash3)
    
    def test_get_prefix(self):
        """测试前缀提取"""
        # 二进制: 10101010101010101010101010101010
        hash_value = 0xAAAAAAAA
        
        prefix_1 = HashFunction.get_prefix(hash_value, 1)
        self.assertEqual(prefix_1, 1)  # 第一位是1
        
        prefix_2 = HashFunction.get_prefix(hash_value, 2)
        self.assertEqual(prefix_2, 2)  # 前两位是10
        
        prefix_0 = HashFunction.get_prefix(hash_value, 0)
        self.assertEqual(prefix_0, 0)


class TestExtendibleHash(unittest.TestCase):
    """测试可扩充散列索引"""
    
    def setUp(self):
        """每个测试前的设置"""
        self.hash_index = ExtendibleHash(bucket_size=2)
    
    def test_initial_state(self):
        """测试初始状态"""
        self.assertEqual(self.hash_index.global_depth, 0)
        self.assertEqual(len(self.hash_index.directory), 1)
        self.assertEqual(len(self.hash_index.buckets), 1)
    
    def test_insert_and_search(self):
        """测试插入和查询"""
        self.hash_index.insert('key1', 'value1')
        self.assertEqual(self.hash_index.search('key1'), 'value1')
        
        self.hash_index.insert('key2', 'value2')
        self.assertEqual(self.hash_index.search('key2'), 'value2')
        
        self.assertIsNone(self.hash_index.search('key3'))
    
    def test_bucket_split(self):
        """测试桶分裂"""
        # 插入3条记录，应该触发分裂（桶容量为2）
        self.hash_index.insert('key1', 'value1')
        self.hash_index.insert('key2', 'value2')
        self.hash_index.insert('key3', 'value3')
        
        # 全局深度应该增加
        self.assertGreater(self.hash_index.global_depth, 0)
        
        # 桶数量应该增加
        self.assertGreater(len(self.hash_index.buckets), 1)
        
        # 所有记录应该都能找到
        self.assertEqual(self.hash_index.search('key1'), 'value1')
        self.assertEqual(self.hash_index.search('key2'), 'value2')
        self.assertEqual(self.hash_index.search('key3'), 'value3')
    
    def test_delete(self):
        """测试删除操作"""
        self.hash_index.insert('key1', 'value1')
        self.hash_index.insert('key2', 'value2')
        
        self.assertTrue(self.hash_index.delete('key1'))
        self.assertIsNone(self.hash_index.search('key1'))
        
        self.assertFalse(self.hash_index.delete('key3'))
    
    def test_update(self):
        """测试更新操作"""
        self.hash_index.insert('key1', 'value1')
        self.assertEqual(self.hash_index.search('key1'), 'value1')
        
        self.hash_index.insert('key1', 'value1_updated')
        self.assertEqual(self.hash_index.search('key1'), 'value1_updated')
    
    def test_multiple_operations(self):
        """测试多次操作"""
        # 插入多条记录
        for i in range(10):
            self.hash_index.insert(f'key{i}', f'value{i}')
        
        # 验证所有记录
        for i in range(10):
            self.assertEqual(self.hash_index.search(f'key{i}'), f'value{i}')
        
        # 删除一些记录
        for i in range(0, 10, 2):
            self.assertTrue(self.hash_index.delete(f'key{i}'))
        
        # 验证删除结果
        for i in range(0, 10, 2):
            self.assertIsNone(self.hash_index.search(f'key{i}'))
        for i in range(1, 10, 2):
            self.assertEqual(self.hash_index.search(f'key{i}'), f'value{i}')
    
    def test_statistics(self):
        """测试统计信息"""
        stats = self.hash_index.get_statistics()
        self.assertEqual(stats['total_records'], 0)
        
        # 插入记录
        for i in range(5):
            self.hash_index.insert(f'key{i}', f'value{i}')
        
        stats = self.hash_index.get_statistics()
        self.assertEqual(stats['total_records'], 5)
        self.assertGreater(stats['space_utilization'], 0)
        self.assertLessEqual(stats['space_utilization'], 1)
    
    def test_get_all_records(self):
        """测试获取所有记录"""
        records = {'key1': 'value1', 'key2': 'value2', 'key3': 'value3'}
        
        for key, value in records.items():
            self.hash_index.insert(key, value)
        
        all_records = self.hash_index.get_all_records()
        self.assertEqual(len(all_records), 3)
        
        # 验证所有记录都在
        record_dict = dict(all_records)
        for key, value in records.items():
            self.assertEqual(record_dict[key], value)


class TestAccountData(unittest.TestCase):
    """测试Account表数据（课堂讲义示例）"""
    
    def test_account_insertion(self):
        """测试account表数据插入"""
        hash_index = ExtendibleHash(bucket_size=2)
        
        # account表数据（使用branch_name作为键）
        account_data = [
            ('Brighton', ('A-217', 750)),
            ('Downtown', ('A-101', 500)),
            ('Downtown', ('A-110', 600)),
            ('Mianus', ('A-215', 700)),
            ('Perryridge', ('A-102', 400)),
            ('Perryridge', ('A-201', 900)),
            ('Perryridge', ('A-218', 700)),
            ('Redwood', ('A-222', 700)),
            ('Round Hill', ('A-305', 350)),
        ]
        
        # 插入所有记录
        for branch_name, account_info in account_data:
            hash_index.insert(branch_name, account_info)
        
        # 验证可以查询到记录
        result = hash_index.search('Brighton')
        self.assertIsNotNone(result)
        
        result = hash_index.search('Mianus')
        self.assertIsNotNone(result)
        
        # 统计信息
        stats = hash_index.get_statistics()
        self.assertGreater(stats['global_depth'], 0)
        self.assertGreater(stats['num_buckets'], 1)
        self.assertGreater(stats['num_splits'], 0)


def run_tests():
    """运行所有测试"""
    # 创建测试套件
    suite = unittest.TestLoader().loadTestsFromModule(sys.modules[__name__])
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)

