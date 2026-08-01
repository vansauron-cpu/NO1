"""
使用示例：隧道围岩分类
"""

import sys
sys.path.append('..')

from tools.tunnel_engineering import rock_mass_rating

# 隧道围岩质量评价
result = rock_mass_rating(
    ucs=80,                    # 单轴抗压强度 80 MPa
    rqd=75,                    # RQD 75%
    joint_spacing=0.6,         # 节理间距 0.6 m
    joint_condition="略粗糙",   # 节理状态
    groundwater="潮湿"         # 地下水状况
)

print("=" * 50)
print("隧道围岩质量评价（RMR分类法）")
print("=" * 50)
print(f"RMR总分: {result['RMR总分']}")
print(f"围岩等级: {result['围岩等级']}")
print(f"稳定性: {result['稳定性']}")
print(f"建议支护: {result['建议支护']}")
print("\n评分明细:")
for key, value in result['评分明细'].items():
    print(f"  {key}: {value} 分")
