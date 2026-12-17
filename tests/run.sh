#!/bin/bash
# 把 tail 接到當下的 index.html 後面，跑 headless Chrome，看 document.title
cd "$(dirname "$0")"

# 先跑原始碼守門：確保沒有動到乘乘熱氣球的存檔（同一個 origin，共用 localStorage）。
# 這一關沒過就不用往下跑了。
python3 -I guard.py || exit 1

CHR="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
mkdir -p build
cat ../index.html tail.txt > build/t.html
"$CHR" --headless --disable-gpu --no-sandbox --virtual-time-budget=700000 \
  --user-data-dir=/tmp/cr-clockday --dump-dom "file://$PWD/build/t.html" 2>/dev/null \
  | python3 -c "
import sys,re
d=sys.stdin.read()
t=re.search(r'<title>(.*?)</title>',d,re.S)
o=re.search(r'<pre id=\"out\">(.*?)</pre>',d,re.S)
print(t.group(1) if t else '沒抓到 title')
if o: print(o.group(1))
"
