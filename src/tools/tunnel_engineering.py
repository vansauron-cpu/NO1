"""
隧道工程计算工具模块
包含围岩分类、支护设计、地表沉降预测等
"""

import math
from typing import Dict, Any


def rock_mass_rating(
    ucs: float,
    rqd: float,
    joint_spacing: float,
    joint_condition: str,
    groundwater: str
) -> Dict[str, Any]:
    """
    隧道围岩质量评价（RMR分类法）

    参数:
        ucs: 岩石单轴抗压强度 (MPa)
        rqd: 岩石质量指标 RQD (%)
        joint_spacing: 节理间距 (m)
        joint_condition: 节理状态
        groundwater: 地下水状况

    返回:
        RMR评分和围岩等级
    """

    # 1. 岩石强度评分
    if ucs > 250:
        score_ucs = 15
    elif ucs > 100:
        score_ucs = 12
    elif ucs > 50:
        score_ucs = 7
    elif ucs > 25:
        score_ucs = 4
    elif ucs > 5:
        score_ucs = 2
    else:
        score_ucs = 1

    # 2. RQD评分
    if rqd >= 90:
        score_rqd = 20
    elif rqd >= 75:
        score_rqd = 17
    elif rqd >= 50:
        score_rqd = 13
    elif rqd >= 25:
        score_rqd = 8
    else:
        score_rqd = 3

    # 3. 节理间距评分
    if joint_spacing > 2:
        score_spacing = 20
    elif joint_spacing > 0.6:
        score_spacing = 15
    elif joint_spacing > 0.2:
        score_spacing = 10
    elif joint_spacing > 0.06:
        score_spacing = 8
    else:
        score_spacing = 5

    # 4. 节理状态评分
    joint_conditions = {
        "非常粗糙": 30,
        "粗糙": 25,
        "略粗糙": 20,
        "略光滑": 10,
        "光滑": 0
    }
    score_joint = joint_conditions.get(joint_condition, 15)

    # 5. 地下水状况评分
    water_conditions = {
        "干燥": 15,
        "潮湿": 10,
        "湿润": 7,
        "滴水": 4,
        "涌水": 0
    }
    score_water = water_conditions.get(groundwater, 7)

    # 总分
    rmr_score = score_ucs + score_rqd + score_spacing + score_joint + score_water

    # 围岩分级
    if rmr_score >= 80:
        rock_class = "I级（完整坚硬岩）"
        support = "无需支护或局部锚杆"
    elif rmr_score >= 60:
        rock_class = "II级（较完整坚硬岩）"
        support = "局部锚杆+喷射混凝土"
    elif rmr_score >= 40:
        rock_class = "III级（较破碎岩体）"
        support = "系统锚杆+喷射混凝土+钢筋网"
    elif rmr_score >= 20:
        rock_class = "IV级（破碎岩体）"
        support = "系统锚杆+钢架+喷射混凝土+钢筋网"
    else:
        rock_class = "V级（极破碎岩体）"
        support = "超前支护+钢架+喷射混凝土+径向注浆"

    return {
        "RMR总分": rmr_score,
        "围岩等级": rock_class,
        "建议支护": support,
        "评分明细": {
            "岩石强度": score_ucs,
            "RQD": score_rqd,
            "节理间距": score_spacing,
            "节理状态": score_joint,
            "地下水": score_water
        },
        "稳定性": "好" if rmr_score >= 60 else "中等" if rmr_score >= 40 else "差"
    }


def calculate_support_design(
    diameter: float,
    depth: float,
    rock_grade: str,
    support_type: str = "综合"
) -> Dict[str, Any]:
    """
    隧道支护设计参数计算

    参数:
        diameter: 隧道直径 (m)
        depth: 埋深 (m)
        rock_grade: 围岩等级 (I-V)
        support_type: 支护类型

    返回:
        支护设计参数
    """

    # 根据围岩等级确定参数
    support_params = {
        "I": {"shotcrete": 0, "bolt_spacing": 0, "steel_arch": None},
        "II": {"shotcrete": 50, "bolt_spacing": 1.5, "steel_arch": None},
        "III": {"shotcrete": 80, "bolt_spacing": 1.0, "steel_arch": "I18"},
        "IV": {"shotcrete": 120, "bolt_spacing": 0.8, "steel_arch": "I20"},
        "V": {"shotcrete": 150, "bolt_spacing": 0.6, "steel_arch": "I22"}
    }

    grade = rock_grade.upper()
    if grade not in support_params:
        grade = "III"  # 默认

    params = support_params[grade]

    # 计算锚杆长度（一般为隧道半径的1/3到1/2）
    bolt_length = diameter * 0.4

    # 围岩压力估算（Terzaghi松散荷载理论）
    rock_load = depth * 0.2 if grade in ["IV", "V"] else depth * 0.1

    # 二次衬砌厚度
    lining_thickness = diameter * 0.08 if grade in ["IV", "V"] else diameter * 0.06

    return {
        "围岩等级": grade,
        "初期支护": {
            "喷射混凝土厚度": f"{params['shotcrete']} mm",
            "锚杆间距": f"{params['bolt_spacing']} m" if params['bolt_spacing'] > 0 else "不需要",
            "锚杆长度": f"{round(bolt_length, 1)} m",
            "钢架类型": params['steel_arch'] if params['steel_arch'] else "不需要"
        },
        "二次衬砌": {
            "混凝土厚度": f"{round(lining_thickness * 1000)} mm",
            "混凝土等级": "C30" if grade in ["I", "II"] else "C35"
        },
        "围岩压力": f"{round(rock_load, 2)} MPa",
        "施工建议": {
            "I-II级": "全断面法或台阶法",
            "III级": "台阶法或CD法",
            "IV-V级": "CD法或双侧壁导坑法，必要时超前支护"
        }.get(grade, "台阶法")
    }


def predict_surface_settlement(
    tunnel_depth: float,
    tunnel_radius: float,
    distance: float,
    volume_loss: float = 1.0
) -> Dict[str, Any]:
    """
    隧道开挖地表沉降预测（Peck公式）

    参数:
        tunnel_depth: 隧道埋深 H (m)
        tunnel_radius: 隧道半径 R (m)
        distance: 距隧道中心线距离 x (m)
        volume_loss: 地层损失率 Vl (%)

    返回:
        地表沉降预测结果
    """

    # Peck公式参数
    # 沉降槽宽度系数
    K = 0.5  # 一般取0.4-0.6

    # 沉降槽宽度参数
    i = K * tunnel_depth

    # 最大沉降量 Smax
    Vs = math.pi * tunnel_radius**2  # 隧道断面积
    Smax = (volume_loss / 100) * Vs / i

    # x位置的沉降量（高斯曲线）
    settlement = Smax * math.exp(-(distance**2) / (2 * i**2))

    # 地表倾斜
    slope = -(distance / i**2) * settlement

    # 地表曲率
    curvature = ((distance**2 / i**4) - (1 / i**2)) * settlement

    # 控制标准
    if abs(settlement * 1000) < 10:
        control_level = "一级（严格控制）"
    elif abs(settlement * 1000) < 30:
        control_level = "二级（一般控制）"
    else:
        control_level = "三级（监测控制）"

    return {
        "距隧道中心距离": f"{distance} m",
        "预测沉降量": f"{round(settlement * 1000, 2)} mm",
        "最大沉降量": f"{round(Smax * 1000, 2)} mm",
        "地表倾斜": f"{round(abs(slope) * 1000, 3)} mm/m",
        "地表曲率": f"{round(abs(curvature) * 1000000, 3)} ×10⁻⁶/m",
        "控制等级": control_level,
        "控制措施建议": {
            "沉降监测": "每天监测，变化率>2mm/天时加密",
            "预警值": f"{round(Smax * 1000 * 0.8, 1)} mm",
            "控制值": f"{round(Smax * 1000, 1)} mm"
        }
    }
