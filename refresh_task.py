#!/www/server/panel/pyenv/bin/python
# -*- coding: utf-8 -*-

import os
import sys
import json
import time
import fcntl
import traceback

os.chdir('/www/server/panel')
sys.path.insert(0, '/www/server/panel/class')
sys.path.insert(0, '/www/server/panel/plugin/tokenrhythm')

import public
import tokenrhythm_main


def reacquire(fd, timeout):
    deadline = time.time() + timeout
    while True:
        try:
            fcntl.flock(fd.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except Exception:
            if time.time() >= deadline:
                return False
            time.sleep(0.1)


def main():
    m = tokenrhythm_main.tokenrhythm_main()
    M = '_tokenrhythm_main__'
    fd = getattr(m, M + 'try_lock')()
    if fd is None:
        print('另一刷新进行中, 跳过')
        return
    marked = False
    try:
        fcntl.flock(fd.fileno(), fcntl.LOCK_UN)
        ok_mark, mark_msg = getattr(m, M + 'check_and_mark_running')()
        if ok_mark:
            marked = True
        if not reacquire(fd, 15):
            print('[%s] 重取数据锁超时, 退出' % time.strftime('%Y-%m-%d %H:%M:%S'))
            return
        if not ok_mark:
            print(mark_msg)
            return
        accounts = getattr(m, M + 'load_accounts')()
        keys = []
        for a in accounts:
            if isinstance(a, dict) and a.get('access_key'):
                keys.append(a['access_key'])
        if not keys:
            cfg = getattr(m, M + 'load_config')()
            cfg['last_run'] = int(time.time())
            cfg['last_result'] = '无账号'
            getattr(m, M + 'save_config')(cfg)
            print('[%s] 无账号, 跳过刷新' % time.strftime('%Y-%m-%d %H:%M:%S'))
            return
        ok_count = 0
        fail_count = 0
        for start in range(0, len(keys), 20):
            chunk = keys[start:start + 20]
            g = public.dict_obj()
            g.access_keys = json.dumps(chunk)
            g.with_me = '0'
            fcntl.flock(fd.fileno(), fcntl.LOCK_UN)
            lock_lost = False
            try:
                r = m.CheckAccounts(g)
            except Exception:
                r = None
            finally:
                if not reacquire(fd, 15):
                    lock_lost = True
            if lock_lost:
                print('[%s] 重取数据锁超时, 提前结束' % time.strftime('%Y-%m-%d %H:%M:%S'))
                break
            results = []
            if isinstance(r, dict):
                data = r.get('data')
                if isinstance(data, dict):
                    results = data.get('results') or []
            for res in results:
                if isinstance(res, dict) and res.get('ok'):
                    ok_count += 1
                else:
                    fail_count += 1
            if len(results) < len(chunk):
                fail_count += len(chunk) - len(results)
            # v1.29: 心跳续约——大批量刷新耗时可能超过 running 标记的 1800s 过期判定,
            # 定期刷新时间戳避免被误判死亡而触发 cron 并发重跑(当前持有数据锁, 直接读写 config)
            cfg = getattr(m, M + 'load_config')()
            running = cfg.get('running')
            if isinstance(running, dict):
                running['t'] = int(time.time())
                cfg['running'] = running
                getattr(m, M + 'save_config')(cfg)
        if reacquire(fd, 15):
            cfg = getattr(m, M + 'load_config')()
            cfg['last_run'] = int(time.time())
            cfg['last_result'] = '成功 %d / 失败 %d' % (ok_count, fail_count)
            getattr(m, M + 'save_config')(cfg)
            print('[%s] 定时刷新完成: 共 %d 个账号, 成功 %d, 失败 %d' % (time.strftime('%Y-%m-%d %H:%M:%S'), len(keys), ok_count, fail_count))
        else:
            print('[%s] 重取数据锁超时, 跳过 last_run/last_result 写回' % time.strftime('%Y-%m-%d %H:%M:%S'))
    finally:
        if marked:
            try:
                fcntl.flock(fd.fileno(), fcntl.LOCK_UN)
            except Exception:
                pass
            try:
                getattr(m, M + 'clear_running')()
            except Exception:
                pass
        getattr(m, M + 'unlock')(fd)


if __name__ == '__main__':
    try:
        main()
    except Exception:
        traceback.print_exc()
        sys.exit(1)
