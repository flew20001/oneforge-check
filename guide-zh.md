# OneForge Check 本机使用指南

[免费对比两张截图](https://oneforge-check.pointycamel8.chatgpt.site/compare.html) · [查看单页报告样例](https://github.com/flew20001/oneforge-check/blob/main/examples/lesson-progress.pdf) · [申请 10 美元试单](https://oneforge-check.pointycamel8.chatgpt.site/#pilot)

选择两张尺寸相同的截图，调整颜色容差，下载标出变化区域的 PNG。图片在当前浏览器里处理，无需登录或安装。

在模拟课堂里，桌面端刷新后进度正常，手机宽度下却从一课归零。报告展示了这个预设缺陷的复现步骤和截图。试单涵盖一条最多五步的网页流程，使用 Chromium 的桌面和手机视口。

[查看公开的 GitHub Actions 运行记录](https://github.com/flew20001/oneforge-check/actions/runs/49219093627)。浏览器测试会核对预设缺陷能否被发现，以及修复后是否全部通过。[独立 API 示例](https://github.com/flew20001/oneforge-check/tree/main/examples/workspace) 还会检查重复请求被拒绝后原记录是否完整。这些结果来自虚构样例。

准备 Python 3.10 以上版本。在解压目录逐行运行以下命令。

```powershell
python -m pip install -r requirements.txt
python -m playwright install chromium
python check.py --demo broken --out before
python check.py --demo fixed --out after
```

第一个演示预期退出码为 1，第二个为 0。打开两个文件夹下的 report.html 对照查看。故障样例含手机宽度溢出和刷新丢单，验收结果分别为 2/6 和 6/6。

根据自己的应用修改 examples/studio.json，另存为 plan.json。用假数据和隔离的测试库，提前启动自己的本机服务。

```powershell
python check.py --url http://127.0.0.1:8000/ --plan plan.json --out runs/first
```

每项流程使用独立浏览器上下文，服务器数据仍会共享。每次运行都要指定新目录。浏览器仅允许同源本地 HTTP 请求，依赖第三方服务的应用需要提前模拟外部依赖。截图和可见文本可能含有私密信息，对外分享前请检查。手机使用模拟视口，不是真机实测。通过检查不代表已经满足商用条件。

[查看演示和单流程试单说明](https://oneforge-check.pointycamel8.chatgpt.site)
