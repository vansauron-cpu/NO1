# 岩土工程与隧道工程 MCP 服务器

这是一个基于 Model Context Protocol (MCP) 的 Python 服务器，专门用于岩土工程、隧道工程计算和物理信息神经网络 (PINN) 分析。

## 功能特性

### 岩土工程工具
- **土壤参数计算**：计算土壤的强度参数、压缩性指标
- **承载力分析**：地基承载力计算（Terzaghi、Meyerhof 等方法）
- **边坡稳定性**：边坡安全系数计算
- **土压力计算**：主动土压力、被动土压力、静止土压力

### 隧道工程工具
- **围岩分类**：基于 RMR、Q 系统的围岩质量评价
- **支护设计**：初期支护、二次衬砌设计参数
- **变形预测**：隧道开挖引起的地表沉降预测
- **稳定性分析**：隧道围岩稳定性评估

### PINN 分析
- **物理信息神经网络**：求解岩土工程偏微分方程
- **渗流分析**：地下水渗流场模拟
- **应力应变分析**：岩土体应力应变场求解

## 安装

```bash
# 克隆仓库
git clone https://github.com/vansauron-cpu/NO1.git
cd NO1

# 安装依赖
pip install -r requirements.txt
```

## 使用方法

### 启动 MCP 服务器

```bash
python src/geotechnical_mcp_server.py
```

### 在 Claude Desktop 中配置

编辑 Claude Desktop 配置文件 `claude_desktop_config.json`：

```json
{
  "mcpServers": {
    "geotechnical": {
      "command": "python",
      "args": ["/path/to/NO1/src/geotechnical_mcp_server.py"]
    }
  }
}
```

## 工具示例

### 1. 土壤承载力计算

```python
# 计算地基承载力
bearing_capacity(
    cohesion=20,  # 粘聚力 (kPa)
    friction_angle=30,  # 内摩擦角 (度)
    unit_weight=18,  # 重度 (kN/m³)
    depth=2,  # 基础埋深 (m)
    width=3  # 基础宽度 (m)
)
```

### 2. 隧道围岩分类

```python
# RMR 围岩分类
rock_mass_rating(
    ucs=80,  # 单轴抗压强度 (MPa)
    rqd=75,  # 岩石质量指标 (%)
    joint_spacing=0.6,  # 节理间距 (m)
    joint_condition="略粗糙",
    groundwater="潮湿"
)
```

### 3. PINN 渗流分析

```python
# 求解达西渗流方程
pinn_seepage_analysis(
    domain_size=[10, 10],  # 计算域尺寸
    permeability=1e-5,  # 渗透系数
    boundary_conditions={...}
)
```

## 技术栈

- **Python 3.8+**
- **MCP SDK**: Model Context Protocol 框架
- **NumPy**: 数值计算
- **TensorFlow/PyTorch**: PINN 神经网络训练
- **SciPy**: 科学计算

## 项目结构

```
NO1/
├── src/
│   ├── geotechnical_mcp_server.py  # MCP 服务器主程序
│   ├── tools/
│   │   ├── soil_mechanics.py       # 土力学计算
│   │   ├── tunnel_engineering.py   # 隧道工程
│   │   └── pinn_solver.py          # PINN 求解器
│   └── utils/
│       └── constants.py             # 工程常数
├── tests/                           # 单元测试
├── examples/                        # 使用示例
├── requirements.txt                 # 依赖包
└── README.md                        # 项目文档
```

## 贡献

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT License

## 联系方式

- GitHub: [@vansauron-cpu](https://github.com/vansauron-cpu)
- 项目地址: https://github.com/vansauron-cpu/NO1
