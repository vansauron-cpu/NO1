"""
岩土工程与隧道工程 MCP 服务器
提供土力学、隧道工程计算和 PINN 分析工具
"""

import asyncio
import json
from typing import Any
from mcp.server import Server
from mcp.types import Tool, TextContent

# 导入工具模块
from tools.soil_mechanics import (
    calculate_bearing_capacity,
    calculate_earth_pressure,
    calculate_slope_stability
)
from tools.tunnel_engineering import (
    rock_mass_rating,
    calculate_support_design,
    predict_surface_settlement
)
from tools.pinn_solver import (
    solve_seepage_problem,
    solve_stress_strain
)

# 创建 MCP 服务器实例
app = Server("geotechnical-mcp-server")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """列出所有可用的工具"""
    return [
        Tool(
            name="bearing_capacity",
            description="计算地基承载力（Terzaghi公式）",
            inputSchema={
                "type": "object",
                "properties": {
                    "cohesion": {"type": "number", "description": "粘聚力 c (kPa)"},
                    "friction_angle": {"type": "number", "description": "内摩擦角 φ (度)"},
                    "unit_weight": {"type": "number", "description": "土体重度 γ (kN/m³)"},
                    "depth": {"type": "number", "description": "基础埋深 D (m)"},
                    "width": {"type": "number", "description": "基础宽度 B (m)"}
                },
                "required": ["cohesion", "friction_angle", "unit_weight", "depth", "width"]
            }
        ),
        Tool(
            name="earth_pressure",
            description="计算土压力（主动、被动、静止）",
            inputSchema={
                "type": "object",
                "properties": {
                    "pressure_type": {
                        "type": "string",
                        "enum": ["active", "passive", "at_rest"],
                        "description": "土压力类型"
                    },
                    "unit_weight": {"type": "number", "description": "土体重度 γ (kN/m³)"},
                    "height": {"type": "number", "description": "挡土墙高度 H (m)"},
                    "friction_angle": {"type": "number", "description": "内摩擦角 φ (度)"},
                    "cohesion": {"type": "number", "description": "粘聚力 c (kPa)", "default": 0}
                },
                "required": ["pressure_type", "unit_weight", "height", "friction_angle"]
            }
        ),
        Tool(
            name="slope_stability",
            description="边坡稳定性分析（圆弧滑动法）",
            inputSchema={
                "type": "object",
                "properties": {
                    "height": {"type": "number", "description": "边坡高度 H (m)"},
                    "angle": {"type": "number", "description": "边坡角度 β (度)"},
                    "cohesion": {"type": "number", "description": "粘聚力 c (kPa)"},
                    "friction_angle": {"type": "number", "description": "内摩擦角 φ (度)"},
                    "unit_weight": {"type": "number", "description": "土体重度 γ (kN/m³)"}
                },
                "required": ["height", "angle", "cohesion", "friction_angle", "unit_weight"]
            }
        ),
        Tool(
            name="rock_mass_rating",
            description="隧道围岩质量评价（RMR分类法）",
            inputSchema={
                "type": "object",
                "properties": {
                    "ucs": {"type": "number", "description": "岩石单轴抗压强度 (MPa)"},
                    "rqd": {"type": "number", "description": "岩石质量指标 RQD (%)"},
                    "joint_spacing": {"type": "number", "description": "节理间距 (m)"},
                    "joint_condition": {"type": "string", "description": "节理状态"},
                    "groundwater": {"type": "string", "description": "地下水状况"}
                },
                "required": ["ucs", "rqd", "joint_spacing", "joint_condition", "groundwater"]
            }
        ),
        Tool(
            name="tunnel_support_design",
            description="隧道支护设计参数计算",
            inputSchema={
                "type": "object",
                "properties": {
                    "diameter": {"type": "number", "description": "隧道直径 (m)"},
                    "depth": {"type": "number", "description": "埋深 (m)"},
                    "rock_grade": {"type": "string", "description": "围岩等级 (I-V)"},
                    "support_type": {"type": "string", "description": "支护类型"}
                },
                "required": ["diameter", "depth", "rock_grade"]
            }
        ),
        Tool(
            name="surface_settlement",
            description="隧道开挖地表沉降预测（Peck公式）",
            inputSchema={
                "type": "object",
                "properties": {
                    "tunnel_depth": {"type": "number", "description": "隧道埋深 (m)"},
                    "tunnel_radius": {"type": "number", "description": "隧道半径 (m)"},
                    "distance": {"type": "number", "description": "距隧道中心线距离 (m)"},
                    "volume_loss": {"type": "number", "description": "地层损失率 (%)", "default": 1.0}
                },
                "required": ["tunnel_depth", "tunnel_radius", "distance"]
            }
        ),
        Tool(
            name="pinn_seepage",
            description="PINN求解渗流问题（达西定律）",
            inputSchema={
                "type": "object",
                "properties": {
                    "domain_width": {"type": "number", "description": "计算域宽度 (m)"},
                    "domain_height": {"type": "number", "description": "计算域高度 (m)"},
                    "permeability": {"type": "number", "description": "渗透系数 k (m/s)"},
                    "boundary_heads": {"type": "object", "description": "边界水头条件"},
                    "epochs": {"type": "integer", "description": "训练轮数", "default": 5000}
                },
                "required": ["domain_width", "domain_height", "permeability", "boundary_heads"]
            }
        ),
        Tool(
            name="pinn_stress_strain",
            description="PINN求解应力应变问题",
            inputSchema={
                "type": "object",
                "properties": {
                    "elastic_modulus": {"type": "number", "description": "弹性模量 E (MPa)"},
                    "poisson_ratio": {"type": "number", "description": "泊松比 ν"},
                    "load": {"type": "number", "description": "荷载 (kPa)"},
                    "geometry": {"type": "object", "description": "几何参数"},
                    "epochs": {"type": "integer", "description": "训练轮数", "default": 5000}
                },
                "required": ["elastic_modulus", "poisson_ratio", "load", "geometry"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """调用指定的工具"""

    try:
        # 土力学工具
        if name == "bearing_capacity":
            result = calculate_bearing_capacity(**arguments)
        elif name == "earth_pressure":
            result = calculate_earth_pressure(**arguments)
        elif name == "slope_stability":
            result = calculate_slope_stability(**arguments)

        # 隧道工程工具
        elif name == "rock_mass_rating":
            result = rock_mass_rating(**arguments)
        elif name == "tunnel_support_design":
            result = calculate_support_design(**arguments)
        elif name == "surface_settlement":
            result = predict_surface_settlement(**arguments)

        # PINN 工具
        elif name == "pinn_seepage":
            result = solve_seepage_problem(**arguments)
        elif name == "pinn_stress_strain":
            result = solve_stress_strain(**arguments)

        else:
            return [TextContent(type="text", text=f"未知工具: {name}")]

        return [TextContent(
            type="text",
            text=json.dumps(result, ensure_ascii=False, indent=2)
        )]

    except Exception as e:
        return [TextContent(
            type="text",
            text=f"错误: {str(e)}"
        )]


async def main():
    """启动服务器"""
    from mcp.server.stdio import stdio_server

    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
