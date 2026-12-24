#!/usr/bin/env bash
# 极路由X (HiWiFi C526A) lede 固件编译脚本 —— 在 WSL2 Ubuntu 内执行
# 用法: bash build.sh
set -euo pipefail

KIT_DIR="$(cd "$(dirname "$0")" && pwd)"
LEDE_DIR="${LEDE_DIR:-$HOME/lede}"
JOBS="${JOBS:-16}"
LOG="$KIT_DIR/build.log"

step() { printf '\n======== %s ========\n' "$*"; }

step "1/8 安装编译依赖"
sudo apt-get update
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
	build-essential clang flex bison g++ gawk gcc-multilib g++-multilib gettext git \
	libncurses-dev libssl-dev python3 python3-setuptools python3-distutils \
	rsync subversion swig time xsltproc zlib1g-dev unzip file wget curl \
	libelf-dev python3-pyelftools libtool-bin automake autoconf pkg-config \
	quilt bc cpio xz-utils zstd ccache libreadline-dev libltdl-dev gperf \
	device-tree-compiler

step "2/8 获取 lede 源码"
if [ ! -d "$LEDE_DIR/.git" ]; then
	git clone --depth=1 https://github.com/coolsnowwolf/lede.git "$LEDE_DIR"
fi
cd "$LEDE_DIR"

step "3/8 写入极路由X(C526A) 设备支持"
cp -a "$KIT_DIR/device/." "$LEDE_DIR/"
chmod +x target/linux/ipq40xx/base-files/etc/init.d/mt7615_reboot
chmod +x target/linux/ipq40xx/base-files/etc/hotplug.d/ieee80211/10_fix_wifi_mac
	chmod +x target/linux/ipq40xx/base-files/etc/uci-defaults/95-luci-theme-maofan
	chmod +x target/linux/ipq40xx/base-files/etc/uci-defaults/96-c526a-defaults
python3 "$KIT_DIR/prepare_device.py" "$LEDE_DIR"

step "4/8 追加 feeds"
while IFS= read -r line; do
	[ -z "$line" ] && continue
	grep -qF "$line" feeds.conf.default || echo "$line" >> feeds.conf.default
done < "$KIT_DIR/feeds.extra"

step "5/8 更新并安装 feeds"
./scripts/feeds update -a
./scripts/feeds install -a
	for pkg in luci-app-store luci-lib-taskd; do
		makefile="feeds/istore/luci/$pkg/src/Makefile"
		sed -i \
			-e 's|po/\$(lang)/\*\.po|po/$(call LuciPoDir,$(lang))/*.po|g' \
			-e 's|\.\$(lang)\.lmo|.$(or $(LUCI_LC_ALIAS.$(lang)),$(lang)).lmo|g' \
			"$makefile"
	done
	test -d feeds/luci/modules/luci-base/ucode \
		|| { echo "错误: MaoFan 需要 ucode LuCI，请使用 openwrt-23.05 或更新的 LuCI feed"; exit 1; }
	sed -i 's/luci-theme-bootstrap/luci-theme-maofan/g' feeds/luci/collections/*/Makefile

step "6/8 生成配置"
cp "$KIT_DIR/config.seed" .config
make defconfig
grep -q '^CONFIG_TARGET_ipq40xx_generic_DEVICE_hiwifi_c526a=y' .config \
	|| { echo "错误: 设备 hiwifi_c526a 未被识别"; exit 1; }
	for k in maofan-data maofan-stun luci-app-maofan luci-theme-maofan nlbwmon luci-app-store; do
		grep -q "^CONFIG_PACKAGE_$k=y" .config || { echo "错误: $k 未选中（依赖可能缺失）"; exit 1; }
	done
	grep -q '^CONFIG_LUCI_LANG_zh_Hans=y' .config \
		|| { echo "错误: 简体中文语言包未选中"; exit 1; }
	for k in luci-app-openclash luci-app-passwall; do
	grep -q "^CONFIG_PACKAGE_$k=y" .config || echo "警告: $k 未选中（依赖可能缺失）"
done

step "7/8 下载源码包"
for i in 1 2 3; do
	make download -j"$JOBS" && break
	echo "下载重试 $i/3 ..."
done

step "8/8 编译固件（日志: $LOG）"
if ! make -j"$JOBS" V=s 2>&1 | tee "$LOG"; then
	echo "编译失败，请查看 $LOG"
	exit 1
fi

mkdir -p "$KIT_DIR/output"
find bin/targets/ipq40xx/generic -maxdepth 1 -name '*c526a*' -exec cp -v {} "$KIT_DIR/output/" \;
cp -v bin/targets/ipq40xx/generic/sha256sums "$KIT_DIR/output/sha256sums" 2>/dev/null || true

step "完成"
ls -lh "$KIT_DIR/output"
