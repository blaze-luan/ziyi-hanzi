# -*- coding: utf-8 -*-
"""字易 · 漢字三層坐標系

漢字的每一筆都在兩套邏輯裡同時成立：
  · 名物 —— 給事物命名（六書，顯性）
  · 定位 —— 給「相」定位（取相投射，隱性）

本包把第二套邏輯做成可查詢的結構。

三層問法：
  格位（256 碼）  問「這是什麼」
  分野（78 部）   問「它屬於哪一類」
  座標（四軸）    問「它站在哪裡」
"""

from .map import HanziMap, Char, AxisPos
from .trajectory import Trajectory, Step, trajectory

__version__ = "0.1.0"
__all__ = ["HanziMap", "Char", "AxisPos", "Trajectory", "Step", "trajectory"]
