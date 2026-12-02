# -*- coding: utf-8 -*-
"""
一次性把手机切到「无线 adb」模式。

用法：
  1. 用数据线把手机连上电脑（只要能连上几十秒就行，很短的断连也可以）
  2. 双击 开启无线调试.bat
  3. 成功后拔掉数据线，手机就通过 Wi-Fi 被电脑控制了

原理：adb tcpip 5555 让手机上的 adbd 监听 5555 端口，
     之后 adb connect <手机IP>:5555 即可通过局域网连接。
"""
import os
import re
import sys
import time
import subprocess

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ADB = os.path.join(SCRIPT_DIR, "adb.exe")
if not os.path.exists(ADB):
    ADB = "adb"

IP_FILE = os.path.join(SCRIPT_DIR, "wireless_ip.txt")
PORT = 5555


def run(args, timeout=20):
    return subprocess.run(
        [ADB] + list(args), capture_output=True, text=True,
        timeout=timeout, encoding="utf-8", errors="replace"
    )


def online_devices():
    r = run(["devices"])
    out = r.stdout or ""
    res = []
    for line in out.splitlines()[1:]:
        parts = line.split()
        if len(parts) >= 2 and parts[1] == "device":
            res.append(parts[0])
    return res


def usb_serial():
    for d in online_devices():
        if ":" not in d:
            return d
    return None


def get_phone_ip(serial=None):
    """从手机侧读 wlan0 的 IPv4，多套兜底"""
    pre = ["-s", serial] if serial else []
    probes = [
        ["shell", "ip", "-f", "inet", "addr", "show", "wlan0"],
        ["shell", "ip", "addr", "show", "wlan0"],
        ["shell", "ifconfig", "wlan0"],
    ]
    for p in probes:
        try:
            r = run(pre + p)
        except Exception:
            continue
        m = re.search(r"inet\s+(\d{1,3}(?:\.\d{1,3}){3})", r.stdout or "")
        if m:
            return m.group(1)

    # 兜底：默认路由里的 src
    try:
        r = run(pre + ["shell", "ip", "route"])
        m = re.search(r"src\s+(\d{1,3}(?:\.\d{1,3}){3})", r.stdout or "")
        if m:
            return m.group(1)
    except Exception:
        pass

    # 兜底：dhcp 属性
    try:
        r = run(pre + ["shell", "getprop", "dhcp.wlan0.ipaddress"])
        ip = (r.stdout or "").strip()
        if re.match(r"^\d{1,3}(?:\.\d{1,3}){3}$", ip):
            return ip
    except Exception:
        pass
    return None


def main():
    print("=" * 62)
    print("  开启无线调试（只需在手机插着数据线时运行一次）")
    print("=" * 62)
    print()

    devs = online_devices()
    if not devs:
        print("❌ 没有检测到设备，无线调试无法从这里直接开启。")
        print()
        print("   请先把手机用数据线连上电脑（USB 调试已授权，")
        print("   手机下拉通知栏里的 USB 模式选「传输文件」），再重新运行本工具。")
        print()
        print("   如果你连数据线实在不稳，可以改用安卓 11+ 的原生无线调试：")
        print("     手机：设置 -> 开发人员选项 -> 无线调试 -> 使用配对码配对")
        print("     电脑：adb pair 手机IP:配对端口   然后   adb connect 手机IP:5555")
        print()
        input("按回车退出...")
        return 1

    serial = usb_serial()
    if serial is None:
        print(f"⚠️ 当前只有无线设备在线 {devs}，可能已经配置过了。")
        ip = get_phone_ip()
        if ip:
            with open(IP_FILE, "w", encoding="utf-8") as f:
                f.write(ip)
            print(f"✅ 已记录手机 IP: {ip}（写入 wireless_ip.txt）")
        input("按回车退出...")
        return 0

    print(f"① 找到 USB 设备: {serial}")

    print("② 让手机监听 5555 端口 (adb tcpip 5555) ...")
    r = run(["-s", serial, "tcpip", str(PORT)])
    msg = ((r.stdout or "") + (r.stderr or "")).strip()
    print(f"   {msg if msg else '已下发指令'}")
    if "cannot" in msg.lower() or "error" in msg.lower():
        print("   ❌ 指令失败，请确认手机「USB 调试」已开启。")
        input("按回车退出...")
        return 1

    time.sleep(2.0)

    print("③ 读取手机 Wi-Fi IP ...")
    ip = get_phone_ip(serial)
    if not ip:
        print("   ⚠️ 自动读取失败，请手动查：手机 设置 -> WLAN -> 当前网络 -> IP")
        ip = input("   请手动输入手机 IP: ").strip()
    if not ip:
        print("   ❌ 没有 IP，无法继续。")
        input("按回车退出...")
        return 1
    print(f"   IP = {ip}")

    target = f"{ip}:{PORT}"
    print(f"④ 连接 {target} ...")
    r = run(["connect", target])
    print(f"   {((r.stdout or '') + (r.stderr or '')).strip()}")

    time.sleep(1.5)
    devs = online_devices()
    if target in devs:
        with open(IP_FILE, "w", encoding="utf-8") as f:
            f.write(ip)
        print()
        print("=" * 62)
        print(f"  ✅ 无线调试已就绪：{target}")
        print(f"     已写入 {os.path.basename(IP_FILE)}，主脚本会自动使用")
        print("=" * 62)
        print()
        print("   现在可以拔掉数据线了。建议先验证一下：")
        print(f"     adb devices      # 应显示 {target}  device")
        print()
        print("   注意：手机重启后 5555 端口会失效，需要重新插线跑一次本工具。")
    else:
        print()
        print("❌ 连接失败。常见原因：")
        print("   · 手机和电脑不在同一个 Wi-Fi / 路由器开了 AP 隔离")
        print("   · 手机防火墙或省电策略拦截")
        print(f"   · IP 不对，可手动执行: adb connect {target} 再试")
    print()
    input("按回车退出...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
