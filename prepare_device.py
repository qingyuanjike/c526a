#!/usr/bin/env python3
"""把极路由X(C526A)设备支持写入 lede 源码树（文本编辑部分）。

用法: python3 prepare_device.py <lede源码根目录>
二进制/脚本类文件已由 build.sh 用 device/ 目录覆盖拷贝。
"""
import sys
import pathlib

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()


def edit(rel, func):
    p = root / rel
    if not p.is_file():
        raise SystemExit(f"[prepare] 文件不存在: {p}")
    old = p.read_text(encoding="utf-8")
    new = func(old)
    if new == old:
        raise SystemExit(f"[prepare] 未产生修改，锚点可能已变化: {rel}")
    p.write_text(new, encoding="utf-8")
    print(f"[prepare] 已修改 {rel}")


def add_image_device(s):
    if "Device/hiwifi_c526a" in s:
        return s
    block = """
define Device/hiwifi_c526a
	$(call Device/FitzImage)
	$(call Device/UbiFit)
	DEVICE_VENDOR := HiWiFi
	DEVICE_MODEL := C526A
	SOC := qcom-ipq4019
	BLOCKSIZE := 128k
	PAGESIZE := 2048
	DEVICE_PACKAGES := ipq-wifi-hiwifi_c526a kmod-mt7615e kmod-mt7615-firmware
endef
TARGET_DEVICES += hiwifi_c526a
"""
    return s.rstrip() + "\n" + block


def add_network(s):
    if "hiwifi,c526a" in s:
        return s
    anchor_ports = '\t\tports="3:lan:2 4:lan:1 0t@eth1 5:wan 0t@eth0"\n\t\t;;\n'
    if anchor_ports not in s:
        raise SystemExit("[prepare] 02_network 中找不到 cm520 端口锚点")
    ins_ports = (
        "\thi" "wifi,c526a)\n"
        '\t\tports="2:lan:3 3:lan:2 4:lan:1 0t@eth1 5:wan 0t@eth0"\n'
        "\t\t;;\n"
    )
    s = s.replace(anchor_ports, anchor_ports + ins_ports, 1)

    anchor_mac = (
        "\tp2w,r619ac-128m)\n"
        "\t\tlan_mac=$(mtd_get_mac_binary ART 0)\n"
        "\t\twan_mac=$(mtd_get_mac_binary ART 6)\n"
        "\t\t;;\n"
    )
    if anchor_mac not in s:
        raise SystemExit("[prepare] 02_network 中找不到 r619ac MAC 锚点")
    ins_mac = (
        "\thi" "wifi,c526a)\n"
        '\t\tlan_mac=$(mtd_get_mac_ascii bdinfo "Vfac_mac ")\n'
        "\t\tlabel_mac=$lan_mac\n"
        '\t\twan_mac=$(macaddr_add "$lan_mac" 1)\n'
        "\t\t;;\n"
    )
    return s.replace(anchor_mac, anchor_mac + ins_mac, 1)


def add_platform(s):
    if "hiwifi,c526a" in s:
        return s
    anchor = "\tmobipromo,cm520-79f|\\\n"
    if anchor not in s:
        raise SystemExit("[prepare] platform.sh 中找不到 cm520 锚点")
    return s.replace(anchor, "\thi" "wifi,c526a|\\\n" + anchor, 1)


def add_ipq_wifi_mk(s):
    if "hiwifi_c526a" in s:
        return s
    anchor = "\txiaomi_be10000 \\\n"
    if anchor not in s:
        raise SystemExit("[prepare] ipq-wifi Makefile 中找不到 ALLWIFIBOARDS 锚点")
    s = s.replace(anchor, anchor + "\thiwifi_c526a \\\n", 1)

    tail_anchor = "$(foreach PACKAGE,$(ALLWIFIPACKAGES)"
    if tail_anchor not in s:
        raise SystemExit("[prepare] ipq-wifi Makefile 中找不到包生成尾部锚点")
    s = s.replace(
        tail_anchor,
        "$(eval $(call generate-ipq-wifi-package,hiwifi_c526a,HiWiFi C526A))\n\n" + tail_anchor,
        1,
    )
    return s


edit("target/linux/ipq40xx/image/generic.mk", add_image_device)
edit("target/linux/ipq40xx/base-files/etc/board.d/02_network", add_network)
edit("target/linux/ipq40xx/base-files/lib/upgrade/platform.sh", add_platform)
edit("package/firmware/ipq-wifi/Makefile", add_ipq_wifi_mk)

for rel, needle in [
    ("target/linux/ipq40xx/image/generic.mk", "Device/hiwifi_c526a"),
    ("target/linux/ipq40xx/base-files/etc/board.d/02_network", "hiwifi,c526a"),
    ("target/linux/ipq40xx/base-files/lib/upgrade/platform.sh", "hiwifi,c526a"),
    ("package/firmware/ipq-wifi/Makefile", "hiwifi_c526a"),
]:
    if needle not in (root / rel).read_text(encoding="utf-8"):
        raise SystemExit(f"[prepare] 校验失败: {rel}")

print("[prepare] 设备支持写入完成")
