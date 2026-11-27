# 网站代码粘贴指南

先复制 [基础代码](../assets/pixel-base.html)，把 `YOUR_TIKTOK_PIXEL_ID` 换成 Events Manager 中的 Pixel ID。需要沿用旧事件时，把选定触发片段的 `Lead` 改成 `SubmitForm`。首页、询盘页和感谢页共用同一个基础入口。用欧盟门控时，按[隐私指南](us-eu-compliance.md)改写基础标签并连接 CMP。

## WordPress

WPCode → Code Snippets → Add Snippet → Custom Code → HTML Snippet。由 **Auto Insert → Site Wide Header** 放基础代码。在 **Site Wide Footer** 放选定触发片段，或按站点能力限定到对应页面。事件片段保留外层 `<script>`。保存后清页面缓存和 CDN 缓存，先用无痕窗口核对。若主题或插件已输出 Pixel，先确认由哪一处保留。[WPCode 插入位置](https://wpcode.com/docs/a-complete-guide-to-snippet-locations/)

| 表单 | 可复制片段 | 粘贴前确认 |
| --- | --- | --- |
| Contact Form 7 | [cf7.html](../assets/form-triggers/cf7.html) | 用短代码或后台列表中的数字替换 `YOUR_CF7_FORM_ID`。只监听成功寄出邮件的 `wpcf7mailsent`。 [CF7 事件](https://contactform7.com/dom-events/) |
| Elementor Pro Form | [elementor.html](../assets/form-triggers/elementor.html) | 在表单小工具的 Advanced → CSS ID 填一个唯一 ID，使用字母、数字、短横线或下划线。替换 `YOUR_ELEMENTOR_FORM_ID`，保留前面的 `#`。片段放到 jQuery 之后，核对渲染结构是该容器下的 `form.elementor-form`。 [Elementor 成功事件](https://github.com/elementor/elementor/issues/9912) |
| WPForms | [wpforms.html](../assets/form-triggers/wpforms.html) | 在表单 Settings → General 的 Advanced 中打开 AJAX。替换数字 ID，核对前端 `wpforms-form-数字`，将片段放到 jQuery 之后。 [WPForms AJAX 设置](https://wpforms.com/docs/how-to-enable-ajax-form-submissions/) · [成功事件](https://wpforms.com/developers/how-to-open-a-new-link-on-form-submission/) |

## 外贸模板站和静态落地页

将基础代码放在全局 Head 自定义代码区，或共用模板的 `</head>` 前。把 [AJAX 触发片段](../assets/form-triggers/generic-ajax-form.html) 放在询盘页底部，在**指定表单的业务成功分支**加入以下一行。成功标准以建站商接口真实响应为准，核对保存成功标记。HTTP 200、按钮点击、进入提交处理函数均可能发生在失败场景。仅在每次确认成功时派发一次，不附带表单字段。

```js
document.dispatchEvent(new Event('tiktok-b2b:form-success'));
```

## 独立感谢页

表单成功后由服务器重定向到同站感谢页。服务器消费一次性提交凭证后，仅在该次响应渲染下面这一行。凭证用会话保存，带过期时间，成功响应禁用缓存，避免刷新、预览或直接打开 URL 时重复报数。

```html
<meta name="tiktok-b2b-form-success" content="confirmed">
```

仅在感谢页放 [感谢页触发片段](../assets/form-triggers/thank-you-page.html)，置于基础代码、成功标记及 CMP 当前状态初始化之后。一站选择 AJAX 成功或感谢页，避免同一笔询盘走两条路径。纯静态感谢页需要建站商提供一次性凭证或改接 AJAX 成功钩子。不要把邮箱、手机号、表单内容或凭证放进 URL。

## Google Tag Manager

已用 GTM 的站点可以在 Web 容器里使用自定义 HTML 或官方接入模板。用单独 Preview 检查触发和先后顺序。基础标签在允许营销追踪后触发一次，转化标签只响应成功分支中推送的自定义事件，例如 `dataLayer.push({event: 'b2b_form_success'})`。若使用 GTM 模板，使用模板自带的 `Lead` 事件配置；若用本技能的 HTML，基础和事件使用同一套 `tiktokB2BCanTrack` 接口。欧盟在 CMP 根据同意状态放行后才可加载，并验证拒绝和撤回。在 GTM Preview 确认基础先于转化，然后用 Pixel Helper 和 Test Events 核对。HTML 体检读取不到 GTM 内部标签或外部脚本，需记录浏览器实测证据。[TikTok Pixel 接入方式](https://ads.tiktok.com/resources/help/article/get-started-pixel?lang=en)
