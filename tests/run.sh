#!/bin/bash
# 把 tail 接到當下的 index.html 後面，跑 headless Chrome，看 document.title
cd "$(dirname "$0")"

# 先跑原始碼守門：確保沒有動到另一個遊戲的存檔（同一個 origin，共用 localStorage）。
# 這一關沒過就不用往下跑了。
python3 -I guard.py || exit 1

CHR="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PORT=8755
PROF=/tmp/cr-clockday

mkdir -p build
cat ../index.html tail.txt  > build/t.html
cat ../index.html tail2.txt > build/t2.html

# 為什麼要起一個 server：file:// 沒有 localStorage（Chrome 會丟 SecurityError），
# 存檔和紀念章就整段測不到。用 127.0.0.1 跑，才跟真的網站一樣。
python3 -I -m http.server "$PORT" --bind 127.0.0.1 --directory build >/dev/null 2>&1 &
SRV=$!
trap 'kill $SRV 2>/dev/null' EXIT
sleep 1

# 每次都從乾淨的 profile 開始：第一段測試要在「一張章都沒有」的狀態下跑。
rm -rf "$PROF"

# 退出碼要跟著紅燈走。原本的版本不管印出 CLOCK BAD 還是抓不到 title 都回 0，
# CI 或 && 串起來的時候會整路綠燈。pipefail 讓 Chrome 自己掛掉也傳得出來。
set -o pipefail
run(){
  "$CHR" --headless --disable-gpu --no-sandbox --virtual-time-budget=700000 \
    --user-data-dir="$PROF" --dump-dom "http://127.0.0.1:$PORT/$1" 2>/dev/null \
    | python3 -I -c "
import sys,re
d=sys.stdin.read()
t=re.search(r'<title>(.*?)</title>',d,re.S)
o=re.search(r'<pre id=\"out\">(.*?)</pre>',d,re.S)
title=t.group(1) if t else '沒抓到 title'
print(title)
if o: print(o.group(1))
sys.exit(0 if (' OK(' in title) else 1)
"
}

# 第一段：整套玩法。跑完會留下存檔（蓋到的章、大鐘停的位置）。
run t.html || exit 1
# 第二段：**同一個 profile** 重新開一次，驗存檔真的留得住、而且壞掉的存檔不會把畫面弄爆。
run t2.html || exit 1
