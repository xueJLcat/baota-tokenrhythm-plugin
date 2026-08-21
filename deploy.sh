#!/bin/bash
PATH=/www/server/panel/pyenv/bin:/bin:/sbin:/usr/bin:/usr/sbin:/usr/local/bin:/usr/local/sbin:~/bin
export PATH

SRC=/opt/gitProjects/baota-rhythm-plugin
DST=/www/server/panel/plugin/tokenrhythm

mkdir -p $DST/log

for f in info.json tokenrhythm_main.py refresh_task.py index.html install.sh upgrade.sh repair.sh icon.png; do
	if [ -f "$SRC/$f" ];then
		cp -f "$SRC/$f" "$DST/$f"
		echo "已同步: $f"
	else
		echo "跳过(文件不存在): $f"
	fi
done

for f in install.sh upgrade.sh repair.sh deploy.sh; do
	[ -f "$DST/$f" ] && chmod +x "$DST/$f"
done
[ -f "$SRC/deploy.sh" ] && chmod +x "$SRC/deploy.sh"

[ -f "$DST/accounts.dat" ] && chmod 600 "$DST/accounts.dat"

touch /www/server/panel/data/tokenrhythm.pl

echo "部署完成。请在浏览器强刷(Ctrl+F5)面板页面后打开插件。"
echo "若仍加载旧代码,请执行: /etc/init.d/bt restart"
