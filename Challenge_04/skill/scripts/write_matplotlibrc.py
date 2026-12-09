#!/usr/bin/env python3
"""write_matplotlibrc.py — 生成 matplotlib 的中文字体回退配置。

平台预检拒绝无扩展名的资源文件（`unsupported Skill resource: matplotlibrc`），
所以 rc 不再作为文件随 Skill 上传，改由本脚本在临时目录里生成，再通过
`MPLCONFIGDIR` 让子进程读取。内容与 V3 原先的 `config/matplotlibrc` 逐字一致。

用法：
  python write_matplotlibrc.py --out <目录>      # 写出 <目录>/matplotlibrc
  python write_matplotlibrc.py --print           # 只打印内容

import 用法：
  sys.path.insert(0, "<skill>/scripts")
  import write_matplotlibrc as wm
  p = wm.write(Path(tempdir))                    # 返回写出的 matplotlibrc 路径
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# matplotlib 3.x 不做逐字形回退，CJK 字体必须排在 DejaVu 之前。
RC_TEXT = (
    "font.family : Microsoft YaHei, SimHei, Noto Sans CJK SC, "
    "Noto Sans SC, DejaVu Sans\n"
)


def write(out_dir) -> Path:
    """把 rc 写到 out_dir/matplotlibrc，返回该文件路径。"""
    d = Path(out_dir)
    d.mkdir(parents=True, exist_ok=True)
    p = d / "matplotlibrc"
    p.write_text(RC_TEXT, encoding="utf-8")
    return p


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--out", help="目标目录，写出 <out>/matplotlibrc")
    g.add_argument("--print", dest="do_print", action="store_true",
                   help="只打印内容")
    a = ap.parse_args(argv)
    if a.do_print:
        sys.stdout.write(RC_TEXT)
        return 0
    try:
        p = write(a.out)
    except OSError as exc:
        print(f"[write_matplotlibrc] ERROR: {exc}", file=sys.stderr)
        return 2
    print(str(p))
    return 0


if __name__ == "__main__":
    sys.exit(main())
