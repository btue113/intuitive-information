#!/bin/zsh
cd "${0:A:h}"
python3 p3.py
render_one() {
  local f=$1 w=$2 h=$3
  print "<html><body style='margin:0'>$(cat $f.svg)</body></html>" >| $f.html
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 --window-size=$w,$h --screenshot=$PWD/../figures/$f.png file://$PWD/$f.html >/dev/null 2>&1
  rm -f $f.html
  ls -la ../figures/$f.png
}
if [[ $# -eq 3 ]]; then
  render_one $1 $2 $3
else
  render_one grow 1240 1180
  render_one cube3_slow_vs_sweep 1240 615
  render_one encode_cube3 1240 565
  render_one row_cube3 1240 575
  render_one row_strides_cube3 1240 765
  render_one row 1240 745
fi
