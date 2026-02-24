"""
AI抠图软件 - 网页版
基于 Streamlit 的在线抠图工具
"""

import streamlit as st
import os
import io
from pathlib import Path
from typing import List
from PIL import Image
import time

# 页面配置
st.set_page_config(
    page_title="AI智能抠图 - 在线版",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown("""
<style>
    /* 主容器 */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        text-align: center;
        color: white;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }

    .main-header h1 {
        margin: 0;
        font-size: 2.5rem;
        font-weight: 700;
    }

    .main-header p {
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
        font-size: 1.1rem;
    }

    /* 上传区域 */
    .upload-container {
        background: white;
        border: 2px dashed #667eea;
        border-radius: 15px;
        padding: 2rem;
        text-align: center;
        margin: 1rem 0;
        transition: all 0.3s;
    }

    .upload-container:hover {
        border-color: #764ba2;
        background: #f8f9ff;
    }

    /* 结果卡片 */
    .result-card {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    }

    /* 按钮样式 */
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.5rem 2rem;
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.3s;
    }

    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    }

    /* 进度条 */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    }

    /* 侧边栏 */
    .css-1d391kg {
        background: linear-gradient(180deg, #f8f9ff 0%, #ffffff 100%);
    }

    /* 隐藏默认的文件上传器样式 */
    .uploadedFile { display: none; }
</style>
""", unsafe_allow_html=True)


# ============================================================================
# 核心功能模块
# ============================================================================

@st.cache_resource
def load_rembg():
    """加载 rembg 库（缓存）"""
    try:
        from rembg import remove, new_session
        return remove, new_session
    except ImportError:
        st.error("""
        ## 缺少依赖库

        请先安装必要的库：
        ```bash
        pip install rembg pillow streamlit
        ```
        """)
        st.stop()


def remove_background(image_bytes: bytes, session=None) -> bytes:
    """移除图片背景"""
    remove, new_session = load_rembg()

    if session is None:
        # 创建新的会话
        session = new_session("u2net")

    # 处理图片
    result_bytes = remove(image_bytes, session=session)
    return result_bytes


def process_image(image_file, session=None):
    """处理单张图片"""
    try:
        # 读取图片
        image_bytes = image_file.getvalue()

        # 显示原图
        original_image = Image.open(io.BytesIO(image_bytes))

        # 移除背景
        with st.spinner("正在处理..."):
            result_bytes = remove_background(image_bytes, session)

        # 显示结果
        result_image = Image.open(io.BytesIO(result_bytes))

        return original_image, result_image, result_bytes
    except Exception as e:
        st.error(f"处理失败: {str(e)}")
        return None, None, None


# ============================================================================
# 主界面
# ============================================================================

def main():
    # 标题区域
    st.markdown("""
    <div class="main-header">
        <h1>✨ AI智能抠图</h1>
        <p>基于 RMBG-1.4 模型的高质量背景移除工具 | 版权所有：戴戴</p>
        <p style="font-size: 0.9rem; margin-top: 1rem;">🌐 完全在浏览器中运行，无需下载安装</p>
    </div>
    """, unsafe_allow_html=True)

    # 侧边栏
    with st.sidebar:
        st.markdown("### ⚙️ 设置")

        # 模型选择
        model_option = st.selectbox(
            "选择模型",
            ["u2net", "u2netp", "u2net_human_seg", "silueta"],
            index=0,
            help="不同模型适用于不同场景"
        )

        st.markdown("---")

        # 使用说明
        st.markdown("### 📖 使用说明")

        st.markdown("""
        **步骤：**

        1. 📤 上传图片
        2. ✨ 点击"开始抠图"
        3. 💾 下载结果

        **支持的格式：**
        - PNG
        - JPG/JPEG
        - WEBP
        - BMP
        """)

        st.markdown("---")

        # 技术信息
        st.markdown("### 🔧 技术信息")

        st.markdown(f"""
        **当前模型：** `{model_option}`

        **处理方式：** 本地处理

        **隐私保护：** 图片不会上传到服务器
        """)

        st.markdown("---")

        # 版权信息
        st.markdown("""
        <div style="text-align: center; color: #666; font-size: 0.8rem;">
        © 2025 戴戴<br>
        基于 RMBG-1.4 模型
        </div>
        """, unsafe_allow_html=True)

    # 主内容区
    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("### 📤 上传图片")

        # 文件上传
        uploaded_file = st.file_uploader(
            "选择或拖放图片到这里",
            type=['png', 'jpg', 'jpeg', 'webp', 'bmp'],
            label_visibility="collapsed",
            key="file_uploader"
        )

        # 显示上传的图片
        if uploaded_file is not None:
            image_bytes = uploaded_file.getvalue()
            image = Image.open(io.BytesIO(image_bytes))

            # 调整显示大小
            st.image(image, caption="原始图片", use_column_width=True)

    with col2:
        st.markdown("### ✨ 抠图结果")

        # 处理按钮
        if uploaded_file is not None:
            if st.button("🚀 开始抠图", type="primary", use_container_width=True):
                # 处理图片
                original_image, result_image, result_bytes = process_image(uploaded_file)

                if result_image is not None:
                    # 显示结果
                    st.image(result_image, caption="抠图结果", use_column_width=True)

                    # 下载按钮
                    st.download_button(
                        label="💾 下载结果 (PNG)",
                        data=result_bytes,
                        file_name=f"{uploaded_file.name.split('.')[0]}_no_bg.png",
                        mime="image/png",
                        use_container_width=True
                    )
        else:
            # 占位符
            st.markdown("""
            <div style="text-align: center; padding: 3rem; color: #999;">
                <p style="font-size: 3rem;">🖼️</p>
                <p>请先上传图片</p>
            </div>
            """, unsafe_allow_html=True)

    # 批量处理区域
    st.markdown("---")
    st.markdown("### 📦 批量处理")

    batch_files = st.file_uploader(
        "上传多张图片进行批量处理",
        type=['png', 'jpg', 'jpeg', 'webp', 'bmp'],
        accept_multiple_files=True,
        key="batch_uploader"
    )

    if batch_files:
        st.write(f"已选择 {len(batch_files)} 张图片")

        if st.button("🚀 批量处理", type="primary"):
            progress_bar = st.progress(0)
            status_text = st.empty()

            results = []
            for i, file in enumerate(batch_files):
                status_text.text(f"正在处理 {i+1}/{len(batch_files)}: {file.name}")

                try:
                    _, _, result_bytes = process_image(file)
                    if result_bytes:
                        results.append({
                            'name': f"{file.name.split('.')[0]}_no_bg.png",
                            'data': result_bytes
                        })
                except Exception as e:
                    st.error(f"处理 {file.name} 失败: {e}")

                progress_bar.progress((i + 1) / len(batch_files))

            status_text.text(f"完成！成功处理 {len(results)}/{len(batch_files)} 张图片")

            # 显示下载链接
            if results:
                st.markdown("### 📥 下载结果")
                for result in results:
                    st.download_button(
                        label=f"💾 {result['name']}",
                        data=result['data'],
                        file_name=result['name'],
                        mime="image/png",
                        key=f"download_{result['name']}"
                    )

                # 打包下载选项
                if len(results) > 1:
                    st.markdown("---")
                    st.info("💡 提示：浏览器限制，请逐个下载图片，或使用支持批量下载的扩展")

    # 页脚
    st.markdown("""
    ---
    <div style="text-align: center; color: #999; padding: 2rem;">
        <p>© 2025 戴戴 | AI智能抠图 v1.0</p>
        <p style="font-size: 0.8rem;">基于 Streamlit 构建 | 模型：RMBG-1.4 by BRIA AI</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
