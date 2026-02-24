# ✨ AI智能抠图 - 在线版

基于 RMBG-1.4 模型的高质量背景移除工具，完全在浏览器中运行。

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://ai-remover-web.streamlit.app)

## ✨ 功能特点

- 🌐 **网页界面**：无需下载安装，浏览器中直接使用
- ⚡ **高质量抠图**：使用 RMBG-1.4 AI 模型
- 📦 **批量处理**：支持同时处理多张图片
- 💻 **跨平台**：任何设备都能使用
- 🔒 **隐私保护**：本地处理，图片不上传服务器
- 🎨 **现代化UI**：渐变色设计，美观易用

## 🚀 快速开始

### 在线使用

直接访问：[https://ai-remover-web.streamlit.app](https://ai-remover-web.streamlit.app)

### 本地运行

```bash
# 克隆仓库
git clone https://github.com/your-username/ai-remover-web.git
cd ai-remover-web

# 安装依赖
pip install -r requirements.txt

# 运行
streamlit run web_app.py
```

## 📖 使用说明

1. 点击"上传图片"选择要处理的图片
2. 点击"开始抠图"按钮
3. 等待处理完成后下载结果

**支持的格式：** PNG, JPG, JPEG, WEBP, BMP

## 🛠️ 技术栈

- **前端**：[Streamlit](https://streamlit.io/)
- **AI 模型**：[RMBG-1.4](https://huggingface.co/briaai/RMBG-1.4) by [BRIA AI](https://bria.ai/)
- **图像处理**：[Pillow](https://pillow.readthedocs.io/)
- **推理引擎**：[ONNX Runtime](https://onnxruntime.ai/)

## 📝 部署

### Streamlit Cloud（推荐）

1. Fork 本仓库到你的 GitHub 账户
2. 访问 [Streamlit Cloud](https://share.streamlit.io)
3. 点击"Deploy now"连接你的 GitHub
4. 选择本仓库并部署

### 其他平台

也可以部署到：
- [Hugging Face Spaces](https://huggingface.co/spaces)
- [Railway](https://railway.app/)
- [Render](https://render.com/)

## 📄 许可证

版权所有 © 2025 戴戴

RMBG-1.4 模型由 BRIA AI 提供，仅供个人学习和研究使用。

## 🙏 致谢

- [BRIA AI](https://bria.ai/) - RMBG-1.4 模型
- [rembg](https://github.com/danielgatis/rembg) - 背景移除库
- [Streamlit](https://streamlit.io/) - Web 应用框架
