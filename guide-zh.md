# OneForge Check 本机使用指南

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
