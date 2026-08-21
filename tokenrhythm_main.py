# -*- coding: utf-8 -*-
# v1.1: 上游错误分流(三元组)、瞬时错误保留上次成功缓存、搜索增强、GetKeyUsage 参数校验、单次导入 200 条上限
# v1.2: tr_ref_device/name/remark 可选化,Cookie 头条件化(仅非空时携带 tr_ref_device)
# v1.4: 删除账号归档(history.dat)、插件操作日志(oplog.dat)与 GetOpLog、GetStats 聚合统计、CheckAccounts 提速(with_me 可选)
# v1.5: 新增 ClearOpLog/ClearArchive 清空操作日志与删除归档接口
# v1.6: 余额趋势快照(snapshots.dat)与 GetTrend/ClearTrend 接口
# v1.8: 并发文件锁(flock)、CheckAccounts 两阶段重构(上游 IO 与落盘分离)、趋势单账号窗口前填充
# v1.10: 趋势快照扩展(调用次数/Token 用量/账号数序列)、定时刷新(cron)、成本排行统计
# v1.11: 每次刷新存点(60 秒合并窗口)、趋势颗粒度可选(分钟/小时)与 1/7/30/90 天窗口、快照老化压缩
# v1.12: 审计修复——锁判空、刷新 running 守卫、cron 同步原子化回滚、token 指纹防串写、聚合 carry、坏点防御、时区偏移解析
# v1.13: 账号状态 5 态模型(unchecked/expired/abnormal/low/ok)、低余额阈值配置、列表筛选与排序
# v1.14: 统计页签按行删除——单条归档删除(DelArchiveEntry)
# v1.15: 移除按账号名清除功能(PurgeByName),仅保留已删除账号的单条记录删除
# v1.16: 审计修复——原子写盘、阈值 0 语义、分页钳位、检查上限显式化、bucket 升档保护、配置完整回滚、refresh_task 标记防泄漏
# v1.22: 趋势筛选联动修复——单账号模式统一走桶网格(粒度/窗口筛选生效)、days 白名单新增 3 天窗口(自动粒度 30 分钟桶)
# v1.23: 账号趋势(accountPoints)同走桶网格+末值下传, 粒度/窗口切换在账号趋势图生效(此前仅窗口截断, 粒度无效果)
# v1.24: 功能性审计修复——快照失败序列并入中断(errorCalls+abortedCalls 对齐"失败含中断"口径)、EditAccount 支持清空 tr_ref_device 与空备注回归自动命名、旧 2 元快照点兼容(缺失列补 None 不再整体丢弃)、RunRefreshNow 补操作日志
# v1.25: 第二轮审计修复——批量导入全部重复(0 入库)也写操作日志(审计留痕)
# v1.26: 新增 GetZeroBalanceKeys——余额耗尽(可用余额 ≤ 0)账号 Key 清单(按最近检查缓存筛选账号, 逐账号实时查询上游 Key)
# v1.27: 低余额 Key 清单阈值页签内可配置——新增 GetExhaustThreshold/SetExhaustThreshold(配置项 exhaust_threshold, 默认 5.0, 独立于 low_balance), GetZeroBalanceKeys 支持 threshold 参数(缺省回退配置)并随响应返回生效阈值
# v1.28: 删除账号不再清除趋势序列(对齐统计归档留存)——DelAccount 保留序列、归档 200 条挤出才清理;GetTrend 支持已删除账号单查并纳入聚合;DelArchiveEntry/ClearArchive 永久删除归档时同步清理留存序列;新增 GetArchiveOptions(趋势下拉用)
# v1.30: 趋势操作区挤兑修复与注释精简(纯前端, 后端仅同步版本号)
# v1.31: 修复 API Key 页签创建 Key 报「插件不存在」——name 为宝塔 /plugin 路由保留参数(定位插件名), CreateApiKey 改用 key_name 传 Key 名称
# v1.32: 确认弹窗点「确认」不关闭修复——新版面板 bt.confirm 基于 layer.confirm 不再自动关闭, 新增 TokenRhythm.ask 封装(确认后手动关闭弹层), 全部确认场景统一走封装(前端修复, 后端仅同步版本号)
# v1.29: 第三轮审计修复——exhaust_threshold 配置键修复可加载;GetTrend 归档序列按 deleted_at 截断(已删账号末值不再进位到当前, 同 token 重添不再双计)与桶网格末尾补 now 点(修复分钟粒度大窗口尾部缺段);oplog 落盘加进程内线程锁;CheckAccounts 指纹跳过账号如实报未落盘;__parse_utc_iso 紧凑偏移;ResetAccountsCache 去重;GetZeroBalanceKeys 截断标识;定时刷新心跳续约(refresh_task)
# v1.33: 邀请推广查询——新增 GetReferralInfo(实时上游 /api/referrals/me)与 GetReferralRecords(/api/referrals/records 分页透传), 仅按需实时查询不落缓存
# v1.34: 操作列挤兑修复——新增「邀请」后 5 动作超出 190px 固定列宽被挤兑换行, 操作列加宽至 232px(实测 5 动作内容约 186px + td padding 16px)并强制链接单行(纯前端, 后端仅同步版本号)
# v1.35: 邀请弹窗留白修复——弹窗改仅约束宽度、高度随内容自适应(固定 660px 高度在记录少/空时底部大片留白), 末节区块去除底部边距(纯前端, 后端仅同步版本号)
# v1.36: 趋势聚合口径拆分——下拉新增「全部账号及删除(聚合)」(在册+已删除留存, 沿用旧默认口径), 原「全部账号(聚合)」改为仅在册账号(access_key 哨兵 __active__/__all__, 历史空值仍含已删除不破坏旧契约)
# v1.37: 账号透视图多账号对比——新增 GetTrendCompare 只读接口(access_keys 批量对比最多 20 个账号, 在册+已删除同网格投影, 已删账号曲线按 deleted_at 截断)
# v1.38: 统计页签「按账号名统计」/「已删除账号」表头新增三角箭头点击排序, 交互对齐账号管理列表(纯前端本地排序, 后端仅同步版本号)
# v1.39: 账号透视图优化——去眼睛图标纯文字, 对比上限 20→30(GetTrendCompare 上限同步), 默认窗口 30 天→1 天(前端默认与后端缺省同步), 图表弹性占满页签全高
# v1.40: 透视图高度改固定值——.tr-persp-body 高度 JS 实测(弹层内容高-页签栏-页头)与插件弹层同高, 随 fitLayer 同步(纯前端, 后端仅同步版本号)
# v1.41: 环比页签——新增 GetChainRatio 只读接口(日/周/月环比, 本期 [周期起点, now] 对上期同期等长窗口; 复用趋势 snapshots, 累计指标取区间增量, 余额/账号数取期末值, 聚合口径同「全部账号及删除」, 已删账号按 deleted_at 截断)
# v1.42: 审计修复——透视图 sizePerspBody 隐藏页签测量页头高度为 0 致 body 定长偏大(进入页签底部撑出滚动), 改仅页签可见时测量并在进入页签时补测; 环比上期无数据(null)时徽标对齐「新增」语义(纯前端, 后端仅同步版本号)
# v1.43: 免责申明页签——新增第 11 页签(静态纯展示): 项目 GitHub 地址(外链+一键复制)、完整免责声明条款(非隶属/合规自负/凭据保管责任/按现状无担保/责任限制/数据参考性/开源更新/不可抗力/条款接受); README 免责声明同步扩充完整版(纯前端, 后端仅同步版本号)
# v1.44: 免责申明扩展——免责条款 10 条扩至 16 条: 新增知识产权与商标声明、隐私与个人信息声明、二次分发与修改版声明(唯一官方渠道)、第三方依赖与上游服务依赖声明、适用主体与未成年人禁用、条款可分割性与争议解决; 责任限制补充免费提供免责表述; README 免责声明同步扩充(纯前端, 后端仅同步版本号)
# v1.45: 环比页签底部留白修复——参考账号透视图定高逻辑: 页头下内容包入 .tr-ratio-body, 高度 JS 实测(弹层内容高-页签栏-页头)占满页签, 两行对比图 flex:1 均分剩余高度(替代 210px 定高), 空态卡同步撑满; sizeRatioBody 随 fitLayer/窗口缩放与 setTab 进入页签联动(纯前端, 后端仅同步版本号)

import os
import json
import time
import re
import fcntl
import hashlib
import tempfile
import threading
from datetime import datetime, timedelta

import requests
import public


class tokenrhythm_main:
    _VERSION = '1.45'
    _PLUGIN_DIR = os.path.join(public.get_plugin_path(), 'tokenrhythm')
    _DATA_FILE = os.path.join(_PLUGIN_DIR, 'accounts.dat')
    _ARCHIVE_FILE = os.path.join(_PLUGIN_DIR, 'history.dat')
    _OPLOG_FILE = os.path.join(_PLUGIN_DIR, 'oplog.dat')
    _SNAP_FILE = os.path.join(_PLUGIN_DIR, 'snapshots.dat')
    _CONFIG_FILE = os.path.join(_PLUGIN_DIR, 'config.dat')
    _LOCK_FILE = os.path.join(_PLUGIN_DIR, 'plugin.lock')
    _BASE_URL = 'https://tokenrhythm.studio'
    _TOKEN_RE = re.compile(r'^sess_[A-Za-z0-9_\-]{8,64}$')
    _KEY_ID_RE = re.compile(r'^[A-Za-z0-9_\-]{1,64}$')
    _CRON_MARKER = '# tokenrhythm-refresh:v1'
    _CRON_CMD = '/www/server/panel/pyenv/bin/python /www/server/panel/plugin/tokenrhythm/refresh_task.py >> /www/server/panel/plugin/tokenrhythm/log/auto_refresh.log 2>&1 ' + _CRON_MARKER
    _OPLOG_LOCK = threading.Lock()

    def __aes_key(self):
        key_file = os.path.join(public.get_panel_path(), 'data', 'a_pass.pl')
        key = public.readFile(key_file)
        if not key:
            key = public.GetRandomString(16)
            public.writeFile(key_file, key)
        return key

    def __data_dir(self):
        if not os.path.isdir(self._PLUGIN_DIR):
            os.makedirs(self._PLUGIN_DIR)
        return self._PLUGIN_DIR

    def __lock(self):
        try:
            self.__data_dir()
        except Exception:
            pass
        try:
            fd = open(self._LOCK_FILE, 'w')
        except Exception:
            return None
        deadline = time.time() + 15
        while True:
            try:
                fcntl.flock(fd.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                return fd
            except Exception:
                if time.time() >= deadline:
                    try:
                        fd.close()
                    except Exception:
                        pass
                    return None
                time.sleep(0.05)

    def __try_lock(self):
        try:
            self.__data_dir()
        except Exception:
            pass
        try:
            fd = open(self._LOCK_FILE, 'w')
        except Exception:
            return None
        try:
            fcntl.flock(fd.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            return fd
        except Exception:
            try:
                fd.close()
            except Exception:
                pass
            return None

    def __unlock(self, fd):
        if fd is None:
            return
        try:
            fcntl.flock(fd.fileno(), fcntl.LOCK_UN)
        except Exception:
            pass
        try:
            fd.close()
        except Exception:
            pass

    def __load_accounts(self):
        if not os.path.exists(self._DATA_FILE):
            return []
        raw = public.readFile(self._DATA_FILE)
        if not raw:
            return []
        try:
            accounts = json.loads(public.aes_decrypt(raw, self.__aes_key()))
        except Exception:
            return []
        if not isinstance(accounts, list):
            return []
        return accounts

    def __atomic_write(self, path, body):
        target_dir = os.path.dirname(path) or '.'
        try:
            tmp_fd, tmp_path = tempfile.mkstemp(prefix='.tmp_', dir=target_dir)
            try:
                with os.fdopen(tmp_fd, 'w') as f:
                    f.write(body)
                    f.flush()
                    os.fsync(f.fileno())
                os.replace(tmp_path, path)
                os.chmod(path, 0o600)
                return
            except Exception:
                try:
                    os.remove(tmp_path)
                except Exception:
                    pass
                raise
        except Exception:
            if public.writeFile(path, body) is False:
                raise RuntimeError('write failed: %s' % path)
            os.chmod(path, 0o600)

    def __save_accounts(self, accounts):
        self.__data_dir()
        body = public.aes_encrypt(json.dumps(accounts), self.__aes_key())
        self.__atomic_write(self._DATA_FILE, body)

    def __load_archive(self):
        if not os.path.exists(self._ARCHIVE_FILE):
            return []
        raw = public.readFile(self._ARCHIVE_FILE)
        if not raw:
            return []
        try:
            archive = json.loads(public.aes_decrypt(raw, self.__aes_key()))
        except Exception:
            return []
        if not isinstance(archive, list):
            return []
        return archive

    def __save_archive(self, archive):
        self.__data_dir()
        body = public.aes_encrypt(json.dumps(archive), self.__aes_key())
        self.__atomic_write(self._ARCHIVE_FILE, body)

    def __load_oplog(self):
        if not os.path.exists(self._OPLOG_FILE):
            return []
        raw = public.readFile(self._OPLOG_FILE)
        if not raw:
            return []
        try:
            oplog = json.loads(public.aes_decrypt(raw, self.__aes_key()))
        except Exception:
            return []
        if not isinstance(oplog, list):
            return []
        return oplog

    def __save_oplog(self, oplog):
        self.__data_dir()
        body = public.aes_encrypt(json.dumps(oplog), self.__aes_key())
        self.__atomic_write(self._OPLOG_FILE, body)

    def __load_snapshots(self):
        if not os.path.exists(self._SNAP_FILE):
            return {}
        raw = public.readFile(self._SNAP_FILE)
        if not raw:
            return {}
        try:
            snaps = json.loads(public.aes_decrypt(raw, self.__aes_key()))
        except Exception:
            return {}
        if not isinstance(snaps, dict):
            return {}
        return snaps

    def __save_snapshots(self, snaps):
        self.__data_dir()
        body = public.aes_encrypt(json.dumps(snaps), self.__aes_key())
        self.__atomic_write(self._SNAP_FILE, body)

    def __default_config(self):
        return {'enabled': False, 'interval': 30, 'last_run': 0, 'last_result': '', 'running': None, 'low_balance': 10.0, 'exhaust_threshold': 5.0}

    def __load_config(self):
        cfg = self.__default_config()
        if not os.path.exists(self._CONFIG_FILE):
            return cfg
        raw = public.readFile(self._CONFIG_FILE)
        if not raw:
            return cfg
        try:
            data = json.loads(public.aes_decrypt(raw, self.__aes_key()))
        except Exception:
            return self.__default_config()
        if not isinstance(data, dict):
            return cfg
        for key in cfg:
            if key in data:
                cfg[key] = data[key]
        return cfg

    def __save_config(self, cfg):
        self.__data_dir()
        body = public.aes_encrypt(json.dumps(cfg), self.__aes_key())
        self.__atomic_write(self._CONFIG_FILE, body)

    def __check_and_mark_running(self):
        fd = self.__lock()
        if fd is None:
            return (False, '系统繁忙, 请稍后重试')
        try:
            cfg = self.__load_config()
            running = cfg.get('running')
            now = int(time.time())
            if isinstance(running, dict):
                last_t = int(self.__to_num(running.get('t') or 0))
                if last_t > 0 and now - last_t < 1800:
                    return (False, '上一次刷新仍在进行中')
            cfg['running'] = {'pid': os.getpid(), 't': now}
            self.__save_config(cfg)
            return (True, None)
        finally:
            self.__unlock(fd)

    def __clear_running(self):
        fd = self.__lock()
        if fd is None:
            return
        try:
            cfg = self.__load_config()
            cfg['running'] = None
            self.__save_config(cfg)
        finally:
            self.__unlock(fd)

    def __read_crontab(self):
        result = public.ExecShell('crontab -l 2>/dev/null')
        out = result[0] if isinstance(result, tuple) else result
        if not out:
            return []
        return [line.rstrip('\n') for line in str(out).splitlines()]

    def __write_crontab(self, lines):
        tmp_fd, tmp_file = tempfile.mkstemp(prefix='tokenrhythm_cron_')
        try:
            with os.fdopen(tmp_fd, 'w') as f:
                f.write('\n'.join(lines) + ('\n' if lines else ''))
            result = public.ExecShell('crontab %s' % tmp_file)
            if isinstance(result, tuple) and result[1]:
                raise RuntimeError(str(result[1]).strip())
        finally:
            try:
                os.remove(tmp_file)
            except Exception:
                pass

    def __cron_schedule(self, interval):
        interval = int(self.__to_num(interval))
        if interval < 60:
            return '*/%d * * * *' % interval
        if interval >= 1440:
            return '0 0 * * *'
        hours = interval // 60
        return '0 */%d * * *' % hours

    def __sync_cron(self, enabled, interval):
        try:
            lines = self.__read_crontab()
            lines = [line for line in lines if self._CRON_MARKER not in line]
            if enabled:
                lines.append('%s %s' % (self.__cron_schedule(interval), self._CRON_CMD))
            self.__write_crontab(lines)
        except Exception as e:
            raise RuntimeError(str(e))

    def __cron_active(self):
        try:
            lines = self.__read_crontab()
            for line in lines:
                if self._CRON_MARKER in line:
                    return True
        except Exception:
            pass
        return False

    def __prune_points(self, pts, now):
        expire_before = now - 90 * 86400
        while pts:
            if not isinstance(pts[0], list):
                pts.pop(0)
                continue
            if self.__to_num(pts[0][0]) < expire_before:
                pts.pop(0)
                continue
            break
        if len(pts) > 9000:
            dense_after = now - 48 * 3600
            kept = []
            last_kept_t = None
            for pt in pts:
                if not isinstance(pt, list):
                    continue
                t = self.__to_num(pt[0])
                if t >= dense_after:
                    kept.append(pt)
                    last_kept_t = t
                    continue
                if last_kept_t is None or t - last_kept_t >= 1800:
                    kept.append(pt)
                    last_kept_t = t
            pts[:] = kept
        while len(pts) > 12000:
            pts.pop(0)
        return pts

    def __append_snap_point(self, snaps, access_key, values):
        pts = snaps.get(access_key, [])
        if not isinstance(pts, list):
            pts = []
        now = int(time.time())
        if not isinstance(values, list):
            values = []
        point = [now] + [self.__to_num(v) for v in values]
        if pts and isinstance(pts[-1], list) and len(pts[-1]) >= 2 and now - self.__to_num(pts[-1][0]) < 60:
            pts[-1] = point
        else:
            pts.append(point)
        self.__prune_points(pts, now)
        snaps[access_key] = pts

    def __append_count_point(self, snaps, count):
        pts = snaps.get('__accounts__', [])
        if not isinstance(pts, list):
            pts = []
        now = int(time.time())
        point = [now, int(self.__to_num(count))]
        if pts and isinstance(pts[-1], list) and len(pts[-1]) >= 2 and now - self.__to_num(pts[-1][0]) < 60:
            pts[-1] = point
        else:
            pts.append(point)
        self.__prune_points(pts, now)
        snaps['__accounts__'] = pts

    def __new_cache(self):
        return {
            'checked_at': 0,
            'ok': False,
            'error': '',
            'name': '',
            'status': '',
            'availableBalanceCny': 0,
            'balanceCny': 0,
            'frozenBalanceCny': 0,
            'expiringBalanceCny': 0,
            'costCny': 0,
            'signupReward': 0,
            'nextExpiryAt': '',
            'currency': 'CNY',
            'calls': 0,
            'successCalls': 0,
            'errorCalls': 0,
            'abortedCalls': 0,
            'inputTokens': 0,
            'outputTokens': 0
        }

    def __mask(self, s):
        if not s:
            return ''
        s = str(s)
        if len(s) <= 8:
            return '*' * len(s)
        return s[:6] + '****' + s[-4:]

    def __find_index(self, accounts, access_key):
        for i in range(len(accounts)):
            if accounts[i].get('access_key') == access_key:
                return i
        return -1

    def __find(self, accounts, access_key):
        index = self.__find_index(accounts, access_key)
        if index < 0:
            return None
        return accounts[index]

    def __to_num(self, value):
        try:
            return float(value)
        except Exception:
            return 0.0

    def __parse_utc_iso(self, value):
        try:
            s = str(value or '').strip()
            if not s:
                return None
            if s.endswith('Z'):
                s = s[:-1]
            if ' ' in s and 'T' not in s:
                s = s.replace(' ', 'T', 1)
            date_part, _, time_part = s.partition('T')
            off_sign = 0
            tz_tail = ''
            if '+' in time_part:
                time_part, tz_tail = time_part.split('+', 1)
                off_sign = 1
            elif '-' in time_part and 'T' in s:
                time_part, tz_tail = time_part.split('-', 1)
                off_sign = -1
            off_h = 0
            off_m = 0
            if off_sign:
                try:
                    oh, _, om = tz_tail.strip().partition(':')
                    oh_d = re.sub(r'[^0-9]', '', oh)
                    om_d = re.sub(r'[^0-9]', '', om)
                    # 紧凑偏移(+0800 无冒号): 4 位数字拆为 HH/MM
                    if not om_d and len(oh_d) == 4:
                        om_d = oh_d[2:]
                        oh_d = oh_d[:2]
                    if oh_d:
                        off_h = int(oh_d)
                    if om_d:
                        off_m = int(om_d)
                    # 非法偏移按无时区处理, 避免解析出离谱时刻
                    if off_h > 14 or off_m > 59:
                        off_sign = 0
                        off_h = 0
                        off_m = 0
                except Exception:
                    off_sign = 0
            micro = 0
            if '.' in time_part:
                time_part, frac = time_part.split('.', 1)
                digits = re.sub(r'[^0-9]', '', frac)
                if digits:
                    micro = int((digits + '000000')[:6])
            if not time_part:
                return None
            if time_part.count(':') == 1:
                time_part += ':00'
            dt = datetime.strptime(date_part + ' ' + time_part, '%Y-%m-%d %H:%M:%S')
            dt = dt + timedelta(microseconds=micro)
            if off_sign == 1:
                dt = dt - timedelta(hours=off_h, minutes=off_m)
            elif off_sign == -1:
                dt = dt + timedelta(hours=off_h, minutes=off_m)
            return dt
        except Exception:
            return None

    def __write_op_log(self, msg):
        try:
            public.WriteLog('TokenRhythm', msg)
        except Exception:
            pass
        fd = self.__try_lock()
        try:
            # v1.29: oplog 落盘加线程锁——持外层锁的方法内调用时 __try_lock 必然失败(同进程不同 fd 互斥),
            # 此时仍可能与锁外写者并发, 进程级锁兜底防丢条
            with self._OPLOG_LOCK:
                oplog = self.__load_oplog()
                if not isinstance(oplog, list):
                    oplog = []
                oplog.insert(0, {'t': int(time.time()), 'm': msg})
                self.__save_oplog(oplog[:500])
        except Exception:
            pass
        finally:
            self.__unlock(fd)

    def __upstream(self, account, method, path, params=None, body=None):
        sess_token = account.get('sess_token', '') or ''
        tr_ref_device = account.get('tr_ref_device', '') or ''
        cookie = 'tr_session=%s' % sess_token
        if tr_ref_device:
            cookie = 'tr_ref_device=%s; %s' % (tr_ref_device, cookie)
        headers = {
            'Authorization': 'Bearer ' + sess_token,
            'Cookie': cookie,
            'User-Agent': 'Mozilla/5.0'
        }
        if body is not None:
            headers['Content-Type'] = 'application/json'
        try:
            resp = requests.request(
                method,
                self._BASE_URL + path,
                params=params,
                headers=headers,
                json=body,
                timeout=(5, 12)
            )
        except Exception:
            return (False, '上游请求超时或网络异常, 请稍后重试', 'network')
        if resp.status_code == 401:
            return (False, '凭据失效或 Token/Cookie 不匹配，请重新登录 tokenrhythm.studio 获取', 'auth')
        if resp.status_code == 404:
            return (False, '资源不存在或已被删除', 'notfound')
        if resp.status_code == 415:
            return (False, '上游要求 JSON 请求头', 'upstream')
        if resp.status_code < 200 or resp.status_code >= 300:
            return (False, '上游错误 HTTP %s: %s' % (resp.status_code, resp.text[:200]), 'http')
        try:
            payload = resp.json()
        except Exception:
            return (False, '上游返回数据解析失败', 'baddata')
        if not isinstance(payload, dict):
            return (False, '上游返回数据格式错误', 'baddata')
        code = payload.get('code')
        if code == 0:
            return (True, payload.get('data'), 'ok')
        if code in ('UNAUTHORIZED', 'FORBIDDEN'):
            return (False, '凭据失效或 Token/Cookie 不匹配，请重新登录 tokenrhythm.studio 获取', 'auth')
        message = payload.get('message', '') or payload.get('msg', '') or ''
        return (False, '上游错误(%s): %s' % (code, message), 'upstream')

    def __account_state(self, account, threshold):
        cache = account.get('cache')
        if not isinstance(cache, dict):
            cache = {}
        checked_at = int(self.__to_num(cache.get('checked_at') or 0))
        if checked_at == 0:
            return 'unchecked'
        if not cache.get('ok'):
            return 'expired'
        available = self.__to_num(cache.get('availableBalanceCny', 0))
        if available <= 0:
            return 'abnormal'
        if available <= self.__to_num(threshold):
            return 'low'
        return 'ok'

    def GetAccountList(self, get):
        p = getattr(get, 'p', '1')
        limit = getattr(get, 'limit', '20')
        search = str(getattr(get, 'search', '') or '').strip()
        try:
            p = int(p)
        except Exception:
            p = 1
        try:
            limit = int(limit)
        except Exception:
            limit = 20
        if p < 1:
            p = 1
        if limit < 1:
            limit = 20
        elif limit > 2000:
            limit = 2000
        state_f = str(getattr(get, 'state', '') or '').strip()
        if state_f not in ('', 'ok', 'low', 'abnormal', 'expired', 'unchecked'):
            state_f = ''
        sort_f = str(getattr(get, 'sort', 'addtime') or 'addtime').strip()
        if sort_f not in ('addtime', 'balance', 'cost', 'calls', 'checked', 'remark'):
            sort_f = 'addtime'
        order_f = str(getattr(get, 'order', 'desc') or 'desc').strip()
        if order_f not in ('asc', 'desc'):
            order_f = 'desc'
        lb = self.__load_config().get('low_balance')
        threshold = self.__to_num(lb) if lb is not None else 10.0
        accounts = self.__load_accounts()
        accounts.sort(key=lambda item: item.get('addtime', 0), reverse=True)
        if search:
            filtered = []
            for item in accounts:
                cache = item.get('cache')
                if not isinstance(cache, dict):
                    cache = {}
                sess_token = item.get('sess_token') or ''
                if search in (item.get('remark') or ''):
                    filtered.append(item)
                elif search in (cache.get('name') or ''):
                    filtered.append(item)
                elif search in sess_token:
                    filtered.append(item)
                elif search in self.__mask(sess_token):
                    filtered.append(item)
            accounts = filtered
        items = []
        for item in accounts:
            cache = item.get('cache')
            if not isinstance(cache, dict):
                cache = {}
            ref_device = item.get('tr_ref_device') or ''
            items.append({
                'access_key': item.get('access_key', ''),
                'remark': item.get('remark', ''),
                'sess_token_masked': self.__mask(item.get('sess_token', '')),
                'tr_ref_device_masked': self.__mask(ref_device) or '',
                'has_ref_device': bool(ref_device),
                'addtime': item.get('addtime', 0),
                'uptime': item.get('uptime', 0),
                'cache': cache,
                'state': self.__account_state(item, threshold)
            })
        if state_f:
            items = [it for it in items if it['state'] == state_f]
        if sort_f == 'balance':
            items.sort(key=lambda it: self.__to_num((it.get('cache') or {}).get('availableBalanceCny', 0)), reverse=(order_f == 'desc'))
        elif sort_f == 'cost':
            items.sort(key=lambda it: self.__to_num((it.get('cache') or {}).get('costCny', 0)), reverse=(order_f == 'desc'))
        elif sort_f == 'calls':
            items.sort(key=lambda it: self.__to_num((it.get('cache') or {}).get('calls', 0)), reverse=(order_f == 'desc'))
        elif sort_f == 'checked':
            items.sort(key=lambda it: self.__to_num((it.get('cache') or {}).get('checked_at', 0)), reverse=(order_f == 'desc'))
        elif sort_f == 'remark':
            items.sort(key=lambda it: str(it.get('remark') or ''), reverse=(order_f == 'desc'))
        else:
            items.sort(key=lambda it: self.__to_num(it.get('addtime', 0)), reverse=(order_f == 'desc'))
        max_page = 1 if not items else (len(items) + limit - 1) // limit
        if p > max_page:
            p = max(1, max_page)
        import page
        info = {
            'p': p,
            'count': len(items),
            'row': limit,
            'return_js': ''
        }
        try:
            from flask import request
            info['uri'] = public.url_encode(request.full_path)
        except Exception:
            info['uri'] = ''
        page_html = page.Page().GetPage(info)
        start_idx = (p - 1) * limit
        end_idx = p * limit
        return {'status': True, 'msg': 'ok', 'page': page_html, 'count': len(items), 'list': items[start_idx:end_idx]}

    def AddAccount(self, get):
        if not hasattr(get, 'sess_token') or not str(get.sess_token).strip():
            return public.returnMsg(False, '缺少参数! sess_token')
        sess_token = str(get.sess_token).strip()
        if not self._TOKEN_RE.match(sess_token):
            return public.returnMsg(False, 'sess_token 格式错误,需以 sess_ 开头')
        remark = str(getattr(get, 'remark', '') or '').strip()
        if not remark:
            remark = '账号-' + sess_token[-4:]
        if len(remark) > 50:
            return public.returnMsg(False, '备注长度不能超过50字符')
        tr_ref_device = str(getattr(get, 'tr_ref_device', '') or '').strip()
        fd = self.__lock()
        if fd is None:
            return public.returnMsg(False, '系统繁忙, 请稍后重试')
        try:
            accounts = self.__load_accounts()
            for item in accounts:
                if item.get('sess_token') == sess_token:
                    return public.returnMsg(False, '账号已存在(凭据重复)')
            now = int(time.time())
            accounts.append({
                'access_key': public.GetRandomString(24),
                'remark': remark,
                'sess_token': sess_token,
                'tr_ref_device': tr_ref_device,
                'addtime': now,
                'uptime': now,
                'cache': self.__new_cache()
            })
            self.__save_accounts(accounts)
            snaps = self.__load_snapshots()
            self.__append_count_point(snaps, len(accounts))
            self.__save_snapshots(snaps)
            self.__write_op_log('添加账号: %s' % (remark if remark else self.__mask(sess_token)))
            return public.returnMsg(True, '添加成功')
        finally:
            self.__unlock(fd)

    def EditAccount(self, get):
        if not hasattr(get, 'access_key') or not str(get.access_key).strip():
            return public.returnMsg(False, '缺少参数! access_key')
        fd = self.__lock()
        if fd is None:
            return public.returnMsg(False, '系统繁忙, 请稍后重试')
        try:
            accounts = self.__load_accounts()
            index = self.__find_index(accounts, str(get.access_key).strip())
            if index < 0:
                return public.returnMsg(False, '账号不存在')
            account = accounts[index]
            rename_auto = False
            if hasattr(get, 'remark'):
                remark = str(get.remark or '').strip()
                if remark:
                    if len(remark) > 50:
                        return public.returnMsg(False, '备注长度不能超过50字符')
                    account['remark'] = remark
                else:
                    # 显式清空备注: 回归 AddAccount 同款自动命名(token 变更时用新 token, 故延后执行)
                    rename_auto = True
            if hasattr(get, 'sess_token') and str(get.sess_token).strip():
                sess_token = str(get.sess_token).strip()
                if not self._TOKEN_RE.match(sess_token):
                    return public.returnMsg(False, 'sess_token 格式错误,需以 sess_ 开头')
                if sess_token != account.get('sess_token'):
                    for item in accounts:
                        if item.get('sess_token') == sess_token and item.get('access_key') != account.get('access_key'):
                            return public.returnMsg(False, '账号已存在(凭据重复)')
                    account['sess_token'] = sess_token
                    account['cache'] = self.__new_cache()
            if rename_auto:
                account['remark'] = '账号-' + str(account.get('sess_token') or '')[-4:]
            if hasattr(get, 'tr_ref_device'):
                # 允许空值: 编辑表单清空设备凭据时应真正清除(此前空值被跳过导致无法清除)
                account['tr_ref_device'] = str(get.tr_ref_device or '').strip()
            account['uptime'] = int(time.time())
            self.__save_accounts(accounts)
            self.__write_op_log('编辑账号: %s' % (account.get('remark') or self.__mask(account.get('sess_token', ''))))
            return public.returnMsg(True, '修改成功')
        finally:
            self.__unlock(fd)

    def GetAccountSecret(self, get):
        if not hasattr(get, 'access_key') or not str(get.access_key).strip():
            return public.returnMsg(False, '缺少参数! access_key')
        account = self.__find(self.__load_accounts(), str(get.access_key).strip())
        if not account:
            return public.returnMsg(False, '账号不存在')
        return {
            'status': True,
            'data': {
                'remark': account.get('remark', ''),
                'sess_token': account.get('sess_token', ''),
                'tr_ref_device': account.get('tr_ref_device', '')
            }
        }

    def DelAccount(self, get):
        if not hasattr(get, 'access_key') or not str(get.access_key).strip():
            return public.returnMsg(False, '缺少参数! access_key')
        access_key = str(get.access_key).strip()
        fd = self.__lock()
        if fd is None:
            return public.returnMsg(False, '系统繁忙, 请稍后重试')
        try:
            accounts = self.__load_accounts()
            index = self.__find_index(accounts, access_key)
            if index < 0:
                return public.returnMsg(False, '账号不存在')
            account = accounts.pop(index)
            cache = account.get('cache')
            if not isinstance(cache, dict):
                cache = {}
            now = int(time.time())
            archive_entry = {
                'access_key': account.get('access_key', ''),
                'remark': account.get('remark', ''),
                'name': cache.get('name', '') or '',
                'masked_token': self.__mask(account.get('sess_token', '')),
                'deleted_at': now,
                'cache': {
                    'availableBalanceCny': cache.get('availableBalanceCny', 0),
                    'balanceCny': cache.get('balanceCny', 0),
                    'costCny': cache.get('costCny', 0),
                    'calls': cache.get('calls', 0),
                    'successCalls': cache.get('successCalls', 0),
                    'errorCalls': cache.get('errorCalls', 0),
                    'abortedCalls': cache.get('abortedCalls', 0),
                    'inputTokens': cache.get('inputTokens', 0),
                    'outputTokens': cache.get('outputTokens', 0),
                    'signupReward': cache.get('signupReward', 0),
                    'nextExpiryAt': cache.get('nextExpiryAt', '') or '',
                    'checked_at': cache.get('checked_at', 0)
                }
            }
            archive = self.__load_archive()
            archive.insert(0, archive_entry)
            dropped = archive[200:]
            self.__save_archive(archive[:200])
            self.__save_accounts(accounts)
            snaps = self.__load_snapshots()
            # v1.28: 删除账号不再清除趋势序列(留存对齐统计归档),
            # 仅清理被 200 条归档上限挤出的记录对应的趋势序列
            for entry in dropped:
                if not isinstance(entry, dict):
                    continue
                dropped_key = str(entry.get('access_key', '') or '')
                if dropped_key and dropped_key != '__accounts__' and dropped_key in snaps:
                    snaps.pop(dropped_key)
            self.__append_count_point(snaps, len(accounts))
            self.__save_snapshots(snaps)
            self.__write_op_log('删除账号: %s' % (account.get('remark') or self.__mask(account.get('sess_token', ''))))
            return public.returnMsg(True, '删除成功')
        finally:
            self.__unlock(fd)

    def ResetAccountsCache(self, get):
        if not hasattr(get, 'access_keys'):
            return public.returnMsg(False, '缺少参数! access_keys')
        try:
            access_keys = json.loads(get.access_keys)
        except Exception:
            return public.returnMsg(False, '参数格式错误')
        if not isinstance(access_keys, list):
            return public.returnMsg(False, '参数格式错误')
        access_keys = [str(item).strip() for item in access_keys][:100]
        access_keys = list(dict.fromkeys([k for k in access_keys if k]))
        fd = self.__lock()
        if fd is None:
            return public.returnMsg(False, '系统繁忙, 请稍后重试')
        try:
            accounts = self.__load_accounts()
            count = 0
            now = int(time.time())
            for access_key in access_keys:
                index = self.__find_index(accounts, access_key)
                if index < 0:
                    continue
                accounts[index]['cache'] = self.__new_cache()
                accounts[index]['uptime'] = now
                count += 1
            if count:
                self.__save_accounts(accounts)
                self.__write_op_log('清除账号缓存: %s 个' % count)
            return public.returnMsg(True, '已清除 %s 个账号的缓存' % count)
        finally:
            self.__unlock(fd)

    def ImportAccounts(self, get):
        if not hasattr(get, 'accounts'):
            return public.returnMsg(False, '缺少参数! accounts')
        try:
            raw_list = json.loads(get.accounts)
        except Exception:
            return public.returnMsg(False, '参数格式错误')
        if not isinstance(raw_list, list):
            return public.returnMsg(False, '参数格式错误')
        if len(raw_list) > 200:
            return public.returnMsg(False, '单次导入不能超过 200 条, 请分批')
        skip_dup = str(getattr(get, 'skip_dup', 'true')).lower() != 'false'
        accounts = self.__load_accounts()
        existing_tokens = set([item.get('sess_token') for item in accounts])
        success = 0
        skipped = 0
        errors = []
        added = []
        now = int(time.time())
        for i in range(len(raw_list)):
            entry = raw_list[i]
            if not isinstance(entry, dict):
                errors.append({'index': i, 'reason': '条目格式错误'})
                continue
            sess_token = str(entry.get('sess_token') or '').strip()
            if not self._TOKEN_RE.match(sess_token):
                errors.append({'index': i, 'reason': 'sess_token 格式错误'})
                continue
            if sess_token in existing_tokens:
                if skip_dup:
                    skipped += 1
                else:
                    errors.append({'index': i, 'reason': '凭据重复'})
                continue
            remark = str(entry.get('remark') or '').strip()
            if not remark:
                remark = '账号-' + sess_token[-4:]
            if len(remark) > 50:
                remark = remark[:50]
            added.append({
                '_idx': i,
                'access_key': public.GetRandomString(24),
                'remark': remark,
                'sess_token': sess_token,
                'tr_ref_device': str(entry.get('tr_ref_device') or '').strip(),
                'addtime': now,
                'uptime': now,
                'cache': self.__new_cache()
            })
            existing_tokens.add(sess_token)
            success += 1
        fd = self.__lock()
        if fd is None:
            return public.returnMsg(False, '系统繁忙, 请稍后重试')
        try:
            if added:
                accounts = self.__load_accounts()
                fresh_tokens = set([item.get('sess_token') for item in accounts])
                final = []
                for item in added:
                    if item['sess_token'] in fresh_tokens:
                        if skip_dup:
                            skipped += 1
                        else:
                            errors.append({'index': item['_idx'], 'reason': '凭据重复'})
                        continue
                    fresh_tokens.add(item['sess_token'])
                    final.append(item)
                success -= len(added) - len(final)
                if final:
                    for item in final:
                        item.pop('_idx', None)
                    accounts.extend(final)
                    self.__save_accounts(accounts)
                    snaps = self.__load_snapshots()
                    self.__append_count_point(snaps, len(accounts))
                    self.__save_snapshots(snaps)
            # 操作日志移出 if added: 全部重复/全部非法(0 入库)同样留痕
            self.__write_op_log('批量导入账号: 成功 %s 个,跳过 %s 个,失败 %s 个' % (success, skipped, len(errors)))
        finally:
            self.__unlock(fd)
        return {'status': True, 'msg': '导入完成', 'success': success, 'skipped': skipped, 'errors': errors}

    def CheckAccounts(self, get):
        if not hasattr(get, 'access_keys'):
            return public.returnMsg(False, '缺少参数! access_keys')
        try:
            access_keys = json.loads(get.access_keys)
        except Exception:
            return public.returnMsg(False, '参数格式错误')
        if not isinstance(access_keys, list):
            return public.returnMsg(False, '参数格式错误')
        access_keys = [str(item).strip() for item in access_keys]
        if len(access_keys) > 20:
            return public.returnMsg(False, '单次最多检查 20 个账号')
        with_me = str(getattr(get, 'with_me', '1') or '1') != '0'
        accounts = self.__load_accounts()
        results = []
        changed = False
        snaps_todo = []
        uptime_touch = {}
        token_fps = {}
        for i in range(len(access_keys)):
            if i > 0:
                time.sleep(0.05)
            access_key = access_keys[i]
            index = self.__find_index(accounts, access_key)
            if index < 0:
                results.append({
                    'access_key': access_key,
                    'ok': False,
                    'error': '账号不存在',
                    'has_ref_device': False,
                    'cache': self.__new_cache()
                })
                continue
            account = accounts[index]
            token_fps[access_key] = hashlib.md5(str(account.get('sess_token') or '').encode('utf-8')).hexdigest()
            cache = account.get('cache')
            if not isinstance(cache, dict):
                cache = self.__new_cache()
            now = int(time.time())
            ok, usage, kind = self.__upstream(account, 'GET', '/api/usage-summary')
            if not ok:
                if kind == 'auth':
                    cache['checked_at'] = now
                    cache['ok'] = False
                    cache['error'] = usage
                    account['uptime'] = now
                    uptime_touch[access_key] = True
                elif cache.get('ok'):
                    cache['checked_at'] = now
                    cache['error'] = usage
                else:
                    cache['checked_at'] = now
                    cache['ok'] = False
                    cache['error'] = usage
                account['cache'] = cache
                changed = True
                results.append({
                    'access_key': access_key,
                    'ok': False,
                    'error': usage,
                    'has_ref_device': bool(account.get('tr_ref_device')),
                    'cache': cache
                })
                continue
            if not isinstance(usage, dict):
                usage = {}
            if (not with_me) and cache.get('name'):
                me_ok, me_data = False, None
            else:
                me_ok, me_data, _kind = self.__upstream(account, 'GET', '/api/me')
            cache['checked_at'] = now
            cache['ok'] = True
            cache['error'] = ''
            cache['availableBalanceCny'] = self.__to_num(usage.get('availableBalanceCny', 0))
            cache['balanceCny'] = self.__to_num(usage.get('balanceCny', 0))
            cache['frozenBalanceCny'] = self.__to_num(usage.get('frozenBalanceCny', 0))
            cache['expiringBalanceCny'] = self.__to_num(usage.get('expiringBalanceCny', 0))
            cache['costCny'] = self.__to_num(usage.get('costCny', 0))
            cache['signupReward'] = self.__to_num(usage.get('signupReward', 0))
            cache['nextExpiryAt'] = usage.get('nextExpiryAt', '') or ''
            cache['currency'] = usage.get('currency', 'CNY') or 'CNY'
            cache['calls'] = self.__to_num(usage.get('calls', 0))
            cache['successCalls'] = self.__to_num(usage.get('successCalls', 0))
            cache['errorCalls'] = self.__to_num(usage.get('errorCalls', 0))
            cache['abortedCalls'] = self.__to_num(usage.get('abortedCalls', 0))
            cache['inputTokens'] = self.__to_num(usage.get('inputTokens', 0))
            cache['outputTokens'] = self.__to_num(usage.get('outputTokens', 0))
            if me_ok and isinstance(me_data, dict):
                cache['name'] = me_data.get('name', '') or ''
                cache['status'] = me_data.get('status', '') or ''
            else:
                cache['name'] = cache.get('name', '') or ''
                cache['status'] = cache.get('status', '') or ''
            account['cache'] = cache
            account['uptime'] = now
            changed = True
            uptime_touch[access_key] = True
            snaps_todo.append((access_key, [
                cache['availableBalanceCny'],
                cache['costCny'],
                cache['successCalls'],
                cache['errorCalls'] + cache['abortedCalls'],
                cache['inputTokens'],
                cache['outputTokens']
            ]))
            results.append({
                'access_key': access_key,
                'ok': True,
                'error': '',
                'has_ref_device': bool(account.get('tr_ref_device')),
                'cache': cache
            })
        # 阶段2: 加锁落盘(重载最新数据→应用本批更新→accounts/snapshots 各保存一次)
        fd = self.__lock()
        if fd is None:
            return {'status': False, 'msg': '系统繁忙, 检查结果未保存, 请重试'}
        try:
            fp_skipped = {}
            if changed:
                fresh = self.__load_accounts()
                snaps = self.__load_snapshots() if snaps_todo else None
                applied = False
                fp_skipped = {}
                for res in results:
                    idx = self.__find_index(fresh, res['access_key'])
                    if idx < 0:
                        continue
                    fp = token_fps.get(res['access_key'])
                    cur_fp = hashlib.md5(str(fresh[idx].get('sess_token') or '').encode('utf-8')).hexdigest()
                    if fp is not None and fp != cur_fp:
                        fp_skipped[res['access_key']] = True
                        continue
                    fresh[idx]['cache'] = res['cache']
                    if uptime_touch.get(res['access_key']):
                        fresh[idx]['uptime'] = int(time.time())
                    applied = True
                if applied:
                    self.__save_accounts(fresh)
                if snaps is not None:
                    for snap in snaps_todo:
                        if fp_skipped.get(snap[0]):
                            continue
                        self.__append_snap_point(snaps, snap[0], snap[1])
                    self.__append_count_point(snaps, len(fresh))
                    self.__save_snapshots(snaps)
        finally:
            self.__unlock(fd)
        # v1.29: 指纹校验跳过的账号(刷新期间凭据被改)如实上报未落盘, 避免旧数据被当新结果
        for res in results:
            if fp_skipped.get(res.get('access_key')):
                res['ok'] = False
                res['error'] = '刷新期间凭据已变更, 本轮结果未落盘'
        return {'status': True, 'msg': 'ok', 'data': {'results': results}}

    def GetOverview(self, get):
        accounts = self.__load_accounts()
        now = int(time.time())
        utc_now = datetime.utcnow()
        lb = self.__load_config().get('low_balance')
        threshold = self.__to_num(lb) if lb is not None else 10.0
        total = len(accounts)
        ok_count = 0
        expired_count = 0
        unchecked_count = 0
        incomplete_count = 0
        abnormal_count = 0
        low_count = 0
        total_available = 0.0
        total_balance = 0.0
        total_cost = 0.0
        total_frozen = 0.0
        expiring = []
        ranking = []
        cost_ranking = []
        for account in accounts:
            cache = account.get('cache')
            if not isinstance(cache, dict):
                cache = {}
            if not (account.get('tr_ref_device') or ''):
                incomplete_count += 1
            checked_at = int(self.__to_num(cache.get('checked_at') or 0))
            if checked_at == 0:
                unchecked_count += 1
            if not cache.get('ok'):
                if checked_at > 0:
                    expired_count += 1
                continue
            ok_count += 1
            available = self.__to_num(cache.get('availableBalanceCny', 0))
            if available <= 0:
                abnormal_count += 1
            elif available <= threshold:
                low_count += 1
            total_available += available
            total_balance += self.__to_num(cache.get('balanceCny', 0))
            total_cost += self.__to_num(cache.get('costCny', 0))
            total_frozen += self.__to_num(cache.get('frozenBalanceCny', 0))
            ranking.append({
                'access_key': account.get('access_key', ''),
                'remark': account.get('remark', ''),
                'name': cache.get('name', ''),
                'availableBalanceCny': available,
                'state': self.__account_state(account, threshold)
            })
            cost_ranking.append({
                'access_key': account.get('access_key', ''),
                'remark': account.get('remark', ''),
                'name': cache.get('name', ''),
                'costCny': round(self.__to_num(cache.get('costCny', 0)), 4)
            })
            next_expiry = cache.get('nextExpiryAt', '')
            dt = self.__parse_utc_iso(next_expiry)
            if dt is None:
                continue
            days_left = round((dt - utc_now).total_seconds() / 86400.0, 1)
            if days_left <= 7:
                expiring.append({
                    'access_key': account.get('access_key', ''),
                    'remark': account.get('remark', ''),
                    'name': cache.get('name', ''),
                    'availableBalanceCny': available,
                    'nextExpiryAt': next_expiry,
                    'daysLeft': days_left
                })
        expiring.sort(key=lambda item: item['daysLeft'])
        ranking.sort(key=lambda item: item['availableBalanceCny'], reverse=True)
        cost_ranking.sort(key=lambda item: item['costCny'], reverse=True)
        data = {
            'total': total,
            'okCount': ok_count,
            'expiredCount': expired_count,
            'uncheckedCount': unchecked_count,
            'incompleteCount': incomplete_count,
            'abnormalCount': abnormal_count,
            'lowCount': low_count,
            'totalAvailable': round(total_available, 4),
            'totalBalance': round(total_balance, 4),
            'totalCost': round(total_cost, 4),
            'totalFrozen': round(total_frozen, 4),
            'expiring': expiring,
            'ranking': ranking[:50],
            'costRanking': cost_ranking[:50],
            'generated_at': now
        }
        return {'status': True, 'msg': 'ok', 'data': data}

    def GetOpLog(self, get):
        p = getattr(get, 'p', '1')
        limit = getattr(get, 'limit', '20')
        try:
            p = int(p)
        except Exception:
            p = 1
        try:
            limit = int(limit)
        except Exception:
            limit = 20
        if p < 1:
            p = 1
        if limit < 1:
            limit = 1
        elif limit > 200:
            limit = 200
        oplog = self.__load_oplog()
        start_idx = (p - 1) * limit
        end_idx = p * limit
        return {'status': True, 'msg': 'ok', 'count': len(oplog), 'list': oplog[start_idx:end_idx]}

    def ClearOpLog(self, get):
        fd = self.__lock()
        if fd is None:
            return public.returnMsg(False, '系统繁忙, 请稍后重试')
        try:
            self.__save_oplog([])
            self.__write_op_log('清空操作日志')
        except Exception:
            return public.returnMsg(False, '清空失败')
        finally:
            self.__unlock(fd)
        return public.returnMsg(True, '操作日志已清空')

    def ClearArchive(self, get):
        fd = self.__lock()
        if fd is None:
            return public.returnMsg(False, '系统繁忙, 请稍后重试')
        try:
            archive = self.__load_archive()
            self.__save_archive([])
            # v1.28: 清空归档即显式放弃历史数据, 同步清理留存趋势序列
            snaps = self.__load_snapshots()
            changed = False
            for entry in archive:
                if not isinstance(entry, dict):
                    continue
                ak = str(entry.get('access_key', '') or '')
                if ak and ak != '__accounts__' and ak in snaps:
                    snaps.pop(ak)
                    changed = True
            if changed:
                self.__save_snapshots(snaps)
            self.__write_op_log('清空已删除账号记录')
        except Exception:
            return public.returnMsg(False, '清空失败')
        finally:
            self.__unlock(fd)
        return public.returnMsg(True, '已删除账号记录已清空')

    def DelArchiveEntry(self, get):
        if not hasattr(get, 'access_key') or not str(get.access_key).strip():
            return public.returnMsg(False, '缺少参数! access_key')
        access_key = str(get.access_key).strip()
        fd = self.__lock()
        if fd is None:
            return public.returnMsg(False, '系统繁忙, 请稍后重试')
        try:
            archive = self.__load_archive()
            index = -1
            for i in range(len(archive)):
                entry = archive[i]
                if isinstance(entry, dict) and entry.get('access_key') == access_key:
                    index = i
                    break
            if index < 0:
                return public.returnMsg(False, '记录不存在')
            entry = archive.pop(index)
            self.__save_archive(archive)
            # v1.28: 归档记录单条永久删除, 同步清理留存趋势序列
            snaps = self.__load_snapshots()
            ak = str(entry.get('access_key', '') or '')
            if ak and ak != '__accounts__' and ak in snaps:
                snaps.pop(ak)
                self.__save_snapshots(snaps)
            self.__write_op_log('删除归档记录: %s' % (entry.get('remark') or entry.get('masked_token') or access_key))
            return public.returnMsg(True, '已删除记录')
        finally:
            self.__unlock(fd)

    def GetArchiveOptions(self, get):
        # v1.28: 已删除账号(归档)轻量清单, 供趋势范围下拉「已删除账号」分组使用
        archive = self.__load_archive()
        opts = []
        for entry in archive:
            if not isinstance(entry, dict):
                continue
            ak = str(entry.get('access_key', '') or '').strip()
            if not ak:
                continue
            opts.append({
                'access_key': ak,
                'remark': entry.get('remark', '') or '',
                'name': entry.get('name', '') or ''
            })
        return {'status': True, 'msg': 'ok', 'data': opts}

    def GetStats(self, get):
        accounts = self.__load_accounts()
        archive = self.__load_archive()
        agg = {}

        def _new_bucket(name):
            return {
                'name': name,
                'alive': 0,
                'deleted': 0,
                'balance': 0.0,
                'cost': 0.0,
                'calls': 0.0,
                'successCalls': 0.0,
                'errorCalls': 0.0,
                'abortedCalls': 0.0,
                'inputTokens': 0.0,
                'outputTokens': 0.0,
                'remarks': [],
                'last_at': 0
            }

        def _bucket(name):
            item = agg.get(name)
            if item is None:
                item = _new_bucket(name)
                agg[name] = item
            return item

        def _add_remark(item, remark):
            remark = str(remark or '').strip()
            if remark and remark not in item['remarks']:
                item['remarks'].append(remark)

        totals = {
            'accounts': len(accounts),
            'deleted': len(archive),
            'balance': 0.0,
            'cost': 0.0,
            'calls': 0.0,
            'inputTokens': 0.0,
            'outputTokens': 0.0
        }
        for account in accounts:
            if not isinstance(account, dict):
                continue
            cache = account.get('cache')
            if not isinstance(cache, dict):
                cache = {}
            name = str(cache.get('name') or account.get('remark') or '').strip() or '(未命名)'
            item = _bucket(name)
            item['alive'] += 1
            available = self.__to_num(cache.get('availableBalanceCny', 0))
            cost = self.__to_num(cache.get('costCny', 0))
            calls = self.__to_num(cache.get('calls', 0))
            item['balance'] += available
            item['cost'] += cost
            item['calls'] += calls
            item['successCalls'] += self.__to_num(cache.get('successCalls', 0))
            item['errorCalls'] += self.__to_num(cache.get('errorCalls', 0))
            item['abortedCalls'] += self.__to_num(cache.get('abortedCalls', 0))
            input_tokens = self.__to_num(cache.get('inputTokens', 0))
            output_tokens = self.__to_num(cache.get('outputTokens', 0))
            item['inputTokens'] += input_tokens
            item['outputTokens'] += output_tokens
            totals['balance'] += available
            totals['cost'] += cost
            totals['calls'] += calls
            totals['inputTokens'] += input_tokens
            totals['outputTokens'] += output_tokens
            _add_remark(item, account.get('remark'))
            uptime = int(self.__to_num(account.get('uptime', 0)))
            if uptime > item['last_at']:
                item['last_at'] = uptime
        for entry in archive:
            if not isinstance(entry, dict):
                continue
            cache = entry.get('cache')
            if not isinstance(cache, dict):
                cache = {}
            name = str(entry.get('name') or entry.get('remark') or '').strip() or '(未命名)'
            item = _bucket(name)
            item['deleted'] += 1
            cost = self.__to_num(cache.get('costCny', 0))
            calls = self.__to_num(cache.get('calls', 0))
            item['cost'] += cost
            item['calls'] += calls
            item['successCalls'] += self.__to_num(cache.get('successCalls', 0))
            item['errorCalls'] += self.__to_num(cache.get('errorCalls', 0))
            item['abortedCalls'] += self.__to_num(cache.get('abortedCalls', 0))
            input_tokens = self.__to_num(cache.get('inputTokens', 0))
            output_tokens = self.__to_num(cache.get('outputTokens', 0))
            item['inputTokens'] += input_tokens
            item['outputTokens'] += output_tokens
            totals['cost'] += cost
            totals['calls'] += calls
            totals['inputTokens'] += input_tokens
            totals['outputTokens'] += output_tokens
            _add_remark(item, entry.get('remark'))
            deleted_at = int(self.__to_num(entry.get('deleted_at', 0)))
            if deleted_at > item['last_at']:
                item['last_at'] = deleted_at
        by_name = []
        for name in agg:
            item = agg[name]
            item['balance'] = round(item['balance'], 4)
            item['cost'] = round(item['cost'], 4)
            item['calls'] = int(item['calls'])
            item['successCalls'] = int(item['successCalls'])
            item['errorCalls'] = int(item['errorCalls'])
            item['abortedCalls'] = int(item['abortedCalls'])
            item['inputTokens'] = int(item['inputTokens'])
            item['outputTokens'] = int(item['outputTokens'])
            item['remarks'] = item['remarks'][:5]
            by_name.append(item)
        by_name.sort(key=lambda x: x['cost'], reverse=True)
        totals['balance'] = round(totals['balance'], 4)
        totals['cost'] = round(totals['cost'], 4)
        totals['calls'] = int(totals['calls'])
        totals['inputTokens'] = int(totals['inputTokens'])
        totals['outputTokens'] = int(totals['outputTokens'])
        return {
            'status': True,
            'msg': 'ok',
            'data': {
                'totals': totals,
                'byName': by_name,
                'deletedList': archive[:200]
            }
        }

    def __downsample(self, pts, max_points=400):
        if len(pts) <= max_points:
            return pts
        step = (len(pts) - 1) / float(max_points - 1)
        sampled = []
        for i in range(max_points):
            sampled.append(pts[int(round(i * step))])
        return sampled

    def __parse_snap_points(self, raw_pts, start=None):
        pts = []
        if not isinstance(raw_pts, list):
            return pts
        for pt in raw_pts:
            # 兼容 v1.6 旧 2 元点 [t, balance]: 缺失列由下方 None 填充, 不得整体丢弃
            if not isinstance(pt, list) or len(pt) < 2:
                continue
            t = int(self.__to_num(pt[0]))
            if start is not None and t < start:
                continue
            row = [t]
            for k in range(1, 7):
                v = pt[k] if k < len(pt) else None
                row.append(self.__to_num(v) if v is not None else None)
            pts.append(row)
        pts.sort(key=lambda x: x[0])
        return pts

    def __parse_count_points(self, raw_pts, start=None):
        pts = []
        if not isinstance(raw_pts, list):
            return pts
        for pt in raw_pts:
            if not isinstance(pt, list) or len(pt) < 2:
                continue
            t = int(self.__to_num(pt[0]))
            if start is not None and t < start:
                continue
            pts.append([t, int(self.__to_num(pt[1]))])
        pts.sort(key=lambda x: x[0])
        return pts

    def __grid_single_series(self, snaps, access_key, end_at, grid_ts, start, bucket):
        # v1.37 透视图: 单账号序列桶网格投影(GetTrend 单账号模式的简化版)——
        # 末值下传到均匀桶网格, 已删账号按 deleted_at 截断(曲线止于删除时刻),
        # 窗口前有点且首桶无原始点时 carry 补点, 末尾降采样
        acc_pts = self.__parse_snap_points(snaps.get(access_key, []))
        if end_at is not None:
            acc_pts = [p for p in acc_pts if p[0] <= end_at]
        if not acc_pts:
            return []
        # 窗口开始前已删除的账号, 窗口内不应有任何贡献(与 GetTrend carry 口径一致)
        if end_at is not None and end_at < start:
            return []
        cur = 0
        last = None
        pts = []
        for T in grid_ts:
            while cur < len(acc_pts) and acc_pts[cur][0] <= T:
                last = acc_pts[cur]
                cur += 1
            if last is None:
                continue
            if end_at is not None and T > end_at:
                break
            pts.append([T] + last[1:7])
        pre_p = None
        first_bucket_has_point = False
        for p in acc_pts:
            if p[0] < start:
                pre_p = p
            else:
                if p[0] < start + bucket:
                    first_bucket_has_point = True
                break
        if pre_p is not None and not first_bucket_has_point and (not pts or pts[0][0] != start):
            pts = [[start] + pre_p[1:7]] + pts
        pts = [[pt[0]] + [round(v, 4) if v is not None else None for v in pt[1:7]] for pt in self.__downsample(pts)]
        return pts

    def GetTrend(self, get):
        try:
            access_key = str(getattr(get, 'access_key', '') or '').strip()
            # v1.36: 聚合口径拆分——__active__ 仅聚合在册账号, ''/__all__ 聚合在册+已删除留存;
            # 历史空值沿用旧口径(含已删除), 已删账号单查与真实 access_key 不受影响
            include_deleted = access_key != '__active__'
            if access_key in ('__active__', '__all__'):
                access_key = ''
            days = str(getattr(get, 'days', '30') or '30').strip()
            if days not in ('1', '3', '7', '30', '90'):
                days = '30'
            D = int(days)
            gran = str(getattr(get, 'gran', 'auto') or 'auto').strip()
            if gran not in ('minute', 'hour', 'auto'):
                gran = 'auto'
            now = int(time.time())
            start = now - D * 86400
            if gran == 'minute':
                bucket = 60
            elif gran == 'hour':
                bucket = 3600
            elif D == 1:
                bucket = 600
            elif D == 3:
                bucket = 1800
            elif D == 7:
                bucket = 3600
            elif D == 30:
                bucket = 10800
            else:
                bucket = 43200
            window = D * 86400
            while window // bucket > 2000:
                bucket *= 2
            # v1.29: 末尾对齐——窗口不整除 bucket 时(如 90 天窗口分钟粒度), 最近约一个 bucket 的数据无网格点承载,
            # 在末尾补 now 点; 主图与账号数图共用同一网格
            grid_ts = list(range(start, now + 1, bucket))
            if grid_ts and grid_ts[-1] != now:
                grid_ts.append(now)
            accounts = self.__load_accounts()
            archive = self.__load_archive()
            snaps = self.__load_snapshots()
            series = []
            # v1.29: series_ends 与 series 一一对应; 归档序列按 deleted_at 截断——
            # 已删账号末值不进位到当前(聚合不虚高), 同 token 删除后重添不双计
            series_ends = []
            if access_key:
                # v1.28: 已删除账号趋势留存(对齐统计归档): 在册或归档中存在即可查询
                found = self.__find(accounts, access_key) is not None
                end_at = None
                if not found:
                    for entry in archive:
                        if isinstance(entry, dict) and entry.get('access_key') == access_key:
                            found = True
                            end_at = int(self.__to_num(entry.get('deleted_at', 0))) or None
                            break
                if not found:
                    return public.returnMsg(False, '账号不存在')
                # 单账号与聚合同走桶网格+末值下传: 粒度/窗口筛选在两种模式下均生效,
                # 且点落在均匀桶网格上(前端 x 轴为 category, 原始非均匀点会造成时间失真)
                raw_pts = self.__parse_snap_points(snaps.get(access_key, []))
                if end_at is not None:
                    raw_pts = [p for p in raw_pts if p[0] <= end_at]
                series = [raw_pts]
                series_ends = [end_at]
                n_accounts = 1
            else:
                seen = set()
                for account in accounts:
                    if not isinstance(account, dict):
                        continue
                    ak = account.get('access_key', '')
                    if not ak or ak in seen:
                        continue
                    seen.add(ak)
                    acc_pts = self.__parse_snap_points(snaps.get(ak, []))
                    if acc_pts:
                        series.append(acc_pts)
                        series_ends.append(None)
                # v1.28: 已删除账号的留存序列同样参与聚合, 历史聚合曲线不因删除而失真
                # v1.36: 仅「全部账号及删除(聚合)」口径纳入, 「全部账号(聚合)」(__active__)只算在册
                if include_deleted:
                    for entry in archive:
                        if not isinstance(entry, dict):
                            continue
                        ak = entry.get('access_key', '')
                        if not ak or ak in seen:
                            continue
                        seen.add(ak)
                        acc_pts = self.__parse_snap_points(snaps.get(ak, []))
                        if not acc_pts:
                            continue
                        end_at = int(self.__to_num(entry.get('deleted_at', 0))) or None
                        if end_at is not None:
                            acc_pts = [p for p in acc_pts if p[0] <= end_at]
                        if acc_pts:
                            series.append(acc_pts)
                            series_ends.append(end_at)
                n_accounts = len(series)
            cursors = [0] * n_accounts
            last_vals = [None] * n_accounts
            pts = []
            for T in grid_ts:
                sums = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
                flags = [False, False, False, False, False, False]
                for idx in range(n_accounts):
                    acc_pts = series[idx]
                    cur = cursors[idx]
                    while cur < len(acc_pts) and acc_pts[cur][0] <= T:
                        last_vals[idx] = acc_pts[cur]
                        cur += 1
                    cursors[idx] = cur
                    lv = last_vals[idx]
                    if lv is None:
                        continue
                    end_at = series_ends[idx]
                    if end_at is not None and T > end_at:
                        continue
                    for k in range(6):
                        v = lv[k + 1] if k + 1 < len(lv) else None
                        if v is not None:
                            sums[k] += v
                            flags[k] = True
                if any(flags):
                    row = [T]
                    for k in range(6):
                        row.append(sums[k] if flags[k] else None)
                    pts.append(row)
            pre_vals = []
            first_bucket_has_point = False
            for si in range(len(series)):
                acc_pts = series[si]
                end_at = series_ends[si]
                # 窗口开始前已删除的账号, 窗口内不应有任何贡献
                if end_at is not None and end_at < start:
                    continue
                pre_p = None
                for p in acc_pts:
                    if p[0] < start:
                        pre_p = p
                    else:
                        if p[0] < start + bucket:
                            first_bucket_has_point = True
                        break
                if pre_p is not None:
                    pre_vals.append(pre_p)
            if pre_vals and not first_bucket_has_point and (not pts or pts[0][0] != start):
                sums = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
                flags = [False, False, False, False, False, False]
                for pre_p in pre_vals:
                    for k in range(6):
                        v = pre_p[k + 1] if k + 1 < len(pre_p) else None
                        if v is not None:
                            sums[k] += v
                            flags[k] = True
                row = [start]
                for k in range(6):
                    row.append(sums[k] if flags[k] else None)
                pts = [row] + pts
            pts = [[pt[0]] + [round(v, 4) if v is not None else None for v in pt[1:7]] for pt in self.__downsample(pts)]
            # 账号数序列与主图同走桶网格+末值下传, 保证粒度/窗口筛选在账号趋势图同样生效
            all_count_pts = self.__parse_count_points(snaps.get('__accounts__', []))
            count_cur = 0
            last_count = None
            account_points = []
            for T in grid_ts:
                while count_cur < len(all_count_pts) and all_count_pts[count_cur][0] <= T:
                    last_count = all_count_pts[count_cur]
                    count_cur += 1
                if last_count is not None:
                    account_points.append([T, last_count[1]])
            pre_count = None
            first_bucket_has_count = False
            for p in all_count_pts:
                if p[0] < start:
                    pre_count = p
                else:
                    if p[0] < start + bucket:
                        first_bucket_has_count = True
                    break
            if pre_count is not None and not first_bucket_has_count and (not account_points or account_points[0][0] != start):
                account_points = [[start, pre_count[1]]] + account_points
            account_points = self.__downsample(account_points)
            return {
                'status': True,
                'msg': 'ok',
                'data': {
                    'points': pts,
                    'accountPoints': account_points,
                    'accounts': n_accounts,
                    'days': D,
                    'gran': gran,
                    'bucket': bucket
                }
            }
        except Exception as e:
            try:
                public.print_log('GetTrend error: %s' % e)
            except Exception:
                pass
            return public.returnMsg(False, '获取趋势失败')

    def GetTrendCompare(self, get):
        # v1.37 透视图: 多账号对比只读接口——access_keys(JSON 数组)批量取各账号趋势曲线,
        # 在册与已删除(归档)账号同网格对比, 已删账号曲线按 deleted_at 截断; 纯读不加锁
        try:
            raw_keys = str(getattr(get, 'access_keys', '') or '').strip()
            try:
                keys_in = json.loads(raw_keys)
            except Exception:
                keys_in = None
            if not isinstance(keys_in, list):
                return public.returnMsg(False, '参数格式错误')
            keys = []
            seen_keys = set()
            for k in keys_in:
                ak = str(k).strip()
                if not ak or ak in seen_keys:
                    continue
                seen_keys.add(ak)
                keys.append(ak)
            if not keys:
                return public.returnMsg(False, '请至少选择一个账号')
            if len(keys) > 30:
                return public.returnMsg(False, '最多同时对比 30 个账号')
            days = str(getattr(get, 'days', '1') or '1').strip()
            if days not in ('1', '3', '7', '30', '90'):
                days = '1'
            D = int(days)
            gran = str(getattr(get, 'gran', 'auto') or 'auto').strip()
            if gran not in ('minute', 'hour', 'auto'):
                gran = 'auto'
            now = int(time.time())
            start = now - D * 86400
            if gran == 'minute':
                bucket = 60
            elif gran == 'hour':
                bucket = 3600
            elif D == 1:
                bucket = 600
            elif D == 3:
                bucket = 1800
            elif D == 7:
                bucket = 3600
            elif D == 30:
                bucket = 10800
            else:
                bucket = 43200
            window = D * 86400
            while window // bucket > 2000:
                bucket *= 2
            # 末尾补 now 点(与 GetTrend 同网格口径)
            grid_ts = list(range(start, now + 1, bucket))
            if grid_ts and grid_ts[-1] != now:
                grid_ts.append(now)
            accounts = self.__load_accounts()
            # 与 GetTrend 聚合口径同款 isinstance 防护: 脏数据不至于整批失败
            accounts = [a for a in accounts if isinstance(a, dict)]
            archive = self.__load_archive()
            snaps = self.__load_snapshots()
            series = {}
            meta = {}
            for ak in keys:
                account = self.__find(accounts, ak)
                end_at = None
                if account is not None:
                    cache = account.get('cache')
                    if not isinstance(cache, dict):
                        cache = {}
                    m = {
                        'remark': account.get('remark', ''),
                        'name': cache.get('name', ''),
                        'deleted': False,
                        'deleted_at': None
                    }
                else:
                    # 已删除账号: 归档中存在即可对比, 曲线按 deleted_at 截断
                    entry_found = None
                    for entry in archive:
                        if isinstance(entry, dict) and entry.get('access_key') == ak:
                            entry_found = entry
                            break
                    if entry_found is None:
                        continue
                    end_at = int(self.__to_num(entry_found.get('deleted_at', 0))) or None
                    m = {
                        'remark': entry_found.get('remark', ''),
                        'name': entry_found.get('name', ''),
                        'deleted': True,
                        'deleted_at': end_at
                    }
                meta[ak] = m
                series[ak] = self.__grid_single_series(snaps, ak, end_at, grid_ts, start, bucket)
            return {
                'status': True,
                'msg': 'ok',
                'data': {
                    'days': D,
                    'gran': gran,
                    'bucket': bucket,
                    'grid': grid_ts,
                    'series': series,
                    'meta': meta,
                    'accounts': len(series)
                }
            }
        except Exception as e:
            try:
                public.print_log('GetTrendCompare error: %s' % e)
            except Exception:
                pass
            return public.returnMsg(False, '获取对比趋势失败')

    _RATIO_EPOCH = datetime(1970, 1, 1)

    def __ratio_epoch(self, dt):
        # 北京时间墙钟 datetime(已 +8h 偏移) → UTC 纪元秒
        return int((dt - self._RATIO_EPOCH).total_seconds()) - 8 * 3600

    def __ratio_windows(self, period, now):
        # 环比窗口(北京时间): 本期 [周期起点, now], 上期取同期等长窗口保证可比;
        # 月窗口上期终点钳制到上月底(本月天数多于上月时不越界)
        bj = datetime.utcfromtimestamp(now + 8 * 3600)
        if period == 'week':
            cur_start = (bj - timedelta(days=bj.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
            prev_start = cur_start - timedelta(days=7)
        elif period == 'month':
            cur_start = bj.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            prev_start = (cur_start - timedelta(days=1)).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        else:
            cur_start = bj.replace(hour=0, minute=0, second=0, microsecond=0)
            prev_start = cur_start - timedelta(days=1)
        cur_s = self.__ratio_epoch(cur_start)
        prev_s = self.__ratio_epoch(prev_start)
        prev_e = prev_s + max(0, now - cur_s)
        if period == 'month':
            prev_e = min(prev_e, cur_s)
        return cur_s, prev_s, prev_e

    def __ratio_window_vals(self, pts, ws, we, end_at):
        # 单账号窗口投影 → (五累计列区间增量[消耗/成功/失败/输入/输出], 期末余额) 或 None(无贡献)
        # 增量 = 期末值 - 期初 carry; 窗口前无点时以窗口内首点为基线(同趋势区间增量口径, 不计导入前用量);
        # 已删账号按 deleted_at 截断: 窗口起点前已删无贡献, 期末余额仅在删除时刻晚于 we 时下传
        if end_at is not None and ws >= end_at:
            return None
        eff_end = we if end_at is None else min(we, end_at)
        base = None
        first = None
        endv = None
        for p in pts:
            t = p[0]
            if t <= ws:
                base = p
            elif t <= eff_end:
                if first is None:
                    first = p
                endv = p
            else:
                break
        if base is None and first is None:
            return None
        lo = base if base is not None else first
        hi = endv if endv is not None else base
        inc = []
        for k in range(2, 7):
            a = lo[k] if k < len(lo) else None
            b = hi[k] if k < len(hi) else None
            inc.append((b - a) if (a is not None and b is not None) else 0.0)
        bal = None
        if end_at is None or we <= end_at:
            src = endv if endv is not None else base
            bal = src[1] if len(src) > 1 else None
        return inc, bal

    def GetChainRatio(self, get):
        # v1.41 环比页签: 日/周/月环比只读接口——复用趋势 snapshots 聚合(在册+已删除留存, 同「全部账号及删除」口径),
        # 累计指标(消耗/调用/Token)取区间增量, 余额/账号数取期末值; 纯读不加锁
        try:
            period = str(getattr(get, 'period', 'day') or 'day').strip()
            if period not in ('day', 'week', 'month'):
                period = 'day'
            now = int(time.time())
            cur_s, prev_s, prev_e = self.__ratio_windows(period, now)
            accounts = self.__load_accounts()
            archive = self.__load_archive()
            snaps = self.__load_snapshots()
            series = []
            ends = []
            seen = set()
            has_data = False
            for account in accounts:
                if not isinstance(account, dict):
                    continue
                ak = account.get('access_key', '')
                if not ak or ak in seen:
                    continue
                seen.add(ak)
                pts = self.__parse_snap_points(snaps.get(ak, []))
                if pts:
                    has_data = True
                    series.append(pts)
                    ends.append(None)
            for entry in archive:
                if not isinstance(entry, dict):
                    continue
                ak = entry.get('access_key', '')
                if not ak or ak in seen:
                    continue
                seen.add(ak)
                pts = self.__parse_snap_points(snaps.get(ak, []))
                if not pts:
                    continue
                has_data = True
                end_at = int(self.__to_num(entry.get('deleted_at', 0))) or None
                series.append(pts)
                ends.append(end_at)

            def agg(ws, we):
                inc = [0.0, 0.0, 0.0, 0.0, 0.0]
                bal = 0.0
                bal_ok = False
                for i in range(len(series)):
                    r = self.__ratio_window_vals(series[i], ws, we, ends[i])
                    if r is None:
                        continue
                    a_inc, a_bal = r
                    for k in range(5):
                        inc[k] += a_inc[k]
                    if a_bal is not None:
                        bal += a_bal
                        bal_ok = True
                return inc, (bal if bal_ok else None)

            cur_inc, cur_bal = agg(cur_s, now)
            prev_inc, prev_bal = agg(prev_s, prev_e)
            count_pts = self.__parse_count_points(snaps.get('__accounts__', []))

            def count_at(T):
                v = None
                for p in count_pts:
                    if p[0] <= T:
                        v = p[1]
                    else:
                        break
                return v

            def metric(cur_v, prev_v, money=False, as_int=False):
                if cur_v is None and prev_v is None:
                    return {'cur': None, 'prev': None, 'delta': None, 'pct': None}
                c = 0.0 if cur_v is None else float(cur_v)
                p = 0.0 if prev_v is None else float(prev_v)
                delta = c - p
                pct = round(delta / abs(p) * 100.0, 2) if p != 0 else None
                if money:
                    c, p, delta = round(c, 4), round(p, 4), round(delta, 4)
                elif as_int:
                    c, p, delta = int(round(c)), int(round(p)), int(round(delta))
                return {'cur': c, 'prev': p, 'delta': delta, 'pct': pct}

            metrics = {
                'cost': metric(cur_inc[0], prev_inc[0], money=True),
                'calls': metric(cur_inc[1] + cur_inc[2], prev_inc[1] + prev_inc[2], as_int=True),
                'successCalls': metric(cur_inc[1], prev_inc[1], as_int=True),
                'errorCalls': metric(cur_inc[2], prev_inc[2], as_int=True),
                'inputTokens': metric(cur_inc[3], prev_inc[3], as_int=True),
                'outputTokens': metric(cur_inc[4], prev_inc[4], as_int=True),
                'balance': metric(cur_bal, prev_bal, money=True),
                'accounts': metric(count_at(now), count_at(prev_e), as_int=True)
            }
            return {
                'status': True,
                'msg': 'ok',
                'data': {
                    'period': period,
                    'cur': [cur_s, now],
                    'prev': [prev_s, prev_e],
                    'hasData': has_data,
                    'metrics': metrics
                }
            }
        except Exception as e:
            try:
                public.print_log('GetChainRatio error: %s' % e)
            except Exception:
                pass
            return public.returnMsg(False, '获取环比数据失败')

    def ClearTrend(self, get):
        fd = self.__lock()
        if fd is None:
            return public.returnMsg(False, '系统繁忙, 请稍后重试')
        try:
            self.__save_snapshots({})
            self.__write_op_log('清空趋势数据')
        except Exception:
            return public.returnMsg(False, '清空失败')
        finally:
            self.__unlock(fd)
        return public.returnMsg(True, '趋势数据已清空')

    def GetRefreshConfig(self, get):
        cfg = self.__load_config()
        now = int(time.time())
        running = cfg.get('running')
        running_now = False
        if isinstance(running, dict):
            last_t = int(self.__to_num(running.get('t') or 0))
            running_now = last_t > 0 and now - last_t < 1800
        return {
            'status': True,
            'msg': 'ok',
            'data': {
                'enabled': bool(cfg.get('enabled')),
                'interval': int(self.__to_num(cfg.get('interval') or 30)),
                'last_run': int(self.__to_num(cfg.get('last_run') or 0)),
                'last_result': str(cfg.get('last_result') or ''),
                'cron_active': self.__cron_active(),
                'running': running_now
            }
        }

    def SetRefreshConfig(self, get):
        enabled = str(getattr(get, 'enabled', '') or '').strip()
        if enabled not in ('0', '1'):
            return public.returnMsg(False, '参数错误! enabled')
        interval = str(getattr(get, 'interval', '30') or '').strip()
        try:
            interval = int(interval)
        except Exception:
            return public.returnMsg(False, '间隔不合法')
        if interval not in (10, 15, 30, 60, 120, 360, 720, 1440):
            return public.returnMsg(False, '间隔不合法')
        is_on = enabled == '1'
        fd = self.__lock()
        if fd is None:
            return public.returnMsg(False, '系统繁忙, 请稍后重试')
        try:
            cfg = self.__load_config()
            old_enabled = bool(cfg.get('enabled'))
            old_interval = int(self.__to_num(cfg.get('interval') or 30))
            cfg['enabled'] = is_on
            cfg['interval'] = interval
            self.__save_config(cfg)
            try:
                self.__sync_cron(is_on, interval)
            except Exception:
                cfg['enabled'] = old_enabled
                cfg['interval'] = old_interval
                self.__save_config(cfg)
                return public.returnMsg(False, '定时任务更新失败,配置已回滚')
        finally:
            self.__unlock(fd)
        if is_on:
            if interval < 60:
                desc = '%d 分钟' % interval
            else:
                desc = '%d 小时' % (interval // 60)
            msg = '已开启定时刷新(每 %s)' % desc
        else:
            msg = '已关闭定时刷新'
        self.__write_op_log('定时刷新设置: %s' % msg)
        return public.returnMsg(True, msg)

    def RunRefreshNow(self, get):
        cfg = self.__load_config()
        running = cfg.get('running')
        if isinstance(running, dict):
            last_t = int(self.__to_num(running.get('t') or 0))
            if last_t > 0 and int(time.time()) - last_t < 1800:
                return public.returnMsg(False, '刷新进行中, 请稍候再试')
        log_dir = os.path.join(self._PLUGIN_DIR, 'log')
        try:
            if not os.path.isdir(log_dir):
                os.makedirs(log_dir)
        except Exception:
            pass
        public.ExecShell('nohup /www/server/panel/pyenv/bin/python %s/refresh_task.py manual > /dev/null 2>&1 &' % self._PLUGIN_DIR)
        self.__write_op_log('手动触发后台刷新')
        return public.returnMsg(True, '后台刷新已启动, 结果见 auto_refresh.log 与配置状态')

    def GetBalanceAlert(self, get):
        cfg = self.__load_config()
        threshold = cfg.get('low_balance')
        if threshold is None:
            threshold = 10.0
        return {
            'status': True,
            'msg': 'ok',
            'data': {
                'threshold': self.__to_num(threshold)
            }
        }

    def SetBalanceAlert(self, get):
        raw_val = str(getattr(get, 'threshold', '') or '').strip()
        try:
            threshold = float(raw_val)
        except Exception:
            return public.returnMsg(False, '阈值格式错误')
        if not (threshold >= 0 and threshold <= 100000000):
            return public.returnMsg(False, '阈值超出范围(0-100000000)')
        fd = self.__lock()
        if fd is None:
            return public.returnMsg(False, '系统繁忙, 请稍后重试')
        try:
            cfg = self.__load_config()
            cfg['low_balance'] = threshold
            self.__save_config(cfg)
        finally:
            self.__unlock(fd)
        self.__write_op_log('设置低余额阈值: %s' % threshold)
        return public.returnMsg(True, '低余额阈值已保存')

    def GetExhaustThreshold(self, get):
        # 低余额 Key 清单阈值(配置 exhaust_threshold, 默认 5.0, 独立于账号管理低余额阈值 low_balance)
        cfg_thr = self.__load_config().get('exhaust_threshold')
        threshold = self.__to_num(cfg_thr) if cfg_thr is not None else 5.0
        return {'status': True, 'msg': 'ok', 'data': {'threshold': threshold}}

    def SetExhaustThreshold(self, get):
        raw_val = str(getattr(get, 'threshold', '') or '').strip()
        try:
            threshold = float(raw_val)
        except Exception:
            return public.returnMsg(False, '阈值格式错误')
        if not (threshold >= 0 and threshold <= 100000000):
            return public.returnMsg(False, '阈值超出范围(0-100000000)')
        fd = self.__lock()
        if fd is None:
            return public.returnMsg(False, '系统繁忙, 请稍后重试')
        try:
            cfg = self.__load_config()
            cfg['exhaust_threshold'] = threshold
            self.__save_config(cfg)
        finally:
            self.__unlock(fd)
        self.__write_op_log('设置低余额 Key 清单阈值: %s' % threshold)
        return public.returnMsg(True, '低余额 Key 清单阈值已保存')

    def GetZeroBalanceKeys(self, get):
        # 低余额账号 Key 清单: 按最近检查缓存筛选(检查成功且可用余额 <= 阈值), Key 列表实时查询上游
        # 阈值优先级: 请求参数 > 配置 exhaust_threshold > 默认 5.0; 与账号管理低余额阈值相互独立
        threshold = None
        raw_thr = str(getattr(get, 'threshold', '') or '').strip()
        if raw_thr:
            try:
                v = float(raw_thr)
                if 0 <= v <= 100000000:
                    threshold = v
            except Exception:
                pass
        if threshold is None:
            cfg_thr = self.__load_config().get('exhaust_threshold')
            threshold = self.__to_num(cfg_thr) if cfg_thr is not None else 5.0
        accounts = self.__load_accounts()
        targets = []
        for account in accounts:
            cache = account.get('cache')
            if not isinstance(cache, dict):
                continue
            if not cache.get('ok'):
                continue
            available = self.__to_num(cache.get('availableBalanceCny', 0))
            if available > threshold:
                continue
            targets.append((account, cache, available))
        total_targets = len(targets)
        targets = targets[:100]  # 单次查询安全上限, 避免串行上游请求过长
        items = []
        for account, cache, available in targets:
            item = {
                'access_key': account.get('access_key', ''),
                'remark': account.get('remark', ''),
                'name': cache.get('name', ''),
                'availableBalanceCny': available,
                'ok': False,
                'error': '',
                'keys': []
            }
            kok, kdata, _kind = self.__upstream(account, 'GET', '/api/api-keys')
            if kok:
                item['ok'] = True
                if isinstance(kdata, list):
                    for krow in kdata:
                        if not isinstance(krow, dict):
                            continue
                        item['keys'].append({
                            'id': str(krow.get('id', '') or ''),
                            'name': krow.get('name', '') or '',
                            'status': krow.get('status', '') or '',
                            'maskedKey': krow.get('maskedKey', '') or '',
                            'createdAt': krow.get('createdAt', '') or '',
                            'lastUsedAt': krow.get('lastUsedAt', '') or ''
                        })
            else:
                item['error'] = str(kdata or '')
            items.append(item)
        return {
            'status': True,
            'msg': 'ok',
            'data': {'accounts': items, 'threshold': threshold, 'total': total_targets, 'truncated': total_targets > len(items), 'generated_at': int(time.time())}
        }

    def GetKeyList(self, get):
        if not hasattr(get, 'access_key') or not str(get.access_key).strip():
            return public.returnMsg(False, '缺少参数! access_key')
        account = self.__find(self.__load_accounts(), str(get.access_key).strip())
        if not account:
            return public.returnMsg(False, '账号不存在')
        ok, data, _kind = self.__upstream(account, 'GET', '/api/api-keys')
        if not ok:
            return public.returnMsg(False, data)
        return {'status': True, 'data': data}

    def CreateApiKey(self, get):
        if not hasattr(get, 'access_key') or not str(get.access_key).strip():
            return public.returnMsg(False, '缺少参数! access_key')
        # 不能使用 name 作参数名: 宝塔 /plugin 路由以 name 定位插件, 前端携带 name 会覆盖插件名导致「插件不存在」
        name = str(getattr(get, 'key_name', '') or '').strip()
        if name and len(name) > 50:
            return public.returnMsg(False, 'Key 名称长度应为 1-50 字符')
        account = self.__find(self.__load_accounts(), str(get.access_key).strip())
        if not account:
            return public.returnMsg(False, '账号不存在')
        if name:
            body = {'name': name}
        else:
            body = {}
        ok, data, _kind = self.__upstream(account, 'POST', '/api/api-keys', body=body)
        if not ok:
            return public.returnMsg(False, data)
        self.__write_op_log('创建 API Key: %s' % (name if name else '(默认名称)'))
        return {'status': True, 'data': data}

    def DeleteApiKey(self, get):
        if not hasattr(get, 'access_key') or not str(get.access_key).strip():
            return public.returnMsg(False, '缺少参数! access_key')
        if not hasattr(get, 'key_id') or not str(get.key_id).strip():
            return public.returnMsg(False, '缺少参数! key_id')
        key_id = str(get.key_id).strip()
        if not self._KEY_ID_RE.match(key_id):
            return public.returnMsg(False, '参数错误! key_id')
        account = self.__find(self.__load_accounts(), str(get.access_key).strip())
        if not account:
            return public.returnMsg(False, '账号不存在')
        ok, data, _kind = self.__upstream(account, 'POST', '/api/api-keys/%s/delete' % key_id, body={})
        if not ok:
            return public.returnMsg(False, data)
        if not isinstance(data, dict) or data.get('status') != 'deleted':
            return public.returnMsg(False, '删除失败,上游未确认删除状态')
        self.__write_op_log('删除 API Key: %s' % self.__mask(key_id))
        return {'status': True, 'msg': '已删除', 'data': data}

    def GetKeyUsage(self, get):
        if not hasattr(get, 'access_key') or not str(get.access_key).strip():
            return public.returnMsg(False, '缺少参数! access_key')
        if not hasattr(get, 'key_id') or not str(get.key_id).strip():
            return public.returnMsg(False, '缺少参数! key_id')
        key_id = str(get.key_id).strip()
        if not self._KEY_ID_RE.match(key_id):
            return public.returnMsg(False, '参数错误! key_id')
        account = self.__find(self.__load_accounts(), str(get.access_key).strip())
        if not account:
            return public.returnMsg(False, '账号不存在')
        range_val = str(getattr(get, 'range', 'all') or 'all')
        if not re.match(r'^[A-Za-z0-9]{1,16}$', range_val):
            range_val = 'all'
        try:
            page_size = int(str(getattr(get, 'pageSize', '50') or '50'))
        except Exception:
            page_size = 50
        if page_size < 1:
            page_size = 1
        elif page_size > 200:
            page_size = 200
        cursor = str(getattr(get, 'cursor', '') or '').strip()
        params = {'range': range_val, 'pageSize': str(page_size)}
        if cursor and len(cursor) <= 512:
            params['cursor'] = cursor
        ok, data, _kind = self.__upstream(account, 'GET', '/api/api-keys/%s/usage-panel' % key_id, params=params)
        if not ok:
            return public.returnMsg(False, data)
        return {'status': True, 'data': data}

    def GetReferralInfo(self, get):
        # 邀请推广概况: 实时查询上游 /api/referrals/me(按需查询, 不落缓存)
        if not hasattr(get, 'access_key') or not str(get.access_key).strip():
            return public.returnMsg(False, '缺少参数! access_key')
        account = self.__find(self.__load_accounts(), str(get.access_key).strip())
        if not account:
            return public.returnMsg(False, '账号不存在')
        ok, data, _kind = self.__upstream(account, 'GET', '/api/referrals/me')
        if not ok:
            return public.returnMsg(False, data)
        return {'status': True, 'msg': 'ok', 'data': data}

    def GetReferralRecords(self, get):
        # 邀请记录: 实时查询上游 /api/referrals/records, page/pageSize 透传(钳位后)
        if not hasattr(get, 'access_key') or not str(get.access_key).strip():
            return public.returnMsg(False, '缺少参数! access_key')
        try:
            page = int(str(getattr(get, 'p', '1') or '1'))
        except Exception:
            page = 1
        if page < 1:
            page = 1
        try:
            page_size = int(str(getattr(get, 'pageSize', '20') or '20'))
        except Exception:
            page_size = 20
        if page_size < 1:
            page_size = 1
        elif page_size > 100:
            page_size = 100
        account = self.__find(self.__load_accounts(), str(get.access_key).strip())
        if not account:
            return public.returnMsg(False, '账号不存在')
        params = {'page': str(page), 'pageSize': str(page_size)}
        ok, data, _kind = self.__upstream(account, 'GET', '/api/referrals/records', params=params)
        if not ok:
            return public.returnMsg(False, data)
        return {'status': True, 'msg': 'ok', 'data': data}

    def uninstall_check(self, get=None):
        return public.returnMsg(True, 'TokenRhythm:账号/归档/日志/趋势数据/刷新配置保存于插件目录(accounts.dat、history.dat、oplog.dat、snapshots.dat、config.dat),定时刷新任务(crontab)也将一并移除,请先备份')
