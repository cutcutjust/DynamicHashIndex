"""
可扩充散列索引主类
实现动态散列索引的核心功能
"""

from typing import Any, Optional, Dict, List, Tuple
from src.bucket import Bucket
from src.hash_function import default_hash, get_prefix


class ExtendibleHash:
    """
    可扩充散列索引主类
    实现动态散列（Extendible Hashing）
    """
    
    def __init__(self, bucket_size: int = 3, hash_bits: int = 32):
        """
        初始化可扩充散列索引
        
        Args:
            bucket_size: 每个桶的容量
            hash_bits: 散列值的总位数（默认32位）
        """
        # 重置桶计数器，确保每个新索引从桶ID 0开始
        Bucket.reset_counter()
        
        self.global_depth = 0  # 全局深度
        self.bucket_size = bucket_size  # 桶容量
        self.hash_bits = hash_bits  # 散列值总位数
        self.buckets = {}  # 所有桶的字典 {bucket_id: Bucket}
        self.directory = []  # 桶地址表（目录）
        
        # 初始化：创建一个空桶
        initial_bucket = Bucket(capacity=bucket_size, local_depth=0)
        self.buckets[initial_bucket.bucket_id] = initial_bucket
        self.directory.append(initial_bucket.bucket_id)
        
        # 统计信息
        self.num_splits = 0  # 分裂次数
        self.num_merges = 0  # 合并次数
        self.num_operations = 0  # 总操作次数
    
    def hash(self, key) -> int:
        """
        计算键的散列值
        
        Args:
            key: 键
            
        Returns:
            int: 散列值
        """
        return default_hash(key)
    
    def _get_bucket_index(self, key) -> int:
        """
        获取键对应的桶索引
        
        Args:
            key: 键
            
        Returns:
            int: 目录中的索引
        """
        hash_value = self.hash(key)
        prefix = get_prefix(hash_value, self.global_depth)
        return prefix
    
    def _get_bucket(self, key) -> Bucket:
        """
        获取键对应的桶对象
        
        Args:
            key: 键
            
        Returns:
            Bucket: 桶对象
        """
        index = self._get_bucket_index(key)
        bucket_id = self.directory[index]
        return self.buckets[bucket_id]
    
    def search(self, key) -> Optional[Any]:
        """
        查找操作
        
        Args:
            key: 要查找的键
            
        Returns:
            value: 找到则返回对应的值，否则返回None
        """
        self.num_operations += 1
        bucket = self._get_bucket(key)
        return bucket.search(key)
    
    def insert(self, key, value) -> bool:
        """
        插入操作
        
        Args:
            key: 键
            value: 值
            
        Returns:
            bool: 插入成功返回True
        """
        self.num_operations += 1
        return self._insert_helper(key, value)
    
    def _insert_helper(self, key, value, depth_limit: int = 100) -> bool:
        """
        插入操作的辅助函数（支持递归）
        
        Args:
            key: 键
            value: 值
            depth_limit: 递归深度限制，防止无限递归
            
        Returns:
            bool: 插入成功返回True
        """
        if depth_limit <= 0:
            raise RecursionError("插入操作递归深度超限，可能存在大量相同散列值的键")
        
        bucket = self._get_bucket(key)
        
        # 尝试插入
        if bucket.insert(key, value):
            return True
        
        # 桶已满，需要分裂
        self._split_bucket(bucket)
        
        # 递归插入
        return self._insert_helper(key, value, depth_limit - 1)
    
    def _split_bucket(self, bucket: Bucket):
        """
        分裂桶 - 标准可扩展散列算法
        
        步骤：
        1. 如果 local_depth == global_depth，先将目录翻倍
        2. 增加桶的局部深度
        3. 创建伙伴桶
        4. 重新分配记录到两个桶
        5. 更新目录指针
        
        Args:
            bucket: 要分裂的桶
        """
        self.num_splits += 1
        
        # 保存原桶ID
        bucket_id = bucket.bucket_id
        
        # 1. 如果需要，扩展目录
        if bucket.local_depth == self.global_depth:
            self._expand_directory()
        
        # 2. 增加局部深度
        bucket.local_depth += 1
        new_local_depth = bucket.local_depth
        
        # 3. 创建新的伙伴桶
        new_bucket = Bucket(capacity=self.bucket_size, local_depth=new_local_depth)
        self.buckets[new_bucket.bucket_id] = new_bucket
        
        # 4. 重新分配记录
        old_records = bucket.get_all_records()
        bucket.clear()
        
        for key, value in old_records:
            hash_value = self.hash(key)
            # 获取散列值的前new_local_depth位
            prefix = get_prefix(hash_value, new_local_depth)
            # 根据最后一位决定放入哪个桶
            if (prefix & 1) == 0:
                bucket.insert(key, value)
            else:
                new_bucket.insert(key, value)
        
        # 5. 更新目录：找出哪些目录项应该指向新桶
        # 在目录中，找出前old_local_depth位匹配原桶、但第new_local_depth位为1的项
        for i in range(len(self.directory)):
            if self.directory[i] == bucket_id:
                # 提取目录索引i的前new_local_depth位
                # i是global_depth位的数，右移(global_depth - new_local_depth)位得到前new_local_depth位
                i_prefix = i >> (self.global_depth - new_local_depth)
                
                # 如果最后一位是1，指向新桶；否则保持指向原桶
                if (i_prefix & 1) == 1:
                    self.directory[i] = new_bucket.bucket_id
    
    def _expand_directory(self):
        """
        扩展目录（目录大小翻倍）
        """
        self.global_depth += 1
        # 目录大小翻倍，新的指针指向相同的桶
        new_directory = []
        for bucket_id in self.directory:
            new_directory.append(bucket_id)
            new_directory.append(bucket_id)
        self.directory = new_directory
    
    def delete(self, key) -> bool:
        """
        删除操作
        
        Args:
            key: 要删除的键
            
        Returns:
            bool: 删除成功返回True，键不存在返回False
        """
        self.num_operations += 1
        bucket = self._get_bucket(key)
        
        result = bucket.delete(key)
        
        if result:
            # 删除成功后，尝试合并桶
            self._try_merge_bucket(bucket)
            # 尝试在整个系统中进行级联合并
            self._try_cascade_merge()
        
        return result
    
    def _try_cascade_merge(self):
        """
        尝试级联合并 - 在整个系统中持续尝试合并直到无法继续
        """
        merged = True
        while merged:
            merged = False
            # 遍历所有桶，尝试找到可以合并的对
            buckets_list = list(self.buckets.values())
            for bucket in buckets_list:
                # 检查该桶是否还存在（可能已被合并删除）
                if bucket.bucket_id not in self.buckets:
                    continue
                
                buddy_bucket = self._find_buddy_bucket(bucket)
                if (buddy_bucket and 
                    bucket.local_depth == buddy_bucket.local_depth and
                    bucket.size() + buddy_bucket.size() <= self.bucket_size):
                    self._merge_buckets(bucket, buddy_bucket)
                    merged = True
                    break
    
    def _try_merge_bucket(self, bucket: Bucket):
        """
        尝试合并桶
        
        Args:
            bucket: 要检查合并的桶
        """
        # 如果局部深度为0，无法合并
        if bucket.local_depth == 0:
            return
        
        # 找到伙伴桶（buddy bucket）
        buddy_bucket = self._find_buddy_bucket(bucket)
        
        if buddy_bucket is None:
            return
        
        # 检查是否可以合并
        if (bucket.local_depth == buddy_bucket.local_depth and 
            bucket.size() + buddy_bucket.size() <= self.bucket_size):
            
            # 合并两个桶
            self._merge_buckets(bucket, buddy_bucket)
    
    def _find_buddy_bucket(self, bucket: Bucket) -> Optional[Bucket]:
        """
        找到伙伴桶
        
        Args:
            bucket: 当前桶
            
        Returns:
            Bucket: 伙伴桶，如果不存在则返回None
        """
        if bucket.local_depth == 0:
            return None
        
        # 在目录中找到指向该桶的第一个索引
        first_index = None
        for i, bucket_id in enumerate(self.directory):
            if bucket_id == bucket.bucket_id:
                first_index = i
                break
        
        if first_index is None:
            return None
        
        # 计算伙伴索引（翻转第local_depth位）
        buddy_index = first_index ^ (1 << (self.global_depth - bucket.local_depth))
        
        if buddy_index >= len(self.directory):
            return None
        
        buddy_bucket_id = self.directory[buddy_index]
        buddy_bucket = self.buckets.get(buddy_bucket_id)
        
        # 确保不是同一个桶
        if buddy_bucket and buddy_bucket.bucket_id != bucket.bucket_id:
            return buddy_bucket
        
        return None
    
    def _merge_buckets(self, bucket1: Bucket, bucket2: Bucket):
        """
        合并两个桶
        
        Args:
            bucket1: 第一个桶
            bucket2: 第二个桶
        """
        self.num_merges += 1
        
        # 将bucket2的记录移到bucket1
        for key, value in bucket2.get_all_records():
            bucket1.insert(key, value)
        
        # 减少局部深度
        bucket1.local_depth -= 1
        
        # 更新目录，将所有指向bucket2的指针改为指向bucket1
        for i in range(len(self.directory)):
            if self.directory[i] == bucket2.bucket_id:
                self.directory[i] = bucket1.bucket_id
        
        # 删除bucket2
        del self.buckets[bucket2.bucket_id]
        
        # 尝试缩减目录
        self._try_shrink_directory()
    
    def _try_shrink_directory(self):
        """
        尝试缩减目录大小
        """
        if self.global_depth == 0:
            return
        
        # 检查是否所有桶的局部深度都小于全局深度
        can_shrink = all(bucket.local_depth < self.global_depth 
                        for bucket in self.buckets.values())
        
        if not can_shrink:
            return
        
        # 缩减目录
        self.global_depth -= 1
        new_directory = []
        for i in range(0, len(self.directory), 2):
            new_directory.append(self.directory[i])
        self.directory = new_directory
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取统计信息
        
        Returns:
            dict: 统计信息字典
        """
        total_records = sum(bucket.size() for bucket in self.buckets.values())
        total_capacity = len(self.buckets) * self.bucket_size
        utilization = total_records / total_capacity if total_capacity > 0 else 0
        
        return {
            'global_depth': self.global_depth,
            'directory_size': len(self.directory),
            'num_buckets': len(self.buckets),
            'bucket_size': self.bucket_size,
            'total_records': total_records,
            'total_capacity': total_capacity,
            'space_utilization': utilization,
            'num_splits': self.num_splits,
            'num_merges': self.num_merges,
            'num_operations': self.num_operations,
        }
    
    def get_all_records(self) -> List[Tuple[Any, Any]]:
        """
        获取所有记录
        
        Returns:
            list: 所有记录的列表
        """
        all_records = []
        seen_buckets = set()
        
        for bucket_id in self.directory:
            if bucket_id not in seen_buckets:
                bucket = self.buckets[bucket_id]
                all_records.extend(bucket.get_all_records())
                seen_buckets.add(bucket_id)
        
        return all_records
    
    def __str__(self) -> str:
        """
        返回索引结构的字符串表示
        终端显示：只显示每个唯一桶的第一个目录项
        """
        result = []
        result.append(f"Global Depth: {self.global_depth}, Buckets: {len(self.buckets)}")
        result.append("Directory:")
        
        # 只显示每个桶第一次出现的目录项
        seen_buckets = set()
        for i, bucket_id in enumerate(self.directory):
            if bucket_id not in seen_buckets:
                bucket = self.buckets[bucket_id]
                prefix = format(i, f'0{self.global_depth}b') if self.global_depth > 0 else '0'
                result.append(f"  [{prefix}] -> {bucket}")
                seen_buckets.add(bucket_id)
        
        return '\n'.join(result)

