# TikTok 独立站表单转化 Skill

给看懂增长陪跑 B2B 学员使用。适用于 WordPress 和外贸模板站，追踪访客在自己的网站**成功提交询盘**的动作。

## 一键安装

打开终端，复制执行下面一行命令，完成后重新打开 Codex 会话即可：

```sh
git clone https://github.com/tang92-tech/tiktok-b2b-lead-pixel.git /tmp/tiktok-b2b-lead-pixel && (d="${HOME}/.agents/skills/tiktok-b2b-lead-pixel"; if [ -e "$d" ] || [ -L "$d" ]; then echo "已有同名 Skill，请先确认版本"; else mkdir -p "${d%/*}" && cp -R /tmp/tiktok-b2b-lead-pixel/skills/tiktok-b2b-lead-pixel "$d" && echo "安装完成：$d"; fi) && rm -rf /tmp/tiktok-b2b-lead-pixel
```

需要 Codex、Git 和 Python 3（可用 `python3 --version` 确认）。如果只想给单个网站项目使用，也可以直接克隆仓库后，把 `skills/tiktok-b2b-lead-pixel` 文件夹放进网站项目的 `.agents/skills/` 目录。[Codex Skill 安装位置](https://developers.openai.com/api/reference/cli)

## 准备清单

- 询盘页网址、网站项目文件或网站后台编辑权限，以及感谢页网址（如有）。
- TikTok 广告户的 Events Manager 访问权限和 Web Pixel ID。还没创建 Pixel 可以一起做。后台密码和 API 密钥请留在自己手里。
- 投放市场（美国、欧盟或两者）、隐私政策网址和 Cookie 设置入口。
- 一个可控的测试环境和测试询盘。提前和负责接收询盘的同事约好。

## 一句启动词

> 用 $tiktok-b2b-lead-pixel 帮我接通 TikTok 独立站询盘追踪。询盘页是【网址】，投放【美国／欧盟／两者】，我有【本地代码／只有网站后台】，Pixel ID 是【已有 ID／还没建】。

## 怎么验收

1. 让 Codex 检查询盘页和感谢页，核对 Pixel ID、转化事件、HTTPS 和隐私政策链接。
2. 用 Chrome 的 TikTok Pixel Helper 检查正常载入。提交一条测试询盘，成功时应只有一次转化。分别试一次失败提交、直接打开及刷新感谢页，均应没有转化。
3. 在 TikTok Events Manager 的 Test Events 选择浏览器测试。用手机打开测试网页重复一次成功询盘，确认后台收到对应事件。
4. 投欧洲时，另外测未选择、拒绝、同意和撤回。未同意前不应有 Pixel 请求，撤回后不应再送出后续转化。

[完整技能](skills/tiktok-b2b-lead-pixel/SKILL.md) · [TikTok 后台操作](skills/tiktok-b2b-lead-pixel/references/tiktok-backend-setup.md)
