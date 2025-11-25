"""
散列函数模块
提供多种散列方法
"""

import hashlib


class HashFunction:
    """
    散列函数类，提供多种散列方法
    """
    
    @staticmethod
    def simple_hash(key, max_value: int = 2**32) -> int:
        """
        简单散列函数（使用Python内置hash）
        
        Args:
            key: 键（可以是任何可哈希类型）
            max_value: 散列值的最大范围
            
        Returns:
            int: 散列值 [0, max_value-1]
        """
        # 将键转换为字符串
        key_str = str(key)
        
        # 使用Python内置hash函数
        hash_value = hash(key_str)
        
        # 确保结果为正数并在指定范围内
        return abs(hash_value) % max_value
    
    @staticmethod
    def python_hash(key) -> int:
        """
        使用Python内置hash函数
        
        Args:
            key: 键
            
        Returns:
            int: 32位散列值
        """
        key_str = str(key)
        hash_value = hash(key_str)
        # 转换为32位无符号整数
        return abs(hash_value) & 0xFFFFFFFF
    
    @staticmethod
    def md5_hash(key) -> int:
        """
        使用MD5散列函数
        
        Args:
            key: 键
            
        Returns:
            int: 32位散列值
        """
        key_str = str(key).encode('utf-8')
        md5_obj = hashlib.md5(key_str)
        # 取MD5结果的前4个字节转换为整数
        hash_bytes = md5_obj.digest()[:4]
        return int.from_bytes(hash_bytes, byteorder='big')
    
    @staticmethod
    def custom_hash(key) -> int:
        """
        自定义散列函数（使用多项式滚动哈希和位混淆）
        
        Args:
            key: 键
            
        Returns:
            int: 32位散列值
        """
        key_str = str(key)
        hash_value = 0
        
        # 使用多项式滚动哈希，选择较大的质数以获得更好的分布
        prime = 16777619  # FNV prime
        hash_value = 2166136261  # FNV offset basis
        
        for char in key_str:
            hash_value = ((hash_value ^ ord(char)) * prime) & 0xFFFFFFFF
        
        # 位混淆以改善分布
        hash_value = ((hash_value >> 16) ^ hash_value) & 0xFFFFFFFF
        hash_value = (hash_value * 0x85ebca6b) & 0xFFFFFFFF
        hash_value = ((hash_value >> 13) ^ hash_value) & 0xFFFFFFFF
        hash_value = (hash_value * 0xc2b2ae35) & 0xFFFFFFFF
        hash_value = ((hash_value >> 16) ^ hash_value) & 0xFFFFFFFF
        
        return hash_value
    
    @staticmethod
    def get_prefix(hash_value: int, depth: int, total_bits: int = 32) -> int:
        """
        获取散列值的前depth位作为前缀
        
        Args:
            hash_value: 散列值
            depth: 需要提取的位数
            total_bits: 散列值的总位数（默认32位）
            
        Returns:
            int: 前缀值
        """
        if depth == 0:
            return 0
        # 右移以获取高位
        shift = total_bits - depth
        return hash_value >> shift
    
    @staticmethod
    def get_binary_string(value: int, bits: int) -> str:
        """
        将整数转换为指定位数的二进制字符串
        
        Args:
            value: 整数值
            bits: 位数
            
        Returns:
            str: 二进制字符串
        """
        return format(value, f'0{bits}b')


# 默认使用的散列函数
def default_hash(key) -> int:
    """
    默认散列函数 - 使用MD5散列以获得最佳分布
    
    Args:
        key: 键
        
    Returns:
        int: 32位散列值
    """
    # 使用MD5散列函数，提供密码学级别的均匀分布
    return HashFunction.md5_hash(key)


def get_prefix(hash_value: int, depth: int) -> int:
    """
    获取散列值前缀的便捷函数
    
    Args:
        hash_value: 散列值
        depth: 深度
        
    Returns:
        int: 前缀值
    """
    return HashFunction.get_prefix(hash_value, depth)

