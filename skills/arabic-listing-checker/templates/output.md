# Report Template

Default report language is Simplified Chinese. Use the Chinese section below unless the seller asks for Arabic or English, then use that labeled section instead. Send one language version only, not all three. Replace every placeholder, delete guidance lines in brackets, and keep the report short enough for a non-specialist seller to act on.

Rules that apply in every language:

- Name readiness blockers before the score. A good score never overrides a blocker.
- Name essential payment or delivery gaps before the score too: if `local_payment` or `delivery_terms` is `partial` or `unknown`, the page is not ready however high the estimate is, and the report says which terms are incomplete. If a critical criterion was excluded as `not_applicable`, print its `na_reason_code` and justification so the seller sees the ground.
- Report the readiness estimate and evidence completeness as two separate numbers. If evidence is too thin, withhold the score and say what is missing instead of printing a number.
- Every problem carries its evidence from the page. No evidence, no finding.
- Arabic search phrases are hypotheses with a Chinese explanation each in the Chinese report. State next to them that there is no search volume or demand data behind them.
- State plainly whether product images were inspected. If they were not, say so and do not imply a visual check.
- The score is a preliminary estimate for prioritizing fixes, based only on the evidence provided. It is not a sales forecast.

---

## 中文版（默认）

# 阿拉伯语产品页检查：{{产品名}}

目标市场：{{市场}}｜渠道：{{渠道}}｜买家：{{买家类型}}

{{如有上线阻断项，先写在这里：上线阻断项：支付、配送、信息安全、法规要求中哪一项未通过或证据不足，附页面证据。没有阻断项则写：未发现上线阻断项，但以下未知项仍需确认。}}

上线就绪度初步估计：{{分数}}/100，仅基于你提供的页面证据，用于排修复优先级，不是销量预测。
{{证据不足时改为：本次不给分数。证据不足以负责任地打分，缺的是：{{缺失证据}}。补齐后再评。}}
证据完整度：{{完整度}}。这个数字说的是清单里有多少项能真正判断，和就绪度分数是两回事。证据越少，分数越只能当参考。
结论：{{一句话结论}}
图片检查：{{已查看产品图片并检查图内文字与版式，或：本次未查看产品图片，图片相关项记为未知，不代表图片没有问题。}}

### 最大的 3 个风险

1. {{风险}}。证据：{{页面原文或缺失说明}}
2. {{风险}}。证据：{{页面原文或缺失说明}}
3. {{风险}}。证据：{{页面原文或缺失说明}}

### 阿拉伯语搜索词建议（假设）

以下词是根据当地买家用语推测的语言假设，没有搜索量、需求量或排名数据支撑。请用平台后台数据、小额广告测试验证，或联系付费数据服务：

- {{阿拉伯语词}}：{{中文说明，买家用这个词时想找什么}}
- {{阿拉伯语词}}：{{中文说明}}
- {{阿拉伯语词}}：{{中文说明}}
- {{阿拉伯语词}}：{{中文说明}}
- {{阿拉伯语词}}：{{中文说明}}

### 品牌名阿拉伯语

- 官方阿拉伯语名：{{已有官方名则写明并按它检查一致性，没有则写：未提供}}
- 你确认的发音：{{卖家提供的发音说明，未提供则写：未提供，发音未核实}}
- 建议写法：{{阿拉伯语写法。发音未核实时必须注明这是猜测}}
- 风险：{{不良含义、读法偏差、多处写法不一致，或未发现}}

### 支付、配送、退货与客服缺口

- 支付：{{缺口与证据}}
- 配送：{{时效与运费缺口与证据}}
- 退货与保修：{{缺口与证据}}
- 阿拉伯语客服：{{缺口与证据}}

### 修复顺序

先修，再考虑投放：

- {{修复项}}
- {{修复项}}
- {{修复项}}

随后修：

- {{修复项}}
- {{修复项}}

### 需要当地人工核实

- {{未知项，例如搜索词是否贴合真实买家、文化适配、法规要求}}

本检查由装在你自己 AI Agent 里的 Arabic Launch 免费 Skill 完成，检查一个页面、一个市场。完整关键词库、竞品与消费者研究、整页阿拉伯语重写、真实当地用户测试和上线计划为付费服务，请在 GitHub 仓库开标题以 `[Arabic Launch]` 开头的 Issue 联系。

---

## النسخة العربية

# فحص صفحة منتج بالعربية: {{اسم المنتج}}

السوق المستهدف: {{السوق}} | القناة: {{القناة}} | المشتري: {{نوع المشتري}}

{{إن وجد مانع جاهزية يذكر هنا أولا: الدفع أو التوصيل أو سلامة المعلومات أو المتطلبات النظامية، مع الدليل من الصفحة. وإن لم يوجد يكتب: لا مانع جاهزية ظاهر، وتبقى بنود مجهولة تحتاج تأكيدا.}}

درجة الجاهزية، تقدير أولي: {{الدرجة}}/100، بناء على الأدلة المقدمة فقط، لترتيب الإصلاحات، وليست توقعا للمبيعات.
{{عند نقص الأدلة تستبدل بـ: الدرجة محجوبة هذه المرة لأن الأدلة لا تكفي، والناقص هو: {{الأدلة الناقصة}}}}
اكتمال الأدلة: {{الاكتمال}}. هذا الرقم يصف كم بندا أمكن الحكم عليه فعلا، وهو منفصل عن درجة الجاهزية.
الخلاصة: {{خلاصة في سطر}}
فحص الصور: {{تمت مشاهدة صور المنتج وفحص نصوصها وتخطيطها، أو: لم تشاهد الصور هذه المرة، وبنود الصور مسجلة مجهولة، وهذا لا يعني أن الصور سليمة.}}

### أكبر 3 مخاطر

1. {{الخطر}}. الدليل: {{نص الصفحة أو بيان الغياب}}
2. {{الخطر}}. الدليل: {{نص الصفحة أو بيان الغياب}}
3. {{الخطر}}. الدليل: {{نص الصفحة أو بيان الغياب}}

### كلمات بحث عربية مقترحة، فرضيات

هذه الكلمات فرضيات لغوية مبنية على كلام المشتري المحلي، ولا توجد خلفها بيانات حجم بحث أو طلب أو ترتيب. تتحقق ببيانات المنصة أو اختبار إعلاني صغير أو خدمة بيانات مدفوعة:

- {{الكلمة}}: {{شرح قصد المشتري}}
- {{الكلمة}}: {{شرح قصد المشتري}}
- {{الكلمة}}: {{شرح قصد المشتري}}

### اسم العلامة بالعربية

- الاسم العربي الرسمي المعتمد: {{يذكر إن وجد ويحترم، أو: غير مقدم}}
- النطق المؤكد من البائع: {{يذكر، أو: غير مقدم والنطق غير مؤكد}}
- الصياغة المقترحة: {{الصياغة، مع التنبيه أنها تخمين إن لم يؤكد النطق}}
- الخطر: {{معنى غير مرغوب أو اختلاف قراءة أو عدم اتساق، أو لا شيء ظاهر}}

### فجوات الدفع والتوصيل والإرجاع والدعم

- الدفع: {{الفجوة والدليل}}
- التوصيل: {{الفجوة والدليل}}
- الإرجاع والضمان: {{الفجوة والدليل}}
- الدعم بالعربية: {{الفجوة والدليل}}

### ترتيب الإصلاح

يصلح قبل الإنفاق:

- {{إصلاح}}
- {{إصلاح}}
- {{إصلاح}}

يصلح بعد ذلك:

- {{إصلاح}}
- {{إصلاح}}

### يحتاج مراجعة بشرية محلية

- {{بند مجهول}}

هذا الفحص من مهارة Arabic Launch المجانية المثبتة في وكيل البائع نفسه، لصفحة واحدة وسوق واحد. قواعد الكلمات الكاملة وأبحاث المنافسين والمستهلك وإعادة الكتابة والاختبارات البشرية وخطط الدخول خدمات مدفوعة، يتواصل بشأنها عبر Issue في GitHub بعنوان يبدأ بـ `[Arabic Launch]`.

---

## English version

# Arabic Listing Check: {{product}}

Target market: {{market}} | Channel: {{channel}} | Buyer: {{buyer segment}}

{{If a readiness blocker exists, name it here first: payment, delivery, information safety, or regulatory requirements, with page evidence. If none, write: No readiness blocker found, with unknowns below still to confirm.}}

Preliminary readiness estimate: {{score}}/100, based only on the evidence provided, for prioritizing fixes. Not a sales forecast.
{{If evidence is too thin, replace with: Score withheld. The evidence provided is not enough for a responsible number. Missing: {{missing evidence}}.}}
Evidence completeness: {{completeness}}. This says how much of the checklist could actually be assessed. It is separate from the readiness estimate.
Verdict: {{one-line verdict}}
Image check: {{Product images were inspected, including in-image text and layout. Or: Images were not inspected this time. Image criteria are recorded as unknown, which does not mean the images are fine.}}

### Top 3 risks

1. {{risk}}. Evidence: {{page quote or what is missing}}
2. {{risk}}. Evidence: {{page quote or what is missing}}
3. {{risk}}. Evidence: {{page quote or what is missing}}

### Suggested Arabic search phrases (hypotheses)

Linguistic hypotheses based on local buyer language. No search volume, demand, or ranking data sits behind them. Validate with platform backend data, a small ad test, or a paid data service:

- {{phrase}}: {{what buyer intent it assumes}}
- {{phrase}}: {{what buyer intent it assumes}}
- {{phrase}}: {{what buyer intent it assumes}}
- {{phrase}}: {{what buyer intent it assumes}}
- {{phrase}}: {{what buyer intent it assumes}}

### Brand name in Arabic

- Approved official Arabic name: {{state it and check consistency against it, or: not provided}}
- Pronunciation confirmed by seller: {{state it, or: not provided, pronunciation unverified}}
- Suggested spelling: {{spelling, labeled a guess when pronunciation is unverified}}
- Risk: {{unwanted meaning, misreading, inconsistency, or none found}}

### Payment, delivery, returns, and support gaps

- Payment: {{gap with evidence}}
- Delivery: {{gap with evidence}}
- Returns and warranty: {{gap with evidence}}
- Arabic support: {{gap with evidence}}

### Fix order

Fix before spending:

- {{fix}}
- {{fix}}
- {{fix}}

Fix next:

- {{fix}}
- {{fix}}

### Needs human local verification

- {{unknown}}

Free check by the Arabic Launch skill, run in the seller's own AI agent, for one page in one market. Full keyword data, competitor and consumer research, listing rewrites, real local user testing, and launch planning are paid services. Open a GitHub Issue titled `[Arabic Launch]` to contact the maintainer.
