"""
土力学计算工具模块
包含地基承载力、土压力、边坡稳定性等计算
"""

import math
from typing import Dict, Any


def calculate_bearing_capacity(
    cohesion: float,
    friction_angle: float,
    unit_weight: float,
    depth: float,
    width: float
) -> Dict[str, Any]:
    """
    计算地基承载力（Terzaghi公式）

    参数:
        cohesion: 粘聚力 c (kPa)
        friction_angle: 内摩擦角 φ (度)
        unit_weight: 土体重度 γ (kN/m³)
        depth: 基础埋深 D (m)
        width: 基础宽度 B (m)

    返回:
        包含极限承载力和容许承载力的字典
    """

    # 转换角度为弧度
    phi_rad = math.radians(friction_angle)

    # Terzaghi承载力系数
    Nq = math.exp(math.pi * math.tan(phi_rad)) * (math.tan(math.pi/4 + phi_rad/2))**2
    Nc = (Nq - 1) / math.tan(phi_rad) if friction_angle > 0 else 5.14
    Ng = 2 * (Nq - 1) * math.tan(phi_rad)

    # 形状系数（条形基础）
    shape_factor_c = 1.0
    shape_factor_g = 1.0

    # 极限承载力
    qu = cohesion * Nc * shape_factor_c + unit_weight * depth * Nq + 0.5 * unit_weight * width * Ng * shape_factor_g

    # 容许承载力（安全系数取3）
    safety_factor = 3.0
    qa = qu / safety_factor

    return {
        "极限承载力_qu": round(qu, 2),
        "容许承载力_qa": round(qa, 2),
        "单位": "kPa",
        "承载力系数": {
            "Nc": round(Nc, 2),
            "Nq": round(Nq, 2),
            "Ng": round(Ng, 2)
        },
        "安全系数": safety_factor,
        "计算方法": "Terzaghi公式"
    }


def calculate_earth_pressure(
    pressure_type: str,
    unit_weight: float,
    height: float,
    friction_angle: float,
    cohesion: float = 0
) -> Dict[str, Any]:
    """
    计算土压力（主动、被动、静止）

    参数:
        pressure_type: 土压力类型 ("active", "passive", "at_rest")
        unit_weight: 土体重度 γ (kN/m³)
        height: 挡土墙高度 H (m)
        friction_angle: 内摩擦角 φ (度)
        cohesion: 粘聚力 c (kPa)

    返回:
        土压力计算结果
    """

    phi_rad = math.radians(friction_angle)

    if pressure_type == "active":
        # 主动土压力系数 Ka
        Ka = math.tan(math.pi/4 - phi_rad/2)**2
        pressure_coefficient = Ka
        # 主动土压力强度
        pa = unit_weight * height * Ka - 2 * cohesion * math.sqrt(Ka)
        # 主动土压力合力
        Pa = 0.5 * unit_weight * height**2 * Ka - 2 * cohesion * height * math.sqrt(Ka)
        pressure_name = "主动土压力"

    elif pressure_type == "passive":
        # 被动土压力系数 Kp
        Kp = math.tan(math.pi/4 + phi_rad/2)**2
        pressure_coefficient = Kp
        # 被动土压力强度
        pa = unit_weight * height * Kp + 2 * cohesion * math.sqrt(Kp)
        # 被动土压力合力
        Pa = 0.5 * unit_weight * height**2 * Kp + 2 * cohesion * height * math.sqrt(Kp)
        pressure_name = "被动土压力"

    else:  # at_rest
        # 静止土压力系数 K0
        K0 = 1 - math.sin(phi_rad)
        pressure_coefficient = K0
        # 静止土压力强度
        pa = unit_weight * height * K0
        # 静止土压力合力
        Pa = 0.5 * unit_weight * height**2 * K0
        pressure_name = "静止土压力"

    # 合力作用点高度（从墙底算起）
    action_point = height / 3

    return {
        "土压力类型": pressure_name,
        "土压力系数": round(pressure_coefficient, 3),
        "底部土压力强度": round(pa, 2),
        "土压力合力": round(Pa, 2),
        "合力作用点高度": round(action_point, 2),
        "单位": {
            "强度": "kPa",
            "合力": "kN/m",
            "高度": "m"
        }
    }


def calculate_slope_stability(
    height: float,
    angle: float,
    cohesion: float,
    friction_angle: float,
    unit_weight: float
) -> Dict[str, Any]:
    """
    边坡稳定性分析（简化Bishop法）

    参数:
        height: 边坡高度 H (m)
        angle: 边坡角度 β (度)
        cohesion: 粘聚力 c (kPa)
        friction_angle: 内摩擦角 φ (度)
        unit_weight: 土体重度 γ (kN/m³)

    返回:
        边坡安全系数和稳定性评价
    """

    beta_rad = math.radians(angle)
    phi_rad = math.radians(friction_angle)

    # 简化计算：假设圆弧滑动面
    # 滑动力矩
    W = 0.5 * unit_weight * height**2 / math.sin(beta_rad)
    Md = W * height * math.sin(beta_rad) / 3

    # 抗滑力矩
    # 滑弧长度估算
    arc_length = height / math.sin(beta_rad) * 1.5

    # 抗滑力
    cohesive_force = cohesion * arc_length
    friction_force = W * math.cos(beta_rad) * math.tan(phi_rad)

    Mr = (cohesive_force + friction_force) * height * 0.6

    # 安全系数
    Fs = Mr / Md if Md > 0 else float('inf')

    # 稳定性评价
    if Fs >= 1.5:
        stability = "稳定"
    elif Fs >= 1.2:
        stability = "基本稳定"
    elif Fs >= 1.0:
        stability = "欠稳定"
    else:
        stability = "不稳定"

    return {
        "安全系数_Fs": round(Fs, 3),
        "稳定性评价": stability,
        "滑动力矩": round(Md, 2),
        "抗滑力矩": round(Mr, 2),
        "建议": {
            "Fs >= 1.5": "边坡稳定，无需处理",
            "1.2 <= Fs < 1.5": "基本稳定，建议监测",
            "1.0 <= Fs < 1.2": "欠稳定，需要加固",
            "Fs < 1.0": "不稳定，必须立即处理"
        },
        "单位": "kN·m/m"
    }
