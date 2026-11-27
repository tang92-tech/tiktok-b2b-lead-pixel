---
name: tiktok-b2b-lead-pixel
description: 为欧美 B2B TikTok 广告接通独立站询盘表单和 TikTok Web Pixel。适用于 WordPress（CF7、Elementor、WPForms、WPCode）、外贸模板站和静态页的识别、代码植入、隐私门控及转化验收。仅处理 TikTok 浏览器 Pixel 和网站表单。
---

# TikTok 独立站询盘追踪

按以下五步完成。网站发布、GTM 发布及广告户设置变更按用户当次授权执行。索取表单和感谢页网址、目标市场、可用编辑方式及 Pixel ID。密码、密钥和真实表单数据留在用户环境。

## 1. 识别站点与表单

- **模式 A，有本地代码或主题文件。** 找到共用页头、询盘表单、实际成功回调和感谢页。搜索现有 TikTok 标签、插件、GTM 和主题入口。确定由一个入口负责初始化，并记录一次成功对应哪一条触发路径。对渲染后的 HTML 用 `scripts/verify_pixel.py --inspect --file <路径>` 补充识别。
- **模式 B，只有网址和网站后台。** 用 `python3 scripts/verify_pixel.py --inspect --url '<网址>'` 查看线索。找不到插件或表单时实际打开网页，确认是否由 JavaScript 或 iframe 渲染，并向学员确认后台类型。和学员确认可以粘贴代码的位置。

脚本路径相对于技能目录。识别结果来自 HTML 线索，动态内容要打开浏览器确认。

## 2. 设置 TikTok 后台

读 [后台操作](references/tiktok-backend-setup.md)。创建或选定 Web Pixel，核对 Pixel ID、手工事件和已有自动规则。新 Pixel 使用 `Lead`，沿用现有 `SubmitForm` 时确认后台映射和广告组优化事件。一次成功只发送一个事件名。浏览器测试优先使用后台打开网站或二维码。

## 3. 安装基础代码和成功事件

按 [网站粘贴指南](references/wp-and-template-guide.md) 选择一套资产。只在指定表单真正成功后触发。感谢页必须有服务器生成的一次性成功凭证，普通公开感谢页直接访问或刷新时不报转化。

- **模式 A** 直接修改本地主题或项目，保留原提交逻辑和部署回退方式。用本地预览取得渲染 HTML。
- **模式 B** 按实际 ID 和事件名生成可直接粘贴的完整代码，逐块写明粘贴位置和生效页面。没有可靠 AJAX 成功钩子时给出独立感谢页方案及所需后台能力。若后台只能跳转到公开静态 URL，先让建站商提供成功回调或一次性凭证。

## 4. 接入隐私控制

读 [美欧隐私检查](references/us-eu-compliance.md)。上线前打开隐私政策、检查数据最小化。欧盟和美欧混投默认对全站采用营销同意门控，使用 `assets/eu-consent-wrapper.js` 并连接网站 CMP 的初始选择和变更回调。表单在拒绝营销追踪后仍可提交。

## 5. 体检和实测

模式 A 用 `--file` 检查渲染 HTML，模式 B 等学员粘贴生效后用 `--url` 复检。传 `--pixel-id`、`--event Lead` 或 `--event SubmitForm` 和 `--region us|eu|us-eu`。独立感谢页流程在询盘页用 `--base-only`，在感谢页用完整检查。修复 FAIL 并核对 WARN。脚本退出码 0 表示 PASS 或 WARN，1 表示体检 FAIL，2 表示命令参数错误。加 `--json` 可分项读取。

再用浏览器、Pixel Helper 和 Events Manager Test Events 实测。记录空表单、服务端失败、一次真实成功、直接访问及刷新感谢页的结果。欧盟加测拒绝、同意和撤回。对于 GTM、外链脚本和 CMP，记录浏览器触发顺序及网络请求。最终交回网页、Pixel ID 核对结果、后台收到的事件及次数、待处理事项。后台接收需要有权限的学员确认。
