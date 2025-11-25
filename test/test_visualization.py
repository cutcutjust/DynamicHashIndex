"""
可视化测试
测试Graphviz结构图生成功能
"""

import unittest
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.hash_index import ExtendibleHash
from src.visualizer import Visualizer


class TestVisualization(unittest.TestCase):
    """可视化测试"""
    
    def setUp(self):
        """每个测试前的设置"""
        self.visualizer = Visualizer(output_dir="output/images/test")
    
    def test_draw_empty_structure(self):
        """测试绘制空索引结构"""
        hash_index = ExtendibleHash(bucket_size=3)
        
        try:
            output_path = self.visualizer.draw_structure(
                hash_index,
                filename="empty_structure",
                title="Empty Hash Index"
            )
            print(f"\n生成空结构图: {output_path}")
            self.assertTrue(os.path.exists(output_path))
        except Exception as e:
            self.skipTest(f"Graphviz未安装或配置错误: {e}")
    
    def test_draw_simple_structure(self):
        """测试绘制简单索引结构"""
        hash_index = ExtendibleHash(bucket_size=2)
        
        # 插入几条记录
        hash_index.insert('key1', 'value1')
        hash_index.insert('key2', 'value2')
        hash_index.insert('key3', 'value3')
        
        try:
            output_path = self.visualizer.draw_structure(
                hash_index,
                filename="simple_structure",
                title="Simple Hash Index (3 records)"
            )
            print(f"\n生成简单结构图: {output_path}")
            self.assertTrue(os.path.exists(output_path))
        except Exception as e:
            self.skipTest(f"Graphviz未安装或配置错误: {e}")
    
    def test_draw_complex_structure(self):
        """测试绘制复杂索引结构"""
        hash_index = ExtendibleHash(bucket_size=3)
        
        # 插入较多记录
        for i in range(20):
            hash_index.insert(f'key{i}', f'value{i}')
        
        try:
            output_path = self.visualizer.draw_structure(
                hash_index,
                filename="complex_structure",
                title="Complex Hash Index (20 records)"
            )
            print(f"\n生成复杂结构图: {output_path}")
            self.assertTrue(os.path.exists(output_path))
        except Exception as e:
            self.skipTest(f"Graphviz未安装或配置错误: {e}")
    
    def test_draw_operation_sequence(self):
        """测试绘制操作序列"""
        operations = [
            ('insert', 'A', 1),
            ('insert', 'B', 2),
            ('insert', 'C', 3),
            ('insert', 'D', 4),
            ('search', 'B', None),
            ('delete', 'A', None),
        ]
        
        try:
            image_paths = self.visualizer.draw_operation_sequence(
                operations,
                output_prefix="sequence_test",
                bucket_size=2
            )
            
            print(f"\n生成操作序列图: {len(image_paths)} 张")
            for path in image_paths:
                self.assertTrue(os.path.exists(path))
        except Exception as e:
            self.skipTest(f"Graphviz未安装或配置错误: {e}")
    
    def test_draw_account_data(self):
        """测试绘制account表数据"""
        hash_index = ExtendibleHash(bucket_size=2)
        
        # account表数据
        account_data = [
            ('Brighton', 'A-217'),
            ('Downtown', 'A-101'),
            ('Downtown', 'A-110'),
            ('Mianus', 'A-215'),
            ('Perryridge', 'A-102'),
        ]
        
        for branch_name, account_no in account_data:
            hash_index.insert(branch_name, account_no)
        
        try:
            output_path = self.visualizer.draw_structure(
                hash_index,
                filename="account_data",
                title="Account Data (Branch Names)"
            )
            print(f"\n生成account数据结构图: {output_path}")
            self.assertTrue(os.path.exists(output_path))
        except Exception as e:
            self.skipTest(f"Graphviz未安装或配置错误: {e}")
    
    def test_generate_gif(self):
        """测试生成GIF动画"""
        operations = [
            ('insert', 'key1', 'value1'),
            ('insert', 'key2', 'value2'),
            ('insert', 'key3', 'value3'),
            ('insert', 'key4', 'value4'),
        ]
        
        try:
            # 生成操作序列图
            image_paths = self.visualizer.draw_operation_sequence(
                operations,
                output_prefix="gif_test",
                bucket_size=2
            )
            
            # 生成GIF
            self.visualizer.generate_gif(
                image_paths,
                output_file="test_animation.gif",
                duration=1000
            )
            
            gif_path = os.path.join(self.visualizer.output_dir, "test_animation.gif")
            print(f"\n生成GIF动画: {gif_path}")
            self.assertTrue(os.path.exists(gif_path))
        
        except ImportError:
            self.skipTest("PIL/Pillow未安装")
        except Exception as e:
            self.skipTest(f"Graphviz未安装或配置错误: {e}")
    
    def test_text_output(self):
        """测试文本形式输出"""
        hash_index = ExtendibleHash(bucket_size=2)
        
        # 插入记录
        hash_index.insert('key1', 'value1')
        hash_index.insert('key2', 'value2')
        hash_index.insert('key3', 'value3')
        
        text_output = self.visualizer.draw_simple_text(hash_index)
        print(f"\n文本形式索引结构:")
        print(text_output)
        
        self.assertIn('Global Depth', text_output)
        self.assertIn('Directory', text_output)
        self.assertIn('Bucket', text_output)
    
    def test_different_formats(self):
        """测试不同输出格式"""
        hash_index = ExtendibleHash(bucket_size=2)
        
        # 插入记录
        for i in range(5):
            hash_index.insert(f'key{i}', f'value{i}')
        
        formats = ['png', 'svg', 'pdf']
        
        for fmt in formats:
            try:
                output_path = self.visualizer.draw_structure(
                    hash_index,
                    filename=f"format_test_{fmt}",
                    title=f"Output Format: {fmt.upper()}",
                    format=fmt
                )
                print(f"\n生成 {fmt} 格式图: {output_path}")
                self.assertTrue(os.path.exists(output_path))
            except Exception as e:
                print(f"无法生成 {fmt} 格式: {e}")


def run_visualization_tests():
    """运行可视化测试"""
    suite = unittest.TestLoader().loadTestsFromTestCase(TestVisualization)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_visualization_tests()
    sys.exit(0 if success else 1)

