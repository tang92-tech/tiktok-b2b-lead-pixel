# 美欧投放前的隐私检查

## 美国

- 由站点负责人确认 CCPA/CPRA 及其他投放州的适用范围。适用时提供出售或共享个人信息的退出入口，尊重 GPC，检查关闭后站点实际如何处理 TikTok 请求。[加州司法部 CCPA 指南](https://oag.ca.gov/privacy/ccpa)
- TikTok Limited Data Use（LDU）适用于平台支持的部分场景和地区。对照当前账户和接入文档核实可用范围、设置位置及效果。由站点的隐私机制决定限制或阻止追踪，并实测退出行为。[TikTok LDU 官方说明](https://ads.tiktok.com/business/en/blog/privacy-updates-improved-data-control-transparency-tools)
- 每个询盘页与感谢页提供容易找到的隐私政策链接，说明 TikTok 广告衡量的目的、共享、用户选择和权利渠道。事件仅发送事件名。表单字段、敏感数据、邮箱、手机号及可识别的自由文本不得传入事件参数、页面 URL 或 dataLayer。关闭高级匹配和额外自动数据采集，检查实际网络请求。[TikTok 数据条款](https://ads.tiktok.com/i18n/official/policy/business-products-terms)

## 欧盟和美欧混投

投放前把 TikTok 归入 CMP 的营销类别。默认禁止，用户明确同意后才加载。用户仍能提交询盘。提供拒绝和可随时撤回的设置入口。隐私政策说明用途、法律依据、接收方、保留期、跨境传输及权利。按 TikTok 条款核对相应处理阶段的共同控制者安排与责任。在适用 GDPR 第 26 条时，提供安排要点和行使权利的入口。各项处理的角色和适用条款交由站点负责人确认。[欧盟法院 Cookie 同意判决](https://eur-lex.europa.eu/legal-content/EN/ALL/?uri=CELEX:62017CJ0673) · [GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj) · [TikTok 广告工具和数据角色](https://ads.tiktok.com/resources/help/article/tiktok-advertiser-tools-and-related-terms?lang=en)

### 模板接线

1. 复制 `pixel-base.html` 并填写 ID。把开头的 `<script>` 改成以下行，保留原有脚本内容及结束标签。浏览器会把该脚本留作文本，直到门控允许加载。

   ```html
   <script id="tiktok-b2b-consent-pixel" type="text/plain">
   ```

2. 紧接着新增一个正常的 `<script>…</script>`，把 [门控模板](../assets/eu-consent-wrapper.js) 的完整内容粘在里面。若网站 CSP 使用 nonce，由服务器给门控脚本提供有效 nonce，模板会复制它给动态脚本。核对生产 CSP 是否允许 TikTok 所需资源。
3. 在门控以后对接 CMP。CMP 读取已保存的选择后调用 `window.tiktokB2BSetMarketingConsent(允许营销 === true)`，每次选择变化时再次调用。用 CMP 的实际营销布尔值替换示意变量。拒绝和撤回都传 `false`。回调要覆盖首次访问、回访和同页修改。禁止用定时器默认放行。客户没有同意时完成的询盘不补报。感谢页方案须在执行感谢页片段前读到当前选择。若 CMP 异步初始化，把一次性的感谢页检查放到初始状态回调，并在浏览器复检。
4. 在无痕窗口打开 Network。未选择和拒绝时无 TikTok Pixel 请求。同意后基础脚本只加载一次，成功表单只回传一次。撤回后确认 CMP 已记下选择、SDK 已收到撤回且后续转化不再发送。清空并重新打开页面验证状态持续有效。检查主题、GTM、预连接和其他插件有无绕过门控。[TikTok Pixel Consent Mode](https://ads.tiktok.com/resources/help/article/about-tiktok-pixel-consent-mode?lang=en)

`verify_pixel.py` 识别上述内嵌模板结构。真实 CMP 回调、其他配置是否绕过门控以及网站履行法定义务的情况，分别由浏览器实测及站点负责人核对。
