# GPT 娘 · Silver Dragon

社区共创角色的非官方 Live2D 实现，提供运行模型、分层 PSD、绑定脚本和交互预览。与 OpenAI 无隶属关系。

[观看 20 秒竖屏展示](media/GPT-Dragon-Short.mp4) · [中文字幕](media/GPT-Dragon-Short.srt) · [模型入口](GPT-Dragon/GPT.model3.json)

<img src="media/GPT-Dragon-Cover.png" width="300" alt="银白龙角、紫色眼睛的 GPT 娘">

## 直接使用

下载完整仓库，保留 GPT-Dragon 文件夹内的相对路径。在兼容的播放器中打开 GPT.model3.json。包含待机、面部演示和 Smile、Wink、Quiet、Joy 四个表情。已在 Windows 上使用 live2d-py 测试，尚未验证 VTube Studio。

![九种面部姿态](media/Faces.png)

## 交互预览

在 Windows 和 Python 3.12 下，从仓库根目录运行以下 PowerShell 命令。需要 OpenGL 图形环境。

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build/preview.py
~~~

移动鼠标控制视线与头部，滚轮缩放。按住空格模拟说话，按住 1 至 4 分别微笑、眨单眼、闭眼、闭眼笑。Esc 退出。没有麦克风输入或摄像头追踪。

## 修改与构建

Source/GPT.psd 包含 19 个图层，Source/layers 保存拆件，Source/GPT.rig.json 记录网格。修改 PSD 后需要手动同步对应的构建输入图。构建会覆盖现有模型和 PSD，请在副本中进行。

安装 Node.js、Git 及上面的 Python 依赖，再运行以下命令。绑定生成依赖 [image2live2d](https://github.com/Wzhang3912/image2live2d) 的 0.2.0 接口。无需重建即可使用仓库内模型。

~~~powershell
cd build
npm ci
git clone https://github.com/Wzhang3912/image2live2d.git image2live2d-main
node pack.cjs
..\.venv\Scripts\python.exe rig.py
..\.venv\Scripts\python.exe acting.py
~~~

rig.py 还会生成实验性的 CMO3，未经官方编辑器验证。要重新渲染无声短片，在 build 目录依次运行 node reel/art.cjs 和 ..\.venv\Scripts\python.exe reel/film.py，需要 FFmpeg、微软雅黑和 Noto Serif SC。成片配乐未作为独立音源提供。

## 共创来源与许可

角色形象源于网友共创。本项目使用投稿者提供的 AI 辅助参考图制作模型，负责拆件、绑定、表情和展示。原始共创者名单尚待补全，欢迎通过 Issues 提供原帖和署名信息。

[MIT](LICENSE) 仅适用于本项目原创的 Python 和 JavaScript 代码。角色设计、图稿、贴图、PSD、模型及动作数据、视频、字幕和音频不纳入 MIT 许可。相关权利归各自权利人，本项目不代表共创者授予商用、再分发或改编许可。第三方依赖遵循各自许可。
