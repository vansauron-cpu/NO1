"""
使用示例：承载力计算
"""

import sys
sys.path.append('..')

from tools.soil_mechanics import calculate_bearing_capacity

# 计算地基承载力
result = calculate_bearing_capacity(
    cohesion=20,        # 粘聚力 20 kPa
    friction_angle=30,  # 内摩擦角 30°
    unit_weight=18,     # 重度 18 kN/m³
    depth=2,            # 埋深 2 m
    width=3             # 基础宽度 3 m
)

print("=" * 50)
print("地基承载力计算结果")
print("=" * 50)
print(f"极限承载力: {result['极限承载力_qu']} kPa")
print(f"容许承载力: {result['容许承载力_qa']} kPa")
print(f"安全系数: {result['安全系数']}")
print(f"计算方法: {result['计算方法']}")
print("\n承载力系数:")
for key, value in result['承载力系数'].items():
    print(f"  {key} = {value}")
