#!/bin/zsh
cd "${0:A:h}"
python3 p5.py
render_one() {
  local f=$1 w=$2 h=$3
  print "<html><body style='margin:0'>$(cat $f.svg)</body></html>" >| $f.html
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 --window-size=$w,$h --screenshot=$PWD/../figures/$f.png file://$PWD/$f.html >/dev/null 2>&1
  /bin/rm -f $f.html
  ls -la ../figures/$f.png
}
if [[ $# -eq 3 ]]; then
  render_one $1 $2 $3
else
  render_one first_fold 1240 600
  render_one every_angle 1240 400
fi
