<p align="center"><img src="../estante_x/web/icono.svg" width="110" alt="Estante X 标志"></p>

<h1 align="center">Estante X</h1>

<p align="center"><a href="../README.md">Español</a> · <a href="README.en.md">English</a> · <b>中文</b> · <a href="README.hi.md">हिन्दी</a> · <a href="README.ar.md">العربية</a> · <a href="README.fr.md">Français</a> · <a href="README.pt.md">Português (Brasil)</a> · <a href="README.ja.md">日本語</a> · <a href="README.ru.md">Русский</a></p>

> 本译文由西班牙语手册自动翻译而来，可能有错误。如果你的母语是中文，非常欢迎指正：请在 GitHub 上提交 issue 或 pull request。源代码、文件名和文件夹名均为西班牙语。

一款适用于 Linux 和 Windows 的游戏启动器，把你的游戏库摆在一个 3D 书架上。它汇集 Steam、Lutris、Heroic（Epic、GOG、Amazon）、模拟器以及你自己的可执行程序；记录你的游玩、用成就和每周挑战奖励你、用手柄保存截图和片段、可以用手机遥控，还能借助 Moonlight 在另一台设备上游玩。家里每个人都有自己的档案，包括各自的进度、笔记和语言：界面支持西班牙语、英语、普通话、印地语、阿拉伯语、法语、巴西葡萄牙语、日语和俄语。

它为搭载 KDE Plasma 的 Arch Linux 设计，可在任何装有 Python 3.10 或更高版本和 Qt 6 的发行版上运行；Debian 和 Ubuntu 有 `.deb` 软件包。Windows 版本已准备就绪，但尚未在真实电脑上测试。遥控提供 Android、Linux 和 Windows 应用。

> **1.0 版：** 远程控制、通过 Sunshine 和 Moonlight 串流以及多台电脑之间的同步在此版本中隐藏，将在未来的更新中回归。作为补充，现在一切都可以用手柄操作：设置、游戏编辑器以及浏览器中的指针。

![书架](capturas/estanteria.jpg)

> 截图中的游戏均为虚构，封面为演示而生成。大部分截图显示的是西班牙语界面。

## 目录

1. [截图](#截图)
2. [安装](#安装)
3. [快速上手](#快速上手)
4. [使用手册](#使用手册)
5. [操作方式](#操作方式)
6. [数据保存位置](#数据保存位置)
7. [如何修改 Estante X](#如何修改-estante-x)
8. [常见问题](#常见问题)
9. [许可证](#许可证)

## 截图

| | |
|---|---|
| ![英语界面](capturas/idioma-en.jpg) 英语界面 | ![阿拉伯语界面](capturas/idioma-ar.jpg) 阿拉伯语，从右到左 |
| ![日语界面](capturas/idioma-ja.jpg) 日语 | ![西里尔键盘](capturas/idioma-ru.jpg) 俄语，带西里尔字母屏幕键盘 |
| ![霓虹主题](capturas/tema-neon.jpg) 霓虹主题 | ![白天的极简主题](capturas/tema-minimalista.jpg) 极简主题，白天氛围 |
| ![黄昏的木质主题](capturas/tema-madera-atardecer.jpg) 黄昏的木质主题 | ![游戏菜单](capturas/menu-juego.jpg) 游戏菜单，可用手柄操作 |
| ![成就](capturas/logros.jpg) 成就与等级 | ![统计](capturas/estadisticas.jpg) 统计 |
| ![图库](capturas/galeria.jpg) 带相框的截图图库 | ![带相框的截图](capturas/captura-enmarcada.jpg) 截图查看器 |
| ![加载画面](capturas/pantalla-de-carga.jpg) 加载画面 | ![成就提示](capturas/aviso-logro.jpg) 成就解锁提示 |
| ![屏幕键盘](capturas/teclado.jpg) 屏幕键盘 | ![快捷菜单](capturas/menu-rapido.jpg) 手柄快捷菜单 |
| ![内置浏览器](capturas/navegador.jpg) 带标签页的内置浏览器 | ![设置](capturas/ajustes.png) 设置 |
| ![本周挑战](capturas/retos.jpg) 本周挑战 | ![轮盘](capturas/ruleta.jpg) 轮盘：玩哪个？ |
| ![图库中的片段](capturas/galeria-clips.jpg) 图库中的片段和截图 | ![遥控二维码](capturas/codigo-qr.jpg) 遥控二维码 |
| ![选择档案](capturas/perfiles.jpg) 启动时选择档案 | ![档案 PIN](capturas/pin.jpg) 每个档案可选的 PIN |
| ![展柜](capturas/vitrina.jpg) 展柜视图：打开的盒子和光盘 | ![笔记和时长](capturas/nota-y-duracion.jpg) 游戏笔记和通关时长 |
| ![新游戏](capturas/nuevos.jpg) 发现的新游戏，由你决定 | ![节日装饰](capturas/temporada.jpg) 节日装饰（万圣节） |
| ![启动动画](capturas/arranque.jpg) 启动动画 | <img src="capturas/remoto-escritorio.png" width="260" alt="Estante X 遥控"> Estante X 遥控：在另一台电脑上选择 PC |
| ![年度回顾](capturas/resumen-del-anio.jpg) 年度回顾 | ![愿望单](capturas/lista-de-deseos.jpg) 带价格的愿望单 |
| ![游戏存档](capturas/partidas-guardadas.jpg) 存档备份 | ![性能诊断](capturas/diagnostico.jpg) 性能诊断（F3） |
| ![单个游戏的性能设置](capturas/rendimiento.png) 单个游戏的性能设置 | <img src="capturas/control-remoto.png" width="260" alt="用手机遥控"> 用手机遥控 |

## 安装

### 系统要求

| 必需 | 用途 |
|---|---|
| Python 3.10 及以上 | 运行 Estante X |
| PyQt6 与 PyQt6-WebEngine | 窗口、书架和浏览器 |
| psutil 与 Pillow（仅 Windows，已包含在安装程序中） | 跟踪运行中的游戏并截图 |

| 可选 | 用途 |
|---|---|
| python-evdev | 游戏运行时（截图）和浏览器中使用手柄 |
| spectacle | 在 KDE Plasma 中截图（也可用 grim、gnome-screenshot 或 ImageMagick） |
| gpu-screen-recorder 与 ffmpeg | 录制最后几秒的片段及其缩略图；ffmpeg 还用于保存 Steam 预告片 |
| yt-dlp | 来自 YouTube 等网站的背景视频 |
| python-yaml（PyYAML） | 存档备份（读取 Ludusavi 的游戏列表） |
| noto-fonts 与 noto-fonts-cjk | 以中文、日语、印地语和阿拉伯语显示界面 |
| Sunshine | 通过 Moonlight 在另一台设备上游玩 |
| gamemode、mangohud、gamescope | 单个游戏的性能选项 |
| retroarch 及其核心 | 模拟器游戏 |
| Steam、Lutris、Heroic | 导入它们的游戏库 |

### 使用安装脚本（推荐）

```bash
git clone https://github.com/ArukouFX/estante-x.git
cd estante-x
./instalar.sh                  # 登录时自动启动
./instalar.sh --sin-autoinicio # 不自动启动
```

安装脚本会识别你的系统：

- **Arch 及其衍生版**（pacman）：安装 `python-pyqt6` 和 `python-pyqt6-webengine`，并提供可选软件包。
- **Debian、Ubuntu 及其衍生版**（apt）：安装 `python3-pyqt6` 和 `python3-pyqt6.qtwebengine`，并提供 `python3-evdev`、`gamemode` 和 `mangohud`。
- **其他发行版**：在仓库中创建 `.venv` 虚拟环境，并用 pip 安装依赖。

随后它会在 `~/.local/bin` 创建 `estante-x` 命令、应用菜单项，以及（如果没有使用 `--sin-autoinicio`）开机自启。

Estante X 从仓库文件夹运行：安装后不要移动或删除该文件夹。更新时运行 `git pull`，或使用 **+ > 检查更新**。

### 作为 Arch 软件包

仓库附带一个 `PKGBUILD`（`estante-x-git`），会把 Estante X 安装到 `/usr/share/estante-x`：

```bash
git clone https://github.com/ArukouFX/estante-x.git
cd estante-x
makepkg -si
```

这种情况下，再次运行 `makepkg -si` 或用 AUR 助手即可更新。

### .deb 软件包（Debian、Ubuntu、KDE neon）

从[版本页面](https://github.com/ArukouFX/estante-x/releases)下载 `estante-x_<版本>_all.deb` 并安装：

```bash
sudo apt install ./estante-x_0.8.0_all.deb
```

它会安装系统的 Qt 依赖，并在菜单中添加 **Estante X** 和 **Estante X 遥控**。更新时安装新版本的 `.deb` 即可。自行构建：`./herramientas/construir-deb.sh`（结果在 `dist/` 中）。

### Flatpak

```bash
flatpak install flathub org.kde.Sdk//6.9 com.riverbankcomputing.PyQt.BaseApp//6.9
flatpak-builder --user --install --force-clean compilado flatpak/io.github.ArukouFX.EstanteX.yml
flatpak run io.github.ArukouFX.EstanteX
```

GitHub 上发布的每个版本也附带 `EstanteX-<版本>.flatpak` 文件，可用 `flatpak install --user EstanteX-<版本>.flatpak` 安装。在 Flatpak 中，游戏、Steam、Lutris、Heroic、ffmpeg 和截图工具通过 `flatpak-spawn --host` 在系统上运行，因此需要安装在电脑上。对于会脱离启动器运行的游戏（部分 Wine 游戏），游戏时间的统计可能不如普通安装包精确。

### Windows（未测试）

> Windows 版本已准备就绪，但尚未在真实电脑上测试。如果你试用了，请在 issue 中说明哪些功能正常、哪些不正常。

从[版本页面](https://github.com/ArukouFX/estante-x/releases)下载 `EstanteX-<版本>-Windows.exe` 并运行。安装程序会在“开始”菜单中添加 **Estante X** 和 **Estante X 遥控**；如果勾选相应选项，登录时会自动打开 Estante X。

与 Linux 的区别：

- 通过 XInput 读取手柄（Xbox 及兼容手柄）；与中间按键的组合键用法相同。
- 截图由 Estante X 自己完成。录制片段需要 ffmpeg（`winget install ffmpeg`），它以 5 秒为一段录制屏幕。
- 在 Windows 文件夹中查找 Steam、Heroic 和 RetroArch。Windows 上没有 Lutris、GameMode、MangoHud 和 gamescope。
- 从源码运行：安装 Python 3.12，执行 `pip install PyQt6 PyQt6-WebEngine psutil Pillow`，然后执行 `python -m estante_x --ventana`。安装程序先用 `pyinstaller herramientas/windows/estante-x.spec` 构建，再用 Inno Setup 编译 `herramientas/windows/estante-x.iss`。

### 不安装直接运行

```bash
git clone https://github.com/ArukouFX/estante-x.git
cd estante-x
./estante-x --ventana
```

### 卸载

```bash
rm -f ~/.local/bin/estante-x ~/.local/share/applications/estante-x.desktop ~/.local/share/applications/estante-x-remoto.desktop ~/.config/autostart/estante-x.desktop
rm -rf ~/.config/estante-x ~/.local/share/estante-x   # 这也会删除你的游戏库、进度和截图
```

使用 `.deb` 软件包时：`sudo apt remove estante-x`。Windows 上：**设置 > 应用 > Estante X > 卸载**。

## 快速上手

首次启动时会打开**欢迎向导**：语言、主题、文字大小、手柄用法和导入游戏。可在**设置 > 系统**中再次运行。

1. 打开 Estante X。第一次会出现 **谁来玩？**：选择以你的用户名创建的档案，或新建其他档案。之后会直接以上次使用的档案启动。
2. 如果书架是空的，点击顶栏的 **+**。
3. 选择 **导入 > 从 Steam**、**从 Lutris** 或 **从 Heroic**。封面、简介和类型会在后台下载。
4. 对于不在任何商店中的游戏，使用 **添加游戏…**：选择可执行文件（如果是 `.exe`，命令会自动补上 `wine`）、一张竖版封面，以及可选的横版背景。
5. 对于模拟器，使用 **导入 > ROM 文件夹…**，选择平台和文件夹。每个平台都有自己的书架。
6. 用方向键或手柄选择游戏，按 **Enter** 或 **A** 开始游戏。

## 使用手册

### 书架

游戏像书一样侧立着。选中的游戏会从书架上抽出，转过来展示封面，屏幕背景也换成它的画面。书架按以下顺序排列，一款游戏可以出现在多个书架上：

1. **收藏**
2. **最近玩过**
3. **进行中**
4. **待玩**
5. 你的 **分类**（每个模拟器平台也各有一个书架）
6. **全部**

下方是游戏卡片：状态、来源、类型、已获得的成就、简介、你的笔记、已玩时长、上次打开时间，以及（如果填写了）通关所需时长和你的完成百分比。

### 视图：书架、网格和列表

游戏库有三种显示方式，可在**设置 > 外观 > 游戏库视图**或**快捷菜单 > 视图**中切换：

- **3D 书架**：原有的视图，游戏像书一样立着。
- **网格**：每个书架一行封面，类似游戏主机。上下切换书架。
- **列表**：书架显示为标签页，每个游戏占一行，显示来源、游戏时间、最近游玩和状态。上下浏览游戏，左右切换书架。

视图按档案分别保存。

### 游戏详情

在游戏上按 **Y**（或**选项 > 游戏详情**）即可集中查看：封面、状态、类型和分类、简介、你的笔记、总时长和最近 30 天时长、游玩次数、最长一次、首次和最近游玩、该游戏的成就、截图以及存档备份。在详情页可以开始游戏（**A**）、收藏（**X**）、打开选项（**Y**）、编辑器、截图和成就。

### 搜索和筛选

搜索不区分大小写和重音，词语顺序不限，并能识别首字母：`gtav` 可以找到 *Grand Theft Auto V*。工具栏的筛选按钮（或**快捷菜单 > 筛选**）可按平台、状态、分类、收藏或在 Linux 上运行良好的游戏缩小范围。已启用的筛选显示在左上角，并附有清除按钮。

### 设置和游戏编辑器

**设置**在 Estante X 内打开，可用手柄操作：上下浏览选项，左右更改数值，**A** 切换或打开屏幕键盘，**X** 选择文件或文件夹，**LB/RB** 切换分区，**B** 返回。更改会立即生效。分区包括外观、无障碍、声音、手柄、片段、存档、账户和系统。

**添加游戏…** 和 **编辑…** 使用同一界面，包含常规、图片和视频、性能、游戏存档和移除等分区。

### 主题

内置六个主题：**木质书架**、**霓虹**、**极简**、**现代主机**、**复古街机**（带电视扫描线和 8 位音效）以及**浅色**。在**设置 > 外观 > 创建或编辑主题…**中，可以基于当前主题创建自己的主题：选择书架、强调色、第二颜色、背景色和字体。编辑器在侧边打开，书架上的变化会立即显示。自定义主题以 `.json` 文件保存在 `~/.config/estante-x/temas/` 中，可以复制到其他电脑。

开启**从所选游戏封面提取强调色**后，强调色会随每个游戏的封面变化。

### 无障碍

在**设置 > 无障碍**中：文字大小（小、正常、大或特大）、高对比度和减少动画（没有盒子旋转、灰尘效果和较长的过渡）。

### 手柄指针

在浏览器和 Estante X 的窗口中，手柄可以控制一个指针：

| 手柄 | 操作 |
|---|---|
| 左摇杆 | 移动指针 |
| A | 点击（按住可拖动） |
| 右摇杆 | 滚动页面 |
| 按住 LT | 指针变慢，便于精确定位 |
| B | 返回或关闭窗口 |

指针会自动靠近附近的链接和按钮。速度、摇杆死区、滚动方向、吸附和振动可在**设置 > 手柄**中调整。十字键仍像以前一样在链接之间切换。

### 通知

提示和成就会保存在**快捷菜单 > 通知**中，以免错过。

### 档案

每个档案都有自己的收藏、状态、游玩时长、成就、等级、挑战、笔记、外观（主题、氛围、声音、缩放）和语言。游戏库和截图是共享的。

- **第一次** 打开此版本时，会出现带大头像的 **谁来玩？**。你之前的数据会转入第一个档案，并以你的用户名命名。
- **之后** 会直接以上次使用的档案启动。如果该档案设有 PIN，启动时会要求输入。
- **切换档案**：点击顶栏的头像，或 **快捷菜单 > 切换档案**。
- **新建、编辑或删除**：在 **谁来玩？** 中选择 **新建档案** 卡片；在某个档案上按 **Y**（或右键）可编辑名称、颜色和 PIN，或删除它。
- **PIN**：可选，4 到 6 位数字，可用手柄在数字键盘上输入，或用实体键盘输入。它以加密形式（PBKDF2）保存，绝不保存明文。

### 展柜

按 **V**、**R3** 或 **选项 > 在展柜中查看**。游戏会从书架上放大出来，盒子打开，印有封面的光盘在小册子旁旋转，小册子上写着你的游玩时长、成就、预计时长和笔记。**←/→** 无需退出即可切换游戏，**X** 打开或合上盒子，**A** 开始游戏，**B** 返回。

### 笔记、时长和背景视频

在游戏的 **选项** 中：

- **添加笔记**：简短的备忘，比如你停在哪里。用屏幕键盘或实体键盘输入。每个档案各自独立。
- **通关时长**：输入小时数（例如 `25` 或 `25-60`）；如果在“设置 > 账户”中填写了凭据，可在 **IGDB** 查询；也可以在内置浏览器中打开 **HowLongToBeat** 搜索。
- **背景视频**：在某款游戏上停留几秒后，它的视频会在书架后面静音播放。可以是 **Steam 预告片**（用 ffmpeg 保存 90 秒的本地副本）、**链接**（直接文件，或通过 yt-dlp 下载的 YouTube 等网站视频）或你电脑上的 **文件**。可在“设置 > 外观”中关闭。下载的视频保存在 `~/.local/share/estante-x/videos/`。

### 新游戏

启动时以及每半小时，Estante X 会检查 Steam、Lutris、Heroic 和你之前导入过的 ROM 文件夹。如果发现已安装但不在书架上的游戏，**+** 按钮会显示数量，并出现 **发现新游戏**：每款游戏可以 **添加** 或 **忽略**（不会再出现），也可以全部添加。未经你确认不会添加任何游戏。可在“设置 > 系统”中关闭。

### 顶栏

它浮在书架上方，几秒后自动隐藏。把鼠标移到屏幕上边缘或使用手柄时会重新出现。从左到右：

- **游戏库 / 浏览器**：在书架和内置浏览器之间切换。
- **搜索游戏**：边输入边筛选书架。
- **+**：添加游戏、导入、备份和检查更新。
- **等级**：你的等级和距下一级的经验。点击打开成就。
- **统计**、**屏幕键盘**、**手柄** 状态、**遥控**（开启时）和 **网络**。
- **时钟**、**档案**、**设置** 和 **电源**（睡眠、重启、关机、退出到桌面）。重启和关机需要再按一次确认。

在浏览器模式下，同一顶栏会显示后退、前进、刷新、地址栏和标签页。

### 开始游戏时

1. 游戏盒飞向屏幕，出现带有游戏画面的加载画面。
2. Estante X 跟踪游戏进程：
   - Steam：通过游戏编号。
   - Lutris：通过 `lutris-wrapper`。
   - Heroic：通过安装文件夹。
   - 其他：通过它创建的进程组，包括 Wine。
3. 游戏窗口获得焦点时，Estante X 会隐藏。如果没有窗口获得焦点，45 秒后也会隐藏。
4. 关闭游戏后，Estante X 会自动回来，记录这次游玩、累加时长并检查成就。

如果 3 分钟内游戏没有出现，加载会取消，Estante X 保持显示。你可以按 **Esc** 或 **B** 停止等待。隐藏期间，可通过系统托盘图标重新显示它。

### 状态、成就与等级

每款游戏可以是 **待玩**、**进行中**、**已通关** 或 **已搁置**（游戏菜单 > 状态）。没有状态或待玩的游戏，第一次游玩时会自动变为“进行中”。

**单个游戏的成就（每款 9 个）**

| 成就 | 达成方式 | XP |
|---|---|---|
| 第一步 | 首次从 Estante X 游玩 | 10 |
| 热身完毕 | 游玩 1 小时 | 15 |
| 专注 | 10 小时 | 40 |
| 老手 | 50 小时 | 100 |
| 王者归来 | 间隔 14 天以上后再次游玩 | 25 |
| 坚持不懈 | 连续 3 天游玩 | 30 |
| 任务完成 | 标记为已通关 | 100 |
| 重拾旧爱 | 通关一款待玩或已搁置的游戏 | 50 |
| 摄影师 | 为该游戏截图 5 张 | 15 |

**综合成就（14 个）**

| 成就 | 达成方式 | XP |
|---|---|---|
| 收藏家、大型收藏、活体图书馆 | 书架上有 10、25 和 50 款游戏 | 20、40、80 |
| 探索者、环球旅行者 | 玩过 5 款和 15 款不同的游戏 | 30、80 |
| 完美一周、势不可挡 | 连续 7 天和 30 天游玩 | 70、250 |
| 结局猎人、全通玩家 | 通关 3 款和 10 款游戏 | 80、200 |
| 马拉松 | 一次连续游玩 3 小时 | 40 |
| 夜猫子 | 在凌晨 2 点到 5 点之间结束游玩 | 15 |
| 早起鸟 | 在早上 6 点到 8 点之间开始游玩 | 15 |
| 私人博物馆 | 共 25 张截图 | 40 |
| 百小时 | 所有游戏累计 100 小时 | 120 |

经验会提升你的等级：2 级需要 100 XP，3 级需要 250 XP，之后每级需要的经验稍多一些。

### Steam 与 RetroAchievements 成就

在 **设置 > 账户** 中：

- **Steam**：你的 Web API 密钥（在 steamcommunity.com/dev/apikey 创建）和 SteamID；留空则使用这台电脑上最后登录 Steam 的用户。你的 Steam 个人资料需要将游戏详情设为公开。
- **RetroAchievements**：你的用户名和 Web API 密钥（在 retroachievements.org 的账户设置中）。会按导入的 ROM 的游戏名匹配。

设置后，**游戏成就** 也会显示商店中的真实成就，带图标和日期。响应会缓存六小时，避免每次查看都调用 API。

### 每周挑战

每周一会出现三个带额外经验的新挑战，根据你的游戏库挑选：玩待玩游戏、重返被遗忘的游戏、在进行中的游戏里长时间游玩、通关一款游戏、玩多款游戏或多天游玩、保存截图和片段。顶栏上带旗帜的按钮会显示你的完成数量。

### 轮盘

不知道玩什么？骰子按钮（或 **R** 键）会转动待玩书架（没有待玩游戏时转动“全部”书架），并随机停在一款游戏上。你可以开始游戏，或再转一次。

### 统计

总时长、最近 7 天、当前和最长连续天数、已通关游戏、最近 14 天的图表、玩得最多的五款游戏以及各状态的分布。只统计从 Estante X 开始的游玩。

### 截图

安装 `python-evdev` 后，即使游戏正在运行，Estante X 也能读取手柄。在 **设置 > 手柄** 中选择组合键：

- 分享键（Xbox Series 手柄）
- 视图 + RB
- 视图 + LB
- 指南键 + A

截图由 Spectacle（或系统中可用的工具）拍摄，伴随快门声，并保存到当前游戏的图库中。图库（卡片上的 **截图** 按钮或 **C** 键）会显示你的截图和 Steam 截图，并按主题加上相框。在查看器中你可以：

- **设为背景**（X）：将该截图设为游戏背景。
- **打开文件夹**：打开截图所在文件夹。
- **删除**（Y）：需要再按一次确认。

### 片段

安装 `gpu-screen-recorder` 后，游玩时会在内存中保留最后 30 秒（时长可在“设置 > 片段”中更改）。按下片段组合键（默认为视图 + LB），这段内容就会作为视频保存到该游戏的图库。录制使用显卡，几乎不影响性能。

为避免占满磁盘：

- 片段会在 30 天后自动删除。
- 如果片段总量超过 10 GB，会先删除最旧的。
- 这两个数值都可在“设置 > 片段”中更改。标记为 **永久保留** 的片段永远不会被删除。
- **上传到 YouTube** 会在内置浏览器中用你的账户打开 YouTube 上传页面；点击“选择文件”时片段会自动附上。之后，**已上传：删除副本** 即可释放空间。

上传通过浏览器而不是 YouTube API 进行，因为 Google 会把用未经审核的 API 项目上传的视频锁定为私享，且无法申诉。

### 在另一台设备上游玩（串流）

> 1.0 版中不可用：将在未来的更新中回归。

Estante X 与 **Sunshine**（串流这台电脑）和 **Moonlight**（在笔记本、手机或电视上接收）集成：

1. 在电脑上运行 `./herramientas/instalar-streaming.sh`。它会从 AUR 安装 Sunshine、授予捕获权限、设为系统服务、启用网络发现和远程开机（Wake-on-LAN），并提供用于片段的 gpu-screen-recorder。
2. 打开 `https://localhost:47990` 并创建 Sunshine 用户。脚本还会在防火墙（ufw 或 firewalld）中开放端口，并显示电脑的 IP。
3. 在 Estante X 中：设置 > 串流 > **立即发送游戏库到 Sunshine**。如果保持自动选项开启，游戏库变动时列表会自动更新。
4. 在装有 Debian、Ubuntu 或 KDE neon 的笔记本上运行 `./herramientas/instalar-moonlight-debian.sh AA:BB:CC:DD:EE:FF`，MAC 地址见“设置 > 串流”。它会安装 Moonlight 和一个用于开机的快捷方式。
5. 打开 Moonlight，选择这台电脑，并在 Sunshine 中输入它显示的 PIN。

Moonlight 中会出现 **Estante X** 和带封面的每款游戏。选择游戏后，Estante X 会在电脑上启动它（并记录时长、成就和片段），由 Sunshine 进行串流。没有连接显示器时，捕获需要一个有效的视频输出：可使用 HDMI 假负载（“dummy”）或虚拟显示器。

### 单个游戏的性能设置

游戏菜单 > **性能…**：

- GameMode
- MangoHud
- Gamescope 及其选项（例如 `-W 2560 -H 1440 -r 144`）
- 环境变量，每行一个
- 额外参数

生效方式取决于游戏来源：

- **自有游戏和模拟器**：启动时应用。
- **Steam**：参数由 Estante X 传递，其余由 Steam 应用。对话框会生成一行内容，供你粘贴到“属性 > 启动选项”。
- **Lutris 和 Heroic**：它们有自己的设置，请在那里启用。

### 内置浏览器

支持标签页、历史记录和保存的会话（你会保持在各网站的登录状态）。下载文件保存到 `~/Downloads`。用手柄时：

- 上下键滚动页面。
- 左右键在链接间移动。
- A 打开选中的链接，B 返回。
- LB 和 RB 切换标签页。
- Y 打开屏幕键盘。

### 屏幕键盘

用于搜索游戏、输入网址和填写网页中的输入框。打开方式：

- 顶栏的键盘按钮或 **L3**。
- 用手柄进入网页的文本框时自动打开。

操作：

- A 输入选中的键，B 删除，X 输入空格，Y 切换大写。
- ´ 键为下一个元音加重音符号。
- 菜单键确认，视图键关闭。
- 在俄语和阿拉伯语中，有一个键可在该字母表和拉丁字母之间切换。

你也可以使用实体键盘输入。中文请使用实体键盘和你的输入法。

### 遥控

> 1.0 版中不可用：将在未来的更新中回归。

1. 在 **设置 > 遥控** 中启用。会生成一个 6 位数的 PIN。
2. 在连接同一网络的手机或笔记本上，打开那里显示的地址（例如 `http://<电脑的 IP>:8765`）。
3. 输入 PIN。

你也可以扫描“快捷菜单 > 遥控”中显示的 **二维码**。

在那里你可以：

- 搜索和筛选游戏库并启动游戏。
- 为当前游戏截图、保存片段，或关闭游戏。
- 显示 Estante X，以及让电脑睡眠或关机。

敏感操作需要再点一次确认。在手机浏览器中选择“添加到主屏幕”即可当作应用使用。连续 5 次输入错误后，PIN 会锁定一分钟。**更改 PIN** 会断开已登录的设备。仅限家庭网络使用：不要暴露到互联网上。

#### 遥控应用

除了浏览器，还有能自动找到家中已开启遥控的 PC 的应用：

- **Android**：从[版本页面](https://github.com/ArukouFX/estante-x/releases)安装 `EstanteX-Remoto.apk`（需要 Android 7 或更高版本，并允许安装未知来源的应用）。
- **Linux 和 Windows**：**Estante X 遥控** 随 Estante X 一起提供，可在应用菜单中找到，也可以运行 `estante-x --remoto`。例如可以用笔记本控制客厅的 PC。

只找到一台 PC 时会直接连接；有多台时，从列表中选择或输入地址。下次会回到上次使用的那台。每台设备只需输入一次 PIN。按 **Esc**（Android 上按返回键）回到列表。搜索使用 **8764/UDP** 端口：如果找不到 PC，请在 PC 的防火墙中放行该端口。

#### 手机上的图库和通知

遥控页面及其应用有一个 **图库** 标签页，列出所有游戏最近的截图和片段：可以在手机上查看和下载。手机还会收到电脑发来的通知（成就、降价、游戏时间、下载完成）。Android 和桌面应用在打开时会把这些通知显示为系统通知。

### 自动书架

除了收藏、进行中、待玩和你自己的分类，Estante X 还会建立自动填充的书架：

- **即将通关**：已玩到预计通关时间的 70% 以上。
- **一个下午就能玩完**：通关时间少于 5 小时。
- **从未玩过**：从未通过 Estante X 打开过。
- **很久没玩了**：进行中，但超过 60 天没玩。
- **在 Linux 上运行良好**：原生版本，或在 ProtonDB 上评为金或白金。

书架至少有两款游戏时才会出现。可在 **设置 > 外观 > 自动书架** 中选择。

### Linux 兼容性（ProtonDB）

在 Linux 上，每款 Steam 游戏的信息卡会显示是否有原生版本，或根据社区报告显示其 ProtonDB 评级（白金、金、银、铜或无法运行）。每天检查一次，评级变化时会通知你。可在 **设置 > 系统** 中关闭。

### 年度回顾

**快捷菜单 > 年度回顾** 会显示你的游戏时长、游戏天数、不同的游戏和新游戏、玩得最多的游戏、按月和按星期的时间、最常玩的时段、最长的一次游戏、最长连续天数、成就、通关游戏和截图，并与上一年比较。用方向键或顶部按钮切换年份。从 12 月中旬起，回顾准备好时会有通知。

### 游戏存档

每次游戏前后，Estante X 会把游戏存档复制到一个 `.zip` 文件中（仅在有变化时），并保留最近 10 个备份（可在 **设置 > 存档** 中更改）。在游戏菜单中，**游戏存档** 会列出备份，可以立即备份，也可以恢复任意一个；恢复前会先备份当前状态。

每个游戏的存档位置来自 [Ludusavi](https://github.com/mtkennerly/ludusavi-manifest) 的公开列表，每周下载一次，需要 PyYAML（`python-yaml`）。支持原生游戏，以及在 Proton、Wine 或 Heroic 中运行的 Windows 游戏。如果某个游戏不在列表中，请在 **编辑 > 游戏存档** 中指定文件夹。

### 时间限制

每个档案可以设置每天的分钟数上限（工作日和周末可以不同）以及允许的时段。在编辑档案时通过 **时间限制…** 设置，需要一个 **管理 PIN**：第一次使用时创建，与档案 PIN 不同。

Estante X 会在结束前 10 分钟和 1 分钟提醒。时间用完后，根据设置，只提醒或在一分钟后关闭游戏。时间用完后无法从 Estante X 打开游戏，除非有人输入管理 PIN 再给 30 分钟。这是家庭用的限制，不是安全锁：只计算从 Estante X（以及已同步的电脑）打开的游戏。

### 愿望单

**快捷菜单 > 愿望单** 保存你想买的游戏。**添加游戏…** 会在 Steam 上按名称搜索（不在 Steam 上时搜索 CheapShark）。Estante X 每 6 小时检查一次价格，降价时会通知你，手机上也会收到。Steam 价格使用你所在地区的货币，CheapShark 价格为美元。**在商店中查看** 会在内置浏览器中打开页面。

### Discord 状态

电脑上打开 Discord 时，你的状态可以显示从 Estante X 打开的游戏以及已玩多久。需要先在 [discord.com/developers/applications](https://discord.com/developers/applications) 创建一个应用（它的名称会显示在“正在玩…”中，例如 Estante X），并把它的“Application ID”粘贴到 **设置 > 账户** 中。

### 多台电脑同步

> 1.0 版中不可用：将在未来的更新中回归。

例如电脑和笔记本：在每台电脑的 **设置 > 同步** 中用相同的代码开启（**生成** 按钮可以创建代码）。共享的内容包括档案（含 PIN）、外观设置、收藏、状态、备注、游戏时间、成就和等级；每台电脑保留自己的游戏库，游戏按 Steam ID 或名称匹配。启动时、关闭游戏时和每 5 分钟同步一次，也可以用 **+ > 立即同步**。

如果两台电脑都有同名档案，会合并为一个。收藏、状态、备注和设置以最近的修改为准；游戏记录和成就会合并且不重复。使用遥控端口（默认 8765/TCP）和 8764/UDP；每次交换都用代码签名。

### 主机模式

让电脑开机直接进入 Estante X，不进桌面：

```bash
./herramientas/sesion-consola.sh            # 添加“Estante X (modo consola)”会话
./herramientas/sesion-consola.sh --quitar   # 移除
```

在登录界面选择 **Estante X (modo consola)**。如已安装 gamescope 则使用它，否则使用 KWin。Estante X 占满整个屏幕，Steam 和游戏在同一会话中打开。**电源 > 注销** 会回到登录界面。若要自动进入，请在登录界面设置（KDE 中为 SDDM）中为该会话开启自动登录。

### 性能与轻量模式

如果书架滚动不流畅：

1. 按 **F3**（或 **+ > 测量性能**）：会显示每秒帧数、最慢帧、绘制的游戏盒数量以及 Chromium 是否使用显卡。在书架上移动一会儿后再按 F3：报告会保存到 `~/.local/share/estante-x/diagnostico.txt`。
2. 如果显示“显卡：否”，说明 Chromium 正在用处理器绘制。此时 Estante X 会开启 **轻量模式**（没有模糊、光效、阴影和背景视频）。另请确认已勾选 **设置 > 系统 > 即使 Chromium 将显卡列入黑名单也使用显卡**。
3. 也可以在 **设置 > 系统 > 轻量模式 > 始终** 中强制开启轻量模式。

Estante X 只绘制镜头附近的游戏盒，因此游戏库的大小几乎没有影响。

### 语言

如果系统语言在支持范围内，Estante X 会使用它：Español、English、中文（普通话）、हिन्दी、العربية、Français、Português (Brasil)、日本語 和 Русский。可在 **设置 > 外观 > 语言** 中更改；语言属于每个档案，因此家里每个人都可以有自己的语言。更改后界面会立即重新加载。

- 阿拉伯语界面从右向左显示。
- 除拉丁字母外，屏幕键盘在俄语中提供西里尔字母，在阿拉伯语中提供阿拉伯字母。中文、日语和印地语请使用实体键盘和输入法。
- 日期、时间和数字遵循各语言的习惯；如果 Steam 提供该语言，游戏简介也会以该语言下载。
- 手机遥控使用当前档案的语言。
- 中文、日语、印地语和阿拉伯语需要相应字体才能正常显示；安装脚本会提供 `noto-fonts` 和 `noto-fonts-cjk`。

> 翻译由机器生成，可能有错误。如果你会说其中某种语言，欢迎提交修正：[如何翻译](#如何翻译)。

### 外观与声音

- **主题**：木质书架、霓虹和极简。
- **氛围**：随时间变化（7 点到 17 点为白天，17 点到 20 点为黄昏，其余为夜晚）或固定。
- **界面缩放**：70 % 到 160 %，适合在电视上使用。
- **启动动画**：标志在两道主题色光束之间出现；按任意键可跳过。
- **节日装饰**：圣诞节（书架上的彩灯和雪花）、新年（烟花）、狂欢节（彩纸和彩旗）、万圣节（落叶和蛛网）以及南半球春天（花瓣）。会根据日期自动开启。
- **声音**：移动和启动游戏时的音效。背景音乐可自动生成，也可播放你的文件夹（mp3、ogg、opus、flac、wav、m4a）；**M** 键开启或静音。

### 备份

**+ > 备份 > 创建备份** 会在你的主文件夹中保存一个 `.zip`，包含游戏库、档案、设置、进度和截图。档案功能出现之前的备份会在恢复时自动转换。**恢复备份…** 可将其恢复；恢复前会先把当前状态保存到 `~/.config/estante-x/antes-de-restaurar`。

### 如果你之前使用 mi-launcher

首次启动会从 `~/.config/mi-launcher` 和 `~/.local/share/mi-launcher` 复制游戏库、设置、已下载的图片和浏览器会话。旧文件夹保持不变；确认一切正常后再删除它们。

## 操作方式

| 键盘 | 手柄（Xbox） | 操作 |
|---|---|---|
| ← → | 十字键或摇杆 | 在书架上移动 |
| ↑ ↓、Page Up / Page Down | LB / RB | 切换书架 |
| Enter | A | 开始游戏 |
| Esc | B | 返回、取消加载 |
| F | X | 收藏 |
| 菜单键、O、右键 | | 游戏选项 |
| | Y | 游戏详情 |
| C | | 游戏截图与片段 |
| V | R3 | 展柜 |
| R | | 轮盘 |
| Tab | 视图键 | 游戏库或浏览器 |
| | 菜单键或指南键 | 快捷菜单 |
| | L3 | 屏幕键盘 |
| M | | 音乐开/关 |
| F1 / F2 | | 游戏库 / 浏览器 |
| Ctrl F / Ctrl L | | 搜索游戏 / 地址栏 |
| Ctrl T / Ctrl W / F5 | | 新标签页 / 关闭标签页 / 刷新 |
| F11 / Ctrl Q | | 全屏 / 退出 |

## 数据保存位置

| 内容 | 位置 |
|---|---|
| 共享游戏库 | `~/.config/estante-x/juegos.json` |
| 通用设置 | `~/.config/estante-x/config.json` |
| 档案列表 | `~/.config/estante-x/perfiles.json` |
| 自定义主题 | `~/.config/estante-x/temas/` |
| 每个档案的数据（收藏、时长、笔记、游玩记录、成就、外观、语言） | `~/.config/estante-x/perfiles/<id>/` |
| 背景视频 | `~/.local/share/estante-x/videos/` |
| 界面翻译 | `estante_x/idiomas/textos.tsv`（在代码中） |
| Steam、RetroAchievements 和 IGDB 的缓存响应 | `~/.local/share/estante-x/cache/` |
| 截图 | `~/.local/share/estante-x/capturas/<游戏 id>/` |
| 已下载的图片 | `~/.local/share/estante-x/arte/` |
| 浏览器会话 | `~/.local/share/estante-x/web/` |
| 存档备份 | `~/.local/share/estante-x/guardados/<游戏 id>/` |
| 每个档案的愿望单 | `~/.config/estante-x/perfiles/<id>/deseos.json` |
| 性能报告（F3） | `~/.local/share/estante-x/diagnostico.txt` |

它们都是可读的 JSON 文件；可以在 Estante X 关闭时编辑。

在 Windows 上，`~/.config/estante-x` 对应 `%APPDATA%\estante-x`，`~/.local/share/estante-x` 对应 `%LOCALAPPDATA%\estante-x`。

## 如何修改 Estante X

### 实现方式

Estante X 是一个 **使用 PyQt6 的 Python 应用**。界面（书架、顶栏、菜单、视图和键盘）是一个由 Qt WebEngine 绘制的本地网页。Python 负责系统层面：启动游戏、跟踪进程、读取手柄、截图、下载图片和保存数据。两者通过 **QWebChannel** 通信。

```
estante_x/
  app.py            入口（python -m estante_x）
  ventana.py        主窗口；Puente 类包含网页可以向 Python 请求的一切
  rutas.py          路径、版本、默认设置以及从 mi-launcher 的迁移
  perfiles.py       档案、PIN 和每个档案的个人数据
  idiomas.py        当前语言、tr() 以及提供给网页界面的翻译目录
  idiomas/textos.tsv  翻译表
  externos.py       Steam 与 RetroAchievements 成就、IGDB 和背景视频
  nuevos.py         新游戏检测
  importadores.py   Steam、Lutris、Heroic 和 ROM 文件夹（SISTEMAS 表）
  arte.py           下载队列：Steam 数据、Heroic 封面和 libretro
  partidas.py       带性能选项的最终命令，以及跟踪进程的 Partida 类
  progreso.py       游玩记录、成就（LOGROS_JUEGO 和 LOGROS_GENERALES）、等级和统计
  mando.py          通过 evdev（Linux）或 XInput（Windows）读取手柄，以及截图
  clips.py          用 gpu-screen-recorder（Linux）或分段 ffmpeg（Windows）录制片段，清理和空间上限
  streaming.py      Sunshine 集成和 Wake-on-LAN 数据
  qr.py             自带的二维码生成器
  remoto.py         遥控的 HTTP 服务器
  cliente.py        Estante X 遥控应用（estante-x --remoto）
  plataforma.py     系统之间的差异：文件夹、进程、打开文件和安装命令
  complementos.py   接入窗口的 0.9 功能（通知、限制、愿望单、同步……）
  guardados.py      使用 Ludusavi 列表备份存档
  sincro.py         多台电脑同步（导出、合并和签名）
  limites.py        档案时间限制和管理 PIN
  resumen.py        年度回顾
  deseos.py         愿望单：搜索和价格（Steam 和 CheapShark）
  compat.py         Linux 兼容性（Steam 和 ProtonDB）
  discord.py        通过本地通道设置 Discord 状态
  navegador.py      没有自身地址栏的内置浏览器
  dialogos.py       Qt 对话框：游戏、设置和 ROM
  web/
    estanteria.html 页面结构
    estanteria.css  样式、主题和氛围
    estanteria.js   3D 场景、游戏卡片、音效和音乐
    interfaz.js     顶栏、菜单、视图、键盘、提示和统一输入
    extras.js       档案、展柜、背景视频、新游戏、启动动画和节日装饰
    idioma.js       T()、日期和数字格式，以及固定文本的翻译
    iconos.js       SVG 图标
    complementos.js 年度回顾、游戏存档和愿望单界面
    diagnostico.js  性能测量（F3）和轻量模式
    remoto.html     手机页面
herramientas/       串流、.deb 软件包、APK、Windows 安装程序（windows/）以及用于翻译的 textos.py
android/            Android 遥控应用（Java，无依赖）
tests/              自动化测试
.github/workflows/  每次改动时运行测试并发布版本
```

### 开发模式运行

```bash
ESTANTEX_DEBUG=1 ./estante-x --ventana
```

- `--ventana` 以窗口而非全屏方式打开。
- `ESTANTEX_DEBUG=1` 会在终端输出界面控制台的所有消息（错误始终会显示）。
- 为了不影响你的真实游戏库，可使用测试用的主文件夹：`HOME=/tmp/prueba ./estante-x --ventana`。
- 修改 `web/` 后，重启 Estante X 即可看到效果。
- 测试：`QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests -v`。GitHub 会在每次改动时运行。
- 发布版本：推送标签（`git tag v0.8.0 && git push --tags`）后，GitHub 会构建 Arch 和 Debian 软件包、Windows 安装程序和 Android APK，并附上 CHANGELOG 中的说明发布版本。
- 不通过 GitHub 构建 Android APK：`./herramientas/construir-apk.sh`（需要 Java 17 和位于 `ANDROID_HOME` 的 Android SDK；脚本会请你接受 SDK 许可）。

### Python 与界面之间的通信

- **网页到 Python**：`py("名称", 参数...)` 调用 `ventana.py` 中 `Puente` 类的同名方法。例如 `py("jugar", id)` 调用 `Puente.jugar`。
- **Python 到网页**：`self.shelf.js("EX.funcion(...)")` 调用 `interfaz.js` 末尾定义的 `EX` 对象的函数（`EX.juegos`、`EX.ajustes`、`EX.vista`、`EX.aviso`、`EX.logros` 等）。
- **输入**：键盘、鼠标和手柄最终都进入 `interfaz.js` 中的 `entrada(boton)`。打开的菜单和视图是“图层”，会先于书架接收按键。

### 实用示例

**添加成就。** 在 `progreso.py` 中向 `LOGROS_GENERALES` 添加一项 `(标题, 描述, xp, 图标, (指标, 目标))`，文本用 `N_("...")` 标记。如果是新指标，在 `Progreso.metricas` 中计算它。对于单个游戏的成就，加到 `LOGROS_JUEGO` 并在 `Progreso.evaluar` 中添加条件。可用的图标在 `interfaz.js` 的 `ICONOS_LOGRO` 中。然后运行 `python herramientas/textos.py` 并翻译新文本。

**添加主题。**
1. 在 `estanteria.css` 中复制 `body[data-tema="minimal"]` 的规则，修改名称并调整颜色（`--acento`、`--acento2`、背景、书架、名牌和图库相框）。
2. 把它加到 `dialogos.py` 的 `SettingsDialog.TEMAS` 中。
3. 如果想要主题专属音乐，调整 `estanteria.js` 中的 `musica.generar()`。

**添加模拟器平台。** 在 `importadores.py` 的 `SISTEMAS` 中添加一项：扩展名、按优先级排列的 RetroArch 核心、独立模拟器的命令（含 `{rom}`）以及 libretro 缩略图仓库中的平台名称。

**添加导入器。**
1. 在 `importadores.py` 中编写一个函数，返回字典列表，至少包含 `nombre`、`comando` 和 `origen`。可选地加上 `portada`、`fondo`、`portada_url`、`fondo_url` 和 `seguir`（用于识别游戏进程的文件夹）。
2. 在 `Ventana.do_import`（`ventana.py`）和 `interfaz.js` 的 `menuImportar()` 中注册它。
3. 如果游戏通过其他启动器打开，在 `tipo_juego` 和 `Partida.vivo`（`partidas.py`）中添加相应情况，让 Estante X 知道它何时结束。

**在游戏菜单中添加操作。** 在 `UI.menuJuego`（`interfaz.js`）中添加 `{ t, i, accion }` 项，文本写在 `T("...")` 中。如果需要 Python，在 `Puente` 中创建带 `@pyqtSlot` 的方法。

### 如何翻译

所有文本都在一张表中：`estante_x/idiomas/textos.tsv`。每行一个文本，第一列为西班牙语，每种语言一列。可以用任何电子表格（制表符分隔）或文本编辑器编辑。

1. 修正或补全你的语言那一列。保留花括号中的部分，例如 `{nombre}` 或 `{n}`：它们会被替换为数据。
2. 如果修改了代码中的文本，运行 `python herramientas/textos.py`：它会把新文本加入表中，并删除不再使用的文本。
3. 运行测试：测试会检查没有缺失的翻译，并且花括号一致。

在代码中，Python 用 `tr("...")` 标记文本，网页界面用 `T("...")`；HTML 中的固定文本带有 `data-t` 属性。要添加新语言，把它加到 `estante_x/idiomas.py` 的 `CODIGOS`、`NOMBRES` 和 `LOCALES` 中，并在表中添加相应的列。

### 代码风格与贡献

- 代码和注释使用中性西班牙语；界面文本通过翻译表提供。
- Python 使用描述性的名称，不引入新的必需依赖；可选功能缺失时应给出清楚的提示（例如 `python-evdev`）。
- 提交改动前，运行 `python -m pyflakes estante_x tests` 和测试，并用 `--ventana` 试用。
- 通过 pull request 提交改动，说明改了什么以及原因；如果涉及界面，请附上截图。

## 路线图

- 解决使用 Sunshine 和 Moonlight 串流时画面全黑的问题。
- 在真实电脑上测试并完善 Windows 版本。

## 常见问题

| 问题 | 解决方法 |
|---|---|
| 无法启动并提到 `QtWebEngineWidgets` | 安装 PyQt6-WebEngine（Arch 上为 `python-pyqt6-webengine`，Debian 上为 `python3-pyqt6.qtwebengine`）。 |
| 截图组合键没有反应 | 安装 `python-evdev`。确认你的用户可以读取 `/dev/input/event*`：通常当前会话有权使用手柄。 |
| “无法截图” | 安装 `spectacle`（KDE）或 `grim`（wlroots）。 |
| 关闭游戏后 Estante X 没有自动回来 | 这是因为它没有识别出游戏进程。从系统托盘打开它，并提交 issue 说明游戏来源。 |
| Steam 游戏没有应用 GameMode 或 MangoHud | 将“性能”对话框生成的那一行复制到 Steam 的启动选项中。 |
| Moonlight 找不到电脑 | 在 Moonlight 中用 + 按钮输入电脑的真实 IP（`ip -4 addr`），并确认防火墙放行了 Sunshine 的端口（`instalar-streaming.sh` 会开放它们）。 |
| Moonlight 画面是黑的 | 电脑需要一个有效的视频输出：连接显示器、HDMI 假负载或虚拟显示器。还要检查捕获权限（`instalar-streaming.sh` 会授予）。 |
| 图库中的片段无法播放 | 使用“在播放器中查看”。某些 Qt WebEngine 版本不包含 H.264 编解码器。 |
| 片段组合键没有反应 | 只有在从 Estante X 打开游戏且安装了 gpu-screen-recorder 时才会录制片段。 |
| 手机无法打开遥控 | 确认两台设备在同一网络，并且防火墙放行了所选端口。 |
| 忘记了档案的 PIN | 在 Estante X 关闭时，把 `~/.config/estante-x/perfiles.json` 中该档案的 `"pin"` 和 `"sal"` 清空。 |
| 没有显示 Steam 成就 | 检查密钥，并确认你的 Steam 个人资料中游戏详情为公开。 |
| 背景视频不显示 | 使用 WebM 文件（VP9 或 AV1）；某些 Qt WebEngine 版本不包含 H.264。Steam 预告片以 AV1 保存。 |
| 中文、日语、印地语或阿拉伯语显示为方框 | 安装 `noto-fonts` 和 `noto-fonts-cjk`（Debian 上为 `fonts-noto-core` 和 `fonts-noto-cjk`）。 |
| 遥控应用找不到 PC | 确认遥控已开启，并在 PC 的防火墙中放行 8764/UDP 端口和遥控端口（默认 8765/TCP）。也可以直接输入地址。 |
| Windows 提示安装程序不受信任 | 安装程序没有签名。点击 **更多信息 > 仍要运行**。 |
| Windows 上无法录制片段 | 安装 ffmpeg（`winget install ffmpeg`）并重启 Estante X。 |
| 书架滚动不流畅 | 按 F3 查看是否使用了显卡，并按照“性能与轻量模式”中的步骤操作。 |
| 某个游戏的存档没有备份 | 安装 PyYAML（`python-yaml`）；如果游戏不在 Ludusavi 列表中，请在“编辑 > 游戏存档”中指定文件夹。 |
| 同步找不到另一台电脑 | 两边使用相同的代码，并在防火墙中放行遥控端口（8765/TCP）和 8764/UDP。 |
| Discord 不显示游戏 | Discord 必须在同一台电脑上打开（Flatpak 版本也可以），并且应用 ID 必须正确。 |
| 界面太小或太大 | 在“设置 > 外观”中调整缩放。 |

## 许可证

Estante X 以 [MIT 许可证](../LICENSE) 发布。你可以自由使用、修改和再分发，但需保留版权声明。

标志中的手柄图案来自 [SVG Repo](https://www.svgrepo.com/)（“game controller gaming”）。
