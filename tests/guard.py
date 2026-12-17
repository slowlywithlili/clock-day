#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""原始碼層級的守門：確保 clock-day 永遠不會動到乘乘熱氣球的存檔。

為什麼需要這一支：
  slowlywithlili.github.io/mul99/ 和 slowlywithlili.github.io/clock-day/
  是「同一個 origin」，共用同一份 localStorage。
  這邊寫錯一個 key，毀掉的是小孩在乘乘熱氣球累積的貼紙和小綠點——
  而且不會有任何錯誤訊息，就是靜靜地不見。

  乘乘熱氣球目前用的 key 只有兩個：
      mul99-adventure-v1
      mul99-adventure-v1-bak
  它自己沒有 clear()、也沒有遍歷所有 key，所以它不會反過來動我們的。

  這支不開瀏覽器，直接掃 index.html。加存檔之前就會先攔下來。
"""
import io, os, re, sys

PREFIX = 'clockday.'          # 本站所有 key 一律用這個前綴
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'index.html')

src = io.open(SRC, encoding='utf-8').read()
# 這支檔案自己的說明裡會提到 mul99，掃的是 index.html，不會誤判
bad = []

# 1. 一次清掉整個 origin：兩邊的存檔一起沒
if re.search(r'localStorage\s*\.\s*clear\s*\(', src):
    bad.append('用到 localStorage.clear()：會把乘乘熱氣球的存檔一起清掉')

# 2. 遍歷所有 key：會掃到別人的資料
for pat, why in [
    (r'localStorage\s*\.\s*key\s*\(',            'localStorage.key()'),
    (r'Object\s*\.\s*keys\s*\(\s*localStorage',  'Object.keys(localStorage)'),
    (r'for\s*\([^)]*\sin\s+localStorage',        'for…in localStorage'),
]:
    if re.search(pat, src):
        bad.append('用到 ' + why + '：會掃到乘乘熱氣球的 key')

# 2b. 中括號取用：localStorage['clear']() 這種寫法上面三條全躲得掉。
#     我們自己永遠不需要這樣寫，所以乾脆整個擋掉。
if re.search(r'localStorage\s*\[', src):
    bad.append("用到 localStorage[...]：中括號取用躲得掉上面的檢查，一律不准")

# 2c. 取別名：var ls = localStorage 之後，ls.clear() 一樣掃不到。
if re.search(r'=\s*localStorage\s*[;,\n)]', src):
    bad.append('把 localStorage 指給別的變數：取別名之後上面的檢查全失效')

# 3. 每一個 key 都要有前綴。字面字串直接檢查；變數要能追到帶前綴的宣告。
calls = re.findall(r'localStorage\s*\.\s*(?:get|set|remove)Item\s*\(\s*([^,)]+)', src)
for raw in calls:
    arg = raw.strip()
    m = re.match(r"""^(['"])(.*?)\1$""", arg, re.S)
    if m:
        if not m.group(2).startswith(PREFIX):
            bad.append('key「' + m.group(2) + '」沒有 ' + PREFIX + ' 前綴')
        continue
    name = arg.split('[')[0].split('.')[0].strip()
    if not re.match(r'^[A-Za-z_$][\w$]*$', name):
        bad.append('key 是算出來的（' + arg + '），掃不出來。請改成具名常數。')
        continue
    decl = re.search(
        r"""(?:const|let|var)\s+""" + re.escape(name) + r"""\s*=\s*(['"])(.*?)\1""", src, re.S)
    if not decl:
        bad.append('key 變數 ' + name + ' 找不到字面宣告，無法確認前綴')
    elif not decl.group(2).startswith(PREFIX):
        bad.append('key 變數 ' + name + ' = 「' + decl.group(2) + '」沒有 ' + PREFIX + ' 前綴')

# 4. 整份原始碼不該出現 mul99 的任何字樣
for word in ['mul99', 'mul99-adventure']:
    if word in src:
        bad.append('原始碼裡出現「' + word + '」：這一站不可以提到或碰乘乘熱氣球的存檔')

n = len(calls)
if bad:
    print('GUARD BAD(' + str(len(bad)) + ')')
    for b in bad:
        print('  ✗ ' + b)
    sys.exit(1)

print('GUARD OK（' + str(n) + ' 個 localStorage 呼叫，'
      + ('全部帶 ' + PREFIX + ' 前綴' if n else '目前完全沒碰儲存') + '）')
