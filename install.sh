#!/bin/bash
PATH=/www/server/panel/pyenv/bin:/bin:/sbin:/usr/bin:/usr/sbin:/usr/local/bin:/usr/local/sbin:~/bin
export PATH
install_tmp='/tmp/bt_install.pl'
Install_tokenrhythm()
{
	mkdir -p /www/server/panel/plugin/tokenrhythm/log
	echo '安装完成' > $install_tmp
}

Uninstall_tokenrhythm()
{
	crontab -l 2>/dev/null | grep -v 'tokenrhythm-refresh:v1' | crontab - 2>/dev/null || true
	rm -rf /www/server/panel/plugin/tokenrhythm
}

action=$1
if [ "${1}" == 'install' ];then
	Install_tokenrhythm
else
	Uninstall_tokenrhythm
fi
