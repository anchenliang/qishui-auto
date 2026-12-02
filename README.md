# 汽水音乐自动看广告脚本（优化版）

本项目基于开源项目 [cvabm/qishui](https://github.com/cvabm/qishui) 进行二次开发与逻辑优化。

### 相比原版的改进：
1. **秒退直播间**：识别到屏幕顶部出现「关注」或「更多直播」等特征时，立即触发手机返回键，不用傻等。
2. **精准过滤标题**：修复原版把「再看XX秒继续解锁」倒计时误当成按钮点击导致的无限死循环问题。
3. **防卡死兜底**：当连续多次未能识别到广告目标时，自动执行返回操作，防止停留在未知页面。

---

## 电脑小白手把手使用教程

### 第一步：手机设置（只需设置一次）
1. 打开手机的 **「设置」** -> **「关于手机」**。
2. 连续快速点击 **「版本号」** 7次以上，直到屏幕提示已开启开发者模式。
3. 返回设置页面，找到 **「开发者选项」**。
4. 开启以下开关：
   - **USB 调试**（必须开启）
   - **USB 调试（安全设置）** 或 **允许模拟点击**（小米/vivo等机型必开，否则脚本只能看不能点）。
5. 用数据线把手机连接到电脑，手机弹窗勾选始终允许并确定。

---

### 第二步：安装运行环境
1. 确保电脑已安装 Python 3。
2. 在本项目文件夹上方的地址栏输入 `cmd` 并按回车打开命令行。
3. 输入以下命令安装依赖库并按回车：
   ```bash
   pip install -r requirements.txt
   ```

---

### 第三步：开始使用
1. 手机打开 **汽水音乐**，进入看广告领时长页面。
2. 保持手机屏幕常亮，不要锁屏。
3. 电脑文件夹中双击运行 **`启动.bat`**（或在黑窗口运行 `python qishui_auto.py`）。
4. 控制台显示 `✅ OCR 就绪` 后，脚本开始全自动运行。

---

### 第四步：如何退出
想停止运行时，直接在电脑黑窗口按下键盘快捷键：
```text
Ctrl + C
```

---

## 本分支的改进（相对上游 sw78159/qishui-auto）

### 1. 支持无线调试，摆脱数据线依赖

数据线松动、接口接触不良时，Windows 会报「无法识别的 USB 设备(设备描述符请求失败)」，`adb devices` 直接为空。此时改用 Wi-Fi 连接：

**一次性开启（需要数据线连一次，几十秒即可）**

1. 用数据线把手机连上电脑，确认 `adb devices` 能看到设备
2. 双击 **`开启无线调试.bat`**
3. 成功后拔掉数据线，之后双击 `启动.bat` 即可

工具会自动完成：`adb tcpip 5555` → 读取手机 Wi-Fi IP（4 种方式兜底）→ `adb connect`，并把 IP 写入 `wireless_ip.txt`。

**主脚本的配套行为**

- 启动时**优先使用无线设备**；USB 与无线同时在线时，所有 adb 命令自动加 `-s` 锁定单个设备，避免 `more than one device` 报错
- **断线自动重连**：检测不到设备时读取 `wireless_ip.txt` 自动 `adb connect`，无需人工干预
- ⚠️ **手机重启后 5555 端口会失效**，需要重新插线跑一次 `开启无线调试.bat`

### 2. 修复点击调试图无法保存

`cv2.imwrite` 在 Windows 下无法写入含中文的路径（本项目目录名就是中文），导致 `debug_clicks/` 永远为空且静默失败、不报错。已改为 `cv2.imencode` + `buf.tofile()`。

### 3. 报错信息可定位

截图失败时区分 4 种原因并给出处置建议：

- 没有检测到任何设备（线没插好 / USB 模式是「仅充电」/ 换线换口）
- 设备未授权（手机上点「允许 USB 调试」）
- 设备 offline
- 能连上但截不到图（锁屏或系统限制截屏）

首次失败立即诊断，之后每 3 次重试一次，避免刷屏；恢复后提示「截图恢复正常」。

### 4. `启动.bat` 增加自检

分三步执行：打印解释器实际路径 → 校验 `cv2 / numpy / rapidocr_onnxruntime` 能否导入（缺包时直接给出安装命令）→ 打印 `adb devices`。避免只看到一堆 `ModuleNotFoundError` traceback。

### 5. 依赖安装（国内网络）

直连 PyPI 容易超时，建议走镜像：

```bash
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/
```

> 注意：如果电脑上装了多个 Python（例如 Anaconda 和官方版），`python` 指向哪个就在哪个环境里装依赖，否则双击 `启动.bat` 会报 `ModuleNotFoundError: No module named 'rapidocr_onnxruntime'`。

### 6. 关于 adb

本项目**不提交** adb 二进制（已在 `.gitignore` 中排除）。请自行准备以下三件套，放到项目目录下，或安装到系统 PATH：

- `adb.exe`
- `AdbWinApi.dll`
- `AdbWinUsbApi.dll`

可从 [Android Platform Tools](https://developer.android.com/tools/releases/platform-tools) 获取。
