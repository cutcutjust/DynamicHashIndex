"""
桶类定义
用于存储实际的键值对记录
"""


class Bucket:
    """
    桶类，存储实际的键值对记录
    """
    
    _bucket_counter = 0  # 类变量，用于生成唯一的桶ID
    
    def __init__(self, capacity: int, local_depth: int = 0, bucket_id: int = None):
        """
        初始化桶
        
        Args:
            capacity: 桶容量（能存储的记录数）
            local_depth: 局部深度
            bucket_id: 桶编号（如果不指定则自动生成）
        """
        if bucket_id is None:
            self.bucket_id = Bucket._bucket_counter
            Bucket._bucket_counter += 1
        else:
            self.bucket_id = bucket_id
            
        self.local_depth = local_depth
        self.capacity = capacity
        self.records = []  # 存储记录列表 [(key, value), ...]
        self.overflow_bucket = None  # 溢出桶指针（可选）
    
    @classmethod
    def reset_counter(cls):
        """
        重置桶计数器（用于创建新的索引结构时调用）
        """
        cls._bucket_counter = 0
    
    def is_full(self) -> bool:
        """
        判断桶是否已满
        
        Returns:
            bool: 桶已满返回True，否则返回False
        """
        return len(self.records) >= self.capacity
    
    def is_empty(self) -> bool:
        """
        判断桶是否为空
        
        Returns:
            bool: 桶为空返回True，否则返回False
        """
        return len(self.records) == 0
    
    def insert(self, key, value) -> bool:
        """
        插入记录到桶中
        
        Args:
            key: 键
            value: 值
            
        Returns:
            bool: 插入成功返回True，桶已满返回False
        """
        # 检查键是否已存在，如果存在则更新值
        for i, (k, v) in enumerate(self.records):
            if k == key:
                self.records[i] = (key, value)
                return True
        
        # 如果桶未满，插入新记录
        if not self.is_full():
            self.records.append((key, value))
            return True
        
        # 桶已满，插入失败
        return False
    
    def delete(self, key) -> bool:
        """
        从桶中删除记录
        
        Args:
            key: 要删除的键
            
        Returns:
            bool: 删除成功返回True，键不存在返回False
        """
        for i, (k, v) in enumerate(self.records):
            if k == key:
                self.records.pop(i)
                return True
        return False
    
    def search(self, key):
        """
        在桶中查找记录
        
        Args:
            key: 要查找的键
            
        Returns:
            value: 找到则返回对应的值，否则返回None
        """
        for k, v in self.records:
            if k == key:
                return v
        return None
    
    def get_all_records(self) -> list:
        """
        获取桶中所有记录
        
        Returns:
            list: 所有记录的列表
        """
        return self.records.copy()
    
    def clear(self):
        """
        清空桶中所有记录
        """
        self.records = []
    
    def size(self) -> int:
        """
        返回桶中记录的数量
        
        Returns:
            int: 记录数量
        """
        return len(self.records)
    
    def __str__(self) -> str:
        """
        返回桶的字符串表示
        """
        records_str = ', '.join([f"{k}" for k, v in self.records])
        return f"Bucket_{self.bucket_id} (LD:{self.local_depth}) [{self.size()}/{self.capacity}] {{{records_str}}}"
    
    def __repr__(self) -> str:
        return self.__str__()

