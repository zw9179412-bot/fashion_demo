# GitHub 公开发布步骤

当前交付为本地源码与结果，尚无公开仓库链接。

1. 登录自己的 GitHub 账号，新建名为 `fashion-image-demo` 的仓库，选择 Public。
2. 仓库应包含本目录的 README.md、Python 代码、requirements.txt、examples 和 results。
3. 不上传 weights、虚拟环境、缓存或本机账号凭据；本项目已有 .gitignore。
4. 如使用 Git，在本目录打开终端，并按 GitHub 新仓库页面显示的实际地址执行：

```powershell
git remote add origin https://github.com/你的账号/fashion-image-demo.git
git push -u origin main
```

上方地址是需要替换的模板，不是真实仓库链接。推送时通过 GitHub 的正常登录流程授权。

5. 使用未登录浏览器确认仓库可公开访问，并核对 README 图片、代码、测试图片和 results 文件。
6. 将真实公开地址回填到论文与答辩材料。提交前填写姓名、班级、学号，并按实际工作确认两人分工。
