"""
可视化模块
使用Graphviz生成索引结构图
"""

import os
from typing import List
from graphviz import Digraph
from PIL import Image
from src.hash_index import ExtendibleHash


class Visualizer:
    """
    可视化类，使用Graphviz生成索引结构图
    """
    
    def __init__(self, output_dir: str = "output/images"):
        """
        初始化可视化器
        
        Args:
            output_dir: 输出目录
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def draw_structure(self, hash_index: ExtendibleHash, filename: str = "hash_structure", 
                      title: str = None, file_format: str = 'png') -> str:
        """
        绘制当前索引结构图
        对于超大数据集，保存为文本日志而不是图片
        
        Args:
            hash_index: 可扩充散列索引对象
            filename: 输出文件名（不含扩展名）
            title: 图标题
            file_format: 输出格式（'png', 'pdf', 'svg'等）
            
        Returns:
            str: 输出文件路径
        """
        # 统计信息
        stats = hash_index.get_statistics()
        
        # 对于大数据集(目录项超过500或桶数超过200),保存为文本日志
        if stats['num_buckets'] > 200 or stats['directory_size'] > 500:
            return self._save_structure_as_text(hash_index, filename, title)
        
        # 创建有向图
        dot = Digraph(comment='Extendible Hash Structure')
        dot.attr(rankdir='LR')  # 从左到右布局
        dot.attr('node', shape='record')
        
        info_label = (f"Global Depth: {stats['global_depth']} | "
                     f"Buckets: {stats['num_buckets']} | "
                     f"Records: {stats['total_records']} | "
                     f"Utilization: {stats['space_utilization']:.2%}")
        
        # 设置图的属性，将标题和统计信息合并显示
        if title:
            combined_label = f"{title}\\n{info_label}"
        else:
            combined_label = info_label
        dot.attr(label=combined_label, fontsize='14', fontname='Arial', labelloc='t')
        
        # 绘制目录（桶地址表）
        directory_label = self._create_directory_label(hash_index)
        dot.node('directory', directory_label, shape='record', 
                style='filled', fillcolor='lightblue')
        
        # 绘制每个唯一的桶
        drawn_buckets = set()
        for bucket_id in hash_index.directory:
            if bucket_id not in drawn_buckets:
                bucket = hash_index.buckets[bucket_id]
                bucket_label = self._create_bucket_label(bucket)
                dot.node(f'bucket_{bucket_id}', bucket_label, shape='record',
                        style='filled', fillcolor='lightgreen')
                drawn_buckets.add(bucket_id)
        
        # 绘制从目录到桶的连接
        # 为了避免重复连接，只绘制每个桶的第一个指针
        bucket_first_index = {}
        for i, bucket_id in enumerate(hash_index.directory):
            if bucket_id not in bucket_first_index:
                bucket_first_index[bucket_id] = i
        
        for bucket_id, first_idx in bucket_first_index.items():
            # 计算有多少个目录项指向这个桶
            count = hash_index.directory.count(bucket_id)
            
            # 创建边标签 - 显示所有指向该桶的目录项前缀
            prefix = format(first_idx, f'0{hash_index.global_depth}b') if hash_index.global_depth > 0 else '0'
            if count > 1:
                # 显示第一个前缀和计数
                edge_label = f"{prefix}...(×{count})"
            else:
                edge_label = prefix
            
            # 使用端口名指定连接点，从directory的第first_idx个端口射出
            dot.edge(f'directory:p{first_idx}', f'bucket_{bucket_id}', label=edge_label)
        
        # 保存文件
        output_path = os.path.join(self.output_dir, filename)
        try:
            dot.render(output_path, format=file_format, cleanup=True)
            return f"{output_path}.{file_format}"
        except Exception as e:
            print(f"生成图片失败: {e}")
            print(f"将结构保存为文本日志...")
            return self._save_structure_as_text(hash_index, filename, title)
    
    def _create_directory_label(self, hash_index: ExtendibleHash) -> str:
        """
        创建目录的标签
        可视化图片：只显示每个唯一桶的第一个目录项
        
        Args:
            hash_index: 散列索引对象
            
        Returns:
            str: 目录标签
        """
        label_parts = ["{Directory|{"]
        
        # 只显示每个桶第一次出现的目录项
        seen_buckets = set()
        first = True
        for i, bucket_id in enumerate(hash_index.directory):
            if bucket_id not in seen_buckets:
                if not first:
                    label_parts.append("|")
                
                prefix = format(i, f'0{hash_index.global_depth}b') if hash_index.global_depth > 0 else '0'
                # 为每个条目添加端口名，格式: <port_name>label
                label_parts.append(f"<p{i}>{prefix}")
                seen_buckets.add(bucket_id)
                first = False
        
        label_parts.append("}}")
        return ''.join(label_parts)
    
    def _save_structure_as_text(self, hash_index: ExtendibleHash, filename: str, title: str = None) -> str:
        """
        将索引结构保存为文本日志（用于超大数据集）
        
        Args:
            hash_index: 散列索引对象
            filename: 输出文件名（不含扩展名）
            title: 标题
            
        Returns:
            str: 输出文件路径
        """
        output_path = os.path.join(self.output_dir, f"{filename}.txt")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            # 写入标题
            if title:
                f.write(f"{title}\n")
                f.write("=" * 80 + "\n\n")
            
            # 写入统计信息
            stats = hash_index.get_statistics()
            f.write("统计信息:\n")
            f.write(f"  全局深度: {stats['global_depth']}\n")
            f.write(f"  目录大小: {stats['directory_size']}\n")
            f.write(f"  桶数量: {stats['num_buckets']}\n")
            f.write(f"  记录总数: {stats['total_records']}\n")
            f.write(f"  总容量: {stats['total_capacity']}\n")
            f.write(f"  空间利用率: {stats['space_utilization']:.2%}\n")
            f.write(f"  分裂次数: {stats['num_splits']}\n")
            f.write(f"  合并次数: {stats['num_merges']}\n")
            f.write("\n" + "=" * 80 + "\n\n")
            
            # 写入索引结构（只显示每个桶的第一个目录项）
            f.write("索引结构:\n\n")
            f.write(str(hash_index))
            f.write("\n\n" + "=" * 80 + "\n\n")
            
            # 写入详细的桶信息
            f.write("详细桶信息:\n\n")
            seen_buckets = set()
            for i, bucket_id in enumerate(hash_index.directory):
                if bucket_id not in seen_buckets:
                    bucket = hash_index.buckets[bucket_id]
                    prefix = format(i, f'0{hash_index.global_depth}b') if hash_index.global_depth > 0 else '0'
                    count = hash_index.directory.count(bucket_id)
                    
                    f.write(f"[{prefix}] -> Bucket_{bucket_id} (LD:{bucket.local_depth}) [{bucket.size()}/{bucket.capacity}]")
                    if count > 1:
                        f.write(f" (×{count} 个目录项指向此桶)")
                    f.write("\n")
                    
                    # 显示记录
                    if bucket.size() > 0:
                        for key, value in bucket.records:
                            f.write(f"    - {key}: {value}\n")
                    else:
                        f.write(f"    (空桶)\n")
                    f.write("\n")
                    
                    seen_buckets.add(bucket_id)
        
        print(f"注意: 数据量较大({stats['num_buckets']}个桶, {stats['directory_size']}个目录项)")
        print(f"结构已保存为文本日志: {output_path}")
        
        return output_path
    
    def _create_bucket_label(self, bucket) -> str:
        """
        创建桶的标签
        
        Args:
            bucket: 桶对象
            
        Returns:
            str: 桶标签
        """
        # 桶头部信息
        header = f"Bucket {bucket.bucket_id}|LD:{bucket.local_depth}|{bucket.size()}/{bucket.capacity}"
        
        # 记录列表
        if bucket.size() == 0:
            records = "empty"
        else:
            # 显示所有记录
            record_strs = []
            for i, (key, value) in enumerate(bucket.records):
                # 转义特殊字符
                key_str = str(key).replace('|', '\\|').replace('{', '\\{').replace('}', '\\}')
                record_strs.append(key_str)
            records = "\\n".join(record_strs)
        
        return f"{{{header}|{records}}}"
    
    def draw_operation_sequence(self, operations: List[tuple], output_prefix: str = "step",
                               bucket_size: int = 3) -> List[str]:
        """
        绘制一系列操作的结构图序列
        
        Args:
            operations: 操作列表 [('insert', key, value), ('delete', key), ('search', key)]
            output_prefix: 输出文件前缀
            bucket_size: 桶大小
            
        Returns:
            list: 生成的图片文件路径列表
        """
        hash_index = ExtendibleHash(bucket_size=bucket_size)
        image_paths = []
        
        # 绘制初始状态
        title = "Initial State"
        path = self.draw_structure(hash_index, f"{output_prefix}_000", title=title)
        image_paths.append(path)
        
        # 执行每个操作并绘制
        for i, op in enumerate(operations, 1):
            op_type = op[0]
            
            if op_type == 'insert':
                key, value = op[1], op[2]
                hash_index.insert(key, value)
                title = f"Step {i}: Insert ({key}, {value})"
            elif op_type == 'delete':
                key = op[1]
                hash_index.delete(key)
                title = f"Step {i}: Delete {key}"
            elif op_type == 'search':
                key = op[1]
                result = hash_index.search(key)
                title = f"Step {i}: Search {key} → {result}"
            else:
                continue
            
            filename = f"{output_prefix}_{i:03d}"
            path = self.draw_structure(hash_index, filename, title=title)
            image_paths.append(path)
        
        return image_paths
    
    def generate_gif(self, image_paths: List[str], output_file: str = "animation.gif",
                    duration: int = 1000, loop: int = 0):
        """
        将图片序列合成GIF动画
        
        Args:
            image_paths: 图片文件路径列表
            output_file: 输出GIF文件名
            duration: 每帧显示时间（毫秒）
            loop: 循环次数（0表示无限循环）
        """
        if not image_paths:
            return
        
        # 读取所有图片
        images = []
        for path in image_paths:
            try:
                img = Image.open(path)
                images.append(img)
            except Exception as e:
                print(f"无法读取图片 {path}: {e}")
        
        if not images:
            return
        
        # 找出所有图片的最大宽度和高度
        max_width = max(img.width for img in images)
        max_height = max(img.height for img in images)
        
        # 将所有图片调整到相同尺寸（居中放置，空白部分填充白色）
        resized_images = []
        for img in images:
            # 创建白色背景的新图片
            new_img = Image.new('RGB', (max_width, max_height), 'white')
            # 计算居中位置
            x_offset = (max_width - img.width) // 2
            y_offset = (max_height - img.height) // 2
            # 将原图粘贴到新图片上
            new_img.paste(img, (x_offset, y_offset))
            resized_images.append(new_img)
        
        # 保存为GIF
        output_path = os.path.join(self.output_dir, output_file)
        resized_images[0].save(
            output_path,
            save_all=True,
            append_images=resized_images[1:],
            duration=duration,
            loop=loop
        )
        
        print(f"GIF动画已保存到: {output_path}")
    
    def draw_simple_text(self, hash_index: ExtendibleHash) -> str:
        """
        生成简单的文本形式的索引结构
        
        Args:
            hash_index: 散列索引对象
            
        Returns:
            str: 文本表示
        """
        return str(hash_index)
    
    def draw_comparison_chart(self, results: dict, output_file: str = "performance_comparison"):
        """
        绘制性能对比图表（使用matplotlib）
        
        Args:
            results: 性能测试结果字典
            output_file: 输出文件名
        """
        try:
            import matplotlib.pyplot as plt
            import matplotlib
            matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
            matplotlib.rcParams['axes.unicode_minus'] = False
            
            fig, axes = plt.subplots(2, 2, figsize=(12, 10))
            fig.suptitle('动态散列索引性能分析', fontsize=16)
            
            # 1. 插入性能
            if 'insert_times' in results:
                ax = axes[0, 0]
                sizes = results.get('sizes', [])
                times = results['insert_times']
                ax.plot(sizes, times, 'b-o', label='插入时间')
                ax.set_xlabel('记录数量')
                ax.set_ylabel('平均插入时间 (ms)')
                ax.set_title('插入性能')
                ax.legend()
                ax.grid(True)
            
            # 2. 查询性能
            if 'search_times' in results:
                ax = axes[0, 1]
                sizes = results.get('sizes', [])
                times = results['search_times']
                ax.plot(sizes, times, 'g-o', label='查询时间')
                ax.set_xlabel('记录数量')
                ax.set_ylabel('平均查询时间 (ms)')
                ax.set_title('查询性能')
                ax.legend()
                ax.grid(True)
            
            # 3. 空间利用率
            if 'utilizations' in results:
                ax = axes[1, 0]
                sizes = results.get('sizes', [])
                utils = results['utilizations']
                ax.plot(sizes, [u * 100 for u in utils], 'r-o', label='空间利用率')
                ax.set_xlabel('记录数量')
                ax.set_ylabel('空间利用率 (%)')
                ax.set_title('空间利用率')
                ax.legend()
                ax.grid(True)
            
            # 4. 目录和桶数量增长
            if 'num_buckets' in results:
                ax = axes[1, 1]
                sizes = results.get('sizes', [])
                buckets = results['num_buckets']
                depths = results.get('global_depths', [])
                
                ax2 = ax.twinx()
                line1 = ax.plot(sizes, buckets, 'b-o', label='桶数量')
                line2 = ax2.plot(sizes, depths, 'r-s', label='全局深度')
                
                ax.set_xlabel('记录数量')
                ax.set_ylabel('桶数量', color='b')
                ax2.set_ylabel('全局深度', color='r')
                ax.set_title('目录增长曲线')
                
                lines = line1 + line2
                labels = [line.get_label() for line in lines]
                ax.legend(lines, labels)
                ax.grid(True)
            
            plt.tight_layout()
            output_path = os.path.join(self.output_dir, f"{output_file}.png")
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            print(f"性能对比图已保存到: {output_path}")
            
        except ImportError:
            print("无法导入matplotlib，跳过性能图表生成")

