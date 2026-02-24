"""
AI抠图软件 - 核心功能模块
使用 rembg 库实现高质量背景移除
"""

import os
import sys
from PIL import Image
from typing import Optional, List, Tuple

# ============================================================================
# PyInstaller 打包修复 - 必须在所有其他导入之前执行
# ============================================================================

# 检测是否为打包环境
IS_FROZEN = getattr(sys, 'frozen', False)

# 设置用户缓存目录
def setup_cache_dir():
    """设置并返回缓存目录"""
    if sys.platform == 'win32':
        # Windows: 使用 APPDATA
        appdata = os.environ.get('APPDATA')
        if not appdata:
            appdata = os.path.expanduser('~')
        cache_dir = os.path.join(appdata, 'bg-remover', 'cache')
    elif sys.platform == 'darwin':
        # macOS: 使用 Library/Caches
        cache_dir = os.path.expanduser('~/Library/Caches/bg-remover')
    else:
        # Linux: 使用 .cache
        cache_dir = os.path.expanduser('~/.cache/bg-remover')

    # 确保目录存在
    try:
        os.makedirs(cache_dir, exist_ok=True)
    except Exception:
        # 如果无法创建缓存目录，使用临时目录
        import tempfile
        cache_dir = os.path.join(tempfile.gettempdir(), 'bg-remover-cache')
        os.makedirs(cache_dir, exist_ok=True)

    return cache_dir

# 设置缓存目录
CACHE_DIR = setup_cache_dir()

# 设置必要的环境变量
os.environ['XDG_CACHE_HOME'] = CACHE_DIR
os.environ['POOCH_CACHE_DIR'] = CACHE_DIR

if sys.platform == 'win32':
    # Windows 特殊处理
    if not os.environ.get('USERPROFILE'):
        os.environ['USERPROFILE'] = os.path.expanduser('~')
    if not os.environ.get('APPDATA'):
        os.environ['APPDATA'] = os.path.join(os.environ.get('USERPROFILE', '~'), 'AppData', 'Roaming')

# ============================================================================
# PyInstaller 打包修复：处理 pymatting 元数据缺失问题
# ============================================================================
try:
    import importlib.metadata as _importlib_metadata
    _original_version = _importlib_metadata.version

    def _patched_version(name: str):
        try:
            return _original_version(name)
        except Exception:
            return "1.0.0"

    _importlib_metadata.version = _patched_version
    import importlib
    importlib.metadata = _importlib_metadata
except Exception:
    pass

# ============================================================================
# 修复 pooch 库的文件处理问题
# ============================================================================
try:
    import pooch

    # 保存原始函数
    _original_retrieve = pooch.retrieve

    def _patched_retrieve(url, *args, **kwargs):
        """修复后的 pooch.retrieve 函数"""
        # 确保 path 参数存在且有效
        if 'path' not in kwargs or kwargs.get('path') is None:
            kwargs['path'] = CACHE_DIR

        # 确保 fname 参数存在
        if 'fname' not in kwargs or kwargs.get('fname') is None:
            # 从 URL 提取文件名
            from urllib.parse import urlparse
            parsed = urlparse(url)
            fname = os.path.basename(parsed.path)
            if not fname or fname == '':
                fname = 'model.bin'
            kwargs['fname'] = fname

        try:
            return _original_retrieve(url, *args, **kwargs)
        except Exception as e:
            # 如果仍然失败，尝试手动下载
            print(f"使用备用下载方法...")
            import requests
            from pathlib import Path

            fname = kwargs.get('fname', os.path.basename(urlparse(url).path))
            local_path = Path(kwargs['path']) / fname

            # 下载文件
            response = requests.get(url, stream=True, timeout=30)
            response.raise_for_status()

            # 写入文件
            local_path.parent.mkdir(parents=True, exist_ok=True)
            with open(local_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            return str(local_path)

    # 替换函数
    pooch.retrieve = _patched_retrieve

except Exception as e:
    print(f"警告: 无法修复 pooch: {e}")
    pass

# ============================================================================
# 修复 filelock 库的问题（如果存在）
# ============================================================================
try:
    import filelock
    import tempfile

    # 确保临时目录可写
    tmpdir = os.path.join(CACHE_DIR, 'tmp')
    os.makedirs(tmpdir, exist_ok=True)
    tempfile.tempdir = tmpdir
except Exception:
    pass

# ============================================================================
# 现在可以安全导入 rembg
# ============================================================================
from rembg import remove, new_session


class BackgroundRemover:
    """背景移除器 - 使用 rembg 库"""

    # 使用 u2net 模型（效果好，速度快）
    MODEL_NAME = "u2net"

    def __init__(self):
        """初始化背景移除器"""
        self.session = None
        self._load_model()

    def _load_model(self):
        """加载模型"""
        print(f"正在加载模型 {self.MODEL_NAME}...")
        print(f"模型缓存目录: {CACHE_DIR}")

        try:
            # 尝试加载模型
            self.session = new_session(self.MODEL_NAME)
            print("模型加载成功!")
        except Exception as e:
            print(f"模型加载失败: {e}")
            print("\n提示:")
            print("1. 请确保已连接网络（首次运行需要下载模型）")
            print("2. 请确保有写入用户目录的权限")
            print(f"3. 模型将下载到: {CACHE_DIR}")
            raise

    def process(self, image: Image.Image) -> Image.Image:
        """
        处理单张图片，移除背景

        Args:
            image: PIL Image 对象

        Returns:
            背景透明的新图片
        """
        # 将 PIL Image 转换为 bytes
        import io
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format='PNG')
        img_bytes = img_byte_arr.getvalue()

        # 使用 rembg 移除背景
        result_bytes = remove(img_bytes, session=self.session)

        # 转换回 PIL Image
        result = Image.open(io.BytesIO(result_bytes))
        return result

    def process_file(self, input_path: str, output_path: str) -> bool:
        """
        处理图片文件

        Args:
            input_path: 输入图片路径
            output_path: 输出图片路径

        Returns:
            是否成功
        """
        try:
            with open(input_path, 'rb') as f:
                input_data = f.read()

            output_data = remove(input_data, session=self.session)

            # 确保输出目录存在
            os.makedirs(os.path.dirname(output_path), exist_ok=True)

            with open(output_path, 'wb') as f:
                f.write(output_data)

            return True
        except Exception as e:
            print(f"处理失败 {input_path}: {e}")
            return False

    def process_batch(
        self,
        input_paths: List[str],
        output_dir: str,
        progress_callback: Optional[callable] = None
    ) -> Tuple[int, int]:
        """
        批量处理图片

        Args:
            input_paths: 输入图片路径列表
            output_dir: 输出目录
            progress_callback: 进度回调函数 (current, total, success_count)

        Returns:
            (成功数量, 总数量)
        """
        os.makedirs(output_dir, exist_ok=True)
        success_count = 0

        for i, input_path in enumerate(input_paths):
            filename = os.path.basename(input_path)
            name, _ = os.path.splitext(filename)
            output_path = os.path.join(output_dir, f"{filename}")

            if self.process_file(input_path, output_path):
                success_count += 1

            if progress_callback:
                progress_callback(i + 1, len(input_paths), success_count)

        return success_count, len(input_paths)


def test():
    """测试函数"""
    remover = BackgroundRemover()

    # 创建测试图片
    test_image = Image.new("RGB", (500, 500), (255, 0, 0))
    result = remover.process(test_image)
    result.save("outputs/test_result.png")
    print("测试完成!")


if __name__ == "__main__":
    test()
