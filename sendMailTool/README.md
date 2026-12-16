# SMTP 邮件发送工具

使用 Python 3 标准库发送邮件，不需要安装第三方依赖。

## 配置

复制示例配置并填写邮箱服务商提供的 SMTP 信息：

```sh
cp config.example.json config.json
```

配置项说明：

| 配置项 | 说明 |
| --- | --- |
| `smtp_server` | SMTP 服务器地址 |
| `smtp_port` | SMTP 端口；本示例使用 25，常见提交端口还有 STARTTLS 的 587、SSL 的 465 |
| `smtp_security` | 连接方式：`starttls`、`ssl` 或 `none` |
| `username` / `password` | SMTP 认证用户名和密码（部分服务商要求使用应用专用密码） |
| `from_email` | 发件人地址；不填时使用 `username` |
| `to_email` | 收件人地址，可填写多个逗号分隔的地址 |
| `subject` / `content` | 邮件主题和纯文本正文 |
| `attachment_path` | 附件在本机上的路径 |
| `attachment_name` | 收件人看到的附件名称 |

不发送附件时，将 `attachment_path` 和 `attachment_name` 都留空；发送附件时两项都需要填写。
`config.json` 已加入 `.gitignore`，请勿将邮箱密码提交到版本控制。
25 端口是否支持 STARTTLS 取决于邮件服务商；若服务商要求明文 SMTP，将 `smtp_security` 设为 `none`，并确认网络未屏蔽 25 端口。

## 发送

### Windows 可执行程序

在 Windows 上安装 Python 3，然后双击运行 `build_windows.bat`。脚本会创建 `dist` 文件夹，其中包含 `MailSender.exe`、`config.json` 和运行说明。首次使用前，编辑 `dist\config.json` 填写真实 SMTP 配置；可双击 `Run-MailSender.bat` 发送邮件。若已有 `dist\config.json`，重新构建时脚本会保留它。

也可以在命令提示符中直接运行 `dist\MailSender.exe`，或指定配置文件：

```bat
dist\MailSender.exe --config "C:\path\to\config.json"
```

Windows 可执行文件需要在 Windows 上构建；macOS 上生成的可执行文件不能直接在 Windows 运行。

### Python 源码运行

```sh
python3 mail_sender.py
```

也可以指定配置文件：

```sh
python3 mail_sender.py --config /path/to/config.json
```
