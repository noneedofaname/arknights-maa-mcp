# 第三方组件与来源

- [MaaFramework / MaaFw 6.0.0](https://pypi.org/project/MaaFw/6.0.0/)（LGPL-3.0）：Python `maa` 控制器提供窗口截图和坐标输入。上游源代码见 [MaaXYZ/MaaFramework](https://github.com/MaaXYZ/MaaFramework)。本仓库不分发 MaaFramework 源码、wheel 或 DLL，由用户安装独立依赖。
- [MaaAssistantArknights](https://github.com/MaaAssistantArknights/MaaAssistantArknights)（AGPL-3.0）：PC 客户端接入方式的参考来源；不分发其任务流程、识别模板或客户端实现。
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)、[Pillow](https://github.com/python-pillow/Pillow)、[psutil](https://github.com/giampaolo/psutil) 和 [pywin32](https://github.com/mhammond/pywin32) 以及 [Pydantic](https://github.com/pydantic/pydantic) 是独立安装的依赖，各自按上游许可证分发。测试使用 [NumPy](https://github.com/numpy/numpy) 生成模拟画面。

仓库的 LICENSE 只覆盖本仓库的自写部分，不重授权任何第三方依赖或游戏素材。
