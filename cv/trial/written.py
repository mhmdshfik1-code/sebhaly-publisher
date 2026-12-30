# مخرجات الكاتب (Claude من جوه المشروع ببرومبت ملف 14، من غير API مدفوع). كل بيانات الناس هنا مصطنعة.
# كل عنصر (إنجليزي، عربي) جنب بعض علشان النسختين مايفترقوش. H = سطر عنوان (وظيفة/شهادة)، B = نقطة.
def H(en, ar): return ("h", en, ar)
def B(en, ar): return ("b", en, ar)
SUM, EXP, EDU, SKL, LNG, CRT = ("Summary", "الملخص"), ("Experience", "الخبرات"), ("Education", "التعليم"), ("Skills", "المهارات"), ("Languages", "اللغات"), ("Certifications", "الشهادات")
PRJ, ACT, TRN = ("Projects", "المشاريع"), ("Activities", "الأنشطة"), ("Internships", "التدريب")
XSUM, KEY = ("Executive Summary", "الملخص التنفيذي"), ("Key Achievements", "أهم الإنجازات")
NOW = ("Present", "حتى الآن")
def cv(name, job, secs, tips, used=(), missing=()): return dict(status="ok", name=name, job=job, secs=secs, tips=tips, used=list(used), missing=list(missing))
def ask(qs, note="", missing=()): return dict(status="need_more_info", questions=qs, note=note, missing=list(missing))

W = {}
W["TEST-01"] = cv(("Ahmed Samy", "أحمد سامي"), ("Data Analyst Intern", "متدرب تحليل بيانات"), [
 (EDU, [H("Bachelor of Commerce, Information Systems | Cairo University | Expected 2027", "بكالوريوس تجارة، نظم معلومات | جامعة القاهرة | متوقع 2027"), B("Grade: Very Good", "التقدير: جيد جداً")]),
 (PRJ, [H("Sales Dashboard | Graduation Project", "لوحة متابعة مبيعات | مشروع التخرج"), B("Built a sales dashboard in Excel", "تصميم لوحة متابعة للمبيعات باستخدام Excel")]),
 (SKL, [B("Excel", "Excel"), B("Power BI (basic)", "Power BI (مستوى أساسي)"), B("SQL (beginner)", "SQL (مستوى مبتدئ)")])],
 ["ابعتلنا الداشبورد بيوضّح إيه بالظبط (مبيعات كام شهر؟ أنهي أرقام؟) ونزوّدها في التعديل المجاني.", "حط الداشبورد على لينك تقدر تبعته مع التقديم."])
W["TEST-02"] = cv(("Menna Allah Tarek", "منة الله طارق"), ("Marketing Intern", "متدربة تسويق"), [
 (EDU, [H("Bachelor of Mass Communication, Public Relations | Ain Shams University | Expected 2027", "بكالوريوس إعلام، علاقات عامة | جامعة عين شمس | متوقع 2027")]),
 (ACT, [H("Social Media Lead | Student Club", "مسؤولة التواصل الاجتماعي | أسرة طلابية"), B("Managed the club's social media", "إدارة التواصل الاجتماعي للأسرة"), H("Career Day", "يوم التوظيف"), B("Organized a career day", "تنظيم يوم توظيف")]),
 (SKL, [B("Canva", "Canva"), B("Content writing", "كتابة المحتوى")])],
 ["قوليلنا الصفحة كانت على أنهي منصة، ويوم التوظيف حضره كام شركة أو طالب لو عندك رقم مؤكد.", "جمّعي 3 تصميمات أو بوستات من شغلك في ملف واحد تبعتيه مع التقديم."])
W["TEST-03"] = cv(("Youssef Mahmoud", "يوسف محمود"), ("Software Engineering Intern", "متدرب هندسة برمجيات"), [
 (EDU, [H("Bachelor of Engineering, Computer Engineering | Mansoura University | Expected 2027", "بكالوريوس هندسة، حاسبات | جامعة المنصورة | متوقع 2027"), B("Grade: Excellent", "التقدير: امتياز")]),
 (PRJ, [H("To-Do Application | Flutter", "تطبيق قائمة مهام | Flutter"), B("Developed a to-do application using Flutter", "تطوير تطبيق لإدارة المهام باستخدام Flutter"), H("College Library Website", "موقع مكتبة الكلية"), B("Built a website for the college library", "إنشاء موقع إلكتروني لمكتبة الكلية")]),
 (SKL, [B("Flutter", "Flutter")])],
 ["الإعلان طالب Firebase وGit وREST APIs. لو استخدمت أي واحدة منهم فعلاً قولّنا ونضيفها، ولو لأ مانقدرش نكتبها.", "ارفع كود التطبيق على لينك تقدر تبعته، ده أقوى دليل للتدريب."], ["Flutter"], ["Firebase", "Git", "REST APIs", "teamwork"])
W["TEST-04"] = ask(["عملتي أي مشروع أو بحث في الكلية ليه علاقة بالمحاسبة؟ كان عن إيه؟", "اتدربتي أو اشتغلتي أو اتطوعتي في أي حاجة، حتى لو أسبوعين؟", "بتستخدمي أي برامج (Excel أو برنامج حسابات)؟ ومستواكي فيها إيه؟"])
W["TEST-05"] = cv(("Omar Hassan", "عمر حسن"), ("Customer Service (Part-time)", "خدمة عملاء (دوام جزئي)"), [
 (EDU, [H("Bachelor of Arts, English | Assiut University | Expected 2028", "بكالوريوس آداب، لغة إنجليزية | جامعة أسيوط | متوقع 2028")]),
 (EXP, [H("Cashier | Family Supermarket | 2025 – Present", "كاشير | سوبر ماركت عائلي | 2025 – حتى الآن"), B("Serve customers directly at the checkout", "خدمة العملاء مباشرة عند الكاشير"), B("Operate the cash register", "تشغيل الكاشير"), B("Close the cash drawer at the end of the day", "إقفال الخزنة في نهاية اليوم")]),
 (SKL, [B("Dealing with customers", "التعامل مع العملاء"), B("Cash register operation and end-of-day closing", "تشغيل الكاشير وإقفال نهاية اليوم")])],
 ["قولّنا مستواك في الإنجليزي كلام وكتابة، دي أهم نقطة في خدمة العملاء.", "لو بتشتغل عدد ساعات ثابت جنب الكلية اكتبهولنا، بيبيّن إنك بتعرف توفّق بين الاتنين."])
W["TEST-06"] = cv(("Nour El-Hoda", "نور الهدى"), ("Graphic Design Intern", "متدربة تصميم جرافيك"), [
 (EDU, [H("Bachelor of Applied Arts, Advertising | Helwan University | Expected 2027", "بكالوريوس فنون تطبيقية، إعلان | جامعة حلوان | متوقع 2027")]),
 (PRJ, [H("Freelance Logo Design", "تصميم شعارات | عمل حر"), B("Designed logos for 5 small brands", "تصميم شعارات لعدد 5 علامات تجارية صغيرة")]),
 (SKL, [B("Adobe Illustrator", "Adobe Illustrator"), B("Adobe Photoshop", "Adobe Photoshop")])],
 ["طلبتي ألوان وصورة: عملناه من غيرهم عن قصد، علشان برامج فرز السير (ATS) ممكن ماتقراش الملف صح، وإحنا مابنحطش صور شخصية.", "الألوان والشغل مكانهم البورتفوليو: حطي الـ 5 لوجوهات في ملف واحد وابعتيه مع الـ CV."])
W["TEST-07"] = cv(("Mohamed Ibrahim", "محمد إبراهيم"), ("Junior Accountant", "محاسب مبتدئ"), [
 (SUM, [B("Accounting graduate (2024) with two months of summer training at an accounting office and an ICDL certificate, seeking a Junior Accountant position.", "خريج محاسبة (2024) أتم تدريباً صيفياً لمدة شهرين في مكتب محاسبة وحاصل على شهادة ICDL، ويسعى إلى وظيفة محاسب مبتدئ.")]),
 (EDU, [H("Bachelor of Commerce, Accounting | Zagazig University | 2024", "بكالوريوس تجارة، محاسبة | جامعة الزقازيق | 2024"), B("Grade: Good", "التقدير: جيد")]),
 (TRN, [H("Summer Trainee | Accounting Office", "متدرب صيفي | مكتب محاسبة"), B("Completed a two-month summer training program", "إتمام تدريب صيفي لمدة شهرين")]),
 (CRT, [B("ICDL", "ICDL")])],
 ["أهم حاجة ناقصة: كنت بتعمل إيه في التدريب بالظبط (قيود، فواتير، برنامج معين)؟ ابعتها ونزوّدها في التعديل المجاني.", "قولّنا سنة التدريب علشان تتكتب جنبه."])
W["TEST-08"] = ask(["اتدربتي أو اشتغلتي أو اتطوعتي في أي مكان، حتى لو مدة قصيرة؟ كنتي بتعملي إيه؟", "كورس الـ HR كان فيه أي مشروع أو تطبيق عملي (فرز سير، مقابلات)؟", "الإعلان طالب Excel وبرامج HRIS. استخدمتي أي واحد منهم فعلاً؟"], missing=["recruitment", "onboarding", "HRIS", "Excel", "communication"])
W["TEST-09"] = cv(("Karim Ashraf", "كريم أشرف"), ("Civil Site Engineer", "مهندس مدني موقع"), [
 (SUM, [B("Civil engineering graduate (2024) with site experience as a trainee site engineer at a contracting company, covering concrete pouring and steel follow-up and daily reporting. Uses AutoCAD and Revit.", "خريج هندسة مدنية (2024) لديه خبرة في الموقع كمهندس موقع متدرب في شركة مقاولات، شملت متابعة أعمال الصب والحديد وكتابة التقارير اليومية. يستخدم AutoCAD وRevit.")]),
 (EDU, [H("Bachelor of Engineering, Civil | Ain Shams University | 2024", "بكالوريوس هندسة، مدني | جامعة عين شمس | 2024"), B("Grade: Very Good", "التقدير: جيد جداً")]),
 (EXP, [H("Trainee Site Engineer | Contracting Company | 2024 – 2025", "مهندس موقع متدرب | شركة مقاولات | 2024 – 2025"), B("Followed up concrete pouring and steel works on site", "متابعة أعمال صب الخرسانة والحديد في الموقع"), B("Wrote daily reports", "كتابة التقارير اليومية")]),
 (SKL, [B("AutoCAD", "AutoCAD"), B("Revit", "Revit")])],
 ["قولّنا نوع المشروع (سكني، كوبري، مصنع) وحجمه لو تعرفه، ده بيفرق جداً لمهندس الموقع.", "لو عندك كارنيه النقابة قولّنا نضيفه."])
W["TEST-10"] = cv(("Aya Gamal", "آية جمال"), ("Pharmacist", "صيدلانية"), [
 (SUM, [B("Pharmacy graduate of Cairo University (2025, Excellent), currently a trainee pharmacist dispensing prescriptions and advising customers.", "خريجة صيدلة من جامعة القاهرة (2025، امتياز)، تعمل حالياً صيدلانية تحت التدريب في صرف الوصفات الطبية وتقديم النصح للعملاء.")]),
 (EDU, [H("Bachelor of Pharmacy | Cairo University | 2025", "بكالوريوس صيدلة | جامعة القاهرة | 2025"), B("Grade: Excellent", "التقدير: امتياز")]),
 (EXP, [H("Trainee Pharmacist | Pharmacy | 2025 – Present", "صيدلانية تحت التدريب | صيدلية | 2025 – حتى الآن"), B("Dispense prescriptions", "صرف الوصفات الطبية"), B("Advise customers", "تقديم النصح للعملاء")]),
 (SKL, [B("Prescription dispensing", "صرف الوصفات الطبية"), B("Customer advice", "نصح العملاء")])],
 ["لو معاكي ترخيص مزاولة المهنة أو كارنيه النقابة قوليلنا، ده أول حاجة الصيدلية بتسأل عليها.", "قوليلنا لو بتستخدمي برنامج معين للصيدلية أو المخزون."])
W["TEST-11"] = ask(["اشتغلت أو اتدربت أو اتطوعت في أي حاجة، حتى لو مالهاش علاقة بالمبيعات؟ كنت بتعمل إيه؟", "عملت أي نشاط فيه إقناع أو تعامل مع ناس (أسرة طلابية، فعالية، مشروع)؟", "بتستخدم أي برامج، ومستواك في الإنجليزي إيه؟"],
 "مش هينفع نكتب خبرة سنة في المبيعات وهي ماحصلتش. دي بتتكشف في أول إنترفيو وبتضيّع الفرصة. بس نقدر نبيّن التحويل من القانون للمبيعات بحاجات حقيقية عملتها.")
W["TEST-12"] = cv(("Rahma Saeed", "رحمة سعيد"), ("Teacher of English", "معلمة لغة إنجليزية"), [
 (SUM, [B("English teacher with a degree in Education (English), teaching preparatory-stage students at a tutoring center since 2024, with a high student pass rate.", "معلمة لغة إنجليزية حاصلة على ليسانس تربية (إنجليزي)، تدرّس لطلاب المرحلة الإعدادية في مركز دروس منذ 2024، ونسبة نجاح طلابها عالية.")]),
 (EDU, [H("Bachelor of Education (Licence), English | Minia University | 2024", "ليسانس تربية، إنجليزي | جامعة المنيا | 2024")]),
 (EXP, [H("English Teacher | Tutoring Center | 2024 – Present", "معلمة لغة إنجليزية | مركز دروس | 2024 – حتى الآن"), B("Teach English to preparatory-stage students", "تدريس اللغة الإنجليزية لطلاب المرحلة الإعدادية"), B("Achieved a high student pass rate", "تحقيق نسبة نجاح عالية بين الطلاب")]),
 (SKL, [B("Teaching English to the preparatory stage", "تدريس اللغة الإنجليزية للمرحلة الإعدادية")])],
 ["لو تعرفي نسبة النجاح بالظبط وعدد الطلبة، ابعتيهم ونكتب الرقم. من غير رقم مؤكد مابنكتبش نسبة.", "قوليلنا لو معاكي أي شهادة في الإنجليزي أو طرق التدريس."])
W["TEST-13"] = cv(("Abdelrahman Nasser", "عبدالرحمن ناصر"), ("Junior Software Developer", "مطور برمجيات مبتدئ"), [
 (SUM, [B("Computer science graduate (2024) and freelance developer who has delivered 3 WordPress websites for clients. Seeking a Junior Software Developer position in Saudi Arabia.", "خريج علوم حاسب (2024) ومطور مستقل أنجز 3 مواقع ووردبريس لعملاء. يسعى إلى وظيفة مطور برمجيات مبتدئ في السعودية.")]),
 (EDU, [H("Bachelor of Computing, Computer Science | Helwan University | 2024", "بكالوريوس حاسبات، علوم حاسب | جامعة حلوان | 2024")]),
 (EXP, [H("Freelance Developer | Self-employed | 2024 – Present", "مطور مستقل | أعمال حرة | 2024 – حتى الآن"), B("Built 3 WordPress websites for clients", "إنشاء 3 مواقع ووردبريس لعملاء")]),
 (SKL, [B("WordPress", "ووردبريس")]),
 (LNG, [B("Arabic", "العربية"), B("English: Good", "الإنجليزية: جيد")])],
 ["ابعتلنا لينكات الـ 3 مواقع، وأي لغات برمجة بتستخدمها فعلاً. الوظيفة برمجة والـ CV دلوقتي فيه ووردبريس بس.", "لو حابب نكتب الجنسية ومكان الإقامة قولّنا، شركات كتير في الخليج بتسأل عليهم."])
W["TEST-14"] = cv(("Tamer Wagih", "تامر وجيه"), ("Senior Accountant", "محاسب أول"), [
 (SUM, [B("Accountant working in the field since 2017, currently a Senior Accountant at a factory. Reduced the monthly closing time from 10 days to 5. Uses Oracle and advanced Excel.", "محاسب يعمل في المجال منذ 2017، ويشغل حالياً وظيفة محاسب أول في مصنع. خفّض وقت الإقفال الشهري من 10 أيام إلى 5. يستخدم Oracle وExcel بمستوى متقدم.")]),
 (EXP, [H("Senior Accountant | Factory | 2021 – Present", "محاسب أول | مصنع | 2021 – حتى الآن"), B("Reduced the monthly closing time from 10 days to 5", "تخفيض وقت الإقفال الشهري من 10 أيام إلى 5"), B("Carry out the monthly closing", "تنفيذ الإقفال الشهري"), H("Accountant | Distribution Company | 2017 – 2021", "محاسب | شركة توزيع | 2017 – 2021"), B("Recorded daily journal entries", "تسجيل القيود اليومية"), B("Prepared bank reconciliations", "إعداد التسويات البنكية")]),
 (EDU, [H("Bachelor of Commerce, Accounting | Cairo University | 2016", "بكالوريوس تجارة، محاسبة | جامعة القاهرة | 2016")]),
 (SKL, [B("Oracle", "Oracle"), B("Excel (advanced)", "Excel (متقدم)"), B("Monthly closing", "الإقفال الشهري"), B("Bank reconciliations", "التسويات البنكية"), B("Journal entries", "القيود اليومية")])],
 ["رقم الإقفال من 10 لـ 5 هو أقوى سطر عندك. جهّز في الإنترفيو إزاي عملتها خطوة خطوة.", "لو بتشرف على حد أو بتتعامل مع المراجع الخارجي أو الضرايب قولّنا نضيفها."])
W["TEST-15"] = cv(("Dina Refaat", "دينا رفعت"), ("Marketing Manager", "مديرة تسويق"), [
 (SUM, [B("Marketing specialist working in the field since 2016, across an agency and a clothing brand. Currently manages the marketing budget, advertising and a team of 3, seeking a Marketing Manager position.", "أخصائية تسويق تعمل في المجال منذ 2016 بين وكالة وعلامة ملابس. تدير حالياً ميزانية التسويق والإعلانات وفريقاً من 3 أفراد، وتسعى إلى وظيفة مديرة تسويق.")]),
 (EXP, [H("Senior Marketing Specialist | Clothing Brand | 2020 – Present", "أخصائية تسويق أولى | علامة ملابس | 2020 – حتى الآن"), B("Manage the marketing budget", "إدارة ميزانية التسويق"), B("Manage advertising", "إدارة الإعلانات"), B("Lead a team of 3", "قيادة فريق من 3 أفراد"), H("Digital Marketing Specialist | Agency | 2016 – 2020", "أخصائية تسويق رقمي | وكالة | 2016 – 2020"), B("Ran Facebook and Google campaigns", "تنفيذ حملات على فيسبوك وجوجل")]),
 (EDU, [H("Bachelor of Commerce, Business Administration | AUC | 2015", "بكالوريوس تجارة، إدارة أعمال | AUC | 2015")]),
 (SKL, [B("Budget ownership", "إدارة الميزانية"), B("Team leadership", "قيادة الفريق"), B("Facebook and Google campaigns", "حملات فيسبوك وجوجل")])],
 ["الإعلان طالب GA4 وperformance marketing وbrand strategy. لو اشتغلتي عليهم فعلاً قوليلنا فين ونضيفهم.", "رقم واحد مؤكد (حجم الميزانية أو نتيجة حملة) هيفرق جداً في وظيفة مدير."], ["budget ownership", "team leadership"], ["performance marketing", "GA4", "brand strategy"])
W["TEST-16"] = cv(("Hossam El-Din", "حسام الدين"), ("IT Support Team Lead", "قائد فريق الدعم الفني"), [
 (SUM, [B("IT support technician at the same company since 2013, solving technical problems for 200 employees and responsible for the network. CCNA certified, seeking an IT Support Team Lead position.", "فني دعم في الشركة نفسها منذ 2013، يحل المشكلات التقنية لعدد 200 موظف ومسؤول عن الشبكة. حاصل على شهادة CCNA، ويسعى إلى وظيفة قائد فريق الدعم الفني.")]),
 (EXP, [H("Support Technician | Company | 2013 – Present", "فني دعم | شركة | 2013 – حتى الآن"), B("Solve technical problems for 200 employees", "حل المشكلات التقنية لعدد 200 موظف"), B("Responsible for the company network", "تولي مسؤولية شبكة الشركة")]),
 (EDU, [H("Technical Diploma | Technical Institute | 2012", "دبلوم فني | معهد | 2012")]),
 (CRT, [B("CCNA", "CCNA")]),
 (SKL, [B("Technical support", "الدعم الفني"), B("Network responsibility", "مسؤولية الشبكات")])],
 ["الوظيفة قيادة فريق ومافيش في بياناتك قيادة. لو درّبت زمايل أو وزّعت شغل عليهم قولّنا، دي أهم نقطة ناقصة.", "قولّنا الأنظمة والأجهزة اللي بتشتغل عليها بالاسم."])
W["TEST-17"] = cv(("Esraa Mounir", "إسراء منير"), ("Data Analyst", "محللة بيانات"), [
 (SUM, [B("Google Data Analytics certificate holder moving into data analysis from customer service, where she prepared daily reports in Excel from 2018 to 2023. Completed a sales data analysis project using open data from Kaggle.", "حاصلة على شهادة Google Data Analytics وتنتقل إلى تحليل البيانات من خدمة العملاء، حيث أعدّت تقارير يومية على Excel من 2018 إلى 2023. أنجزت مشروع تحليل بيانات مبيعات مفتوحة من Kaggle.")]),
 (PRJ, [H("Sales Data Analysis | Kaggle", "تحليل بيانات مبيعات | Kaggle"), B("Analyzed an open sales dataset from Kaggle", "تحليل بيانات مبيعات مفتوحة من Kaggle")]),
 (EXP, [H("Customer Service Representative | Call Center | 2018 – 2023", "موظفة خدمة عملاء | مركز اتصال | 2018 – 2023"), B("Prepared daily reports in Excel", "إعداد تقارير يومية على Excel"), B("Responded to customers", "الرد على العملاء")]),
 (CRT, [B("Google Data Analytics Certificate", "شهادة Google Data Analytics")]),
 (EDU, [H("Bachelor of Arts, Geography | Cairo University | 2017", "بكالوريوس آداب، جغرافيا | جامعة القاهرة | 2017")]),
 (SKL, [B("Excel", "Excel"), B("Data analysis", "تحليل البيانات"), B("Daily reporting", "إعداد التقارير اليومية")])],
 ["من 2023 لدلوقتي مافيش حاجة مكتوبة. قوليلنا كنتي بتعملي إيه (الشهادة والمشروع لو في الفترة دي نكتب تاريخهم).", "الأدوات اللي استخدمتيها في مشروع Kaggle (SQL أو Python أو Tableau) أهم حاجة تضيفيها لو حقيقية."])
W["TEST-18"] = cv(("Walid Shoukry", "وليد شكري"), ("Procurement Officer", "مسؤول مشتريات"), [
 (SUM, [B("Procurement officer at a contracting company in Dubai since 2016, negotiating with suppliers and achieving cost savings. Resident in the UAE.", "مسؤول مشتريات في شركة مقاولات في دبي منذ 2016، يتفاوض مع الموردين ويحقق توفيراً في التكاليف. مقيم في الإمارات.")]),
 (EXP, [H("Procurement Officer | Contracting Company, Dubai | 2016 – Present", "مسؤول مشتريات | شركة مقاولات، دبي | 2016 – حتى الآن"), B("Negotiate with suppliers", "التفاوض مع الموردين"), B("Achieve cost savings", "تحقيق توفير في التكاليف")]),
 (EDU, [H("Bachelor of Commerce | Ain Shams University | 2012", "بكالوريوس تجارة | جامعة عين شمس | 2012")]),
 (SKL, [B("Supplier negotiation", "التفاوض مع الموردين"), B("Cost saving", "توفير التكاليف")])],
 ["لو عندك رقم مؤكد للتوفير (نسبة أو مبلغ) ابعته ونحطه. من غير تأكيد مابنكتبش رقم.", "قولّنا بتشتري إيه (مواد بناء، معدات) وعلى أنهي نظام. ولو حابب نكتب الجنسية ونوع الإقامة قولّنا."])
W["TEST-19"] = cv(("Eng. Sherif Ezzat", "م. شريف عزت"), ("Operations Director", "مدير إدارة العمليات"), [
 (XSUM, [B("Operations Manager responsible for 4 factories at a group since 2020.", "مدير عمليات مسؤول عن 4 مصانع في مجموعة منذ 2020."), B("Previously managed a food factory with 350 workers and 3 production lines (2014 – 2020).", "أدار سابقاً مصنع أغذية يضم 350 عاملاً و3 خطوط إنتاج (2014 – 2020)."), B("Mechanical engineer with an MBA (2012), seeking an Operations Director position.", "مهندس ميكانيكا حاصل على MBA (2012)، ويسعى إلى وظيفة مدير إدارة العمليات.")]),
 (KEY, [B("Reduced waste by 18% at the group", "تخفيض الهالك بنسبة 18% في المجموعة"), B("Implemented ISO 22000 at the group", "تطبيق ISO 22000 في المجموعة")]),
 (EXP, [H("Operations Manager | Group | 2020 – Present", "مدير عمليات | مجموعة | 2020 – حتى الآن"), B("Manage operations across 4 factories", "إدارة العمليات في 4 مصانع"), B("Implemented ISO 22000 and reduced waste by 18%", "تطبيق ISO 22000 وتخفيض الهالك بنسبة 18%"), H("Factory Manager | Food Factory | 2014 – 2020", "مدير مصنع | مصنع أغذية | 2014 – 2020"), B("Managed 350 workers and 3 production lines", "إدارة 350 عاملاً و3 خطوط إنتاج")]),
 (EDU, [H("MBA | 2012", "MBA | 2012"), H("Bachelor of Engineering, Mechanical | Alexandria University | 2004", "بكالوريوس هندسة، ميكانيكا | جامعة الإسكندرية | 2004")])],
 ["من 2004 لـ 2014 مافيش خبرات مكتوبة، ودي 10 سنين هيتسأل عليها. ابعتلنا الوظايف دي.", "قولّنا الـ MBA من أنهي جامعة، والهالك قلّ 18% في قد إيه وقت."])
W["TEST-20"] = cv(("Dr. Hala Nabil", "د. هالة نبيل"), ("Head of HR", "رئيسة الموارد البشرية"), [
 (XSUM, [B("HR Director at a telecommunications company in Qatar since 2021.", "مديرة إدارة الموارد البشرية في شركة اتصالات في قطر منذ 2021."), B("Previously HR Manager at a bank in Kuwait (2015 – 2021) with a team of 12.", "عملت سابقاً مديرة موارد بشرية في بنك في الكويت (2015 – 2021) مع فريق من 12 فرداً."), B("Holds a PhD in Human Resources Management and is seeking a Head of HR position.", "حاصلة على دكتوراه في إدارة الموارد البشرية، وتسعى إلى وظيفة رئيسة الموارد البشرية.")]),
 (KEY, [B("Restructured salaries at the telecommunications company in Qatar", "إعادة هيكلة الرواتب في شركة الاتصالات في قطر"), B("Handled the nationalization policy at the same company", "تولي سياسة التوطين في الشركة نفسها")]),
 (EXP, [H("HR Director | Telecommunications Company, Qatar | 2021 – Present", "مديرة إدارة الموارد البشرية | شركة اتصالات، قطر | 2021 – حتى الآن"), B("Responsible for salary restructuring and the nationalization policy", "تولي مسؤولية هيكلة الرواتب وسياسة التوطين"), H("HR Manager | Bank, Kuwait | 2015 – 2021", "مديرة موارد بشرية | بنك، الكويت | 2015 – 2021"), B("Managed a team of 12", "إدارة فريق من 12 فرداً")]),
 (EDU, [H("PhD, Human Resources Management | Cairo University | 2015", "دكتوراه، إدارة موارد بشرية | جامعة القاهرة | 2015")]),
 (LNG, [B("Arabic", "العربية"), B("English: Excellent", "الإنجليزية: ممتاز")])],
 ["هيكلة الرواتب أثّرت على كام موظف؟ وسياسة التوطين وصلت لنسبة كام؟ رقم واحد مؤكد يرفع الـ CV جداً.", "لو فيه خبرات قبل 2015 ابعتيها. ولو حابة نكتب الجنسية ومكان الإقامة قوليلنا."])

# جولة تانية للي رجعوا بأسئلة: ردود عميل مصطنعة (اتكتبت للتجربة) ← CV
ANS = {
 "TEST-04": "1) عملت مشروع في الكلية عن تحليل القوائم المالية لشركة افتراضية مع 3 زمايل. 2) لأ مااتدربتش لسه. 3) Excel كويس.",
 "TEST-08": "1) اتدربت شهر في صيف 2024 في قسم الموارد البشرية في شركة صغيرة، كنت بفرز السير الذاتية وبرتب مواعيد المقابلات. 2) لأ الكورس كان نظري. 3) Excel آه، HRIS لأ.",
 "TEST-11": "1) اشتغلت صيف 2024 في مكتب محامي، بستقبل العملاء وبرد على التليفون. 2) كنت في أسرة طلابية وبقنع الطلبة يشتركوا في الفعاليات. 3) Word، والإنجليزي متوسط.",
}
W2 = {}
W2["TEST-04"] = cv(("Salma Adel", "سلمى عادل"), ("Accounting Intern", "متدربة محاسبة"), [
 (EDU, [H("Bachelor of Commerce, Accounting | Alexandria University | Expected 2027", "بكالوريوس تجارة، محاسبة | جامعة الإسكندرية | متوقع 2027")]),
 (PRJ, [H("Financial Statement Analysis | College Project", "تحليل القوائم المالية | مشروع في الكلية"), B("Analyzed the financial statements of a hypothetical company with 3 colleagues", "تحليل القوائم المالية لشركة افتراضية مع 3 زملاء")]),
 (SKL, [B("Excel (good)", "Excel (جيد)"), B("Financial statement analysis", "تحليل القوائم المالية")])],
 ["قوليلنا كان دورك إيه بالظبط في المشروع.", "أول تدريب تاخديه، حتى لو أسبوعين، ابعتيه ونحدّث الـ CV."])
W2["TEST-08"] = cv(("Hagar Mostafa", "هاجر مصطفى"), ("HR Coordinator", "منسقة موارد بشرية"), [
 (SUM, [B("Psychology graduate (2025) with an online HR Diploma course and one month of training in an HR department, screening CVs and scheduling interviews. Seeking an HR Coordinator position.", "خريجة علم نفس (2025) أتمت كورس HR Diploma عبر الإنترنت وتدريباً لمدة شهر في قسم الموارد البشرية شمل فرز السير الذاتية وترتيب مواعيد المقابلات. تسعى إلى وظيفة منسقة موارد بشرية.")]),
 (EDU, [H("Bachelor of Arts, Psychology | Tanta University | 2025", "بكالوريوس آداب، علم نفس | جامعة طنطا | 2025")]),
 (TRN, [H("HR Trainee | Small Company | Summer 2024 (one month)", "متدربة موارد بشرية | شركة صغيرة | صيف 2024 (شهر)"), B("Screened CVs for recruitment", "فرز السير الذاتية للتوظيف"), B("Scheduled interviews", "ترتيب مواعيد المقابلات")]),
 (CRT, [B("HR Diploma (online course)", "HR Diploma (كورس عبر الإنترنت)")]),
 (SKL, [B("CV screening", "فرز السير الذاتية"), B("Interview scheduling", "ترتيب المقابلات"), B("Excel", "Excel")])],
 ["الإعلان طالب HRIS وonboarding ومش عندك، فمااتكتبوش. فيه شرح مجاني لأنظمة HRIS تقدري تبدئي بيه.", "قوليلنا رتبتي كام مقابلة تقريباً لو فاكرة رقم مؤكد."], ["recruitment", "Excel"], ["onboarding", "HRIS", "communication"])
W2["TEST-11"] = cv(("Ziad Fouad", "زياد فؤاد"), ("Sales Representative", "مندوب مبيعات"), [
 (SUM, [B("Law graduate (2025) moving into sales, with experience receiving clients and answering calls at a law office and persuading students to join student club events. Seeking a Sales Representative position.", "خريج حقوق (2025) ينتقل إلى مجال المبيعات، ولديه خبرة في استقبال العملاء والرد على المكالمات في مكتب محاماة وإقناع الطلاب بالمشاركة في فعاليات أسرة طلابية. يسعى إلى وظيفة مندوب مبيعات.")]),
 (EDU, [H("Bachelor of Law | Benha University | 2025", "بكالوريوس حقوق | جامعة بنها | 2025")]),
 (EXP, [H("Law Office | Summer 2024", "مكتب محاماة | صيف 2024"), B("Received clients", "استقبال العملاء"), B("Answered phone calls", "الرد على المكالمات الهاتفية")]),
 (ACT, [H("Member | Student Club", "عضو | أسرة طلابية"), B("Persuaded students to join events", "إقناع الطلاب بالمشاركة في الفعاليات")]),
 (SKL, [B("Dealing with clients", "التعامل مع العملاء"), B("Persuasion", "الإقناع"), B("Word", "Word")]),
 (LNG, [B("English: Intermediate", "الإنجليزية: متوسط")])],
 ["خبرة المبيعات مااتكتبتش لأنها ماحصلتش، والبديل الحقيقي (الإقناع والتعامل مع العملاء) ظاهر.", "لو تفتكر اشترك كام طالب بسببك، رقم مؤكد واحد يبقى أقوى سطر عندك."])
