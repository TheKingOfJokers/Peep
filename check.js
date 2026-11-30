
    // Set the theme before first paint so there is no flash
    (() => {
      let saved = null;
      try {
        saved = JSON.parse(localStorage.getItem("agent-theme-v2"));
      } catch {}
      document.documentElement.dataset.theme = saved || "light";
      let lang = "en";
      let codeFont = "app";
      try {
        lang = localStorage.getItem("agent-lang") === "ar" ? "ar" : "en";
        codeFont = localStorage.getItem("agent-code-font") === "mono" ? "mono" : "app";
      } catch {}
      document.documentElement.lang = lang;
      document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
      document.documentElement.dataset.codeFont = codeFont;
    })();
  
;

    /* ---------- Language: English, or Arabic laid out right to left ----------
       The page is written in English. In Arabic, text is swapped as it appears on
       screen. What people and bots write (messages, code, output, names) is never
       touched. */
    const LANG = document.documentElement.lang === "ar" ? "ar" : "en";
    const AR = {
      // sidebar, top bar, composer
      "Bots and chats": "البوتات والمحادثات", "Close sidebar": "إغلاق الشريط الجانبي", "Open sidebar": "فتح الشريط الجانبي",
      "New bot": "بوت جديد", "New Bot": "بوت جديد", "Chats": "المحادثات", "New chat": "محادثة جديدة", "New chat (Ctrl+K)": "محادثة جديدة (Ctrl+K)",
      "Settings": "الإعدادات", "Sounds": "الأصوات", "Sounds are on": "الأصوات مفعّلة", "Sounds are off": "الأصوات متوقفة",
      "Switch theme": "تبديل المظهر", "Light / dark": "فاتح / داكن", "Create your first Bot": "أنشئ أول بوت لك", "Edit bot": "تعديل البوت",
      "General helper": "مساعد عام", "Deleted bot": "بوت محذوف", "No chats yet": "لا توجد محادثات بعد", "Pinned": "المثبّتة", "Today": "اليوم",
      "Yesterday": "أمس", "Earlier": "أقدم", "Untitled task": "محادثة بلا عنوان", "Task options": "خيارات المحادثة", "Pin": "تثبيت", "Unpin": "إلغاء التثبيت",
      "Rename": "إعادة تسمية", "Export (.md)": "تصدير (.md)", "Delete": "حذف", "Task deleted": "حُذفت المحادثة", "Undo": "تراجع",
      "Latest": "الأحدث", "No model connected": "لا يوجد نموذج متصل", "Add one so your bots can answer.": "أضف نموذجًا لتتمكن بوتاتك من الرد.",
      "Connect a model": "ربط نموذج", "Choose model": "اختر النموذج", "Choose which model it uses.": "اختر النموذج الذي يستخدمه.",
      "Drop to attach": "أفلت للإرفاق", "Message": "رسالة", "Message…": "اكتب رسالة…", "Message the team…": "راسل الفريق…",
      "Actions": "إجراءات", "Upload or add files": "رفع أو إضافة ملفات", "Take a screenshot": "التقاط لقطة شاشة", "Folder": "المجلد",
      "Project": "المشروع", "Web search": "البحث في الويب", "Project folder": "مجلد المشروع", "Open menu": "فتح القائمة", "Add": "إضافة",
      "Send message": "إرسال الرسالة", "Send (Enter). Shift+Enter for a new line": "إرسال (Enter). ‏Shift+Enter لسطر جديد", "Stop": "إيقاف",
      "Ask for changes": "اسأل قبل التغيير", "Approval mode": "وضع الموافقة", "Ask every step": "اسأل في كل خطوة", "Auto": "تلقائي",
      "When bots use tools": "عندما تستخدم البوتات الأدوات",
      "You approve every tool a bot uses, even reading files.": "توافق على كل أداة يستخدمها البوت، حتى قراءة الملفات.",
      "Reading is automatic. You approve file edits and commands.": "القراءة تلقائية، وتوافق أنت على تعديل الملفات وتشغيل الأوامر.",
      "Bots never ask. Every step runs on its own.": "لا تسأل البوتات أبدًا، وتُنفَّذ كل خطوة تلقائيًا.",
      "Choose": "اختيار", "Choose a project folder": "اختر مجلد المشروع", "Add files or choose a folder": "أضف ملفات أو اختر مجلدًا",
      "Choose folder…": "اختر مجلدًا…", "Choosing…": "جارٍ الاختيار…", "Choose a folder": "اختر مجلدًا",
      "Pick a bot first": "اختر بوتًا أولًا", "Connect a model before sending": "اربط نموذجًا قبل الإرسال",
      "Screenshots aren't supported in this window": "لقطات الشاشة غير مدعومة في هذه النافذة",

      // empty chat and team picker
      "Ask anything, attach files, or point me at a project folder.": "اسأل أي شيء، أو أرفق ملفات، أو وجّهني إلى مجلد مشروع.",
      "Who answers": "من يرد", "One bot": "بوت واحد", "A team": "فريق", "Bots": "البوتات", "Team": "الفريق", "Your team": "فريقك",
      "Team members": "أعضاء الفريق", "How they work": "طريقة العمل", "Customize team": "تخصيص الفريق", "Teammate": "عضو في الفريق",
      "Lead": "القائد", "Make lead": "اجعله القائد", "A team needs at least 2 bots": "يحتاج الفريق إلى بوتين على الأقل",
      "No provider yet": "لا يوجد مزوّد بعد", "No model yet": "لا يوجد نموذج بعد",
      "Lead decides": "القائد يقرر", "The lead picks who helps, and with what.": "يختار القائد من يساعد وبماذا.",
      "Everyone answers": "الجميع يجيب", "Each teammate works on it, then the lead combines. Uses more of your model quota.": "يعمل كل عضو على الطلب ثم يجمع القائد النتائج. يستهلك من حصتك أكثر.",
      "Talk it over": "تشاوروا أولًا", "Two rounds of discussion, then the lead answers. Uses more of your model quota.": "جولتان من النقاش ثم يجيب القائد. يستهلك من حصتك أكثر.",

      // bot creator
      "Bot settings": "إعدادات البوت", "Name": "الاسم", "Give it a name": "اختر له اسمًا", "Surprise me": "فاجئني",
      "A random look, and a name if you haven't typed one": "مظهر عشوائي، واسم إن لم تكتب واحدًا", "Look": "الشكل", "Personality": "الشخصية",
      "Colour": "اللون", "Shape": "الهيئة", "Eyes": "العينان", "How it talks": "أسلوب كلامه", "Job (optional)": "وظيفته (اختياري)",
      "For example: testing and quality": "مثلًا: الاختبار والجودة", "What should it do? (optional)": "ماذا تريد أن يفعل؟ (اختياري)",
      "For example: review my code and point out bugs.": "مثلًا: راجع الكود وأشر إلى الأخطاء.", "Start from a template": "ابدأ من قالب",
      "Cancel": "إلغاء", "Create bot": "إنشاء البوت", "Save changes": "حفظ التغييرات", "Click again to delete": "اضغط مرة أخرى للحذف",
      "Bot deleted. Its chats are still in the list.": "حُذف البوت، وما زالت محادثاته في القائمة.",
      "Normal": "عادي", "Cheerful": "مرح", "Straight to the point": "مباشر", "Teacher": "معلّم", "Pirate": "قرصان", "Poet": "شاعر", "Any colour": "أي لون",
      "Classic": "كلاسيكي", "Round": "مستدير", "Tall": "طويل", "Tiny": "صغير", "Far apart": "متباعدتان",
      "Code Reviewer": "مراجع الكود", "Reads your project and points out bugs and risky code": "يقرأ مشروعك ويشير إلى الأخطاء والكود الخطر",
      "Explainer": "الشارح", "Walks you through how a project works, in plain words": "يشرح لك كيف يعمل المشروع بكلمات بسيطة",
      "Bug Fixer": "مصلح الأخطاء", "Tracks down an error and fixes it with you": "يتتبع الخطأ ويصلحه معك",
      "Test Writer": "كاتب الاختبارات", "Adds tests and runs them until they pass": "يضيف الاختبارات ويشغّلها حتى تنجح",
      "Researcher": "الباحث", "Reads web pages and sums up what matters": "يقرأ صفحات الويب ويلخص المهم",
      "Writer": "الكاتب", "Drafts READMEs, notes and messages": "يكتب مسودات الملفات التعريفية والملاحظات والرسائل",

      // tool steps and output
      "Read file": "قراءة ملف", "Reading file": "جارٍ قراءة ملف", "List files": "عرض الملفات", "Listing files": "جارٍ عرض الملفات", "Listed files": "عُرضت الملفات",
      "Find files": "إيجاد ملفات", "Finding files": "جارٍ إيجاد الملفات", "Found files": "وُجدت الملفات", "Search files": "بحث في الملفات",
      "Searching": "جارٍ البحث", "Searched files": "تم البحث في الملفات", "Write file": "كتابة ملف", "Writing file": "جارٍ كتابة ملف", "Wrote file": "كُتب الملف",
      "Edit file": "تعديل ملف", "Editing file": "جارٍ تعديل ملف", "Edited file": "عُدّل الملف", "Run command": "تشغيل أمر", "Running command": "جارٍ تشغيل أمر",
      "Ran command": "شُغّل الأمر", "Fetch page": "جلب صفحة", "Fetching page": "جارٍ جلب صفحة", "Fetched page": "جُلبت الصفحة",
      "Searching the web": "جارٍ البحث في الويب", "Searched the web": "تم البحث في الويب", "Run code": "تشغيل كود", "Running code": "جارٍ تشغيل الكود",
      "Ran code": "شُغّل الكود", "Message a bot": "مراسلة بوت", "Messaging a bot": "جارٍ مراسلة بوت", "Messaged a bot": "تمت مراسلة بوت",
      "Update checklist": "تحديث قائمة المهام", "Updating checklist": "جارٍ تحديث القائمة", "Updated checklist": "حُدّثت القائمة",
      "Use a skill": "استخدام مهارة", "Reading a skill": "جارٍ قراءة مهارة", "Used a skill": "استُخدمت مهارة", "Save a skill": "حفظ مهارة",
      "Saving a skill": "جارٍ حفظ مهارة", "Saved a skill": "حُفظت مهارة", "Delete a skill": "حذف مهارة", "Deleting a skill": "جارٍ حذف مهارة",
      "Deleted a skill": "حُذفت مهارة", "Remember": "تذكّر", "Remembering": "جارٍ الحفظ في الذاكرة", "Remembered": "حُفظ في الذاكرة",
      "Forget a note": "نسيان ملاحظة", "Forgetting": "جارٍ النسيان", "Forgot a note": "نُسيت ملاحظة",
      "write this file": "كتابة هذا الملف", "edit this file": "تعديل هذا الملف", "run this command": "تشغيل هذا الأمر",
      "run this code in the E2B sandbox": "تشغيل هذا الكود في بيئة E2B", "send this message": "إرسال هذه الرسالة", "save this skill": "حفظ هذه المهارة",
      "delete this skill": "حذف هذه المهارة", "remember this": "تذكّر هذا", "forget this note": "نسيان هذه الملاحظة", "use this tool": "استخدام هذه الأداة",
      "Waiting for you": "بانتظارك", "Failed": "فشل", "Denied": "مرفوض", "Stopped": "متوقف", "Allow": "سماح", "Deny": "رفض",
      "Done": "تم", "Working": "يعمل", "Working…": "يعمل…", "Waiting": "ينتظر", "Skipped": "تم تخطيه", "Approval": "موافقة", "Live": "مباشر",
      "Thinking…": "يفكر…", "Copy": "نسخ", "Copied": "تم النسخ", "Copy reply": "نسخ الرد", "Retry": "إعادة المحاولة",
      "Clipboard isn't available": "الحافظة غير متاحة", "Output": "المخرجات", "Matches": "النتائج", "Page": "الصفحة", "Skill": "المهارة", "Note": "ملاحظة",
      "File": "ملف", "New file": "ملف جديد", "Show less": "عرض أقل", "none": "لا شيء", "empty": "فارغ", "no matches": "لا نتائج",
      "No files found": "لم يُعثر على ملفات", "No files found.": "لم يُعثر على ملفات.", "No matches": "لا توجد نتائج", "No matches.": "لا توجد نتائج.",
      "Empty file": "ملف فارغ", "This folder is empty.": "هذا المجلد فارغ.", "Stopped before it finished.": "توقف قبل أن ينتهي.",
      "Only the start of the result is shown here. The bot received all of it.": "تظهر هنا بداية النتيجة فقط، وقد استلمها البوت كاملة.",
      "Wrap": "التفاف الأسطر", "Taller": "تكبير", "Filter output": "تصفية المخرجات", "Succeeded": "نجح", "Not run": "لم يُنفَّذ",
      "Nothing matches.": "لا شيء مطابق.", "No output.": "لا توجد مخرجات.", "Denied by the user.": "رفضه المستخدم.",
      "Checklist": "قائمة المهام", "Plan": "الخطة", "Plans": "الخطط", "Tasks": "المهام", "Subtask": "مهمة", "Discussion": "نقاش",
      "Discussions": "النقاشات", "Team discussion": "نقاش الفريق", "Chats ": "المحادثات",
      "Something went wrong.": "حدث خطأ ما.", "Open settings": "فتح الإعدادات", "The team": "الفريق", "Completed": "اكتمل",
      "Waiting for your approval": "بانتظار موافقتك", "No response.": "لا يوجد رد.", "(empty response)": "(رد فارغ)",
      "The bot that led this team was deleted": "حُذف البوت الذي كان يقود هذا الفريق",
      "Needs your approval": "يحتاج موافقتك", "New reply": "رد جديد", "(!) Needs you · Peep Bot": "(!) بانتظارك · Peep Bot",
      "Couldn't save chat history. Is the app still running?": "تعذّر حفظ المحادثات. هل التطبيق ما زال يعمل؟",
      "Can't reach the app. Is start.bat still running?": "تعذّر الوصول إلى التطبيق. هل start.bat ما زال يعمل؟",
      "Couldn't send your answer to the app server": "تعذّر إرسال إجابتك إلى خادم التطبيق",

      // settings
      "Settings pages": "صفحات الإعدادات", "Providers": "المزوّدون", "Tools": "الأدوات", "Data": "البيانات", "Appearance": "المظهر",
      "Close settings": "إغلاق الإعدادات", "The services your bots get their models from.": "الخدمات التي تحصل منها بوتاتك على نماذجها.",
      "Each bot has its own model, abilities, skills and memory.": "لكل بوت نموذجه وقدراته ومهاراته وذاكرته.",
      "Who works together, and how.": "من يعمل معًا، وكيف.", "What your bots may do, and when they ask you first.": "ما يُسمح لبوتاتك بفعله، ومتى تسألك أولًا.",
      "Everything the app has saved on this computer.": "كل ما حفظه التطبيق على هذا الجهاز.", "Language and the font used for code.": "اللغة وخط الكود.",
      "Language": "اللغة", "The app's own text. Your bots still answer in the language you write in.": "نصوص التطبيق. تظل بوتاتك ترد باللغة التي تكتب بها.",
      "Code font": "خط الكود", "Used for code, files and command output. Monospace keeps columns lined up.": "يُستخدم للكود والملفات ومخرجات الأوامر. الخط ثابت العرض يحافظ على محاذاة الأعمدة.",
      "App font (Inter)": "خط التطبيق (Inter)", "Monospace (DM Mono)": "ثابت العرض (DM Mono)",
      "Wait for the reply to finish first": "انتظر حتى ينتهي الرد أولًا",
      "Add provider": "إضافة مزوّد", "Search providers": "ابحث عن مزوّد", "Custom provider": "مزوّد مخصص", "Back to all providers": "العودة إلى كل المزوّدين",
      "Back": "رجوع", "Get a key": "احصل على مفتاح", "Type": "النوع", "Base URL": "رابط الخادم", "API key": "مفتاح API", "Default model": "النموذج الافتراضي",
      "Fetch models": "جلب النماذج", "Fetching…": "جارٍ الجلب…", "Save": "حفظ", "Saved": "تم الحفظ", "Required": "مطلوب", "Optional": "اختياري",
      "New here, or want to start over?": "جديد هنا، أو تريد البدء من جديد؟", "Run setup again": "أعد تشغيل الإعداد",
      "No providers yet. Add one to start chatting with your bots.": "لا يوجد مزوّدون بعد. أضف واحدًا لتبدأ المحادثة مع بوتاتك.",
      "No default model": "لا يوجد نموذج افتراضي", "Remove": "إزالة", "Remove?": "إزالة؟", "Popular": "الأكثر استخدامًا", "Loading…": "جارٍ التحميل…",
      "No provider matches. Use Custom provider to add it by its address.": "لا يوجد مزوّد مطابق. استخدم «مزوّد مخصص» لإضافته برابطه.",
      "Replace the ${…} part of the address with your own value.": "استبدل الجزء ${…} في الرابط بقيمتك.",
      "No models returned.": "لم تُرجَع أي نماذج.", "Select provider": "اختر المزوّد", "Type or fetch a model": "اكتب اسم نموذج أو اجلبه",
      "Click 'Fetch models' to load models": "اضغط «جلب النماذج» لتحميلها", "Select…": "اختر…", "No options": "لا توجد خيارات",
      "No models available": "لا توجد نماذج متاحة", "Show models": "عرض النماذج", "Loading models…": "جارٍ تحميل النماذج…", "Couldn't load models": "تعذّر تحميل النماذج",
      "Custom (OpenAI-compatible)": "مخصص (متوافق مع OpenAI)", "Ollama (local)": "Ollama (محلي)",
      "Choose the provider and model for each bot, and give it its own instructions. Leave the model empty to use the provider's default.": "اختر المزوّد والنموذج لكل بوت وأعطه تعليماته الخاصة. اترك النموذج فارغًا لاستخدام النموذج الافتراضي للمزوّد.",
      "No provider": "بلا مزوّد", "Create a bot first, then choose its model here.": "أنشئ بوتًا أولًا ثم اختر نموذجه هنا.", "Model": "النموذج",
      "Add a job, for example: testing and quality": "أضف وظيفة، مثلًا: الاختبار والجودة", "Select a provider to fetch models": "اختر مزوّدًا لجلب النماذج",
      "Use provider default": "استخدم افتراضي المزوّد", "Abilities (click to switch off for this bot)": "القدرات (اضغط لإيقافها لهذا البوت)",
      "Skills": "المهارات", "Memory": "الذاكرة", "Skill name": "اسم المهارة", "When to use it": "متى تُستخدم", "The steps to follow": "الخطوات المطلوبة",
      "Add skill": "إضافة مهارة", "Something it should remember": "شيء يجب أن يتذكره",
      "No skills yet. Add one here, or ask the bot to learn something.": "لا توجد مهارات بعد. أضف واحدة هنا أو اطلب من البوت أن يتعلم شيئًا.",
      "Nothing remembered yet.": "لا يوجد شيء في الذاكرة بعد.",
      "Create a second bot to make a team.": "أنشئ بوتًا ثانيًا لتكوين فريق.", "Team name": "اسم الفريق",
      "Who is in it, and what each one does": "من فيه، ودور كل واحد", "Instructions for the whole team (optional)": "تعليمات للفريق كله (اختياري)",
      "For example: answer in Arabic and keep it short.": "مثلًا: أجب بالعربية وباختصار.", "Chat with this team": "تحدّث مع هذا الفريق",
      "Role in this team, for example: checks for mistakes": "دوره في الفريق، مثلًا: يتحقق من الأخطاء",
      "Read files": "قراءة الملفات", "Open files in your project folder": "فتح الملفات في مجلد مشروعك", "List folders": "عرض المجلدات",
      "See which files are there": "معرفة الملفات الموجودة", "Look them up by name": "البحث عنها بالاسم", "Search text": "البحث في النص",
      "Look inside files": "البحث داخل الملفات", "Write files": "كتابة الملفات", "Create or replace a file": "إنشاء ملف أو استبداله",
      "Edit files": "تعديل الملفات", "Change part of a file": "تغيير جزء من ملف", "Run commands": "تشغيل الأوامر",
      "PowerShell, on this computer": "PowerShell على هذا الجهاز", "Read web pages": "قراءة صفحات الويب", "Open a page by its address": "فتح صفحة برابطها",
      "Search the web": "البحث في الويب", "Find pages on a topic and read their summaries": "إيجاد صفحات حول موضوع وقراءة ملخصاتها",
      "In an E2B cloud sandbox": "في بيئة E2B السحابية", "Message other bots": "مراسلة البوتات الأخرى",
      "Chat, ask for help and hand over work": "المحادثة وطلب المساعدة وتسليم العمل", "Keep a checklist": "الاحتفاظ بقائمة مهام",
      "Track the steps of a longer task": "تتبّع خطوات المهام الطويلة", "Use skills": "استخدام المهارات",
      "Read a saved skill and follow it": "قراءة مهارة محفوظة واتباعها", "Create skills": "إنشاء المهارات", "Save a method for next time": "حفظ طريقة للمرة القادمة",
      "Delete skills": "حذف المهارات", "Remove one of its own skills": "حذف إحدى مهاراته", "Keep a note for later chats": "حفظ ملاحظة للمحادثات القادمة",
      "Forget": "نسيان", "Remove a remembered note": "حذف ملاحظة محفوظة", "Your project and the web": "مشروعك والويب",
      "Working together": "العمل الجماعي", "On their own": "العمل المستقل",
      "Brave Search API key": "مفتاح Brave Search", "Get a free key": "احصل على مفتاح مجاني",
      ". It is stored in this app's data folder. Search queries are sent to Brave.": ". يُحفظ في مجلد بيانات التطبيق، وتُرسل عمليات البحث إلى Brave.",
      "Remove saved key": "حذف المفتاح المحفوظ", "Code sandbox": "بيئة تشغيل الكود", "Enable the code sandbox": "تفعيل بيئة تشغيل الكود",
      "Package": "الحزمة", "Run this once in a terminal, then restart the app.": "شغّل هذا مرة واحدة في الطرفية ثم أعد تشغيل التطبيق.",
      "E2B API key": "مفتاح E2B", ". It is stored in this app's data folder, and code that bots run here is sent to E2B.": ". يُحفظ في مجلد بيانات التطبيق، ويُرسل الكود الذي تشغّله البوتات هنا إلى E2B.",
      "On. Bots can run code on E2B's cloud machines.": "مفعّل. تستطيع البوتات تشغيل الكود على أجهزة E2B السحابية.",
      "Off. Bots can't run code.": "متوقف. لا تستطيع البوتات تشغيل الكود.", "Not included in the .exe version of Peep Bot.": "غير متضمَّن في نسخة ‎.exe من Peep Bot.",
      "E2B key saved": "حُفظ مفتاح E2B", "E2B key removed": "حُذف مفتاح E2B", "Paste a key first.": "الصق المفتاح أولًا.",
      "Lets bots look things up on the web. Add a free key to turn it on.": "تتيح للبوتات البحث في الويب. أضف مفتاحًا مجانيًا لتفعيلها.",
      "On. Bots can search the web.": "مفعّل. تستطيع البوتات البحث في الويب.", "Off. Bots can't search the web.": "متوقف. لا تستطيع البوتات البحث في الويب.",
      "Paste your key": "الصق مفتاحك", "Search key saved": "حُفظ مفتاح البحث", "Search key removed": "حُذف مفتاح البحث",
      "Start fresh": "ابدأ من جديد",
      "Erases every bot, chat, skill, memory note, connection, scheduled task, saved key and file the app has stored, then opens the welcome screen. Your project folders are not touched. This can't be undone.": "يمسح كل البوتات والمحادثات والمهارات وملاحظات الذاكرة والاتصالات والمهام المجدولة والمفاتيح والملفات التي حفظها التطبيق، ثم يفتح شاشة الترحيب. لا تُمَس مجلدات مشاريعك. لا يمكن التراجع.",
      "Erase everything…": "مسح كل شيء…", "Erase everything?": "مسح كل شيء؟", "Erase everything": "مسح كل شيء",
      "This permanently deletes every bot, chat, skill, memory note, connection, scheduled task, saved API key and stored file in this app. Your project folders are not touched.": "سيؤدي هذا إلى حذف كل البوتات والمحادثات والمهارات وملاحظات الذاكرة والاتصالات والمهام المجدولة ومفاتيح API والملفات في هذا التطبيق حذفًا نهائيًا. لا تُمَس مجلدات مشاريعك.",
      "This can't be undone.": "لا يمكن التراجع عن ذلك.",

      "Connections": "الاتصالات", "Schedules": "المهام المجدولة", "Methods any bot can follow.": "طرق يستطيع أي بوت اتباعها.",
      "Outside tools your bots can use.": "أدوات خارجية تستطيع بوتاتك استخدامها.", "Jobs your bots do on a timer.": "أعمال تنفذها بوتاتك بتوقيت محدد.",
      "Every bot can use these. Type / in the message box to ask for one by name.": "يستطيع كل بوت استخدامها. اكتب / في خانة الرسالة لطلب مهارة باسمها.",
      "Add a skill": "أضف مهارة", "Import a SKILL.md file": "استيراد ملف SKILL.md", "Open the skills folder": "فتح مجلد المهارات",
      "Only add skills you have read: bots follow what they say.": "لا تضف إلا مهارات قرأتها، فالبوتات تتبع ما فيها.",
      "Use a skill": "استخدم مهارة", "Built in": "مدمجة", "Added by you": "أضفتها أنت", "Show steps": "عرض الخطوات", "Hide steps": "إخفاء الخطوات",
      "Skill added": "أُضيفت المهارة", "That file is too large.": "الملف كبير جدًا.", "Skill not found.": "المهارة غير موجودة.",
      "Only skills you added can be deleted. Switch this one off instead.": "لا يمكن حذف إلا المهارات التي أضفتها. أوقف هذه بدلًا من ذلك.",
      "Code review": "مراجعة الكود", "when asked to review code or a change": "عند طلب مراجعة كود أو تعديل",
      "Fix a bug": "إصلاح خطأ", "when something is broken or an error appears": "عند تعطل شيء أو ظهور خطأ",
      "Write tests": "كتابة الاختبارات", "when asked to add or improve tests": "عند طلب إضافة اختبارات أو تحسينها",
      "Explain a project": "شرح مشروع", "when asked what a project or folder does": "عند السؤال عما يفعله مشروع أو مجلد",
      "Research a topic": "بحث في موضوع", "when current or outside information is needed": "عند الحاجة إلى معلومات حديثة أو خارجية",
      "Release notes": "ملاحظات الإصدار", "when preparing a release or summing up changes": "عند تحضير إصدار أو تلخيص التغييرات",
      "Translate to Arabic": "الترجمة إلى العربية", "when asked to translate text or interface wording into Arabic": "عند طلب ترجمة نص أو واجهة إلى العربية",
      "Plan a task": "تخطيط مهمة", "when a request is large or unclear": "عندما يكون الطلب كبيرًا أو غير واضح",
      "MCP servers give your bots extra tools, such as access to GitHub or a database. Bots ask before each use unless you choose Auto.": "تمنح خوادم MCP بوتاتك أدوات إضافية مثل الوصول إلى GitHub أو قاعدة بيانات. تسألك البوتات قبل كل استخدام إلا إذا اخترت «تلقائي».",
      "Add a connection": "أضف اتصالًا", "Kind of connection": "نوع الاتصال", "Program": "برنامج", "Web address": "عنوان ويب", "Paste JSON": "لصق JSON",
      "Command": "الأمر", "Environment variables": "متغيرات البيئة", "Headers": "الترويسات", "Connect": "اتصال",
      "A program connection runs software on this computer with your permissions. Only add ones you trust.": "اتصال البرنامج يشغّل برنامجًا على هذا الجهاز بصلاحياتك. لا تضف إلا ما تثق به.",
      "Tokens are stored in this app's data folder and are not shown again.": "تُحفظ الرموز السرية في مجلد بيانات التطبيق ولا تُعرض مرة أخرى.",
      "No connections yet.": "لا توجد اتصالات بعد.", "Connected": "متصل", "Connecting…": "جارٍ الاتصال…", "Off": "متوقف", "Reconnect": "إعادة الاتصال",
      "Paste the JSON first.": "الصق JSON أولًا.", "Connection not found.": "الاتصال غير موجود.", "That isn't valid JSON.": "هذا ليس JSON صالحًا.",
      'The JSON needs an "mcpServers" section.': "يحتاج JSON إلى قسم \"mcpServers\".", "Give the connection a name.": "أعط الاتصال اسمًا.",
      "A connection needs either a command or a web address.": "يحتاج الاتصال إلى أمر أو عنوان ويب.",
      "The address must start with https:// or http://.": "يجب أن يبدأ العنوان بـ https:// أو http://.",
      "A bot does a job on its own and the result appears in your chats. Tasks run only while the app is open; a missed one runs when you next open it.": "ينفذ البوت عملًا بنفسه وتظهر النتيجة في محادثاتك. تعمل المهام فقط والتطبيق مفتوح، وتُنفَّذ المهمة الفائتة عند فتحه التالي.",
      "New task": "مهمة جديدة", "Task name": "اسم المهمة", "What should the bot do?": "ماذا يفعل البوت؟", "How often": "التكرار",
      "Every day": "كل يوم", "Every week": "كل أسبوع", "Repeating": "متكررة", "Once": "مرة واحدة", "Day": "اليوم", "Time": "الوقت",
      "Minutes apart (15 or more)": "الدقائق بين كل مرة (15 على الأقل)", "Date and time": "التاريخ والوقت",
      Monday: "الاثنين", Tuesday: "الثلاثاء", Wednesday: "الأربعاء", Thursday: "الخميس", Friday: "الجمعة", Saturday: "السبت", Sunday: "الأحد",
      "What it may do": "ما يُسمح له به", "Look only": "اطلاع فقط", "Full access": "صلاحية كاملة",
      "It can read files and web pages and chat with other bots. It cannot change anything.": "يقرأ الملفات وصفحات الويب ويحادث البوتات الأخرى، ولا يغيّر شيئًا.",
      "It can change files and run commands without asking you. Use only for jobs you trust.": "يعدّل الملفات ويشغّل الأوامر دون سؤالك. استخدمه للأعمال التي تثق بها فقط.",
      "Add task": "إضافة المهمة", "Task added": "أُضيفت المهمة", "Choose a bot": "اختر بوتًا", "No scheduled tasks yet.": "لا توجد مهام مجدولة بعد.",
      "Running now": "تعمل الآن", "Next:": "التالي:", "Last:": "الأخير:", "Paused": "متوقفة مؤقتًا", "Run now": "شغّل الآن", "Open result": "فتح النتيجة", "Open": "فتح",
      "Give the task a name.": "أعط المهمة اسمًا.", "Say what the bot should do.": "اكتب ما يجب أن يفعله البوت.", "Choose a bot.": "اختر بوتًا.",
      "Choose how often it runs.": "حدد تكرار المهمة.", "Choose a date and time.": "اختر التاريخ والوقت.", "Say how many minutes apart.": "حدد عدد الدقائق.",
      "Choose a time of day.": "اختر وقتًا من اليوم.", "Choose a day.": "اختر يومًا.", "That time has already passed.": "انقضى هذا الوقت.",
      "It is already running.": "المهمة تعمل بالفعل.", "Scheduled task not found.": "المهمة غير موجودة.",

      "That is a placeholder from an example, not a key. Paste your own key.": "هذا نص مثال وليس مفتاحًا. الصق مفتاحك.",
      "That key has spaces or unusual characters in it. Paste only the key.": "في المفتاح مسافات أو رموز غير معتادة. الصق المفتاح وحده.",

      "Thinking": "التفكير", "Fast": "سريع", "Model's own": "افتراضي النموذج", "Deep": "عميق",
      "Unknown thinking speed.": "سرعة تفكير غير معروفة.",

      "Waiting for the model…": "بانتظار النموذج…",
      "Council": "المجلس", "Everyone proposes, they banter and vote, and Elder John has the last word.": "يقترح الجميع ثم يتمازحون ويصوتون، والكلمة الأخيرة للشيخ John.",
      "Everyone proposes, the team votes, and Elder John has the last word.": "يقترح الجميع ويصوت الفريق، والكلمة الأخيرة للشيخ John.",
      "Elder John": "الشيخ John", "adjusts his beard and opens the council.": "يسوّي لحيته ويفتتح المجلس.",
      "wakes from a nap and calls the council to order.": "يصحو من غفوته ويدعو المجلس إلى الانعقاد.",
      "bangs his walking stick twice. Silence.": "يضرب بعصاه مرتين. صمت.", "sips his tea and says: let us hear it.": "يرتشف شايه ويقول: هاتوا ما عندكم.",
      "has seen a thousand arguments and is ready for one more.": "شهد ألف جدال ومستعد لواحد آخر.",
      "Ideas": "الأفكار", "Banter and votes": "المزاح والتصويت", "Your vote": "صوتك", "Verdict": "الحكم",
      "Step 1: each bot pitches one idea.": "الخطوة 1: يطرح كل بوت فكرة واحدة.",
      "Step 2: they tease each other, then vote. Nobody can vote for their own idea.": "الخطوة 2: يمازح بعضهم بعضًا ثم يصوتون. لا أحد يصوت لفكرته.",
      "Step 3: your turn. Pick the idea you like best.": "الخطوة 3: دورك. اختر الفكرة التي تعجبك.",
      "Step 4: Elder John decides. He may overrule everyone.": "الخطوة 4: يقرر الشيخ John، وله أن ينقض رأي الجميع.",
      "The meeting is over. The answer is below.": "انتهى الاجتماع. الإجابة بالأسفل.", "The ideas": "الأفكار", "The banter": "المزاح",
      "Elder John’s favourite joke": "النكتة المفضلة عند الشيخ John", "Your turn. Which idea do you like?": "دورك. أي فكرة تعجبك؟",
      "Skip my vote": "تخطي صوتي", "You": "أنت", "Council record": "سجل المجلس", "Appeal this ruling": "استئناف الحكم",
      "I object to your ruling because": "أعترض على حكمك لأن", "Show it all faster": "اعرض كل شيء أسرع", "Your vote is needed": "صوتك مطلوب",
      "Everyone agrees, even Elder John": "الجميع متفق، حتى الشيخ John", "Elder John agrees with the vote": "الشيخ John يوافق على التصويت",
      "Council meetings": "اجتماعات المجلس", "How fast things appear": "سرعة ظهور الأحداث", "Slow": "بطيء", "Quick": "سريع جدًا",
      "You get a vote too": "لك صوت أيضًا", "Bots can vote in a new lead": "يمكن للبوتات انتخاب قائد جديد",
      "Waiting for your vote…": "بانتظار صوتك…", "Trusted, no approval": "موثوق، بلا سؤال", "Ask before each use": "اسأل قبل كل استخدام",
      "Build in Roblox Studio": "البناء في Roblox Studio", "when building or changing a Roblox game in Studio": "عند البناء أو تغيير لعبة Roblox في Studio",
      "Campaign": "الحملة", "Replies and votes": "الردود والتصويت", "The council is campaigning…": "المجلس يخوض الحملة…",
      "The council is replying and voting…": "المجلس يرد ويصوت…", "Carrying out the winning idea": "تنفيذ الفكرة الفائزة",
      "Carry out the winning idea": "تنفيذ الفكرة الفائزة", "What they looked at": "ما اطلعوا عليه", "Campaign and replies": "الحملة والردود",
      "Step 1: each bot pitches an idea. They can read your project and search the web first.": "الخطوة 1: يطرح كل بوت فكرة. يمكنهم قراءة مشروعك والبحث في الويب أولًا.",
      "Step 2: each bot makes a speech to one colleague, by name.": "الخطوة 2: يلقي كل بوت كلمة موجهة إلى زميل واحد باسمه.",
      "Step 3: they answer the speeches aimed at them, then vote. Nobody votes for their own idea.": "الخطوة 3: يردون على الكلمات الموجهة إليهم ثم يصوتون. لا أحد يصوت لفكرته.",
      "Step 4: your turn. Pick the idea you like best, or skip.": "الخطوة 4: دورك. اختر الفكرة التي تعجبك أو تخطَّ.",
      "Step 5: Elder John decides, and may overrule everyone.": "الخطوة 5: يقرر الشيخ John، وله أن ينقض رأي الجميع.",
      "Done. The answer is below.": "انتهى. الإجابة بالأسفل.", "Wins": "مرات الفوز", "Best jokes": "أفضل النكات", "Overruled": "مرات النقض",
      "Elder John’s favourite joke": "النكتة المفضلة عند الشيخ John", "calls the council to order.": "يفتتح المجلس.", "The vote": "التصويت",
      "Overruled by Elder John": "الشيخ John ينقض التصويت", "Elder John breaks the tie": "الشيخ John يحسم التعادل",
      "Unanimous, and Elder John agrees": "بالإجماع، والشيخ John يوافق", "Elder John upholds the vote": "الشيخ John يؤيد التصويت",
      "Elder John has decided": "الشيخ John قرر", "Elder John calls a vote on this": "يدعو الشيخ John للتصويت على هذا",
      "The council is hearing proposals…": "المجلس يستمع إلى المقترحات…", "The council is voting…": "المجلس يصوت…",
      "Elder John is ruling…": "الشيخ John يصدر حكمه…",

      circle: "دائرة", oval: "بيضاوي", square: "مربع", pill: "كبسولة", triangle: "مثلث", hexagon: "سداسي", cloud: "سحابة", drop: "قطرة",

      // first-run setup and "not running"
      "Set up your app": "إعداد تطبيقك", "Skip setup": "تخطي الإعداد", "Meet Peep Bot": "تعرّف على Peep Bot", "Setup takes about two minutes.": "يستغرق الإعداد نحو دقيقتين.",
      "Use your own key from Google, OpenAI, Anthropic and others, or run one locally.": "استخدم مفتاحك من Google أو OpenAI أو Anthropic وغيرها، أو شغّل نموذجًا محليًا.",
      "Bots read and change files there. You decide when they have to ask first.": "تقرأ البوتات الملفات هناك وتعدّلها، وأنت تحدد متى تسألك أولًا.",
      "Create a bot": "أنشئ بوتًا", "Give it a face, a name and a job.": "أعطه وجهًا واسمًا ووظيفة.", "Get started": "ابدأ",
      "Your bots need an AI model to think with. Pick where it comes from.": "تحتاج بوتاتك إلى نموذج ذكاء اصطناعي لتفكر به. اختر مصدره.",
      "Add another": "إضافة آخر", "Continue": "متابعة", "Check connection": "فحص الاتصال", "Type a model name": "اكتب اسم النموذج",
      "No models listed. Type the name.": "لا توجد نماذج مدرجة. اكتب الاسم.", "Paste your API key first.": "الصق مفتاح API أولًا.", "Checking…": "جارٍ الفحص…",
      "Connected, but no models were listed.": "تم الاتصال، لكن لم تُدرج أي نماذج.", "Save anyway": "حفظ على أي حال", "Save and continue": "حفظ ومتابعة",
      "Choose a model first.": "اختر نموذجًا أولًا.", "Address": "العنوان", "Paste your key here": "الصق مفتاحك هنا",
      "Saved only on this computer, in data/settings.json.": "يُحفظ على هذا الجهاز فقط في data/settings.json.",
      "Don't have Ollama? Download it": "ليس لديك Ollama؟ نزّله", "Provider": "المزوّد", "Later": "لاحقًا", "No folder chosen": "لم يُختر مجلد",
      "A folder window has opened. It may be behind your browser.": "فُتحت نافذة اختيار المجلد، وقد تكون خلف المتصفح.", "Where can your bots work?": "أين تعمل بوتاتك؟",
      "Bots can read everything in this folder, so pick one project rather than your whole Downloads or user folder.": "تستطيع البوتات قراءة كل ما في هذا المجلد، فاختر مشروعًا واحدًا لا مجلد التنزيلات أو المستخدم كله.",
      "When should they ask you first?": "متى تسألك أولًا؟", "You're all set": "أصبح كل شيء جاهزًا",
      "Connect a model whenever you're ready, from Settings.": "اربط نموذجًا من الإعدادات متى كنت جاهزًا.", "Say hello to your bots.": "رحّب ببوتاتك.",
      "Start chatting": "ابدأ المحادثة", "Create your first bot": "أنشئ أول بوت لك", "Start from one of these. You can change everything later.": "ابدأ بأحد هذه، ويمكنك تغيير كل شيء لاحقًا.",
      "First bot": "أول بوت", "Design my own": "أصمّمه بنفسي", "Google's models": "نماذج Google", "GPT models": "نماذج GPT", "Claude models": "نماذج Claude",
      "Many models, one key": "نماذج كثيرة بمفتاح واحد", "Very fast open models": "نماذج مفتوحة سريعة جدًا", "Runs on your computer, no key": "يعمل على جهازك بلا مفتاح",
      "Any OpenAI-style address": "أي عنوان متوافق مع OpenAI",
      "Peep Bot isn't running": "Peep Bot لا يعمل", "You opened index.html on its own. It needs the app running behind it.": "فتحت index.html وحده، وهو يحتاج إلى تشغيل التطبيق خلفه.",
      "This page lost contact with the app.": "فقدت هذه الصفحة الاتصال بالتطبيق.", "Unzip the folder.": "فك ضغط المجلد.",
      "Open files from the extracted agent-app folder, not from inside the zip.": "افتح الملفات من مجلد agent-app المستخرج لا من داخل الملف المضغوط.",
      "Double-click start.bat.": "انقر مرتين على start.bat.", "It needs Python, from python.org.": "يحتاج إلى Python من python.org.",
      "Keep its window open.": "أبقِ نافذته مفتوحة.", "This page connects by itself once the app is up.": "تتصل الصفحة تلقائيًا بمجرد تشغيل التطبيق.",
      "Or run this in a terminal inside the folder:": "أو شغّل هذا في طرفية داخل المجلد:", "Open the app": "افتح التطبيق",

      // messages from the app server
      "That image couldn't be read.": "تعذّرت قراءة الصورة.", "Only PNG, JPEG, GIF and WebP images are supported.": "الصور المدعومة: PNG وJPEG وGIF وWebP فقط.",
      "That image is too large.": "الصورة كبيرة جدًا.", "The provider took too long to respond.": "تأخر المزوّد كثيرًا في الرد.",
      "Base URL is required.": "رابط الخادم مطلوب.", "The provider returned an empty response.": "أرسل المزوّد ردًا فارغًا.",
      "API key is required for this provider.": "مفتاح API مطلوب لهذا المزوّد.", "Give your bot a name.": "أعط البوت اسمًا.", "Bot not found.": "البوت غير موجود.",
      "That folder doesn't exist.": "هذا المجلد غير موجود.", "That folder is protected.": "هذا المجلد محمي.",
      "That doesn't look like a search key. Copy the whole key from the search provider.": "لا يبدو هذا مفتاح بحث. انسخ المفتاح كاملًا من مزوّد البحث.",
      "That doesn't look like an E2B API key. They start with e2b_.": "لا يبدو هذا مفتاح E2B. تبدأ المفاتيح بـ e2b_.",
      "Provider not found.": "المزوّد غير موجود.", "Message is empty.": "الرسالة فارغة.", "That bot no longer exists.": "هذا البوت لم يعد موجودًا.",
      "No provider is set for this agent.": "لم يُحدَّد مزوّد لهذا البوت.", "No model selected for this agent.": "لم يُحدَّد نموذج لهذا البوت.",
      "A skill needs a name.": "تحتاج المهارة إلى اسم.", "A skill needs instructions.": "تحتاج المهارة إلى تعليمات.",
      "There is nothing to remember.": "لا يوجد ما يُحفظ.", "Done.": "تم.", "Delegating subtasks…": "جارٍ توزيع المهام…",
      "Working through the plan…": "جارٍ تنفيذ الخطة…",
    };

    const tr = (text) => (LANG === "ar" ? translate(String(text)) ?? String(text) : String(text));
    const apart = (value) => (/[A-Za-z]/.test(value) ? `\u2068${value}\u2069` : value);
    const listOf = (names) => (LANG === "ar" ? names.map(apart).join(" و") : names.join(" and "));
    const word = (value) => translate(value.replace(/[\u2068\u2069]/g, "")) ?? value;
    const COUNTED = { file: "الملفات", line: "الأسطر", match: "النتائج", image: "الصور", skill: "المهارات", note: "الملاحظات", message: "الرسائل" };
    const counted = (n, unit) => `${COUNTED[unit.replace(/[\u2068\u2069]/g, "")]}: ${n}`;
    const UNIT = "(file|line|match|image|skill|note|message)(?:es|s)?";

    // sentences with a name or a number inside
    const AR_PATTERNS = [
      [new RegExp(`^(\\d+\\+?) ${UNIT}$`), (m) => counted(m[1], m[2])],
      [new RegExp(`^Abilities, skills and memory · (\\d+) ${UNIT}, (\\d+) ${UNIT}$`), (m) => `القدرات والمهارات والذاكرة · ${counted(m[1], m[2])}، ${counted(m[3], m[4])}`],
      [new RegExp(`^(\\d+) ${UNIT} · (.*)$`), (m) => `${counted(m[1], m[2])} · ${m[3]}`],
      [/^(\d+) of (\d+) done$/, (m) => `اكتمل ${m[1]} من ${m[2]}`],
      [/^(\d+) of (\d+) in the team$/, (m) => `${m[1]} من ${m[2]} في الفريق`],
      [/^(\d+) of (\d+)$/, (m) => `${m[1]} من ${m[2]}`],
      [/^(Waiting|Working|Done|Failed|Skipped) · after (.+)$/, (m) => `${word(m[1])} · بعد ${m[2]}`],
      [/^after (.+)$/, (m) => `بعد ${m[1]}`],
      [/^Running · (\d+)s$/, (m) => `يعمل · ${m[1]} ث`],
      [/^(Succeeded|Failed|Stopped|Not run) · ([\d.]+)s$/, (m) => `${word(m[1])} · ${m[2]} ث`],
      [/^Exit code (-?\d+)(?: · ([\d.]+)s)?$/, (m) => `رمز الخروج ${m[1]}${m[2] ? ` · ${m[2]} ث` : ""}`],
      [/^exit (-?\d+)$/, (m) => `خروج ${m[1]}`],
      [/^(\d+) earlier lines not shown\. Copy gets everything\.$/, (m) => `هناك ${m[1]} سطرًا سابقًا غير معروض. النسخ يشمل الكل.`],
      [/^(\d+) more lines$/, (m) => `أسطر أخرى: ${m[1]}`],
      [/^Show (\d+) more$/, (m) => `عرض ${m[1]} أخرى`],
      [/^(.+) sandbox$/, (m) => `بيئة ${m[1]}`],
      [/^Allow (.+?) to (.+)\?$/, (m) => `هل تسمح لـ ${m[1]} بـ${word(m[2])}؟`],
      [/^(.+) is waiting for your approval$/, (m) => `${word(m[1])} ينتظر موافقتك`],
      [/^(.+) finished$/, (m) => `انتهى ${word(m[1])}`],
      [/^(.+) is replying…$/, (m) => `${m[1]} يكتب ردًا…`],
      [/^(.+) are talking…$/, (m) => `${m[1]} يتحادثان…`],
      [/^(\d+) teammates (?:is|are) working…$/, (m) => `${m[1]} من أعضاء الفريق يعملون…`],
      [/^(.+) (?:is|are) working…$/, (m) => `${m[1]} يعمل…`],
      [/^(.+) is planning…$/, (m) => `${m[1]} يخطط…`],
      [/^(.+) is following up…$/, (m) => `${m[1]} يتابع…`],
      [/^(.+) is writing the final answer…$/, (m) => `${m[1]} يكتب الإجابة النهائية…`],
      [/^Delegating to (.+)…$/, (m) => `جارٍ تكليف ${m[1]}…`],
      [/^Discussion: (.+)$/, (m) => `نقاش: ${m[1]}`],
      [/^Stopped after (\d+)s$/, (m) => `توقف بعد ${m[1]} ث`],
      [/^Completed in (\d+)s$/, (m) => `اكتمل خلال ${m[1]} ث`],
      [/^Stopped · (\d+)s$/, (m) => `متوقف · ${m[1]} ث`],
      [/^Worked with (\d+) teammates( · (\d+)s)?$/, (m) => `عمل مع ${m[1]} من الأعضاء${m[3] ? ` · ${m[3]} ث` : ""}`],
      [/^Worked with (.+?)( · (\d+)s)?$/, (m) => `عمل مع ${m[1]}${m[3] ? ` · ${m[3]} ث` : ""}`],
      [/^Worked on it( · (\d+)s)?$/, (m) => `عمل على الطلب${m[2] ? ` · ${m[2]} ث` : ""}`],
      [/^(.+) followed up$/, (m) => `تابع ${m[1]}`],
      [/^· led by (.+)$/, (m) => `· بقيادة ${m[1]}`],
      [/^Team of (\d+)$/, (m) => `فريق من ${m[1]}`],
      [/^Message (.+)…$/, (m) => `راسل ${m[1]}…`],
      [/^Edit (.+)$/, (m) => `تعديل ${m[1]}`],
      [/^Options for (.+)$/, (m) => `خيارات ${m[1]}`],
      [/^Remove (.+)$/, (m) => `إزالة ${m[1]}`],
      [/^(.+) has no model$/, (m) => `${m[1]} بلا نموذج`],
      [/^(.+) is ready$/, (m) => `${m[1]} جاهز`],
      [/^Everyone answers first, then (.+) combines it\.$/, (m) => `يجيب الجميع أولًا ثم يجمع ${m[1]} الإجابات.`],
      [/^The team talks it over, then (.+) answers\.$/, (m) => `يتشاور الفريق ثم يجيب ${m[1]}.`],
      [/^(.+) leads: it splits up the work and writes the final answer\.$/, (m) => `يقود ${m[1]} الفريق: يوزّع العمل ويكتب الإجابة النهائية.`],
      [/^Job of (.+)$/, (m) => `وظيفة ${m[1]}`],
      [/^Role of (.+)$/, (m) => `دور ${m[1]}`],
      [/^Include (.+) in the team$/, (m) => `ضم ${m[1]} إلى الفريق`],
      [/^Instructions for (.+) \(optional\)\..*$/, (m) => `تعليمات لـ ${m[1]} (اختياري). مثلًا: أنت مراجع الكود لدينا. أجب بالعربية المصرية.`],
      [/^Default: (.+)$/, (m) => `الافتراضي: ${m[1]}`],
      [/^Enable (.+)$/, (m) => `تفعيل ${word(m[1])}`],
      [/^All others \((\d+)\)$/, (m) => `البقية (${m[1]})`],
      [/^(\d+) found$/, (m) => `النتائج: ${m[1]}`],
      [/^Connected\. (\d+) models available\.$/, (m) => `تم الاتصال. النماذج المتاحة: ${m[1]}.`],
      [/^Step (\d+) of (\d+)$/, (m) => `الخطوة ${m[1]} من ${m[2]}`],
      [/^Saved: (.+)$/, (m) => `محفوظ: ${m[1]}`],
      [/^Add files or change folder \(now: (.+)\)$/, (m) => `أضف ملفات أو غيّر المجلد (الحالي: ${m[1]})`],
      [/^Lets bots run code on E2B's cloud machines\. Still needed: .+\.$/, () => "تتيح للبوتات تشغيل الكود على أجهزة E2B. ما زالت تحتاج إلى الحزمة أو المفتاح."],
      [/^Couldn't send (.+)$/, (m) => `تعذّر إرسال ${m[1]}`],
      [/^(Saving failed|Request failed) \((\d+)\)$/, (m) => `فشل الطلب (${m[2]})`],
      [/^The provider is busy\. Trying again in (\d+)s\.$/, (m) => `المزوّد مشغول. إعادة المحاولة خلال ${m[1]} ث.`],
      [/^Could not reach provider \((.*)\)\.$/, (m) => `تعذّر الوصول إلى المزوّد (${m[1]}).`],
      [/^Connection interrupted \((.*)\)\.$/, (m) => `انقطع الاتصال (${m[1]}).`],
      [/^Couldn't (?:save|save chat history|open the folder picker) \((.*)\)\.$/, (m) => `تعذّر إتمام العملية (${m[1]}).`],
      [/^You can have up to (\d+) bots\.$/, (m) => `الحد الأقصى ${m[1]} بوتًا.`],
      [/^No provider is set for lead (.+)\.$/, (m) => `لم يُحدَّد مزوّد للقائد ${m[1]}.`],
      [/^No model selected for lead (.+)\.$/, (m) => `لم يُحدَّد نموذج للقائد ${m[1]}.`],
      [/^Colour (#.+)$/, (m) => `اللون ${m[1]}`],
      [/^Thinking… (\d+)s$/, (m) => `يفكر… ${m[1]} ث`],
      [/^Thought for (\d+)s$/, (m) => `فكّر لمدة ${m[1]} ث`],
      [/^(.+) is the new lead$/, (m) => `${m[1]} هو القائد الجديد`],
      [/^(\d+) of (\d+) bots voted for the change\.$/, (m) => `صوّت ${m[1]} من ${m[2]} على التغيير.`],
      [/^Winning idea: (.+)$/, (m) => `الفكرة الفائزة: ${m[1]}`],
      [/^(Wins|Best jokes|Overruled): (\d+)$/, (m) => `${{ Wins: "مرات الفوز", "Best jokes": "أفضل النكات", Overruled: "مرات النقض" }[m[1]]}: ${m[2]}`],
      [/^The council met( · (\d+)s)?$/, (m) => `انعقد المجلس${m[2] ? ` · ${m[2]} ث` : ""}`],
      [/^(.+) stayed silent: (.*)$/, (m) => `لم يتكلم ${m[1]}: ${m[2]}`],
      [/^Waiting for the model… (\d+)s$/, (m) => `بانتظار النموذج… ${m[1]} ث`],
      [/^The provider refused your API key\. Check it in Settings → Providers\. (.*)$/, (m) => `رفض المزوّد مفتاح API. تحقق منه في الإعدادات ← المزوّدون. ${m[1]}`],
      [/^The provider refused this key\. Check that it is current and meant for this provider\. (.*)$/, (m) => `رفض المزوّد هذا المفتاح. تأكد أنه ساري المفعول وخاص بهذا المزوّد. ${m[1]}`],
      [/^Every (\d+) minutes$/, (m) => `كل ${m[1]} دقيقة`],
      [/^Tools: (.+)$/, (m) => `الأدوات: ${word(m[1])}`],
      [/^use (.+)$/, (m) => `استخدام ${m[1]}`],
      [/^Scheduled task finished: (.+)$/, (m) => `انتهت المهمة المجدولة: ${m[1]}`],
      [/^Not connected: (.+)\.$/, (m) => `غير متصل: ${m[1]}.`],
      [/^Choose between (\d+) minutes and one week\.$/, (m) => `اختر بين ${m[1]} دقيقة وأسبوع.`],
      [/^You can have up to (\d+) (connections|scheduled tasks)\.$/, (m) => `الحد الأقصى ${m[1]}.`],
    ];

    function translate(text) {
      const key = text.replace(/\s+/g, " ").trim();
      if (!key) return null;
      let said = Object.hasOwn(AR, key) ? AR[key] : null;
      if (said === null) {
        for (const [pattern, build] of AR_PATTERNS) {
          const found = pattern.exec(key);
          if (found) {
            said = build(found.map((part, i) => (i && part ? apart(part) : part)));
            break;
          }
        }
      }
      if (said === null) return null;
      return `${/^\s/.test(text) ? " " : ""}${said}${/\s$/.test(text) ? " " : ""}`;
    }

    // text written by people and bots, or that must stay exactly as it is
    const USER_TEXT = [
      "script", "style", "textarea", "code", "[data-keep]", ".md", ".bubble", ".run-out", ".run-cmd", ".plain", ".code-lines", ".diff", ".matches",
      ".code-block", ".kv dd", ".file-list", ".task-title", ".bot-title", ".pick-name", ".agent-card b", ".say-name", ".step-who",
      ".step-text", ".subtask-agent", ".subtask-title", ".subtask-instr", ".followup-text", ".room-topic", ".room-msg-author",
      ".mind-text", ".reasoning-text", ".motion b", ".motion div > span", ".banter-text", ".verdict div > span", ".tally-name", ".record-name", ".item-code", ".item-detail.ltr", ".slash-item b", ".provider-name", ".cat-tile", ".agent-config-who > span", ".team-row-name", ".match-file",
    ].join(",");
    const SPOKEN = ["placeholder", "title", "aria-label"];

    function translateText(node) {
      const holder = node.parentElement;
      if (!holder || (holder.closest(USER_TEXT) && !holder.closest(".step-note"))) return;
      const said = translate(node.data);
      if (said !== null && said !== node.data) node.data = said;
    }

    function translateAttribute(el, name) {
      const value = el.getAttribute(name);
      // a text box may show a hint of ours even though what is typed in it is the user's
      if (!value || el.closest(".md, .bubble, [data-keep], .cat-tile, .bot-open")) return;
      const said = translate(value);
      if (said !== null && said !== value) el.setAttribute(name, said);
    }

    function translateTree(root) {
      if (root.nodeType === Node.TEXT_NODE) return translateText(root);
      if (root.nodeType !== Node.ELEMENT_NODE) return;
      [root, ...root.querySelectorAll("[placeholder], [title], [aria-label]")].forEach((el) => SPOKEN.forEach((name) => translateAttribute(el, name)));
      const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      for (let node = walker.nextNode(); node; node = walker.nextNode()) translateText(node);
    }

    if (LANG === "ar") {
      translateTree(document.documentElement);
      new MutationObserver((changes) => {
        for (const change of changes) {
          if (change.type === "characterData") translateText(change.target);
          else if (change.type === "attributes") translateAttribute(change.target, change.attributeName);
          else change.addedNodes.forEach(translateTree);
        }
      }).observe(document.documentElement, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: SPOKEN });
    }
  
;

    const form = document.getElementById("promptForm");
    const input = document.getElementById("promptInput");
    const addBtn = document.getElementById("addBtn");
    const addMenuWrap = document.getElementById("addMenuWrap");
    const plusMenu = document.getElementById("plusMenu");
    const sendBtn = document.getElementById("sendBtn");
    const fileInput = document.getElementById("fileInput");
    const attachmentsEl = document.getElementById("attachments");
    const composer = document.getElementById("composer");
    const chat = document.getElementById("chat");
    const chatInner = document.getElementById("chatInner");
    const taskList = document.getElementById("taskList");
    const newTaskBtn = document.getElementById("newTaskBtn");
    const agents = []; // the user's bots, loaded from the app server

    const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const NAMES_KEY = "agent-names"; // used by earlier versions
    const LAST_BOT_KEY = "agent-last-bot";
    const TASKS_KEY = "agent-tasks";
    const SIDEBAR_KEY = "agent-sidebar-collapsed";

    const MISSING_BOT = { id: "0", name: "Deleted bot", color: "#a3a3a3", shape: "circle", dataset: { id: "0" } };
    let activeAgent = MISSING_BOT;
    let teamMode = false;
    let teamIds = new Set();
    let leadId = "1";
    let teamLoaded = false; // the saved line-up is applied once, when settings first arrive
    let teamSaving = Promise.resolve();
    let appSettings = null; // latest settings from the Python server
    let currentWorkspace = ""; // project folder for the next message
    let approvalMode = "changes"; // "all" | "changes" | "auto"
    let currentRun = null; // { abortController, runId } while agents are working
    let attachedItems = [];
    const menuOptions = { "web-search": true };

    const esc = (s) =>
      String(s).replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch]);

    /* ---------- Storage helpers ---------- */
    function readJSON(key, fallback) {
      try {
        const v = JSON.parse(localStorage.getItem(key));
        return v ?? fallback;
      } catch {
        return fallback;
      }
    }

    function writeJSON(key, value) {
      try {
        localStorage.setItem(key, JSON.stringify(value));
      } catch {
        // storage unavailable
      }
    }

    /* ---------- UI helpers: toasts, announcements, motion ---------- */
    const toastsEl = document.getElementById("toasts");
    const announcer = document.getElementById("announcer");

    function toast(message, { action = "", onAction = null, duration = 5000 } = {}) {
      const el = document.createElement("div");
      el.className = "toast";
      const text = document.createElement("span");
      text.textContent = message;
      el.appendChild(text);

      let timer = null;
      const dismiss = () => {
        clearTimeout(timer);
        if (el.classList.contains("leaving")) return;
        el.classList.add("leaving");
        setTimeout(() => el.remove(), reducedMotion ? 0 : 180);
      };
      const arm = () => (timer = setTimeout(dismiss, duration));

      if (action) {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.textContent = action;
        btn.addEventListener("click", () => {
          dismiss();
          onAction?.();
        });
        el.appendChild(btn);
      }
      // Don't take it away while someone is reaching for it
      el.addEventListener("pointerenter", () => clearTimeout(timer));
      el.addEventListener("pointerleave", arm);
      el.addEventListener("focusin", () => clearTimeout(timer));
      el.addEventListener("focusout", arm);

      while (toastsEl.children.length >= 3) toastsEl.firstElementChild.remove();
      toastsEl.appendChild(el);
      arm();
    }

    function announce(message) {
      announcer.textContent = "";
      requestAnimationFrame(() => (announcer.textContent = message));
    }

    // A pill that slides to whichever child of a segmented control is active
    function initSlider(container) {
      const thumb = document.createElement("span");
      thumb.className = "seg-thumb";
      thumb.setAttribute("aria-hidden", "true");
      container.prepend(thumb);

      const place = () => {
        const active = container.querySelector(":scope > .active");
        if (!active || !active.offsetWidth) {
          thumb.classList.remove("show", "ready");
          return;
        }
        thumb.style.width = `${active.offsetWidth}px`;
        thumb.style.height = `${active.offsetHeight}px`;
        thumb.style.transform = `translate(${active.offsetLeft}px, ${active.offsetTop}px)`;
        if (!thumb.classList.contains("show")) thumb.classList.add("show");
        // The first placement is instant; later moves glide
        if (!thumb.classList.contains("ready")) requestAnimationFrame(() => thumb.offsetWidth && thumb.classList.add("ready"));
      };

      new MutationObserver((records) => {
        if (records.some((r) => r.target !== thumb)) place();
      }).observe(container, { subtree: true, attributes: true, attributeFilter: ["class"] });
      const sizes = new ResizeObserver(place);
      [container, ...container.children].forEach((el) => el !== thumb && sizes.observe(el));
    }

    // Reorder / add / remove children without detaching the ones that stay put
    // (detaching an element would restart its animations)
    function syncChildren(parent, nodes) {
      const keep = new Set(nodes);
      Array.from(parent.children).forEach((child) => !keep.has(child) && child.remove());
      nodes.forEach((node, i) => {
        if (parent.children[i] !== node) parent.insertBefore(node, parent.children[i] || null);
      });
    }

    /* ---------- Theme ---------- */
    const themeBtn = document.getElementById("themeBtn");

    function setTheme(theme) {
      document.documentElement.dataset.theme = theme;
      writeJSON("agent-theme-v2", theme);
    }

    themeBtn.addEventListener("click", () => {
      const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      if (!document.startViewTransition || reducedMotion) return setTheme(next);

      // The new theme spreads out from the button
      const r = themeBtn.getBoundingClientRect();
      const x = r.left + r.width / 2;
      const y = r.top + r.height / 2;
      const radius = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
      const root = document.documentElement;
      root.classList.add("theme-switching");
      const transition = document.startViewTransition(() => setTheme(next));
      transition.ready
        .then(() =>
          root.animate(
            { clipPath: [`circle(0px at ${x}px ${y}px)`, `circle(${radius}px at ${x}px ${y}px)`] },
            { duration: 520, easing: "cubic-bezier(0.77, 0, 0.175, 1)", pseudoElement: "::view-transition-new(root)" }
          )
        )
        .catch(() => {});
      transition.finished.finally(() => root.classList.remove("theme-switching"));
    });

    /* ---------- Bots ---------- */
    // Every bot is a flat shape with two eyes. `dy` places the eyes inside the
    // shape and `reach` limits how far they may wander.
    const BOT_SHAPES = {
      circle: { dy: 0, rx: 9.5, ry: 11, taper: 1, body: '<circle cx="20" cy="20" r="19"/>' },
      oval: { dy: 0, rx: 10, ry: 8.8, taper: 1, body: '<ellipse cx="20" cy="20" rx="19.5" ry="16.5"/>' },
      square: { dy: 0, rx: 9.2, ry: 10.4, taper: 1, body: '<rect x="2.5" y="2.5" width="35" height="35" rx="11"/>' },
      pill: { dy: 0, rx: 10.5, ry: 5.4, taper: 1, body: '<rect x="0.5" y="8" width="39" height="24" rx="12"/>' },
      triangle: { dy: 6, rx: 8, ry: 5.2, taper: 0.35, body: '<path d="M16.300 5.300a4.300 4.300 0 0 1 7.400 0l14.400 24.800a4.300 4.300 0 0 1-3.700 6.400H5.600a4.300 4.300 0 0 1-3.700-6.400z"/>' },
      hexagon: { dy: 0, rx: 8.6, ry: 10, taper: 1, body: '<path d="M17 2.200a6 6 0 0 1 6 0l11 6.400a6 6 0 0 1 3 5.200v12.400a6 6 0 0 1-3 5.200l-11 6.400a6 6 0 0 1-6 0L6 31.400a6 6 0 0 1-3-5.200V13.800a6 6 0 0 1 3-5.200z"/>' },
      cloud: { dy: 2, rx: 8.5, ry: 7, taper: 1, body: '<circle cx="11" cy="23.5" r="10.5"/><circle cx="21" cy="17" r="12"/><circle cx="30" cy="24.5" r="9.5"/><rect x="11" y="22" width="19" height="12"/>' },
      drop: { dy: 5, rx: 8, ry: 7.5, taper: 0.4, body: '<path d="M20 1c6.500 8 15.500 16 15.500 24.500a15.500 13.500 0 0 1-31 0C4.500 17 13.500 9 20 1z"/>' },
    };
    const BOT_COLORS = ["#8b6440", "#ee4444", "#f07030", "#f2a03d", "#58c47a", "#52b8a8", "#3b82f6", "#8b5cf6", "#ec4899", "#737373"];

    // Where the eyes sit for a gaze (u, v), each -1..1, inside a given shape
    function eyeOffset(shape, u, v) {
      const narrow = shape.taper + (1 - shape.taper) * ((v + 1) / 2);
      return { x: u * shape.rx * narrow, y: v * shape.ry };
    }

    const REST_GAZE = { u: 0.45, v: -0.35 };

    const safeColor = (color) => (/^#[0-9a-f]{6}$/i.test(color) ? color : MISSING_BOT.color);

    // Squeezes the animated poses so they stay inside narrow shapes: [across, up-and-down]
    const POSE_FIT = { oval: [1, 0.85], pill: [1, 0.55], triangle: [0.68, 0.6], cloud: [0.9, 0.72], drop: [0.74, 0.8] };
    const EYE_X = 20.2; // centre of the pair in the 40 x 40 drawing
    const n2 = (value) => Math.round(value * 100) / 100;

    // Each eye is one thick rounded stroke: start, bend and end points plus a width
    function eyePath(e, fit) {
      const x = (value) => n2(EYE_X + value * fit[0]);
      const y = (value) => n2(20 + value * fit[1]);
      return `M${x(e[0])} ${y(e[1])}Q${x(e[2])} ${y(e[3])} ${x(e[4])} ${y(e[5])}`;
    }

    // How each eye style reshapes the two strokes: thickness, length, distance apart
    const EYE_STYLES = {
      classic: { label: "Classic", w: 1, h: 1, gap: 1 },
      round: { label: "Round", w: 1.45, h: 0.1, gap: 1.08 },
      tall: { label: "Tall", w: 0.9, h: 2.1, gap: 1 },
      tiny: { label: "Tiny", w: 0.66, h: 0.55, gap: 0.72 },
      wide: { label: "Far apart", w: 1.05, h: 1, gap: 1.5 },
    };

    function styleEye(eye, name) {
      const style = EYE_STYLES[name];
      if (!style || style === EYE_STYLES.classic) return eye;
      const across = (eye[0] + eye[4]) / 2;
      const middle = (eye[1] + eye[5]) / 2;
      const upright = Math.abs(eye[4] - eye[0]) < 0.6; // only upright eyes get longer or shorter
      return eye.map((v, i) => {
        if (i === 6) return v * style.w;
        if (i % 2 === 0) return v + across * (style.gap - 1);
        return upright ? middle + (v - middle) * style.h : v;
      });
    }

    // Things to wear. `art` is drawn around the top of the head, `face` follows the eyes.
    const HAT_TOP = { circle: 1.5, oval: 4, square: 3, pill: 8.5, triangle: 4.5, hexagon: 2, cloud: 5.5, drop: 3.5 };
    const ACCESSORIES = {
      none: { label: "Nothing" },
      party: { label: "Party hat", art: '<path d="M-8.5 2.5 0-16 8.5 2.5z" fill="#f2a03d" stroke="#a4561a" stroke-width="1.2" stroke-linejoin="round"/><path d="M-6.2 2.5 0-16 2.2 2.5z" fill="#ffffff" fill-opacity=".28"/><circle cx="-3" cy="-4.5" r="1.3" fill="#ec4899"/><circle cx="2.6" cy="-7.6" r="1.3" fill="#ec4899"/><circle cx="0" cy="-1.5" r="1.3" fill="#ec4899"/><path d="M-9.8 2.5h19.6" stroke="#a4561a" stroke-width="2.4" stroke-linecap="round"/><circle cy="-16.6" r="2.9" fill="#ec4899" stroke="#a4561a" stroke-width="1"/>' },
      crown: { label: "Crown", art: '<path d="M-9.5-3.5-10.8-15 -5-8.5 0-16 5-8.5 10.8-15 9.5-3.5z" fill="#f5b301" stroke="#8c5a00" stroke-width="1.2" stroke-linejoin="round"/><path d="M-7.6-4.5-8.4-11.4-4.6-7.4" fill="none" stroke="#ffffff" stroke-opacity=".5" stroke-width="1.1" stroke-linecap="round"/><rect x="-10.2" y="-4" width="20.4" height="4.6" rx="1.4" fill="#f5b301" stroke="#8c5a00" stroke-width="1.2"/><circle cx="-5" cy="-1.7" r="1.05" fill="#e5484d"/><circle cx="0" cy="-1.7" r="1.25" fill="#3b82f6"/><circle cx="5" cy="-1.7" r="1.05" fill="#e5484d"/>' },
      cap: { label: "Cap", art: '<path d="M-10.5 0.5C-10.5-9.5 10.5-9.5 10.5 0.5z" fill="#2f3646" stroke="#11151d" stroke-width="1.2"/><path d="M-6.5-1.5C-5.5-6 -2-7.6 1-7.8" fill="none" stroke="#ffffff" stroke-opacity=".22" stroke-width="1.4" stroke-linecap="round"/><path d="M3.5 0.5C11.5-0.5 16.8 1.2 18.2 4.4 12 5.2 6.2 4 3.5 0.5z" fill="#2f3646" stroke="#11151d" stroke-width="1.2" stroke-linejoin="round"/><circle cy="-9" r="1.5" fill="#2f3646" stroke="#11151d" stroke-width=".9"/><path d="M-10.8 0.5h21.6" stroke="#11151d" stroke-width="1.8" stroke-linecap="round"/>' },
      headphones: { label: "Headphones", art: '<path d="M-17 13C-18.5-7 18.5-7 17 13" fill="none" stroke="#1d212c" stroke-width="4.8" stroke-linecap="round"/><path d="M-17 13C-18.5-7 18.5-7 17 13" fill="none" stroke="#3b4256" stroke-width="2.6" stroke-linecap="round"/><rect x="-22.5" y="8.5" width="8.5" height="13.5" rx="3.8" fill="#2f3646" stroke="#1d212c" stroke-width="1.2"/><rect x="-20.6" y="11" width="4.6" height="3.2" rx="1.6" fill="#ffffff" fill-opacity=".2"/><rect x="14" y="8.5" width="8.5" height="13.5" rx="3.8" fill="#2f3646" stroke="#1d212c" stroke-width="1.2"/><rect x="15.4" y="11" width="4.6" height="3.2" rx="1.6" fill="#ffffff" fill-opacity=".2"/>' },
      glasses: { label: "Glasses", face: '<g fill="rgba(255,255,255,0.42)" stroke="#17181c" stroke-width="1.8"><circle cx="-4.3" cy="0" r="4.5"/><circle cx="4.3" cy="0" r="4.5"/></g><path d="M-1.1-1.3Q0-2.6 1.1-1.3M-8.8-1 -12.4-2M8.8-1 12.4-2" fill="none" stroke="#17181c" stroke-width="1.6" stroke-linecap="round"/>' },
      bow: { label: "Bow", art: '<g transform="translate(9 3) rotate(16)"><path d="M0 0-9.5-6.5v13zM0 0 9.5-6.5v13z" fill="#e5484d" stroke="#8f1f22" stroke-width="1.2" stroke-linejoin="round"/><path d="M-6.5-3.5-2.8-1" fill="none" stroke="#ffffff" stroke-opacity=".35" stroke-width="1.2" stroke-linecap="round"/><circle r="3" fill="#c9302c" stroke="#8f1f22" stroke-width="1.1"/></g>' },
      sprout: { label: "Sprout", art: '<path d="M0 0q-.6-6 0-11" fill="none" stroke="#24703f" stroke-width="3.8" stroke-linecap="round"/><path d="M0 0q-.6-6 0-11" fill="none" stroke="#43b872" stroke-width="1.9" stroke-linecap="round"/><path d="M0-7.5C-4.6-10.4-9.4-9.6-10.9-6.4-6.8-4.6-3.2-5 0-7.5zM0-7.5C4.6-10.4 9.4-9.6 10.9-6.4 6.8-4.6 3.2-5 0-7.5z" fill="#43b872" stroke="#24703f" stroke-width="1.1" stroke-linejoin="round"/><path d="M-6.2-7.2q2-1.3 3.4-.4" fill="none" stroke="#ffffff" stroke-opacity=".4" stroke-width="1" stroke-linecap="round"/>' },
      halo: { label: "Halo", art: '<ellipse cy="-8" rx="12.5" ry="5" fill="none" stroke="#8a6400" stroke-width="4.6"/><ellipse cy="-8" rx="12.5" ry="5" fill="none" stroke="#ffd34d" stroke-width="2.4"/><ellipse cy="-8" rx="12.5" ry="5" fill="none" stroke="#ffffff" stroke-opacity=".55" stroke-width=".7" stroke-dasharray="4 9"/>' },
    };

    function botSvg(bot, size, cls = "") {
      const shape = BOT_SHAPES[bot.shape] || BOT_SHAPES.circle;
      const kind = BOT_SHAPES[bot.shape] ? bot.shape : "circle";
      const fit = POSE_FIT[kind] || [1, 1];
      const closed = cls.includes("asleep");
      const at = eyeOffset(shape, closed ? 0.1 : REST_GAZE.u, closed ? 0.4 : REST_GAZE.v);
      const eyes = closed
        ? [[-7.1, 1, -4.6, 3, -2.1, 1, 2], [2.1, 1, 4.6, 3, 7.1, 1, 2]]
        : [[-4.1, -1.7, -4.1, 0, -4.1, 1.7, 3.8], [4.1, -1.7, 4.1, 0, 4.1, 1.7, 3.8]];
      const style = EYE_STYLES[bot.eyes] ? bot.eyes : "classic";
      const wear = {}; // wearing is switched off: nothing is drawn
      const glasses = wear.face
        ? `<g transform="translate(${EYE_X} 20) scale(${n2(EYE_STYLES[style].gap * fit[0])} ${n2(Math.max(fit[1], 0.75))})"><g class="specs">${wear.face}</g></g>`
        : "";
      return `<svg class="bot ${cls}" data-bot="${Number(bot.id) || 0}" data-shape="${kind}" data-eyes="${style}" data-wear="${ACCESSORIES[bot.hat] && bot.hat !== "none" ? bot.hat : ""}" width="${size}" height="${size}" viewBox="0 0 40 40" aria-hidden="true">
        <g class="rig">
          <g class="bot-body" fill="${safeColor(bot.color)}">${shape.body}</g>
          <g transform="translate(0 ${shape.dy})">
            <g class="eyes" transform="translate(${n2(at.x)} ${n2(at.y)})"><g class="tilt" transform="rotate(${closed ? 0 : 14} ${EYE_X} 20)">
              ${eyes.map((e) => styleEye(e, style)).map((e) => `<path class="eye" d="${eyePath(e, fit)}" stroke-width="${n2(e[6])}"/>`).join("")}${glasses}
            </g></g>
            <g class="fx"></g>
          </g>
          ${wear.art ? `<ellipse class="hat-shadow" cx="20" cy="${n2(HAT_TOP[kind] + 0.4)}" rx="${n2(9 * 1)}" ry="1.5" fill="#000" fill-opacity=".16"/><g class="hat" transform="translate(20 ${HAT_TOP[kind]})">${wear.art}</g>` : ""}
        </g>
      </svg>`;
    }

    function getName(agent) {
      return agent.name;
    }

    function agentById(id) {
      return agents.find((a) => a.id === String(id)) || MISSING_BOT;
    }

    function agentColor(id) {
      return safeColor(agentById(id).color);
    }

    function faceSvg(id, w = 22, h = 18, cls = "") {
      return botSvg(agentById(id), Math.round(Math.max(w, h)), cls);
    }

    function updatePlaceholder() {
      input.placeholder = teamMode ? "Message the team…" : `Message ${getName(activeAgent)}…`;
    }

    /* Short reactions (a wink, a celebration) that play over whatever a bot is doing */
    const reactions = new Map(); // bot id -> [{ state, start, end }]

    function queueReaction(list, state, ms, delay) {
      const start = performance.now() + delay;
      return [...list.filter((r) => r.end > performance.now()), { state, start, end: start + ms }];
    }

    function react(botId, state, ms, delay = 0) {
      const id = String(botId);
      reactions.set(id, queueReaction(reactions.get(id) || [], state, ms, delay));
      wake();
    }

    /* ---------- Solo / team selection ---------- */
    const modeButtons = Array.from(document.querySelectorAll(".mode-btn"));
    const whoWrap = document.getElementById("whoWrap");
    const whoChip = document.getElementById("whoChip");
    const whoMenu = document.getElementById("whoMenu");
    const whoFaces = document.getElementById("whoFaces");
    const whoLabel = document.getElementById("whoLabel");
    const whoBots = document.getElementById("whoBots");
    const whoTeam = document.getElementById("whoTeam");
    const teamPopCount = document.getElementById("teamPopCount");
    const teamRows = document.getElementById("teamRows");
    const CHECK_SVG = `<svg width="11" height="11" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M9.4 19.4 2.6 12.6l3.2-3.2 3.6 3.6 8.8-8.8 3.2 3.2z"/></svg>`;
    const CROWN_SVG = `<svg width="11" height="11" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M2 7l5 4 5-8 5 8 5-4-2 13H4z"/></svg>`;

    // Agents that answer the next message (lead first in team mode)
    function selectedAgents() {
      if (!teamMode) return [activeAgent];
      const members = agents.filter((a) => teamIds.has(a.dataset.id));
      return members.sort((a, b) => (a.dataset.id === leadId ? -1 : b.dataset.id === leadId ? 1 : 0));
    }

    function agentModel(id) {
      const cfg = appSettings?.agents?.[id];
      if (!cfg) return "";
      const provider = appSettings.providers?.find((x) => x.id === cfg.provider_id);
      if (!provider) return "No provider yet";
      return cfg.model || provider.model || provider.name;
    }

    const teamRowEls = new Map();

    // a lead is shown and chosen with the same button everywhere
    function paintLeadPill(button, leads) {
      setHTML(button, `${CROWN_SVG}<span>${leads ? "Lead" : "Make lead"}</span>`);
      button.classList.toggle("on", leads);
      button.setAttribute("aria-pressed", String(leads));
    }

    const botRole = (id) => appSettings?.agents?.[id]?.job || agentModel(id) || "";

    function pickCard(agent) {
      const card = elem("div", "pick-card");
      card.tabIndex = 0;
      card.innerHTML = `<span class="pick-mark">${CHECK_SVG}</span><span class="pick-face"></span><span class="pick-name" dir="auto"></span><span class="pick-sub" dir="auto"></span>`;
      return card;
    }

    function paintCard(card, agent) {
      setHTML(card.querySelector(".pick-face"), botSvg(agent, 46));
      setText(card.querySelector(".pick-name"), getName(agent));
      setText(card.querySelector(".pick-sub"), botRole(agent.dataset.id) || "\u00a0");
      card.title = [getName(agent), botRole(agent.dataset.id), agentModel(agent.dataset.id)].filter((x, i, a) => x && a.indexOf(x) === i).join(" \u00b7 ");
    }

    const onPress = (el, run) => {
      el.addEventListener("click", run);
      el.addEventListener("keydown", (e) => {
        if (e.target === el && (e.key === "Enter" || e.key === " ")) {
          e.preventDefault();
          run();
        }
      });
    };

    function buildTeamRow(agent) {
      const id = agent.dataset.id;
      const row = pickCard(agent);
      row.setAttribute("role", "checkbox");
      const lead = elem("button", "lead-pill");
      lead.type = "button";
      lead.addEventListener("click", (e) => {
        e.stopPropagation();
        leadId = id;
        paintSelection();
        rememberLineup();
        react(agent.id, "happy", 900);
      });
      row.append(lead);
      onPress(row, () => toggleMember(agent));
      teamRows.appendChild(row);
      return { row, lead };
    }

    function renderTeamRows() {
      const activeCount = teamIds.size;
      if (teamPopCount) teamPopCount.textContent = `${activeCount} of ${agents.length} in the team`;
      agents.forEach((a) => {
        const id = a.dataset.id;
        const on = teamIds.has(id);
        let v = teamRowEls.get(a);
        if (!v) teamRowEls.set(a, (v = buildTeamRow(a)));
        paintCard(v.row, a);
        v.row.classList.toggle("on", on);
        v.row.setAttribute("aria-checked", String(on));
        if (on && activeCount <= 2) v.row.title = "A team needs at least 2 bots";
        v.lead.style.visibility = on ? "" : "hidden";
        paintLeadPill(v.lead, on && id === leadId);
      });
      const style = appSettings?.team?.style || "auto";
      document.querySelectorAll("#whoStyle button").forEach((b) => b.setAttribute("aria-checked", String(b.dataset.style === style)));
    }

    // The composer chip that says who will answer, and its menu
    function paintWho() {
      const members = selectedAgents();
      setHTML(whoFaces, members.slice(0, 3).map((a) => botSvg(a, 20)).join(""));
      setHTML(document.getElementById("peek"), members.slice(0, 3).map((a) => botSvg(a, 44)).join(""));
      whoLabel.textContent = teamMode ? teamName() || `Team of ${members.length}` : activeAgent.name;
      document.body.classList.toggle("few-bots", agents.length < 2);
      modeButtons.forEach((b) => {
        const on = (b.dataset.mode === "team") === teamMode;
        b.classList.toggle("active", on);
        b.setAttribute("aria-checked", String(on));
      });
      whoBots.hidden = teamMode;
      whoTeam.hidden = !teamMode;
      whoBots.replaceChildren(
        ...agents.map((bot) => {
          const card = pickCard(bot);
          paintCard(card, bot);
          card.setAttribute("role", "radio");
          card.setAttribute("aria-checked", String(bot === activeAgent));
          card.classList.toggle("on", bot === activeAgent);
          onPress(card, () => {
            closeChipMenus();
            selectAgent(bot);
            input.focus();
          });
          return card;
        })
      );
    }

    function paintSelection() {
      paintWho();
      renderTeamRows();
      updatePlaceholder();
      document.documentElement.style.setProperty("--accent", safeColor((teamMode ? agentById(leadId) : activeAgent).color));
      renderStage();
      renderBotList();
      renderTopbar();
      wake();
    }

    const teamName = () => appSettings?.team?.name || "";

    // Saves run one after another; a function is read only when its turn comes
    function saveTeam(change) {
      teamSaving = teamSaving.then(async () => {
        try {
          const data = await api("PUT", "/api/team", typeof change === "function" ? change() : change);
          appSettings = data;
          if (settings) settings = data;
          paintSelection();
          const note = document.getElementById("teamSaved");
          note.classList.add("show");
          clearTimeout(note._timer);
          note._timer = setTimeout(() => note.classList.remove("show"), 1200);
        } catch (err) {
          toast(err.message);
        }
      });
      return teamSaving;
    }

    const rememberLineup = () => saveTeam({ members: [...teamIds], lead: leadId });

    function toggleMember(agent) {
      const id = agent.dataset.id;
      if (teamIds.has(id)) {
        if (teamIds.size <= 2) return toast("A team needs at least 2 bots");
        teamIds.delete(id);
        if (leadId === id) leadId = [...teamIds][0];
      } else {
        teamIds.add(id);
      }
      paintSelection();
      rememberLineup();
      react(agent.id, teamIds.has(id) ? "wink" : "sad", 900);
    }

    function selectAgent(agent) {
      if (teamMode || agent === activeAgent) return;
      activeAgent = agent;
      writeJSON(LAST_BOT_KEY, agent.id);
      paintSelection();
      react(agent.id, "wink", 900);
    }

    function setTeamMode(on, ids, lead) {
      const exists = (id) => agents.some((a) => a.id === id);
      const wanted = (ids || []).map(String).filter(exists);
      teamMode = on && agents.length > 1;
      if (teamMode) {
        let list = wanted.length > 1 ? wanted : [...teamIds].filter(exists);
        if (list.length < 2) {
          // start with the current bot and the next couple
          list = [activeAgent, ...agents.filter((a) => a !== activeAgent)].map((a) => a.id).filter(exists).slice(0, 3);
        }
        teamIds = new Set(list);
        if (lead && teamIds.has(String(lead))) leadId = String(lead);
        else if (!teamIds.has(leadId)) leadId = teamIds.has(activeAgent.id) ? activeAgent.id : list[0];
      } else {
        if (wanted.length) activeAgent = agentById(wanted[0]);
      }
      paintSelection();
    }

    modeButtons.forEach((b) => b.addEventListener("click", () => setTeamMode(b.dataset.mode === "team")));
    /* ---------- Bot list, top bar and empty chat ---------- */
    const stage = document.getElementById("stage");
    const setupNote = document.getElementById("setupNote");
    const setupCard = document.getElementById("setupCard");
    const botList = document.getElementById("botList");
    const createBotBtn = document.getElementById("createBotBtn");
    const topBot = document.getElementById("topBot");
    const topFaces = document.getElementById("topFaces");
    const topName = document.getElementById("topName");

    const creatorOpen = () => document.body.classList.contains("view-creator");
    const PENCIL_SVG = `<svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M15.8 2.6a2 2 0 0 1 2.8 0l2.8 2.8a2 2 0 0 1 0 2.8L19.6 10 14 4.4zM12.6 5.8l5.6 5.6L8.6 21H3v-5.6z"/></svg>`;

    function renderBotList() {
      document.getElementById("createBotLabel").textContent = agents.length ? "New bot" : "Create your first Bot";
      createBotBtn.classList.toggle("current", creatorOpen() && !draft.id);
      createBotBtn.classList.toggle("first", !agents.length);
      const isCurrent = (bot) => (creatorOpen() ? draft.id === bot.id : !teamMode && bot === activeAgent);
      const signature = JSON.stringify(agents.map((b) => [b.id, b.name, b.color, b.shape, b.eyes, b.hat, botSummary(b), agentModel(b.id)]));
      if (botList.dataset.signature === signature) {
        botList.querySelectorAll(".bot-row").forEach((row) => row.classList.toggle("current", isCurrent(agentById(row.dataset.id))));
        return paintStatus();
      }
      botList.dataset.signature = signature;
      botList.innerHTML = "";
      agents.forEach((bot) => {
        const row = document.createElement("div");
        row.className = "bot-row" + (isCurrent(bot) ? " current" : "");
        row.dataset.id = bot.id;
        row.setAttribute("role", "listitem");

        const open = document.createElement("button");
        open.type = "button";
        open.className = "bot-open";
        open.innerHTML = `<span class="bot-avatar">${botSvg(bot, 32)}</span><span class="bot-text"><span class="bot-title" dir="auto"></span><span class="bot-sub"></span></span>`;
        open.querySelector(".bot-title").textContent = bot.name;
        open.querySelector(".bot-sub").textContent = botSummary(bot);
        open.title = [bot.name, agentModel(bot.id)].filter(Boolean).join(" · ");
        open.addEventListener("click", () => openBot(bot));

        const edit = document.createElement("button");
        edit.type = "button";
        edit.className = "bot-edit";
        edit.title = "Edit bot";
        edit.setAttribute("aria-label", `Edit ${bot.name}`);
        edit.innerHTML = PENCIL_SVG;
        edit.addEventListener("click", () => openCreator({ bot }));

        row.append(open, edit);
        botList.appendChild(row);
      });
      paintStatus();
    }

    // Opens the bot's latest conversation, or a fresh one
    function openBot(bot) {
      activeAgent = bot;
      writeJSON(LAST_BOT_KEY, bot.id);
      const latest = tasks.find((t) => !t.team && String(t.agentId) === bot.id);
      if (latest) openTask(latest.id);
      else newTask();
      react(bot.id, "wink", 900);
    }

    function renderTopbar() {
      let faces, name;
      if (creatorOpen()) {
        faces = botSvg(draftBot(), 24);
        name = draftBot().name;
      } else if (teamMode) {
        faces = selectedAgents().slice(0, 4).map((a) => botSvg(a, 22)).join("");
        name = teamName() || tr("Team");
      } else {
        faces = agents.length ? botSvg(activeAgent, 24) : "";
        name = agents.length ? activeAgent.name : "Peep Bot";
      }
      setHTML(topFaces, faces);
      topName.textContent = name;
      const editable = !creatorOpen() && !teamMode && agents.includes(activeAgent);
      topBot.disabled = !editable;
      topBot.title = editable ? "Edit bot" : "";
    }

    topBot.addEventListener("click", () => openCreator({ bot: activeAgent }));

    function needsSetup() {
      return agents.length > 0 && selectedAgents().some((a) => !appSettings?.agents?.[a.id]?.provider_id);
    }

    function renderStage() {
      const members = teamMode ? selectedAgents() : [activeAgent];
      const instructions = appSettings?.agents?.[activeAgent.id]?.instructions || "";
      const lead = teamMode ? getName(agentById(leadId)) : "";
      const heading = teamMode ? teamName() || tr("Your team") : activeAgent.name;
      const about = teamMode
        ? {
            all: `Everyone answers first, then ${lead} combines it.`,
            discuss: `The team talks it over, then ${lead} answers.`,
            council: "Everyone proposes, the team votes, and Elder John has the last word.",
          }[appSettings?.team?.style] || `${lead} leads: it splits up the work and writes the final answer.`
        : SUGGESTIONS.find((s) => s.instructions === instructions)?.about ||
          instructions.split("\n")[0] ||
          "Ask anything, attach files, or point me at a project folder.";
      const roleOf = (id) => appSettings?.team?.roles?.[id] || appSettings?.agents?.[id]?.job || "";
      const mind = appSettings?.minds?.[activeAgent.id];
      const knows = !teamMode && mind
        ? [mind.skills && plural(mind.skills, "skill"), mind.memory && plural(mind.memory, "note")].filter(Boolean).join(" \u00b7 ")
        : "";
      const signature = JSON.stringify([teamMode, heading, about, knows, leadId, members.map((a) => [a.id, a.name, a.color, a.shape, a.eyes, a.hat, roleOf(a.id)])]);
      if (stage.dataset.signature !== signature) {
        stage.dataset.signature = signature;
        stage.innerHTML = "";
        if (agents.length) {
          const faces = document.createElement("div");
          faces.className = teamMode ? "stage-faces team" : "stage-faces";
          if (teamMode) {
            members.slice(0, 8).forEach((a) => {
              const card = elem("div", "agent-card");
              card.innerHTML = botSvg(a, 60, "look");
              card.append(textNode("b", "", getName(a)), textNode("span", "", roleOf(a.id) || "Teammate"));
              if (a.id === leadId) {
                const tag = elem("em", "lead-pill on");
                tag.innerHTML = `${CROWN_SVG}<span>Lead</span>`;
                card.append(tag);
              }
              faces.append(card);
            });
          } else faces.innerHTML = botSvg(activeAgent, 104, "look");
          const title = document.createElement("h1");
          title.className = "stage-title";
          title.dir = "auto";
          title.textContent = heading;
          const text = document.createElement("p");
          text.className = "stage-about";
          text.dir = "auto";
          text.textContent = about;
          stage.append(faces, title, text);
          if (knows) {
            const button = textNode("button", "outline-btn", knows);
            button.type = "button";
            button.addEventListener("click", () => openSettings("agents"));
            stage.append(button);
          }
        }
      }
      paintSetup();
    }

    function paintSetup() {
      const needed = needsSetup();
      setupCard.hidden = !needed;
      if (!needed) return;
      const none = !appSettings.providers.length;
      const bot = selectedAgents().find((a) => !appSettings.agents?.[a.id]?.provider_id) || activeAgent;
      setHTML(setupCard.querySelector(".setup-face"), botSvg(bot, 34));
      document.getElementById("setupTitle").textContent = none ? "No model connected" : `${bot.name} has no model`;
      document.getElementById("setupDetail").textContent = none ? "Add one so your bots can answer." : "Choose which model it uses.";
      setupNote.textContent = none ? "Connect a model" : "Choose model";
    }

    setupNote.addEventListener("click", () => (appSettings?.providers?.length ? openSettings("agents") : openOnboarding(1)));

    // A short line under each name in the sidebar
    function botSummary(bot) {
      const job = appSettings?.agents?.[bot.id]?.job;
      if (job) return job;
      const instructions = appSettings?.agents?.[bot.id]?.instructions || "";
      return SUGGESTIONS.find((s) => s.instructions === instructions)?.about || instructions.split("\n")[0] || "General helper";
    }

    /* ---------- Bot creator ---------- */
    const botForm = document.getElementById("botForm");
    const botPreview = document.getElementById("botPreview");
    const botColors = document.getElementById("botColors");
    const botShapes = document.getElementById("botShapes");
    const botName = document.getElementById("botName");
    const botInstructions = document.getElementById("botInstructions");
    const botSave = document.getElementById("botSave");
    const botCancel = document.getElementById("botCancel");
    const botDelete = document.getElementById("botDelete");
    const suggestions = document.getElementById("suggestions");

    const draft = { id: null, color: "#3b82f6", shape: "circle", eyes: "classic", hat: "none", personality: "", returnTo: null };
    const draftBot = () => ({ id: draft.id || "0", color: draft.color, shape: draft.shape, eyes: draft.eyes, hat: draft.hat, name: botName.value.trim() || "New Bot" });

    const SUGGESTIONS = [
      { name: "Code Reviewer", shape: "hexagon", color: "#f07030", about: "Reads your project and points out bugs and risky code",
        instructions: "You review code. Read the relevant files before judging them. Report real bugs first, with file and line, then smaller improvements. Don't edit files unless asked." },
      { name: "Explainer", shape: "cloud", color: "#ec4899", about: "Walks you through how a project works, in plain words",
        instructions: "You explain projects and code in plain language. Look around the folder first, start with the big picture, then the details." },
      { name: "Bug Fixer", shape: "drop", color: "#ee4444", about: "Tracks down an error and fixes it with you",
        instructions: "You fix bugs. Reproduce or locate the cause before changing anything, make the smallest fix, then check it." },
      { name: "Test Writer", shape: "square", color: "#58c47a", about: "Adds tests and runs them until they pass",
        instructions: "You write tests. Follow the project's existing test style, cover the edge cases, and run the tests." },
      { name: "Researcher", shape: "triangle", color: "#8b5cf6", about: "Reads web pages and sums up what matters",
        instructions: "You research. Fetch the pages you are given or need, summarize them briefly and say where each point came from." },
      { name: "Writer", shape: "pill", color: "#52b8a8", about: "Drafts READMEs, notes and messages",
        instructions: "You write clear, short documents. Read the source material first and match the user's language and tone." },
    ];

    SUGGESTIONS.forEach((s) => {
      const card = document.createElement("button");
      card.type = "button";
      card.className = "suggestion";
      card.dataset.name = s.name;
      card.title = s.about;
      card.innerHTML = `${botSvg(s, 42)}<span class="suggestion-text"><span class="suggestion-name">${esc(s.name)}</span><span class="suggestion-about">${esc(s.about)}</span></span>`;
      card.addEventListener("click", () => {
        Object.assign(draft, { color: s.color, shape: s.shape });
        botName.value = tr(s.name);
        botInstructions.value = s.instructions;
        paintCreator(true);
        botSave.focus();
      });
      document.getElementById("suggestionRow").appendChild(card);
    });

    BOT_COLORS.forEach((color) => {
      const el = document.createElement("button");
      el.type = "button";
      el.className = "swatch";
      el.dataset.color = color;
      el.style.setProperty("--swatch", color);
      el.setAttribute("role", "radio");
      el.setAttribute("aria-label", `Colour ${color}`);
      el.addEventListener("click", () => {
        draft.color = color;
        paintCreator(true);
      });
      botColors.appendChild(el);
    });

    Object.keys(BOT_SHAPES).forEach((shape) => {
      const el = document.createElement("button");
      el.type = "button";
      el.className = "shape";
      el.dataset.shape = shape;
      el.setAttribute("role", "radio");
      el.setAttribute("aria-label", shape);
      el.addEventListener("click", () => {
        draft.shape = shape;
        paintCreator(true);
      });
      botShapes.appendChild(el);
    });

    /* eyes, things to wear and manner of speaking */
    const botEyes = document.getElementById("botEyes");
    const botManner = document.getElementById("botManner");
    const MANNERS = { "": "Normal", cheerful: "Cheerful", direct: "Straight to the point", teacher: "Teacher", pirate: "Pirate", poet: "Poet" };

    function lookPicker(holder, choices, key) {
      Object.entries(choices).forEach(([value, choice]) => {
        const el = elem("button", "shape");
        el.type = "button";
        el.dataset.value = value;
        el.title = choice.label;
        el.setAttribute("role", "radio");
        el.setAttribute("aria-label", choice.label);
        el.addEventListener("click", () => {
          draft[key] = value;
          paintCreator(true);
        });
        holder.appendChild(el);
      });
    }
    lookPicker(botEyes, EYE_STYLES, "eyes");

    Object.entries(MANNERS).forEach(([value, label]) => {
      const chip = textNode("button", "suggestion manner", label);
      chip.type = "button";
      chip.dataset.value = value;
      chip.setAttribute("role", "radio");
      chip.addEventListener("click", () => {
        draft.personality = value;
        paintCaption();
      });
      botManner.appendChild(chip);
    });

    // any colour at all, next to the ready-made ones
    const customColor = elem("label", "swatch custom");
    customColor.title = "Any colour";
    customColor.innerHTML = `<input type="color" aria-label="Any colour" /><span aria-hidden="true">+</span>`;
    const colorInput = customColor.querySelector("input");
    colorInput.addEventListener("input", () => {
      draft.color = colorInput.value.toLowerCase();
      paintCreator();
    });
    botColors.appendChild(customColor);

    function setCreatorTab(name) {
      document.querySelectorAll("[data-creator-tab]").forEach((b) => b.classList.toggle("active", b.dataset.creatorTab === name));
      document.querySelectorAll(".creator-pane").forEach((p) => (p.hidden = p.dataset.pane !== name));
      wake();
    }
    document.querySelectorAll("[data-creator-tab]").forEach((b) => b.addEventListener("click", () => setCreatorTab(b.dataset.creatorTab)));

    const PEEP_NAMES = ["Pip", "Mochi", "Bean", "Noodle", "Biscuit", "Pixel", "Wobble", "Sprout", "Tofu", "Maple", "Zuzu", "Button", "Peanut", "Comet", "Nibbles", "Doodle"];
    const pickOne = (list) => list[Math.floor(Math.random() * list.length)];

    document.getElementById("botSurprise").addEventListener("click", () => {
      Object.assign(draft, {
        color: pickOne(BOT_COLORS),
        shape: pickOne(Object.keys(BOT_SHAPES)),
        eyes: pickOne(Object.keys(EYE_STYLES)),
      });
      const typed = botName.value.trim();
      if (!typed || PEEP_NAMES.includes(typed)) botName.value = pickOne(PEEP_NAMES);
      paintCreator(true);
      react(draftBot().id, "burst", 700);
      peep(Math.floor(Math.random() * 7), 3);
    });

    // Marks the template the instructions came from
    function paintCaption() {
      const instructions = botInstructions.value.trim();
      const template = SUGGESTIONS.find((s) => s.instructions === instructions);
      document.querySelectorAll("#suggestionRow .suggestion").forEach((card) =>
        card.setAttribute("aria-pressed", String(card.dataset.name === template?.name))
      );
      botManner.querySelectorAll(".manner").forEach((chip) => {
        const on = chip.dataset.value === draft.personality;
        chip.setAttribute("aria-pressed", String(on));
        chip.setAttribute("aria-checked", String(on));
      });
    }

    function paintCreator(bounce = false) {
      document.getElementById("creator").style.setProperty("--bot", draft.color);
      paintCaption();
      botColors.querySelectorAll(".swatch[data-color]").forEach((el) => el.setAttribute("aria-checked", String(el.dataset.color === draft.color)));
      const own = !BOT_COLORS.includes(draft.color);
      customColor.setAttribute("aria-checked", String(own));
      customColor.style.setProperty("--swatch", own ? draft.color : "var(--soft)");
      colorInput.value = draft.color;
      [[botEyes, "eyes"]].forEach(([holder, key]) =>
        holder.querySelectorAll(".shape").forEach((el) => {
          el.setAttribute("aria-checked", String(el.dataset.value === draft[key]));
          const shape = key === "eyes" ? "circle" : draft.shape; // eyes read best on a round face
          const sample = { id: "0", color: draft.color, shape, eyes: draft.eyes, hat: "none", [key]: el.dataset.value };
          setHTML(el, botSvg(sample, 28));
        })
      );
      botShapes.querySelectorAll(".shape").forEach((el) => {
        el.setAttribute("aria-checked", String(el.dataset.shape === draft.shape));
        setHTML(el, botSvg({ id: "0", color: draft.color, shape: el.dataset.shape }, 30));
      });
      const previous = botPreview.querySelector("svg");
      botPreview.innerHTML = botSvg(draftBot(), 46, "look");
      const next = botPreview.querySelector("svg");
      next._eyes = previous?._eyes; // keep the eyes where they were looking
      if (bounce) next.classList.add("bounce");
      botSave.disabled = !botName.value.trim();
      renderTopbar();
      wake();
    }

    botName.addEventListener("input", () => {
      botSave.disabled = !botName.value.trim();
      paintCaption();
      renderTopbar();
    });
    botInstructions.addEventListener("input", paintCaption);

    function openCreator({ bot = null } = {}) {
      if (bot === MISSING_BOT) bot = null;
      if (!creatorOpen()) draft.returnTo = currentTaskId;
      closeTaskMenu();
      draft.id = bot?.id || null;
      draft.color = bot?.color || "#3b82f6";
      draft.shape = bot?.shape || "circle";
      draft.eyes = bot?.eyes || "classic";
      draft.hat = bot?.hat || "none";
      draft.personality = (bot && appSettings?.agents?.[bot.id]?.personality) || "";
      setCreatorTab("look");
      botName.value = bot?.name || "";
      document.getElementById("botJob").value = (bot && appSettings?.agents?.[bot.id]?.job) || "";
      botInstructions.value = (bot && appSettings?.agents?.[bot.id]?.instructions) || "";
      botSave.textContent = bot ? "Save changes" : "Create bot";
      setText(document.getElementById("botHeading"), bot ? "Edit bot" : "New bot");
      botDelete.hidden = !bot;
      botDelete.textContent = "Delete";
      botDelete.classList.remove("armed");
      botCancel.hidden = !agents.length;
      suggestions.hidden = !!bot;
      currentTaskId = null;
      flight = null;
      chatInner.innerHTML = "";
      document.body.classList.remove("chat-mode");
      document.body.classList.add("view-creator");
      renderSidebar();
      paintSelection();
      paintCreator();
      if (isNarrow()) setSidebarCollapsed(true, false);
      botName.focus({ preventScroll: true });
    }

    function closeCreator() {
      document.body.classList.remove("view-creator");
    }

    createBotBtn.addEventListener("click", () => openCreator());
    botCancel.addEventListener("click", () => {
      if (tasks.some((t) => t.id === draft.returnTo)) openTask(draft.returnTo);
      else newTask();
    });

    botForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const name = botName.value.trim();
      if (!name || botSave.disabled) return;
      const { color, shape, eyes, hat, personality } = draft;
      const job = document.getElementById("botJob").value.trim();
      const details = { name, color, shape, eyes, hat, personality, job, instructions: botInstructions.value.trim() };
      const preview = botPreview.getBoundingClientRect(); // measured while it is still on screen
      botSave.disabled = true;
      try {
        if (draft.id) {
          syncBots(await api("PUT", "/api/agents", { [draft.id]: details }));
          botCancel.click();
        } else {
          const data = await api("POST", "/api/agents", details);
          syncBots(data);
          teamMode = false;
          openBot(agentById(data.created_id));
          react(data.created_id, "burst", 750, 40);
          react(data.created_id, "happy", 1500, 790);
          confetti(preview, color);
          peep(Number(data.created_id), 4);
        }
      } catch (err) {
        toast(err.message);
        botSave.disabled = false;
      }
    });

    // Deleting takes a second click, so it can't happen by accident
    botDelete.addEventListener("click", async () => {
      if (!botDelete.classList.contains("armed")) {
        botDelete.classList.add("armed");
        botDelete.textContent = "Click again to delete";
        setTimeout(() => {
          botDelete.classList.remove("armed");
          botDelete.textContent = "Delete";
        }, 3500);
        return;
      }
      try {
        syncBots(await api("DELETE", `/api/agents/${draft.id}`));
        toast("Bot deleted. Its chats are still in the list.");
        if (agents.length) newTask();
        else openCreator();
      } catch (err) {
        toast(err.message);
      }
    });

    // The server's settings are the source of truth for which bots exist
    function syncBots(data) {
      appSettings = data;
      const known = new Map(agents.map((a) => [a.id, a]));
      const next = Object.entries(data.agents || {})
        .sort((x, y) => Number(x[0]) - Number(y[0]))
        .map(([id, cfg]) =>
          Object.assign(known.get(id) || { id, dataset: { id } }, { name: cfg.name, color: cfg.color, shape: cfg.shape, eyes: cfg.eyes, hat: cfg.hat })
        );
      agents.splice(0, agents.length, ...next);
      if (!agents.includes(activeAgent)) activeAgent = agents[0] || MISSING_BOT;
      if (!teamLoaded && data.team) {
        teamLoaded = true;
        if (data.team.members.length > 1) {
          teamIds = new Set(data.team.members);
          leadId = data.team.lead || data.team.members[0];
        }
      }
      teamIds = new Set([...teamIds].filter((id) => agents.some((a) => a.id === id)));
      if (!teamIds.has(leadId)) leadId = [...teamIds][0] || activeAgent.id;
      if (teamMode && teamIds.size < 2) teamMode = false;
      teamRows.innerHTML = "";
      teamRowEls.clear();
      paintSelection();
    }

    /* ---------- Bot animation ----------
       Fifteen states. A state is a pose for the two eyes and the body, and every
       change of state morphs from the last drawn pose to the new one. Where the
       eyes look is a spring, so it stays fluid in every state. */
    const EYE_STIFFNESS = 150;
    const EYE_DAMPING = 19; // below 2 * sqrt(stiffness), so there is a slight overshoot
    const POINTER_IDLE_MS = 2600;
    const SLEEP_AFTER_MS = 45000;
    const MORPH_MS = 320;
    const BLINK_MS = 300;

    let pointer = null;
    let pointerMovedAt = -Infinity;
    let lastTyped = -Infinity;
    let lastActivity = performance.now();
    let draggingFiles = false;
    let frame = 0;
    let lastFrame = 0;
    let napTimer = 0;

    const bar = (x, length = 3.4, width = 3.8) => [x, -length / 2, x, 0, x, length / 2, width];
    const dot = (x, y, width = 4.4) => [x, y, x, y, x + 0.01, y, width];
    const arc = (x, half, bend, width = 2.8, y = 0) => [x - half, y, x, y + bend, x + half, y, width];
    const CENTRE = { u: 0, v: 0 };
    const zigzag = (t) => Math.abs((((t % 1) + 1) % 1) * 4 - 2) - 1; // -1..1

    // v: left eye (7), right eye (7), tilt, body x, y, scale x, scale y, spin, gaze reach
    function pose(left, right, { tilt = 14, x = 0, y = 0, sx = 1, sy = 1, spin = 0, reach = 1, gaze = null } = {}) {
      return { v: [...left, ...right, tilt, x, y, sx, sy, spin, reach], gaze };
    }

    // T is the running clock, t the seconds since this state began
    const BOT_STATES = {
      idle: () => pose(bar(-4.1), bar(4.1)),
      listening: (T) => pose(bar(-4.1, 4.4), bar(4.1, 4.4), { tilt: 6, sy: 1 + Math.sin(T * 3) * 0.014, reach: 0.9 }),
      thinking: (T) =>
        pose(dot(-4.4, Math.sin(T * 6) * 1.9), dot(4.4, Math.sin(T * 6 - 1.5) * 1.9), {
          tilt: 0, reach: 0.8, gaze: { u: Math.sin(T * 1.3) * 0.55, v: -0.55 },
        }),
      writing: (T) => {
        const hop = Math.abs(Math.sin(T * 7));
        return pose(bar(-4.1, 1.2, 4), bar(4.1, 1.2, 4), {
          tilt: 0, y: -hop * 1.8, sx: 1 + (1 - hop) * 0.05, sy: 1 - (1 - hop) * 0.05, reach: 0.85, gaze: { u: zigzag(T * 0.8) * 0.65, v: 0.3 },
        });
      },
      alert: (T) => {
        const p = (T % 1.5) / 1.5;
        const hop = p < 0.3 ? Math.sin((p / 0.3) * Math.PI) : 0;
        const land = p >= 0.3 && p < 0.44 ? Math.sin(((p - 0.3) / 0.14) * Math.PI) : 0;
        return pose(bar(-4.6, 4.6, 4.6), bar(4.6, 4.6, 4.6), {
          tilt: 0, y: -hop * 4.5, sx: 1 - hop * 0.05 + land * 0.1, sy: 1 + hop * 0.07 - land * 0.1, reach: 0.6, gaze: { u: 0, v: -0.15 },
        });
      },
      exclamation: (T, t) => pose([0, -6.8, 0, -3.9, 0, -1, 4.4], dot(0, 4.9, 4.8), { tilt: 0, x: Math.sin(t * 32) * 1.8 * Math.exp(-t * 3), gaze: CENTRE }),
      wide: () => pose(bar(-5, 3.4, 5.8), bar(5, 3.4, 5.8), { tilt: 3, sx: 1.05, sy: 1.05, reach: 0.65 }),
      wink: (T, t) => pose(bar(-4.4, 3.8), arc(4.6, 2.7, -3.4, 2.8, 0.6), { tilt: 6, reach: 0.65 }),
      happy: (T) => pose(arc(-4.7, 2.7, -4.4, 2.9, 1.2), arc(4.7, 2.7, -4.4, 2.9, 1.2), { tilt: 0, y: -Math.abs(Math.sin(T * 8)) * 1.8, reach: 0.45 }),
      burst: (T, t) => {
        const s = Math.sin(Math.min(t / 0.7, 1) * Math.PI);
        return pose(dot(-4.4 - s * 2.4, 0, 4 + s * 2.6), dot(4.4 + s * 2.4, 0, 4 + s * 2.6), { tilt: 0, sx: 1 + s * 0.15, sy: 1 + s * 0.15, gaze: CENTRE });
      },
      sleep: (T) => {
        const breath = Math.sin(T * 1.5);
        return pose(arc(-4.6, 2.5, 2, 2, 0.6), arc(4.6, 2.5, 2, 2, 0.6), { tilt: 0, y: breath * 0.5, sx: 1 - breath * 0.018, sy: 1 + breath * 0.03, gaze: { u: 0.1, v: 0.4 } });
      },
      sad: () => pose([-6.8, 1.2, -4.5, -0.2, -2.4, -1.2, 2.9], [2.4, -1.2, 4.5, -0.2, 6.8, 1.2, 2.9], { tilt: 0, y: 0.8, sy: 0.96, reach: 0.7, gaze: { u: 0, v: 0.55 } }),
    };
    const CALM_STATES = new Set(["idle", "wide", "sad"]); // nothing moves on its own
    const BLINKING_STATES = new Set(["idle", "listening", "writing"]);

    // Extra pieces some states draw around the eyes
    function stateFx(state, T, t, color, fit) {
      if (state === "burst") {
        const p = Math.min(t / 0.75, 1);
        return Array.from({ length: 9 }, (_, i) => {
          const a = (i / 9) * Math.PI * 2 + 0.3;
          const r = 15 + p * 13;
          return `<circle class="spark" cx="${n2(20 + Math.cos(a) * r)}" cy="${n2(20 + Math.sin(a) * r)}" r="${n2(2.4 * (1 - p))}" fill="${i % 2 ? color : "#f59e0b"}"/>`;
        }).join("");
      }
      if (state === "sleep") {
        return [0, 0.5]
          .map((offset) => {
            const p = (T * 0.38 + offset) % 1;
            return `<path class="zed" d="M0 0h5l-5 5h5" opacity="${n2(Math.sin(p * Math.PI))}" transform="translate(${n2(30 + p * 8)} ${n2(7 - p * 13)}) scale(${n2(0.55 + p * 0.55)})"/>`;
          })
          .join("");
      }
      return "";
    }

    const toolState = (name) => (["shell", "write", "edit", "sandbox"].includes(name) ? "writing" : "thinking");
    const needsApproval = (parts) =>
      !!parts?.some((p) => (p.type === "tool" && p.status === "approval") || (p.type === "chat" && needsApproval(p.items)));

    // What a reply in progress is doing, judged from its parts
    function partsState(parts, canWrite) {
      if (needsApproval(parts)) return "alert";
      const running = [...(parts || [])].reverse().find((p) => p.type === "tool" && p.status === "running");
      if (running) return toolState(running.name);
      return canWrite && parts?.[parts.length - 1]?.type === "text" ? "writing" : "thinking";
    }

    // bot id -> state, for the bots working right now
    function computeLive() {
      const live = new Map();
      if (!currentRun) return live;
      const task = tasks.find((x) => x.id === currentRun.taskId);
      const m = task?.messages[task.messages.length - 1];
      if (!m) return live;
      if (m.role === "user") live.set(String(task.agentId), "thinking");
      else if (m.role === "agent") {
        live.set(String(m.agentId), partsState(m.parts, true));
        (m.parts || []).forEach((p) => p.type === "chat" && p.typing != null && live.set(String(p.typing), "writing"));
      }
      else if (!m.finishedAt) {
        const lead = String(m.leadId);
        (m.subtasks || []).forEach((st) => {
          if (st.status === "running" || needsApproval(st.parts)) live.set(String(st.agentId), partsState(st.parts, true));
        });
        (m.discussions || []).forEach((room) => {
          if (!room.closed && room.typingAgentId != null) live.set(String(room.typingAgentId), "writing");
        });
        (m.chats || []).forEach((chat) => chat.typing != null && live.set(String(chat.typing), "writing"));
        if (m.final) live.set(lead, partsState(m.final.parts, true));
        else if (needsApproval(m.leadParts)) live.set(lead, "alert");
        else if (!live.has(lead)) live.set(lead, partsState(m.leadParts, false));
      }
      return live;
    }

    const playing = (list, now) => list?.filter((r) => r.start <= now && r.end > now).pop()?.state;

    function stateOf(svg, ctx) {
      if (svg.classList.contains("asleep")) return "sleep";
      if (svg.dataset.state) return svg.dataset.state;
      const id = svg.dataset.bot;

      if (svg.closest(".msg-avatar")) {
        const msg = svg.closest(".msg-agent");
        const reaction = playing(msg?._reactions, ctx.now);
        if (reaction) return reaction;
        const mood = msg?.dataset.mood;
        if (mood === "waiting") return "alert";
        if (mood === "failed") return "sad";
        if (mood !== "working") return "idle";
        const m = msg._message;
        if (!m) return "thinking";
        return m.role === "team" ? ctx.live.get(String(m.leadId)) || "thinking" : partsState(m.parts, true);
      }
      const subtask = svg.closest(".subtask-head")?.parentElement?._subtask;
      if (subtask) return subtask.status === "running" ? partsState(subtask.parts, true) : "idle";
      if (svg.closest(".room-typing")) return "writing";
      if (svg.closest(".room-msg, .followup-callout")) return "idle";
      const row = svg.closest(".task-item");
      if (row) return currentRun?.taskId === row.dataset.taskId ? ctx.live.get(id) || "idle" : "idle";

      const reaction = playing(reactions.get(id), ctx.now);
      if (reaction) return reaction;
      if (ctx.live.has(id)) return ctx.live.get(id);
      const addressed = ctx.selected.has(id);
      if (draggingFiles && addressed) return "wide";
      if (ctx.spot && addressed) return "listening";
      return ctx.asleep ? "sleep" : "idle";
    }

    function wake() {
      if (frame) return;
      clearTimeout(napTimer);
      lastFrame = 0;
      frame = requestAnimationFrame(tick);
    }

    // Anyone doing anything keeps the bots up; if they were dozing they start awake
    function stirred() {
      const now = performance.now();
      if (now - lastActivity > SLEEP_AFTER_MS) selectedAgents().forEach((a) => react(a.id, "wide", 650));
      lastActivity = now;
    }

    window.addEventListener("pointermove", (e) => {
      stirred();
      pointer = { x: e.clientX, y: e.clientY };
      pointerMovedAt = performance.now();
      wake();
    });
    ["keydown", "pointerdown"].forEach((type) => window.addEventListener(type, () => (stirred(), wake()), true));
    const losePointer = () => {
      pointer = null;
      draggingFiles = false;
      wake();
    };
    document.documentElement.addEventListener("pointerleave", losePointer);
    window.addEventListener("blur", losePointer);
    // Poke a big bot and it reacts. Keep poking and it looks sad.
    const pokes = new Map(); // bot id -> times of the latest pokes

    function poke(id) {
      const now = performance.now();
      const recent = [...(pokes.get(id) || []).filter((at) => now - at < 2500), now];
      pokes.set(id, recent);
      if (recent.length >= 5) {
        pokes.delete(id);
        react(id, "sad", 1600);
        return peep(Number(id), 5);
      }
      react(id, pickOne(["wink", "happy", "wide", "burst"]), 900);
      peep(Number(id));
    }

    document.addEventListener("click", (e) => {
      const svg = e.target.closest?.(".stage-faces, .creator-preview, .ob-faces, .peek") && e.target.closest("svg.bot");
      if (svg) poke(svg.dataset.bot);
    });

    /* the "peep": two or more tiny rising chirps, a different pitch for each bot */
    const SOUND_KEY = "peepbot-sound";
    let soundOn = readJSON(SOUND_KEY, true) !== false;
    let audio = null;

    function peep(seed = 0, count = 2) {
      if (!soundOn) return;
      try {
        audio ||= new (window.AudioContext || window.webkitAudioContext)();
        if (audio.state === "suspended") audio.resume();
        const base = 820 + (seed % 7) * 75;
        for (let i = 0; i < count; i++) {
          const at = audio.currentTime + i * 0.11;
          const tone = audio.createOscillator();
          const volume = audio.createGain();
          tone.frequency.setValueAtTime(base * (1 + i * 0.14), at);
          tone.frequency.exponentialRampToValueAtTime(base * (1.45 + i * 0.14), at + 0.07);
          volume.gain.setValueAtTime(0.0001, at);
          volume.gain.exponentialRampToValueAtTime(0.06, at + 0.012);
          volume.gain.exponentialRampToValueAtTime(0.0001, at + 0.09);
          tone.connect(volume).connect(audio.destination);
          tone.start(at);
          tone.stop(at + 0.1);
        }
      } catch {
        // no sound on this machine: carry on quietly
      }
    }

    const soundBtn = document.getElementById("soundBtn");
    function paintSound() {
      soundBtn.setAttribute("aria-pressed", String(soundOn));
      soundBtn.title = soundOn ? "Sounds are on" : "Sounds are off";
    }
    soundBtn.addEventListener("click", () => {
      soundOn = !soundOn;
      writeJSON(SOUND_KEY, soundOn);
      paintSound();
      peep(3);
    });
    paintSound();

    // A short shower of paper when a new bot arrives
    function confetti(from, color) {
      if (reducedMotion || !from?.width) return;
      const x = from.left + from.width / 2;
      const y = from.top + from.height / 2;
      const colors = [color, "#f5b301", "#ec4899", "#3b82f6", "#43b872"];
      for (let i = 0; i < 34; i++) {
        const bit = elem("span", "confetti");
        bit.style.left = `${x}px`;
        bit.style.top = `${y}px`;
        bit.style.background = colors[i % colors.length];
        document.body.appendChild(bit);
        const angle = Math.random() * Math.PI * 2;
        const far = 50 + Math.random() * 130;
        const dx = Math.cos(angle) * far;
        const dy = Math.sin(angle) * far * 0.8;
        bit.animate(
          [
            { transform: "translate(0, 0) rotate(0deg)", opacity: 1 },
            { transform: `translate(${dx}px, ${dy}px) rotate(${Math.random() * 360}deg)`, opacity: 1, offset: 0.6 },
            { transform: `translate(${dx * 1.1}px, ${dy + 90}px) rotate(${Math.random() * 720}deg)`, opacity: 0 },
          ],
          { duration: 900 + Math.random() * 500, easing: "cubic-bezier(0.2, 0.6, 0.4, 1)", fill: "forwards" }
        ).onfinish = () => bit.remove();
      }
    }

    // Roughly where the text cursor is, so bots can read along while you type
    function typingSpot() {
      const r = input.getBoundingClientRect();
      const line = input.value.slice(input.value.lastIndexOf("\n") + 1).length;
      const along = Math.min(line * 7.5, r.width - 12);
      return { x: getComputedStyle(input).direction === "rtl" ? r.right - along : r.left + along, y: r.top + r.height / 2 };
    }

    // Where a bot with nothing scripted wants to look: u and v from -1 to 1
    function gaze(svg, rect, now, spot) {
      if (reducedMotion) return REST_GAZE;
      const target = spot || (pointer && now - pointerMovedAt < POINTER_IDLE_MS ? pointer : null);
      if (target) {
        const dx = target.x - (rect.left + rect.width / 2);
        const dy = target.y - (rect.top + rect.height / 2);
        const distance = Math.hypot(dx, dy) || 1;
        const pull = Math.tanh(distance / 130); // soft near the face, never jumps
        return { u: (dx / distance) * pull, v: (dy / distance) * pull };
      }
      // nothing to watch: wander anywhere on the face, each bot on its own clock
      const idle = (svg._idle ||= { ...REST_GAZE, until: now + 600 + Math.random() * 2000 });
      if (now >= idle.until) {
        // move to a clearly different place, sometimes right across the face
        const from = Math.atan2(idle.v, idle.u);
        const angle = from + Math.PI * (0.5 + Math.random());
        const far = 0.35 + Math.sqrt(Math.random()) * 0.65;
        idle.u = Math.cos(angle) * far;
        idle.v = Math.sin(angle) * far;
        idle.until = now + 900 + Math.random() * 2600;
      }
      return idle;
    }

    // 0 = open, 1 = shut: lids drop quickly and open a little more slowly
    function blinkAmount(svg, now) {
      svg._blinkAt ||= now + 800 + Math.random() * 5000;
      if (now >= svg._blinkAt) {
        const double = !svg._doubled && Math.random() < 0.16;
        svg._doubled = double;
        svg._blinkStart = now;
        svg._blinkAt = now + (double ? 420 : 2600 + Math.random() * 5200);
      }
      const p = (now - (svg._blinkStart ?? -Infinity)) / BLINK_MS;
      if (p >= 1) return 0;
      return p < 0.36 ? (p / 0.36) ** 2 : (1 - (p - 0.36) / 0.64) ** 3;
    }

    /* ---------- Things that are worn move too ----------
       Each has its own gentle habit (idle), and all of them are on a loose spring:
       they trail the body when it hops, lean the way the eyes look and wobble when
       something happens. `pivot` is the point each one rocks around. */
    const wave = (T, speed, size) => Math.sin(T * speed) * size;
    const WEAR_MOTION = {
      party: { pivot: [0, 2.5], idle: (T) => ({ turn: wave(T, 3.1, 7) }) },
      crown: { pivot: [0, 3], idle: (T) => ({ turn: wave(T, 1.7, 3.5), lift: -Math.abs(wave(T, 2.6, 1.8)) }) },
      cap: { pivot: [0, 3.5], idle: (T) => ({ turn: wave(T, 1.5, 5), lift: -Math.max(0, wave(T, 3, 1)) }) },
      headphones: { pivot: [0, 8], idle: (T) => ({ turn: wave(T, 2.4, 3.5), lift: -Math.abs(wave(T, 4.8, 1.3)), wide: 1 + wave(T, 4.8, 0.025) }) },
      bow: { pivot: [8.5, 2], idle: (T) => ({ turn: wave(T, 5, 10), wide: 1 + wave(T, 5, 0.07) }) },
      sprout: { pivot: [0, 0], idle: (T) => ({ turn: wave(T, 2.3, 13) + wave(T, 5.7, 3) }) },
      halo: { pivot: [0, -7], idle: (T) => ({ turn: wave(T, 1.2, 7), lift: wave(T, 2.2, 1.8) - 0.8 }) },
      glasses: { pivot: [0, 0], idle: (T) => ({ turn: wave(T, 1.4, 3), lift: wave(T, 2.1, 0.45) }) },
    };
    const within = (value, low, high) => Math.min(high, Math.max(low, value));

    function moveWear(svg, bodyY, eyes, T, dt, jolt) {
      const kind = svg.dataset.wear;
      const motion = WEAR_MOTION[kind];
      if (!motion) return false;
      const part = (svg._wearPart ||= svg.querySelector(kind === "glasses" ? ".specs" : ".hat"));
      if (!part) return false;
      // every bot keeps its own time, so a row of them doesn't sway in step
      const s = (svg._wear ||= { turn: 0, spin: 0, lift: 0, fall: 0, bodyY, offset: Math.random() * 6 });
      s.fall -= (bodyY - s.bodyY) * 9; // the body moves first and the hat catches up
      s.bodyY = bodyY;
      if (jolt) {
        s.spin += (Math.random() < 0.5 ? -1 : 1) * 150;
        s.fall -= 24;
      }
      const lean = eyes.x * 0.9;
      const steps = Math.ceil(dt / (1 / 120));
      const h = dt / steps;
      for (let i = 0; i < steps; i++) {
        s.spin += (130 * (lean - s.turn) - 7 * s.spin) * h;
        s.turn += s.spin * h;
        s.fall += (-150 * s.lift - 8 * s.fall) * h;
        s.lift += s.fall * h;
      }
      const idle = motion.idle(T + s.offset);
      const turn = within(s.turn + (idle.turn || 0), -30, 30);
      const lift = within(s.lift + (idle.lift || 0), -7, 3.5);
      const wide = idle.wide || 1;
      const [px, py] = motion.pivot;
      const move = `translate(${n2(px)} ${n2(py + lift)}) rotate(${n2(turn)}) scale(${wide.toFixed(3)} 1) translate(${n2(-px)} ${n2(-py)})`;
      // a hat sits on top of the head; glasses stay with the eyes
      part.setAttribute("transform", kind === "glasses" ? move : `translate(20 ${HAT_TOP[svg.dataset.shape] ?? 2}) ${move}`);
      return true;
    }

    function drawBot(svg, v, eyes, shut) {
      const kind = svg.dataset.shape;
      const fit = POSE_FIT[kind] || [1, 1];
      const parts = (svg._parts ||= {
        rig: svg.querySelector(".rig"),
        eyes: svg.querySelector(".eyes"),
        tilt: svg.querySelector(".tilt"),
        paths: svg.querySelectorAll(".eye"),
        fx: svg.querySelector(".fx"),
      });
      [v.slice(0, 7), v.slice(7, 14)].forEach((pose, i) => {
        let eye = styleEye(pose, svg.dataset.eyes);
        if (shut) {
          // morph toward a closed lid at the same place
          const x = (eye[0] + eye[4]) / 2;
          const y = (eye[1] + eye[5]) / 2;
          const lid = [x - 2.3, y, x, y + 0.2, x + 2.3, y, 1.7];
          eye = eye.map((value, k) => value + (lid[k] - value) * shut);
        }
        parts.paths[i].setAttribute("d", eyePath(eye, fit));
        parts.paths[i].setAttribute("stroke-width", n2(eye[6]));
      });
      const [tilt, x, y, sx, sy, spin] = v.slice(14, 20);
      parts.tilt.setAttribute("transform", `rotate(${n2(tilt)} ${EYE_X} 20)`);
      parts.rig.setAttribute("transform", `translate(${n2(20 + x)} ${n2(20 + y)}) rotate(${n2(spin)}) scale(${sx.toFixed(3)} ${sy.toFixed(3)}) translate(-20 -20)`);

      const speed = Math.hypot(eyes.vx, eyes.vy);
      const stretch = Math.min(speed / 260, 0.18); // along the direction of travel
      const angle = (Math.atan2(eyes.vy, eyes.vx) * 180) / Math.PI || 0;
      const turn = 1 - Math.min(Math.abs(eyes.x) / 55, 0.16); // narrower toward the side, like on a ball
      parts.eyes.setAttribute(
        "transform",
        `translate(${n2(eyes.x + 20)} ${n2(eyes.y + 20)}) rotate(${n2(angle)}) ` +
          `scale(${(1 + stretch).toFixed(3)} ${(1 - stretch * 0.55).toFixed(3)}) rotate(${n2(-angle)}) ` +
          `scale(${turn.toFixed(3)} 1) translate(-20 -20)`
      );
    }

    function tick(now) {
      frame = 0;
      const dt = lastFrame ? Math.min((now - lastFrame) / 1000, 1 / 20) : 1 / 60;
      lastFrame = now;
      const ctx = {
        now,
        spot: now - lastTyped < 1500 ? typingSpot() : null,
        live: computeLive(),
        selected: new Set(selectedAgents().map((a) => a.id)),
        asleep: !currentRun && now - lastActivity > SLEEP_AFTER_MS,
      };

      // read every position first, then write, so the page is laid out only once
      const visible = [];
      document.querySelectorAll("svg.bot").forEach((svg) => {
        if (!svg.getClientRects().length) return; // hidden
        const rect = svg.getBoundingClientRect();
        if (rect.bottom < 0 || rect.top > innerHeight) return; // scrolled away
        visible.push([svg, rect, stateOf(svg, ctx)]);
      });

      let moving = false;
      let dozing = false;
      let swaying = false; // someone is wearing something that moves
      let due = now + 4000;
      visible.forEach(([svg, rect, state]) => {
        const shape = BOT_SHAPES[svg.dataset.shape] || BOT_SHAPES.circle;
        // a surprise, a wink or a cheer shakes whatever the bot is wearing
        const jolt = svg._state !== undefined && svg._state !== state && ["happy", "burst", "wink", "wide", "alert", "exclamation", "sad"].includes(state);
        if (svg._state !== state) {
          svg._from = svg._pose || null;
          svg._state = state;
          svg._since = now;
          svg.dataset.anim = state;
        }
        // with reduced motion each state is a single still picture
        const T = reducedMotion ? 0.35 : now / 1000;
        const t = reducedMotion ? 0.35 : (now - svg._since) / 1000;
        const target = (BOT_STATES[state] || BOT_STATES.idle)(T, t);
        const p = reducedMotion || !svg._from ? 1 : Math.min((now - svg._since) / MORPH_MS, 1);
        const k = p * p * (3 - 2 * p);
        const v = p < 1 ? target.v.map((value, i) => svg._from[i] + (value - svg._from[i]) * k) : target.v;
        svg._pose = v;

        const want = target.gaze || gaze(svg, rect, now, ctx.spot);
        const offset = eyeOffset(shape, want.u, want.v);
        const tx = offset.x * v[20];
        const ty = offset.y * v[20];
        const eyes = (svg._eyes ||= { ...eyeOffset(shape, REST_GAZE.u, REST_GAZE.v), vx: 0, vy: 0 });
        eyes.vx ||= 0;
        eyes.vy ||= 0;
        if (reducedMotion) {
          Object.assign(eyes, { x: tx, y: ty, vx: 0, vy: 0 });
        } else {
          // small fixed steps keep the spring stable on slow frames
          const steps = Math.ceil(dt / (1 / 120));
          const h = dt / steps;
          for (let i = 0; i < steps; i++) {
            eyes.vx += (EYE_STIFFNESS * (tx - eyes.x) - EYE_DAMPING * eyes.vx) * h;
            eyes.vy += (EYE_STIFFNESS * (ty - eyes.y) - EYE_DAMPING * eyes.vy) * h;
            eyes.x += eyes.vx * h;
            eyes.y += eyes.vy * h;
          }
        }
        if (Math.hypot(eyes.vx, eyes.vy) < 0.15 && Math.abs(tx - eyes.x) < 0.03 && Math.abs(ty - eyes.y) < 0.03) {
          Object.assign(eyes, { x: tx, y: ty, vx: 0, vy: 0 });
        } else {
          moving = true;
        }

        const shut = !reducedMotion && BLINKING_STATES.has(state) ? blinkAmount(svg, now) : 0;
        drawBot(svg, v, eyes, shut);
        if (!reducedMotion && moveWear(svg, v[16], eyes, T, dt, jolt)) swaying = true;
        const fx = stateFx(state, T, t, svg.querySelector(".bot-body").getAttribute("fill"), POSE_FIT[svg.dataset.shape] || [1, 1]);
        if (fx || svg._fx) svg._parts.fx.innerHTML = fx;
        svg._fx = !!fx;

        if (p < 1 || shut) moving = true;
        else if (state === "sleep") dozing = true;
        else if (!CALM_STATES.has(state)) moving = true;
        if (svg._idle && !target.gaze) due = Math.min(due, svg._idle.until);
        if (BLINKING_STATES.has(state) && svg._blinkAt) due = Math.min(due, svg._blinkAt);
      });

      if (reducedMotion) return;
      if (moving || ctx.spot) {
        frame = requestAnimationFrame(tick);
        return;
      }
      // nothing is moving: sleep until the next glance, blink, reaction or nap time
      if (pointer && now - pointerMovedAt < POINTER_IDLE_MS) due = Math.min(due, pointerMovedAt + POINTER_IDLE_MS);
      reactions.forEach((list) => list.forEach((r) => [r.start, r.end].forEach((at) => at > now && (due = Math.min(due, at)))));
      if (!ctx.asleep) due = Math.min(due, lastActivity + SLEEP_AFTER_MS + 20);
      // breathing while asleep only needs a low frame rate
      // swaying only needs a modest frame rate
      napTimer = setTimeout(wake, swaying ? 33 : dozing ? 66 : Math.max(60, due - now));
    }

    /* ---------- Status badges ---------- */
    const BADGE_LABELS = { working: "Working", attention: "Needs your approval", unread: "New reply" };

    function setBadge(host, status) {
      if (!host) return;
      let badge = host.querySelector(":scope > .badge");
      if (!status || status === "working") return badge?.remove();
      if (!badge) {
        badge = document.createElement("span");
        badge.className = "badge";
        badge.setAttribute("role", "img");
        if (host.classList.contains("task-item")) host.insertBefore(badge, host.querySelector(".task-more"));
        else host.appendChild(badge);
      }
      if (badge.dataset.status === status) return;
      badge.dataset.status = status;
      badge.title = BADGE_LABELS[status];
      badge.setAttribute("aria-label", BADGE_LABELS[status]);
      badge.textContent = status === "attention" ? "!" : "";
    }

    function paintStatus() {
      const live = computeLive();
      const asks = [...live.values()].includes("alert");
      const statusOf = (id) => {
        const state = live.get(id);
        if (state) return state === "alert" ? "attention" : "working";
        return tasks.some((t) => t.unread && !t.team && String(t.agentId) === id) ? "unread" : "";
      };
      botList.querySelectorAll(".bot-row").forEach((row) => setBadge(row.querySelector(".bot-avatar"), statusOf(row.dataset.id)));
      taskList.querySelectorAll(".task-item").forEach((row) => {
        const task = tasks.find((t) => t.id === row.dataset.taskId);
        const running = currentRun && currentRun.taskId === row.dataset.taskId;
        setBadge(row, running ? (asks ? "attention" : "working") : task?.unread ? "unread" : "");
      });
      chatInner.querySelectorAll(".msg-agent").forEach((msg) => {
        const mood = msg.dataset.mood;
        setBadge(msg.querySelector(".msg-avatar"), mood === "waiting" ? "attention" : mood === "working" ? "working" : "");
      });
      document.title = asks ? "(!) Needs you · Peep Bot" : "Peep Bot";
      wake();
    }

    /* ---------- Sidebar ---------- */
    const isNarrow = () => window.matchMedia("(max-width: 760px)").matches;

    function setSidebarCollapsed(collapsed, persist = true) {
      document.body.classList.toggle("sidebar-collapsed", collapsed);
      if (persist) writeJSON(SIDEBAR_KEY, collapsed);
    }

    setSidebarCollapsed(isNarrow() || readJSON(SIDEBAR_KEY, false), false);
    document.getElementById("sidebarClose").addEventListener("click", () => {
      setSidebarCollapsed(true);
      document.getElementById("sidebarOpen").focus({ preventScroll: true });
    });
    document.getElementById("sidebarOpen").addEventListener("click", () => setSidebarCollapsed(false));
    document.getElementById("sidebarScrim").addEventListener("click", () => setSidebarCollapsed(true, false));

    /* ---------- Tasks ---------- */
    // Task: { id, title, agentId, agentIds, group, updatedAt, messages: [...] }
    // Agent message: { role: "agent", agentId, text, parts: [{ type: "text" | "tool", ... }], error }
    let tasks = []; // filled from the app server by loadHistory()
    let currentTaskId = null;

    // Replies that never finished (page closed) shouldn't spin forever
    function stopPendingParts(parts) {
      (parts || []).forEach((p) => {
        if (p.type === "tool" && (p.status === "running" || p.status === "approval")) p.status = "stopped";
        if (p.type === "chat") {
          p.typing = null;
          stopPendingParts(p.items);
        }
      });
    }

    function repairReply(m) {
      stopPendingParts(m.parts);
      m.streaming = false;
      if (m.text == null) m.text = partsText(m) || "No response.";
    }

    function repairTask(t) {
      t.messages.forEach((m) => {
        if (m.role === "agent") repairReply(m);
        if (m.role === "team") {
          stopPendingParts(m.leadParts);
          (m.subtasks || []).forEach((st) => {
            stopPendingParts(st.parts);
            if (st.status === "running") st.status = "stopped";
          });
          stopPendingParts(m.chats);
          (m.discussions || []).forEach((r) => {
            r.typingAgentId = null;
            if (!r.closed) r.closed = true;
          });
          (m.runs || []).forEach(repairReply);
          if (m.final) repairReply(m.final);
          if (!m.finishedAt) {
            m.stopped = true;
            m.phase = "done";
            m.finishedAt = Date.now();
          }
        }
      });
    }

    function partsText(m) {
      return (m.parts || []).filter((p) => p.type === "text").map((p) => p.text).join("\n\n");
    }

    // Chats are saved by the app server in data/tasks, one file per task, so only
    // the task that changed is written and a second window can't wipe the others
    let persistTimer = null;
    const saved = new Map(); // task id -> the JSON last handed to the server
    const pending = new Map(); // task id -> JSON waiting to be written (null = delete)
    const writing = new Set();
    let saveWarned = false;

    function serializeTask(t) {
      return JSON.stringify({
        ...t,
        messages: t.messages.map((m) => ({
          ...m,
          files: m.files?.map(({ name, isImage, fileId }) => ({ name, isImage, fileId })),
        })),
      });
    }

    function persistTasks() {
      clearTimeout(persistTimer);
      persistTimer = null;
      const alive = new Set();
      tasks.forEach((t) => {
        alive.add(t.id);
        const json = serializeTask(t);
        if (saved.get(t.id) !== json) {
          saved.set(t.id, json);
          queueWrite(t.id, json);
        }
      });
      Array.from(saved.keys()).forEach((id) => {
        if (alive.has(id)) return;
        saved.delete(id);
        queueWrite(id, null);
      });
    }

    function queueWrite(id, json) {
      pending.set(id, json);
      if (!writing.has(id)) writeTask(id);
    }

    let leaving = false; // true while the page is closing

    async function sendTask(id, json) {
      const url = `/api/tasks/${id}`;
      const options = {
        method: json === null ? "DELETE" : "PUT",
        headers: json === null ? undefined : { "Content-Type": "application/json" },
        body: json ?? undefined,
      };
      // "keepalive" lets a save finish while the page closes. Browsers only allow a
      // small total of it, so it is used then and only then, with a normal fallback.
      if (leaving && (json?.length ?? 0) < 16000) {
        try {
          return await fetch(url, { ...options, keepalive: true });
        } catch {
          // allowance used up: send it the ordinary way
        }
      }
      return fetch(url, options);
    }

    // One write per task at a time, so an older version can never land last
    async function writeTask(id) {
      writing.add(id);
      while (pending.has(id)) {
        const json = pending.get(id);
        pending.delete(id);
        try {
          const res = await sendTask(id, json);
          await res.text(); // finish the reply so the connection is released
          if (!res.ok) throw new Error(`Saving failed (${res.status})`);
          saveWarned = false;
        } catch (err) {
          console.error(err);
          saved.set(id, ""); // try again on the next save
          if (!saveWarned) toast("Couldn't save chat history. Is the app still running?");
          saveWarned = true;
          break;
        }
      }
      writing.delete(id);
    }

    window.addEventListener("pagehide", () => {
      leaving = true;
      if (persistTimer) persistTasks();
    });
    window.addEventListener("pageshow", () => (leaving = false));

    async function loadHistory() {
      let stored;
      try {
        stored = (await api("GET", "/api/tasks")).tasks;
      } catch (err) {
        toast(err.message);
        renderSidebar();
        return;
      }
      stored.forEach((t) => {
        repairTask(t);
        saved.set(t.id, serializeTask(t));
      });

      // Earlier versions kept chats inside the browser: move them over once
      const old = readJSON(TASKS_KEY, []).filter((t) => t?.id && Array.isArray(t.messages) && !saved.has(t.id));
      old.forEach(repairTask);
      const known = new Set(tasks.map((t) => t.id));
      tasks = [...tasks, ...[...stored, ...old].filter((t) => !known.has(t.id))].sort(
        (x, y) => (y.updatedAt || 0) - (x.updatedAt || 0)
      );
      renderSidebar();

      try {
        for (const t of old) {
          const json = serializeTask(t);
          await api("PUT", `/api/tasks/${t.id}`, JSON.parse(json));
          saved.set(t.id, json);
        }
        localStorage.removeItem(TASKS_KEY);
      } catch (err) {
        console.error(err); // the browser copy stays until every chat is on disk
      }
    }

    function schedulePersist() {
      if (persistTimer) return;
      persistTimer = setTimeout(() => {
        persistTimer = null;
        persistTasks();
      }, 350);
    }

    function makeTitle(text, files) {
      const source = text || files[0]?.name || "Untitled task";
      const clean = source.replace(/\s+/g, " ").trim();
      return clean.length > 48 ? clean.slice(0, 48) + "…" : clean;
    }

    const taskMenu = document.getElementById("taskMenu");
    const taskMenuPinLabel = document.getElementById("taskMenuPinLabel");
    let menuTaskId = null;
    let menuAnchorRow = null;

    function closeTaskMenu() {
      taskMenu.classList.remove("open");
      if (menuAnchorRow) {
        menuAnchorRow.classList.remove("menu-open");
        menuAnchorRow = null;
      }
      menuTaskId = null;
    }

    function openTaskMenu(task, row, btn) {
      if (menuTaskId === task.id && taskMenu.classList.contains("open")) {
        closeTaskMenu();
        return;
      }
      closeTaskMenu();
      menuTaskId = task.id;
      menuAnchorRow = row;
      row.classList.add("menu-open");
      taskMenuPinLabel.textContent = task.pinned ? "Unpin" : "Pin";

      const r = btn.getBoundingClientRect();
      const mh = taskMenu.offsetHeight || 168;
      const mw = taskMenu.offsetWidth || 180;
      const left = Math.min(r.right - 20, window.innerWidth - mw - 10);
      const flip = r.bottom + mh + 10 > window.innerHeight;
      const top = flip ? Math.max(8, r.top - mh - 4) : r.bottom + 4;
      taskMenu.style.left = `${Math.max(8, left)}px`;
      taskMenu.style.top = `${top}px`;
      taskMenu.style.setProperty("--origin", flip ? "bottom left" : "top left");
      void taskMenu.offsetWidth;
      taskMenu.classList.add("open");
    }

    document.addEventListener("click", (e) => {
      if (taskMenu.classList.contains("open") && !taskMenu.contains(e.target) && !e.target.closest(".task-more")) {
        closeTaskMenu();
      }
    });
    taskList.addEventListener("scroll", closeTaskMenu);
    window.addEventListener("resize", closeTaskMenu);

    function startTaskRename(task, row) {
      const titleEl = row.querySelector(".task-title");
      if (!titleEl) return;
      const inputEl = document.createElement("input");
      inputEl.type = "text";
      inputEl.className = "task-title-input";
      inputEl.dir = "auto";
      inputEl.value = task.title;
      titleEl.replaceWith(inputEl);
      inputEl.focus();
      inputEl.select();

      let done = false;
      const finish = (save) => {
        if (done) return;
        done = true;
        const next = inputEl.value.replace(/\s+/g, " ").trim().slice(0, 80);
        if (save && next) {
          task.title = next;
          persistTasks();
        }
        renderSidebar();
      };
      inputEl.addEventListener("click", (e) => e.stopPropagation());
      inputEl.addEventListener("keydown", (e) => {
        e.stopPropagation();
        if (e.key === "Enter") {
          e.preventDefault();
          finish(true);
        } else if (e.key === "Escape") {
          e.preventDefault();
          finish(false);
        }
      });
      inputEl.addEventListener("blur", () => finish(true));
    }

    function exportTaskMarkdown(task) {
      const lines = [`# ${task.title}`, ""];
      task.messages.forEach((m) => {
        if (m.role === "user") {
          lines.push("## You", "");
          if (m.files?.length) lines.push(m.files.map((f) => `- Attached: \`${f.name}\``).join("\n"), "");
          if (m.text) lines.push(m.text, "");
        } else if (m.role === "team") {
          lines.push(`## Team (led by ${getName(agentById(m.leadId))})`, "");
          if (m.subtasks?.length) {
            lines.push("### Subtasks", "");
            m.subtasks.forEach((st) => {
              lines.push(`#### ${getName(agentById(st.agentId))} — ${st.title}`, "");
              const stBody = (st.parts || []).filter((p) => p.type === "text").map((p) => p.text).join("\n\n");
              if (stBody) lines.push(stBody, "");
            });
          }
          if (m.discussions?.length) {
            m.discussions.forEach((r) => {
              lines.push(`### Discussion: ${r.topic}`, "");
              (r.messages || []).forEach((rm) => {
                lines.push(`**${getName(agentById(rm.agentId))}:** ${rm.text}`, "");
              });
            });
          }
          const body = m.final ? m.final.text || partsText(m.final) || m.final.errorText || "" : "";
          if (body) lines.push(body, "");
        } else {
          lines.push(`## ${getName(agentById(m.agentId))}`, "");
          const body = m.text || partsText(m) || m.errorText || "";
          if (body) lines.push(body, "");
        }
      });
      const blob = new Blob([lines.join("\n")], { type: "text/markdown;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `${task.title.replace(/[\\/:*?"<>|]+/g, "").trim().slice(0, 40) || "task"}.md`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }

    taskMenu.addEventListener("click", (e) => {
      const btn = e.target.closest(".task-menu-item");
      if (!btn || !menuTaskId) return;
      const action = btn.dataset.taskAction;
      const task = tasks.find((t) => t.id === menuTaskId);
      const row = menuAnchorRow;
      closeTaskMenu();
      if (!task) return;

      if (action === "pin") {
        task.pinned = !task.pinned;
        persistTasks();
        renderSidebar();
      } else if (action === "rename") {
        if (row) startTaskRename(task, row);
      } else if (action === "export") {
        exportTaskMarkdown(task);
      } else if (action === "delete") {
        deleteTask(task.id);
      }
    });

    function buildTaskRow(task, newId) {
      const item = document.createElement("div");
      item.className = "task-item";
      if (task.id === currentTaskId) item.classList.add("active");
      if (task.id === newId) item.classList.add("new");
      item.setAttribute("role", "listitem");
      item.tabIndex = 0;
      item.title = task.title;
      item.dataset.taskId = task.id;
      item.style.setProperty("--agent", agentColor(task.team ? task.leadId ?? task.agentId : task.agentId));
      if (task.id === currentTaskId) item.setAttribute("aria-current", "page");

      if ((task.team || task.group) && task.agentIds?.length > 1) {
        item.innerHTML = `<span class="task-faces">${task.agentIds.slice(0, 3).map((id) => faceSvg(id, 18, 18, "task-face")).join("")}</span>`;
      } else {
        item.innerHTML = faceSvg(task.agentId, 22, 22, "task-face");
      }

      const title = document.createElement("span");
      title.className = "task-title";
      title.dir = "auto";
      title.textContent = task.title;

      const more = document.createElement("button");
      more.type = "button";
      more.className = "task-more";
      more.setAttribute("aria-label", `Options for ${task.title}`);
      more.setAttribute("aria-haspopup", "menu");
      more.innerHTML = `<svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="2.5" y="9.5" width="5" height="5" rx="1.5"/><rect x="9.5" y="9.5" width="5" height="5" rx="1.5"/><rect x="16.5" y="9.5" width="5" height="5" rx="1.5"/></svg>`;
      more.addEventListener("click", (e) => {
        e.stopPropagation();
        openTaskMenu(task, item, more);
        if (e.detail === 0) focusFirstItem(taskMenu);
      });

      item.append(title, more);
      item.addEventListener("click", () => {
        if (!item.querySelector(".task-title-input")) openTask(task.id);
      });
      item.addEventListener("keydown", (e) => {
        if (e.target !== item || item.querySelector(".task-title-input")) return;
        if (e.key === "Enter") openTask(task.id);
        if (e.key === "Delete") deleteTask(task.id);
      });
      return item;
    }

    function dayGroup(time) {
      if (!time) return "Earlier";
      const today = new Date().setHours(0, 0, 0, 0);
      if (time >= today) return "Today";
      return time >= today - 86400000 ? "Yesterday" : "Earlier";
    }

    function paintRunning() {
      paintStatus();
    }

    // A reply that arrives while you're somewhere else is marked until you open it
    function finishRun(taskId) {
      const task = tasks.find((t) => t.id === taskId);
      const reply = task?.messages[task.messages.length - 1];
      if (reply && reply.role !== "user" && !reply.stopped && !reply.error && !reply.final?.error) {
        peep(Number(reply.leadId ?? reply.agentId) || 0);
      }
      if (!task || (currentTaskId === taskId && !creatorOpen() && !document.hidden)) return;
      task.unread = true;
      persistTasks();
      if (!taskList.querySelector(".task-title-input")) renderSidebar();
      renderBotList();
    }

    function markRead(task) {
      if (!task?.unread) return;
      delete task.unread;
      persistTasks();
    }

    document.addEventListener("visibilitychange", () => {
      if (document.hidden) return;
      markRead(tasks.find((t) => t.id === currentTaskId));
      paintStatus();
    });

    let sidebarPainted = false;

    function renderSidebar(newId = null) {
      closeTaskMenu();
      const scroll = taskList.scrollTop;
      taskList.innerHTML = "";
      taskList.classList.toggle("stagger", !sidebarPainted);
      sidebarPainted = true;

      const section = (title, list) => {
        if (!list.length) return;
        const h = document.createElement("div");
        h.className = "sb-section";
        h.textContent = title;
        taskList.appendChild(h);
        list.forEach((t) => taskList.appendChild(buildTaskRow(t, newId)));
      };

      if (!tasks.length) {
        const empty = document.createElement("div");
        empty.className = "sb-empty";
        empty.textContent = "No chats yet";
        taskList.appendChild(empty);
        return;
      }

      section("Pinned", tasks.filter((t) => t.pinned));
      const regular = tasks.filter((t) => !t.pinned);
      ["Today", "Yesterday", "Earlier"].forEach((g) => section(g, regular.filter((t) => dayGroup(t.updatedAt) === g)));
      Array.from(taskList.children).forEach((el, i) => el.style.setProperty("--i", Math.min(i, 12)));
      taskList.scrollTop = scroll;
      paintRunning();
    }

    function resetComposer() {
      attachedItems = [];
      input.value = "";
      lastTyped = -Infinity;
      autoResize();
      renderAttachments();
      updateSendState();
    }

    function newTask({ keyboard = false } = {}) {
      if (!agents.length && appSettings) return openCreator();
      // Keyboard shortcuts are used constantly, so they skip the entrance animation
      stage.classList.toggle("no-intro", keyboard);
      closeCreator();
      currentTaskId = null;
      flight = null;
      chatInner.innerHTML = "";
      document.body.classList.remove("chat-mode");
      resetComposer();
      renderSidebar();
      paintSelection();
      updateJump();
      if (isNarrow()) setSidebarCollapsed(true, false);
      input.focus();
    }

    function openTask(id) {
      const task = tasks.find((t) => t.id === id);
      if (!task) return;
      closeCreator();
      currentTaskId = id;
      markRead(task);
      flight = null;
      chatInner.innerHTML = "";
      document.body.classList.add("chat-mode");
      animateEnter = false; // saved history appears at once
      task.messages.forEach((m) => renderMessage(m, false));
      animateEnter = true;
      setTeamMode(!!task.team, task.agentIds || [task.agentId], task.leadId);
      currentWorkspace = task.workspace || appSettings?.workspace || currentWorkspace;
      renderProjectChip();
      renderSidebar();
      chat.scrollTop = chat.scrollHeight;
      updateJump();
      if (isNarrow()) setSidebarCollapsed(true, false);
      input.focus();
    }

    function deleteTask(id) {
      const index = tasks.findIndex((t) => t.id === id);
      if (index === -1) return;
      const task = tasks[index];
      const row = taskList.querySelector(`[data-task-id="${id}"]`);
      if (row?.classList.contains("leaving")) return;

      const remove = () => {
        const wasOpen = id === currentTaskId;
        tasks = tasks.filter((t) => t.id !== id);
        persistTasks();
        if (wasOpen) newTask();
        else renderSidebar();
        toast("Task deleted", {
          action: "Undo",
          duration: 7000,
          onAction: () => {
            tasks.splice(Math.min(index, tasks.length), 0, task);
            persistTasks();
            if (wasOpen && currentTaskId === null) openTask(id);
            else renderSidebar(id);
          },
        });
      };

      if (!row || reducedMotion) return remove();
      row.classList.add("leaving");
      setTimeout(remove, 170);
    }

    newTaskBtn.addEventListener("click", () => newTask());

    /* ---------- Menu ---------- */
    const MENU_ITEMS = ".menu-item:not([hidden] .menu-item), .task-menu-item, .team-row:not([hidden] .team-row)";

    function focusFirstItem(menu) {
      menu.querySelector(MENU_ITEMS)?.focus();
    }

    // Arrow keys move through whichever menu is open; Escape returns to its button
    document.addEventListener(
      "keydown",
      (e) => {
        const menu = document.querySelector(".plus-menu.open, .task-menu.open");
        if (!menu || document.activeElement === input) return;
        if (e.key === "Escape") {
          if (!menu.contains(document.activeElement)) return;
          const trigger =
            menu === taskMenu
              ? menuAnchorRow
              : menu.parentElement.querySelector(":scope > button");
          trigger?.focus();
          return;
        }
        if (!["ArrowDown", "ArrowUp", "Home", "End"].includes(e.key)) return;
        const items = Array.from(menu.querySelectorAll(MENU_ITEMS));
        if (!items.length) return;
        e.preventDefault();
        const at = items.indexOf(document.activeElement);
        let next = e.key === "ArrowDown" ? at + 1 : at - 1;
        if (e.key === "Home") next = 0;
        if (e.key === "End") next = items.length - 1;
        items[(next + items.length) % items.length].focus();
      },
      true
    );

    function setMenuOpen(open) {
      plusMenu.classList.toggle("open", open);
      addBtn.classList.toggle("open", open);
      addBtn.setAttribute("aria-expanded", String(open));
    }

    addBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      // while the folder list is showing, "+" simply closes it
      const open = !plusMenu.classList.contains("open") && !projectMenu.classList.contains("open");
      closeChipMenus();
      setMenuOpen(open);
      if (e.detail === 0 && plusMenu.classList.contains("open")) focusFirstItem(plusMenu);
    });

    document.addEventListener("click", (e) => {
      if (!addMenuWrap.contains(e.target)) setMenuOpen(false);
    });

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        setMenuOpen(false);
        closeTaskMenu();
      }
      const mod = e.ctrlKey || e.metaKey;
      if (mod && e.key.toLowerCase() === "u") {
        e.preventDefault();
        setMenuOpen(false);
        fileInput.click();
      }
      if (mod && e.key.toLowerCase() === "k") {
        e.preventDefault();
        if (!settingsModal.classList.contains("open") && !overlayOpen()) newTask({ keyboard: true });
      }
    });

    plusMenu.addEventListener("click", async (e) => {
      const item = e.target.closest(".menu-item");
      if (!item) return;

      const key = item.dataset.toggle;
      if (key) {
        menuOptions[key] = !menuOptions[key];
        item.classList.toggle("checked", menuOptions[key]);
        item.setAttribute("aria-checked", String(menuOptions[key]));
        return;
      }

      setMenuOpen(false);
      const action = item.dataset.action;
      if (action === "folder") openFolderMenu(e.detail === 0);
      else if (action === "upload") fileInput.click();
      else if (action === "screenshot") await captureScreenshot();
      else if (action === "skill") {
        input.value = "/";
        autoResize();
        setTimeout(() => {
          input.focus();
          paintSlash();
        });
      }
    });

    async function captureScreenshot() {
      if (!navigator.mediaDevices?.getDisplayMedia) return toast("Screenshots aren't supported in this window");
      try {
        const stream = await navigator.mediaDevices.getDisplayMedia({ video: true });
        const video = document.createElement("video");
        video.srcObject = stream;
        await video.play();
        const canvas = document.createElement("canvas");
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        canvas.getContext("2d").drawImage(video, 0, 0);
        stream.getTracks().forEach((t) => t.stop());
        canvas.toBlob((blob) => {
          if (blob) addFiles([new File([blob], `screenshot-${Date.now()}.png`, { type: "image/png" })]);
        }, "image/png");
      } catch {
        // cancelled
      }
    }

    /* ---------- Attachments ---------- */
    function getExt(name) {
      const parts = name.split(".");
      return parts.length > 1 ? parts.pop().toUpperCase().slice(0, 6) : "FILE";
    }

    function updateSendState() {
      const has = currentRun !== null || input.value.trim().length > 0 || attachedItems.length > 0;
      sendBtn.disabled = !has;
      sendBtn.classList.toggle("active", has);
    }

    function autoResize() {
      input.style.height = "auto";
      input.style.height = Math.min(input.scrollHeight, 220) + "px";
    }
    window.addEventListener("resize", autoResize); // a narrower box wraps onto more lines

    function addFiles(list) {
      Array.from(list).forEach((file) => {
        const isImage = file.type.startsWith("image/");
        attachedItems.push({
          file,
          name: file.name,
          isImage,
          previewUrl: isImage ? URL.createObjectURL(file) : null,
        });
      });
      renderAttachments();
      updateSendState();
    }

    function removeAttachment(item, el) {
      el.classList.add("removing");
      setTimeout(() => {
        const idx = attachedItems.indexOf(item);
        if (idx === -1) return;
        const [removed] = attachedItems.splice(idx, 1);
        if (removed.previewUrl) URL.revokeObjectURL(removed.previewUrl);
        renderAttachments();
        updateSendState();
      }, reducedMotion ? 0 : 140);
    }

    function buildAttachmentCard({ name, isImage, previewUrl, fileId }) {
      const card = document.createElement("div");
      card.title = name;

      const badge = document.createElement("span");
      badge.className = "attachment-card-badge";
      badge.textContent = getExt(name);

      const picture = previewUrl || (fileId ? `/api/files/${fileId}` : null);
      if (isImage && picture) {
        card.className = "attachment-image-card";
        const img = document.createElement("img");
        img.src = picture;
        img.alt = name;
        card.append(img, badge);
      } else {
        card.className = "attachment-card";
        const label = document.createElement("div");
        label.className = "attachment-card-name";
        label.textContent = name;
        card.append(label, badge);
      }
      return card;
    }

    function buildAttachmentItem(item) {
      const wrapper = document.createElement("div");
      wrapper.className = "attachment-item enter";

      const removeBtn = document.createElement("button");
      removeBtn.type = "button";
      removeBtn.className = "attachment-remove";
      removeBtn.setAttribute("aria-label", `Remove ${item.name}`);
      removeBtn.innerHTML = `<svg width="10" height="10" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 3l6 6 6-6 3 3-6 6 6 6-3 3-6-6-6 6-3-3 6-6-6-6z"/></svg>`;
      removeBtn.addEventListener("click", () => removeAttachment(item, wrapper));
      wrapper.addEventListener("animationend", () => wrapper.classList.remove("enter"));

      wrapper.append(buildAttachmentCard(item), removeBtn);
      return wrapper;
    }

    function renderAttachments() {
      attachmentsEl.classList.toggle("has-files", attachedItems.length > 0);
      syncChildren(
        attachmentsEl,
        attachedItems.map((item) => (item.el ||= buildAttachmentItem(item)))
      );
    }

    document.getElementById("promptForm").addEventListener("click", (e) => {
      if (e.target.matches(".prompt-box, .prompt-actions, .actions-left, .actions-right")) input.focus();
    });

    /* ---------- Chat rendering ---------- */
    const jumpBtn = document.getElementById("jumpBtn");
    let flight = null; // where the chosen face stood on the home stage

    function enterChatMode() {
      if (document.body.classList.contains("chat-mode")) return;
      const speaker = teamMode ? agentById(leadId) : activeAgent;
      const figure = stage.querySelector(`svg.bot[data-bot="${speaker.id}"]`);
      flight = !reducedMotion && figure?.getClientRects().length ? figure.getBoundingClientRect() : null;

      const first = composer.getBoundingClientRect().top;
      document.body.classList.add("chat-mode");
      const last = composer.getBoundingClientRect().top;
      if (!reducedMotion && first !== last) {
        composer.animate(
          [{ transform: `translateY(${first - last}px)` }, { transform: "translateY(0)" }],
          { duration: 460, easing: "cubic-bezier(0.23, 1, 0.32, 1)" }
        );
      }
    }

    // The face you picked travels into the conversation and becomes the avatar
    function flyFace(msg) {
      const from = flight;
      const target = msg.querySelector(".msg-avatar svg");
      if (!from || !target) return;
      flight = null;
      msg.classList.remove("animate");
      const to = target.getBoundingClientRect();
      const ghost = target.cloneNode(true);
      ghost.classList.add("flyer");
      Object.assign(ghost.style, { left: `${to.left}px`, top: `${to.top}px`, width: `${to.width}px`, height: `${to.height}px` });
      document.body.appendChild(ghost);
      target.style.visibility = "hidden";
      const land = () => {
        ghost.remove();
        target.style.visibility = "";
      };
      const flightPath = ghost.animate(
        [
          { transform: `translate(${from.left - to.left}px, ${from.top - to.top}px) scale(${from.width / to.width})` },
          { transform: "none" },
        ],
        { duration: 560, easing: "cubic-bezier(0.34, 1.2, 0.64, 1)" }
      );
      flightPath.onfinish = land;
      flightPath.oncancel = land;
    }

    function updateJump() {
      jumpBtn.classList.toggle("show", chat.scrollHeight - chat.scrollTop - chat.clientHeight > 160);
    }

    chat.addEventListener("scroll", updateJump, { passive: true });
    jumpBtn.addEventListener("click", () => {
      scrollChatToBottom();
      input.focus({ preventScroll: true });
    });

    function scrollChatToBottom() {
      chat.scrollTo({ top: chat.scrollHeight, behavior: reducedMotion ? "auto" : "smooth" });
    }

    /* ---------- Agent message rendering (text + tool steps) ---------- */
    const messageEls = new WeakMap();

    const TOOL_ICONS = {
      read: '<path fill-rule="evenodd" d="M5 2h9l6 6v12a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2zM7 11.5v2.4h9v-2.4zM7 16v2.4h6V16z"/>',
      list: '<path d="M3 4h4v4H3zM10 4.5h11v3H10zM3 10h4v4H3zM10 10.5h11v3H10zM3 16h4v4H3zM10 16.5h11v3H10z"/>',
      glob: '<path d="M10.4 2h3.2v7l6-3.6 1.6 2.8-6 3.8 6 3.8-1.6 2.8-6-3.6v7h-3.2v-7l-6 3.6-1.6-2.8 6-3.8-6-3.8 1.6-2.8 6 3.6z"/>',
      grep: '<path fill-rule="evenodd" d="M10 2a8 8 0 0 1 6.3 12.9l5.4 5.4-2.4 2.4-5.4-5.4A8 8 0 1 1 10 2zM10 5.4a4.6 4.6 0 1 0 0 9.2 4.6 4.6 0 0 0 0-9.2z"/>',
      write: '<path fill-rule="evenodd" d="M5 2h9l6 6v12a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2zM10.2 10v2.9H7.3v2.6h2.9v2.9h2.6v-2.9h2.9v-2.6h-2.9V10z"/>',
      edit: '<path d="M15.8 2.6a2 2 0 0 1 2.8 0l2.8 2.8a2 2 0 0 1 0 2.8L19.6 10 14 4.4zM12.6 5.8l5.6 5.6L8.6 21H3v-5.6z"/>',
      shell: '<path fill-rule="evenodd" d="M4 3h16a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zM6.8 7.2 5.1 8.9 7.2 11l-2.1 2.1 1.7 1.7 3.8-3.8zM12 14v2.5h6V14z"/>',
      webfetch: '<g fill="none" stroke="currentColor" stroke-width="2.4"><circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/></g>',
      websearch: '<g fill="none" stroke="currentColor" stroke-width="2.4"><circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/></g><circle cx="18.5" cy="18.5" r="3.2" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M21 21l1.6 1.6" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>',
      message_agent: '<path d="M5 3h14a3 3 0 0 1 3 3v9a3 3 0 0 1-3 3h-8l-6 4.500V18a3 3 0 0 1-3-3V6a3 3 0 0 1 3-3z"/>',
      todo: '<path d="M3 5h4v4H3zM10 5.500h11v3H10zM3 15h4v4H3zM10 15.500h11v3H10z"/>',
      use_skill: '<path d="m12 2 2.900 6.300 6.900.800-5.100 4.700 1.400 6.800L12 17.200l-6.100 3.400 1.400-6.800L2.200 9.100l6.900-.800z"/>',
      save_skill: '<path d="m12 2 2.900 6.300 6.900.800-5.100 4.700 1.400 6.800L12 17.200l-6.100 3.400 1.400-6.800L2.200 9.100l6.900-.800z"/>',
      delete_skill: '<path d="M9 2h6l1 2h5v3H3V4h5zM5 9h14l-1 11a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2z"/>',
      remember: '<path d="M6 3h12a1.500 1.500 0 0 1 1.500 1.500V22L12 17.500 4.500 22V4.500A1.500 1.500 0 0 1 6 3z"/>',
      forget: '<path d="M9 2h6l1 2h5v3H3V4h5zM5 9h14l-1 11a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2z"/>',
      sandbox: '<path d="M8 2h8v2.6h-1.2v4.6l5.700 9.300A2.3 2.3 0 0 1 18.5 22h-13a2.3 2.3 0 0 1-2-3.5l5.7-9.3V4.6H8zm3.8 2.6v5.4L9.5 13.8h5L12.2 10V4.600z"/>',
    };
    // [before it runs, while it runs, once it has]
    const TOOL_NAMES = {
      read: ["Read file", "Reading file", "Read file"],
      list: ["List files", "Listing files", "Listed files"],
      glob: ["Find files", "Finding files", "Found files"],
      grep: ["Search files", "Searching", "Searched files"],
      write: ["Write file", "Writing file", "Wrote file"],
      edit: ["Edit file", "Editing file", "Edited file"],
      shell: ["Run command", "Running command", "Ran command"],
      webfetch: ["Fetch page", "Fetching page", "Fetched page"],
      websearch: ["Search the web", "Searching the web", "Searched the web"],
      sandbox: ["Run code", "Running code", "Ran code"],
      message_agent: ["Message a bot", "Messaging a bot", "Messaged a bot"],
      todo: ["Update checklist", "Updating checklist", "Updated checklist"],
      use_skill: ["Use a skill", "Reading a skill", "Used a skill"],
      save_skill: ["Save a skill", "Saving a skill", "Saved a skill"],
      delete_skill: ["Delete a skill", "Deleting a skill", "Deleted a skill"],
      remember: ["Remember", "Remembering", "Remembered"],
      forget: ["Forget a note", "Forgetting", "Forgot a note"],
    };
    const TOOL_VERBS = {
      write: "write this file",
      edit: "edit this file",
      shell: "run this command",
      sandbox: "run this code in the E2B sandbox",
      message_agent: "send this message",
      save_skill: "save this skill",
      delete_skill: "delete this skill",
      remember: "remember this",
      forget: "forget this note",
    };
    const STATE_LABELS = { approval: "Waiting for you", error: "Failed", denied: "Denied", stopped: "Stopped" };
    const LANGUAGE_LABELS = { python: "Python", javascript: "JavaScript", bash: "Bash" };
    const SERVER_PREVIEW = 20000; // the server shortens longer outputs and adds "…"

    function toolTitle(p) {
      const names = TOOL_NAMES[p.name];
      if (!names) return p.title || p.name;
      return names[p.status === "running" ? 1 : p.status === "done" ? 2 : 0];
    }

    function toolSubject(p) {
      const a = p.args || {};
      if (p.name === "sandbox") return LANGUAGE_LABELS[a.language || "python"] || String(a.language);
      if (p.name === "message_agent") {
        const to = agents.find((x) => [x.dataset.id, getName(x).toLowerCase()].includes(String(a.agent_id).toLowerCase()));
        return `${to ? `${getName(to)}: ` : ""}${a.message || ""}`.replace(/\s+/g, " ");
      }
      if (p.name === "todo") return "";
      const value = String(a.filePath || a.command || a.pattern || a.url || a.path || a.query || a.name || a.note || a.id || "").replace(/\s+/g, " ");
      if (p.name === "list" && (!value || value === ".")) return "Project folder";
      return value;
    }

    // The output as lines, with the tool's own "…" footnotes set apart
    function outputLines(p) {
      const out = p.output || "";
      const clipped = out.length > SERVER_PREVIEW && out.endsWith("…");
      const lines = out.split("\n");
      if (clipped) lines.pop(); // the last line was cut in half
      const notes = lines.filter((l) => l.startsWith("… ")).map((l) => l.slice(2));
      if (clipped) notes.push("Only the start of the result is shown here. The bot received all of it.");
      return { lines: lines.filter((l) => l && !l.startsWith("… ")), notes, clipped };
    }

    function plural(n, word, more = false) {
      return `${n}${more ? "+" : ""} ${word}${n === 1 && !more ? "" : word.endsWith("ch") ? "es" : "s"}`;
    }

    // The short summary on the right of a card
    function toolMeta(p) {
      const a = p.args || {};
      if (p.name === "sandbox" && p.images?.length) return { text: plural(p.images.length, "image") };
      if (p.status !== "done" || !p.output) return { text: "" };
      const { lines, notes } = outputLines(p);
      const more = notes.length > 0;
      if (p.name === "list") return { text: plural(lines.slice(1).filter((l) => !l.endsWith("/")).length, "file", more) };
      if (p.name === "glob") return { text: p.output === "No files found." ? "none" : plural(lines.length, "file", more) };
      if (p.name === "grep") return { text: p.output === "No matches." ? "no matches" : plural(lines.length, "match", more) };
      if (p.name === "read") return { text: p.output === "(empty file)" ? "empty" : plural(lines.length, "line", more) };
      if (p.name === "write") return { text: plural(String(a.content ?? "").replace(/\n$/, "").split("\n").length, "line") };
      if (p.name === "edit") {
        const count = (s) => String(s ?? "").split("\n").length;
        return { text: `+${count(a.newString)} −${count(a.oldString)}` };
      }
      if (p.name === "shell") {
        const code = /^exit code (-?\d+)/.exec(p.output)?.[1];
        return code === undefined ? { text: "" } : { text: `exit ${code}`, bad: code !== "0" };
      }
      return { text: "" };
    }

    /* ---------- Markdown renderer (XSS-safe, zero dependencies) ---------- */
    function inlineMd(raw) {
      const codes = [];
      let s = esc(raw).replace(/`([^`\n]+)`/g, (_, c) => {
        codes.push(`<code>${c}</code>`);
        return `\u0000C${codes.length - 1}\u0000`;
      });
      s = s.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, (_, label, url) => {
        return `<a href="${url}" target="_blank" rel="noopener noreferrer">${label}</a>`;
      });
      s = s.replace(/\*\*([^*\n]+?)\*\*/g, "<strong>$1</strong>");
      s = s.replace(/(^|[^\w*])\*([^\s*](?:[^*\n]*?[^\s*])?)\*(?!\w)/g, "$1<em>$2</em>");
      s = s.replace(/~~([^~\n]+?)~~/g, "<del>$1</del>");
      return s.replace(/\u0000C(\d+)\u0000/g, (_, i) => codes[Number(i)]);
    }

    function renderMarkdown(raw) {
      const text = String(raw || "").replace(/\r\n/g, "\n").trim();
      if (!text) return "";

      const fenced = [];
      const stripped = text.replace(/```([a-zA-Z0-9_+-]*)[ \t]*\n([\s\S]*?)```/g, (_, lang, code) => {
        const cleanCode = code.replace(/\n$/, "");
        const label = esc(lang || "code");
        const html =
          `<div class="code-block">` +
          `<div class="code-head"><span class="code-lang">${label}</span>` +
          `<button type="button" class="code-copy">Copy</button></div>` +
          `<pre><code>${esc(cleanCode)}</code></pre></div>`;
        fenced.push(html);
        return `\n\u0000F${fenced.length - 1}\u0000\n`;
      });

      const lines = stripped.split("\n");
      const out = [];
      let i = 0;

      const isTableSep = (line) => /^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$/.test(line);
      const splitCells = (line) =>
        line
          .trim()
          .replace(/^\|/, "")
          .replace(/\|$/, "")
          .split("|")
          .map((c) => inlineMd(c.trim()));

      while (i < lines.length) {
        const line = lines[i];
        const trimmed = line.trim();

        if (!trimmed) {
          i++;
          continue;
        }

        const fMatch = trimmed.match(/^\u0000F(\d+)\u0000$/);
        if (fMatch) {
          out.push(fenced[Number(fMatch[1])]);
          i++;
          continue;
        }

        const hMatch = trimmed.match(/^(#{1,4})\s+(.+)$/);
        if (hMatch) {
          const level = hMatch[1].length;
          out.push(`<h${level} dir="auto">${inlineMd(hMatch[2])}</h${level}>`);
          i++;
          continue;
        }

        if (/^(-{3,}|\*{3,}|_{3,})$/.test(trimmed)) {
          out.push("<hr>");
          i++;
          continue;
        }

        if (/^>\s?/.test(trimmed)) {
          const qLines = [];
          while (i < lines.length && /^>\s?/.test(lines[i].trim())) {
            qLines.push(inlineMd(lines[i].trim().replace(/^>\s?/, "")));
            i++;
          }
          out.push(`<blockquote dir="auto">${qLines.join("<br>")}</blockquote>`);
          continue;
        }

        if (line.includes("|") && i + 1 < lines.length && isTableSep(lines[i + 1])) {
          const headers = splitCells(line);
          i += 2;
          const rows = [];
          while (i < lines.length && lines[i].includes("|") && lines[i].trim()) {
            rows.push(splitCells(lines[i]));
            i++;
          }
          const ths = headers.map((h) => `<th>${h}</th>`).join("");
          const trs = rows.map((r) => `<tr>${r.map((c) => `<td>${c}</td>`).join("")}</tr>`).join("");
          out.push(`<div class="table-wrap"><table dir="auto"><thead><tr>${ths}</tr></thead><tbody>${trs}</tbody></table></div>`);
          continue;
        }

        if (/^\s*[-*•]\s+/.test(line)) {
          const items = [];
          while (i < lines.length && /^\s*[-*•]\s+/.test(lines[i])) {
            items.push(`<li>${inlineMd(lines[i].replace(/^\s*[-*•]\s+/, ""))}</li>`);
            i++;
          }
          out.push(`<ul dir="auto">${items.join("")}</ul>`);
          continue;
        }

        if (/^\s*\d+[.)]\s+/.test(line)) {
          const items = [];
          while (i < lines.length && /^\s*\d+[.)]\s+/.test(lines[i])) {
            items.push(`<li>${inlineMd(lines[i].replace(/^\s*\d+[.)]\s+/, ""))}</li>`);
            i++;
          }
          out.push(`<ol dir="auto">${items.join("")}</ol>`);
          continue;
        }

        // Paragraph: collect lines until blank line or next block construct
        const para = [];
        while (
          i < lines.length &&
          lines[i].trim() &&
          !/^\u0000F\d+\u0000$/.test(lines[i].trim()) &&
          !/^(#{1,4})\s+/.test(lines[i].trim()) &&
          !/^(-{3,}|\*{3,}|_{3,})$/.test(lines[i].trim()) &&
          !/^>\s?/.test(lines[i].trim()) &&
          !/^\s*[-*•]\s+/.test(lines[i]) &&
          !/^\s*\d+[.)]\s+/.test(lines[i]) &&
          !(lines[i].includes("|") && i + 1 < lines.length && isTableSep(lines[i + 1]))
        ) {
          para.push(inlineMd(lines[i]));
          i++;
        }
        out.push(`<p dir="auto">${para.join("<br>")}</p>`);
      }

      return out.join("");
    }

    function markdownBlock(text) {
      const el = document.createElement("div");
      el.className = "md";
      el.innerHTML = renderMarkdown(text);
      return el;
    }

    function textBlock(text, cls = "") {
      const el = document.createElement("div");
      el.className = `msg-text ${cls}`.trim();
      el.dir = "auto";
      el.textContent = text;
      return el;
    }

    // Delegated copy handler for fenced code blocks
    chatInner.addEventListener("click", async (e) => {
      const btn = e.target.closest(".code-copy");
      if (!btn) return;
      const code = btn.closest(".code-block")?.querySelector("pre code")?.textContent || "";
      try {
        await navigator.clipboard.writeText(code);
        btn.textContent = "Copied";
        setTimeout(() => (btn.textContent = "Copy"), 1300);
      } catch {
        // clipboard unavailable
      }
    });

    const CHEVRON_RIGHT_SVG = `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 5.5 15.500 12 9 18.500"/></svg>`;
    const ROOM_SVG = `<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M5 3h14a3 3 0 0 1 3 3v9a3 3 0 0 1-3 3h-8l-6 4.5V18a3 3 0 0 1-3-3V6a3 3 0 0 1 3-3z"/></svg>`;
    const ERR_X_SVG = `<svg width="11" height="11" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 3l6 6 6-6 3 3-6 6 6 6-3 3-6-6-6 6-3-3 6-6-6-6z"/></svg>`;

    /* ---------- What a tool was given and what came back ---------- */
    const FOLDER_ROW_SVG = `<svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M4 4h5.200l2.4 2.600H20a2 2 0 0 1 2 2V18a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z"/></svg>`;
    const FILE_ROW_SVG = `<svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 2h8.200L20 7.800V20a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2zm7.500 1.800v4.700h4.700z"/></svg>`;
    const FILE_COLORS = {
      py: "#3b82f6", js: "#e5a012", ts: "#2f74c0", jsx: "#e5a012", tsx: "#2f74c0", json: "#4caf6b",
      html: "#f07030", css: "#8b5cf6", md: "#3fa398", txt: "#8a8f98", pdf: "#e5484d",
      png: "#ec4899", jpg: "#ec4899", jpeg: "#ec4899", gif: "#ec4899", webp: "#ec4899", svg: "#ec4899",
      zip: "#a2764a", rar: "#a2764a", "7z": "#a2764a", exe: "#64748b", bat: "#64748b", ps1: "#64748b",
    };
    const FILES_SHOWN = 12;
    const ROWS_LIMIT = 400;

    function textNode(tag, className, text) {
      const el = elem(tag, className);
      el.textContent = text;
      return el;
    }

    function note(text, bad = false) {
      return textNode("div", bad ? "tool-note bad" : "tool-note", text);
    }

    function copyButton(text) {
      const button = textNode("button", "panel-copy", "Copy");
      button.type = "button";
      button.addEventListener("click", async () => {
        try {
          await navigator.clipboard.writeText(text);
        } catch {
          return toast("Clipboard isn't available");
        }
        button.textContent = "Copied";
        setTimeout(() => (button.textContent = "Copy"), 1300);
      });
      return button;
    }

    function panel(title, body, copy = "") {
      const box = elem("div", "panel");
      if (title || copy) {
        const head = elem("div", "panel-head");
        head.append(textNode("span", "panel-title", title));
        if (copy) head.append(copyButton(copy));
        box.append(head);
      }
      body.classList.add("panel-body");
      box.append(body);
      return box;
    }

    function plainView(text) {
      return textNode("div", "plain", text.length > 6000 ? text.slice(0, 6000) + "\n…" : text);
    }

    function codeView(rows) {
      const view = elem("div", "code-lines");
      rows.slice(0, ROWS_LIMIT).forEach(([number, text]) => {
        const row = elem("div", "code-row");
        row.append(textNode("span", "code-num", number), textNode("span", "code-text", text || " "));
        view.append(row);
      });
      if (rows.length > ROWS_LIMIT) view.append(note(`${rows.length - ROWS_LIMIT} more lines`));
      return view;
    }

    function sourceView(source) {
      return codeView(String(source ?? "").replace(/\n$/, "").split("\n").map((line, i) => [i + 1, line]));
    }

    const RUN_LINES = 600;
    const lineTone = (line) =>
      /\b(error|exception|traceback|fatal|failed)\b|FullyQualifiedErrorId|CategoryInfo/i.test(line) ? "bad"
        : /\b(warn(ing)?|deprecated)\b/i.test(line) ? "warn"
          : /\b(passed|success(ful(ly)?)?)\b|\u2714/i.test(line) ? "good" : "";

    function commandLine(command) {
      const row = elem("div", "run-cmd");
      row.append(textNode("span", "", "\u203a"), textNode("code", "", command || ""));
      return row;
    }

    // what the bot is about to run (shown with the approval question)
    function commandPreview(command) {
      const box = elem("div", "run wrap");
      const bar = elem("div", "run-bar");
      bar.append(textNode("span", "run-name", "PowerShell"));
      box.append(bar, commandLine(command));
      return box;
    }

    // One element per step, updated in place, so scrolling and the filter survive new output
    function runView(p) {
      const box = view(p, "run", () => {
        const el = elem("div", "run wrap");
        const bar = elem("div", "run-bar");
        const tools = elem("span", "run-tools");
        const toggle = (label, cls, on) => {
          const b = textNode("button", "", label);
          b.type = "button";
          b.setAttribute("aria-pressed", String(on));
          b.addEventListener("click", () => {
            const next = el.classList.toggle(cls);
            b.setAttribute("aria-pressed", String(next));
          });
          return b;
        };
        const copy = textNode("button", "", "Copy");
        copy.type = "button";
        copy.addEventListener("click", async () => {
          try {
            await navigator.clipboard.writeText(el._text || "");
          } catch {
            return toast("Clipboard isn't available");
          }
          copy.textContent = "Copied";
          setTimeout(() => (copy.textContent = "Copy"), 1300);
        });
        tools.append(toggle("Wrap", "wrap", true), toggle("Taller", "tall", false), copy);
        bar.append(textNode("span", "run-name", ""), textNode("span", "run-state", ""), tools);
        const filter = elem("input", "run-filter");
        filter.type = "search";
        filter.placeholder = "Filter output";
        filter.setAttribute("aria-label", "Filter output");
        filter.addEventListener("input", () => el._paint());
        el.append(bar, filter, elem("div", "run-out"));
        return el;
      });

      const raw = String(p.status === "running" ? p.live || "" : p.output || p.live || "");
      const code = /^exit code (-?\d+)\n?/.exec(raw);
      const text = raw
        .replace(/^exit code -?\d+\n?/, "")
        // the last line of a sandbox result is a message to the bot about pictures already on screen
        .replace(/\n*\(\d+ images? produced; [^()]*to the user\.\)$/, "")
        .replace(/\r/g, "");
      box._text = text;
      setText(box.querySelector(".run-name"), p.name === "shell" ? "PowerShell" : `${toolSubject(p)} sandbox`);

      const state = box.querySelector(".run-state");
      const took = p.seconds != null ? ` \u00b7 ${p.seconds}s` : "";
      const failed = p.status === "error" || (code && code[1] !== "0");
      if (p.status === "running") {
        p.startedAt ||= Date.now();
        state.dataset.since = p.startedAt;
        setText(state, `Running \u00b7 ${Math.round((Date.now() - p.startedAt) / 1000)}s`);
      } else {
        delete state.dataset.since;
        const word = p.status === "denied" ? "Not run" : p.status === "stopped" ? "Stopped"
          : code && code[1] !== "0" ? `Exit code ${code[1]}` : failed ? "Failed" : "Succeeded";
        setText(state, word + took);
      }
      state.className = `run-state ${p.status === "running" ? "" : failed ? "bad" : p.status === "done" ? "ok" : ""}`;

      box._paint = () => {
        const out = box.querySelector(".run-out");
        const filter = box.querySelector(".run-filter");
        const all = box._text ? box._text.replace(/\n+$/, "").split("\n") : [];
        filter.hidden = all.length < 12;
        const wanted = filter.hidden ? "" : filter.value.trim().toLowerCase();
        const key = `${wanted}\u0000${box._text}`;
        if (out._key === key) return;
        out._key = key;
        const atEnd = out.scrollHeight - out.scrollTop - out.clientHeight < 24;
        const rows = all.map((line, i) => [i + 1, line]).filter(([, line]) => !wanted || line.toLowerCase().includes(wanted));
        const shown = rows.slice(-RUN_LINES);
        const nodes = shown.map(([number, line]) => {
          const row = elem("div", `run-line ${lineTone(line)}`);
          row.append(textNode("span", "", number), textNode("span", "", line || " "));
          return row;
        });
        if (rows.length > shown.length) nodes.unshift(textNode("div", "run-more", `${rows.length - shown.length} earlier lines not shown. Copy gets everything.`));
        if (wanted && !rows.length) nodes.push(textNode("div", "run-more", "Nothing matches."));
        if (!all.length && p.status === "done") nodes.push(textNode("div", "run-more", "No output."));
        out.replaceChildren(...nodes);
        if (atEnd || p.status === "running") out.scrollTop = out.scrollHeight;
      };
      box._paint();
      return box;
    }
    // waiting and running commands count the seconds, in plain text
    setInterval(() => {
      document.querySelectorAll(".thinking[data-since]").forEach((el) => {
        const seconds = Math.round((Date.now() - Number(el.dataset.since)) / 1000);
        if (seconds >= 3) setText(el, `Waiting for the model\u2026 ${seconds}s`);
      });
      document.querySelectorAll(".reasoning-title[data-since]").forEach((el) =>
        setText(el, `Thinking\u2026 ${Math.max(1, Math.round((Date.now() - Number(el.dataset.since)) / 1000))}s`));
      document.querySelectorAll(".run-state[data-since]").forEach((el) =>
        setText(el, `Running \u00b7 ${Math.round((Date.now() - Number(el.dataset.since)) / 1000)}s`));
    }, 1000);

    function diffView(before, after) {
      const view = elem("div", "diff");
      const rows = (text, kind, sign) =>
        String(text ?? "").split("\n").slice(0, ROWS_LIMIT).forEach((line) => {
          const row = elem("div", `diff-row ${kind}`);
          row.append(textNode("span", "", sign), textNode("span", "", line || " "));
          view.append(row);
        });
      rows(before, "del", "−");
      rows(after, "add", "+");
      return view;
    }

    // entries: { name, dir, level, folder }
    function fileView(p, entries, rerender) {
      const box = elem("div", "panel");
      const list = elem("div", "file-list panel-body");
      const shown = p.showAll ? entries : entries.slice(0, FILES_SHOWN);
      shown.forEach((f) => {
        const row = elem("div", f.folder ? "file-row is-folder" : "file-row");
        const dot = f.name.lastIndexOf(".");
        const ext = !f.folder && dot > 0 ? f.name.slice(dot + 1).toLowerCase() : "";
        row.style.setProperty("--level", Math.min(f.level || 0, 6));
        if (FILE_COLORS[ext]) row.style.setProperty("--file", FILE_COLORS[ext]);
        row.innerHTML = f.folder ? FOLDER_ROW_SVG : FILE_ROW_SVG;
        const name = elem("span", "file-name");
        if (f.dir) name.append(textNode("span", "file-dir", f.dir));
        name.append(f.name);
        name.title = (f.dir || "") + f.name;
        row.append(name);
        if (ext && ext.length <= 5) row.append(textNode("span", "file-ext", ext));
        list.append(row);
      });
      box.append(list);
      if (entries.length > FILES_SHOWN) {
        const more = textNode("button", "show-more", p.showAll ? "Show less" : `Show ${entries.length - FILES_SHOWN} more`);
        more.type = "button";
        more.addEventListener("click", () => {
          p.showAll = !p.showAll;
          rerender();
        });
        box.append(more);
      }
      return box;
    }

    // Highlights the search words (only for plain words, never an arbitrary pattern)
    function marked(text, pattern) {
      const holder = elem("span", "code-text");
      const words = /^[\w .\-|]+$/.test(pattern || "") ? pattern.split("|").filter(Boolean) : [];
      if (!words.length) {
        holder.textContent = text;
        return holder;
      }
      const escaped = words.map((w) => w.replace(/[.\-]/g, "\\$&"));
      text.split(new RegExp(`(${escaped.join("|")})`)).forEach((piece, i) => {
        if (piece) holder.append(i % 2 ? textNode("mark", "", piece) : piece);
      });
      return holder;
    }

    function matchView(lines, pattern) {
      const view = elem("div", "matches");
      let file = null;
      for (const line of lines) {
        const found = /^(.*?):(\d+): (.*)$/.exec(line);
        if (!found) return plainView(lines.join("\n"));
        if (found[1] !== file) {
          file = found[1];
          view.append(textNode("div", "match-file", file));
        }
        const row = elem("div", "code-row");
        row.append(textNode("span", "code-num", found[2]), marked(found[3], pattern));
        view.append(row);
      }
      return view;
    }

    function argsView(args) {
      const entries = Object.entries(args || {}).filter(([, v]) => v !== "" && v != null);
      if (!entries.length) return null;
      const list = elem("dl", "kv");
      entries.forEach(([key, value]) => {
        const text = typeof value === "string" ? value : JSON.stringify(value);
        list.append(textNode("dt", "", key), textNode("dd", "", text.slice(0, 2000)));
      });
      return panel("", list);
    }

    // What the bot wants to do (also what the approval question shows)
    function toolPreview(p) {
      const a = p.args || {};
      if (p.name === "shell") return commandPreview(a.command);
      if (p.name === "save_skill") return panel(a.name || "Skill", plainView(`${a.description || ""}\n\n${a.instructions || ""}`.trim()));
      if (p.name === "message_agent") return panel("Message", plainView(String(a.message || "")));
      if (p.name === "remember") return panel("Note", plainView(String(a.note || "")));
      if (p.name === "sandbox") return panel(toolSubject(p), sourceView(a.code), String(a.code ?? ""));
      if (p.name === "write") return panel(a.filePath || "New file", sourceView(a.content), String(a.content ?? ""));
      if (p.name === "edit") return panel(a.filePath || "File", diffView(a.oldString, a.newString));
      return argsView(a);
    }

    function toolBody(p, rerender) {
      const a = p.args || {};
      const out = p.output || "";
      const failed = p.status === "error" || p.status === "denied";
      const nodes = [];

      if (p.name === "shell") return [runView(p)];
      if (p.name === "sandbox") return [panel(toolSubject(p), sourceView(a.code), String(a.code ?? "")), runView(p)];
      if (["save_skill", "delete_skill", "use_skill", "remember", "forget", "message_agent", "todo"].includes(p.name)) {
        if (p.name === "save_skill") nodes.push(toolPreview(p));
        if (p.name === "use_skill" && out && !failed) nodes.push(panel("Skill", plainView(out), out));
        else nodes.push(note(out || "Working\u2026", failed));
        return nodes;
      }
      if (["write", "edit"].includes(p.name)) {
        nodes.push(toolPreview(p));
        if (!out) return nodes;
        nodes.push(note(out, failed));
        return nodes;
      }
      if (failed || !out) {
        const given = argsView(a);
        if (given) nodes.push(given);
        if (out) nodes.push(note(out, failed));
        else if (!given) nodes.push(note(p.status === "stopped" ? "Stopped before it finished." : "Working…"));
        return nodes;
      }

      const { lines, notes, clipped } = outputLines(p);
      const nothing = ["No files found.", "No matches.", "(empty file)"].includes(out);
      if (nothing) {
        nodes.push(note(out.replace(/[()]/g, "")));
      } else if (p.name === "list") {
        const entries = lines.slice(1).map((line) => {
          const indent = line.length - line.trimStart().length;
          const folder = line.endsWith("/");
          const name = line.trim().replace(/\/$/, "");
          return { name, folder, level: Math.max(indent / 2 - 1, 0) };
        });
        nodes.push(entries.length ? fileView(p, entries, rerender) : note("This folder is empty."));
      } else if (p.name === "glob") {
        const entries = lines.map((line) => {
          const cut = Math.max(line.lastIndexOf("/"), line.lastIndexOf("\\"));
          return { name: line.slice(cut + 1), dir: line.slice(0, cut + 1) };
        });
        nodes.push(fileView(p, entries, rerender));
      } else if (p.name === "grep") {
        nodes.push(panel("Matches", matchView(lines, a.pattern), out));
      } else if (p.name === "read") {
        const rows = lines.map((line) => /^\s*(\d+)\t(.*)$/.exec(line));
        const body = rows.every(Boolean) ? codeView(rows.map((r) => [r[1], r[2]])) : plainView(out);
        nodes.push(panel(a.filePath || "File", body, rows.every(Boolean) ? rows.map((r) => r[2]).join("\n") : out));
      } else {
        nodes.push(panel(p.name === "webfetch" ? String(a.url || "Page") : "Output", plainView(out), out));
        return nodes;
      }
      notes.forEach((text) => nodes.push(note(text.charAt(0).toUpperCase() + text.slice(1))));
      return nodes;
    }

    // Each piece of a reply keeps its element between repaints, so streaming text
    // never restarts animations and expand / collapse can transition smoothly
    const views = new WeakMap(); // data object -> { slot: element }
    let animateEnter = true;

    function view(key, slot, create) {
      let bag = views.get(key);
      if (!bag) views.set(key, (bag = {}));
      if (!bag[slot]) {
        const el = create();
        if (animateEnter) {
          el.classList.add("enter");
          el.addEventListener("animationend", (e) => e.target === el && el.classList.remove("enter"));
        }
        bag[slot] = el;
      }
      return bag[slot];
    }

    function elem(tag, className = "") {
      const el = document.createElement(tag);
      if (className) el.className = className;
      return el;
    }

    function fold(content) {
      const outer = elem("div", "fold");
      const inner = elem("div", "fold-inner");
      inner.appendChild(content);
      outer.appendChild(inner);
      return outer;
    }

    function setOpen(card, head, open) {
      card.classList.toggle("open", open);
      head.setAttribute("aria-expanded", String(open));
    }

    function setText(el, text) {
      // compare with what is really shown, so translated text isn't rewritten on every repaint
      const shown = LANG === "ar" && !el.closest(USER_TEXT) ? tr(text) : text;
      if (el.textContent !== shown) el.textContent = shown;
    }

    function setHTML(el, html) {
      if (el._html !== html) {
        el._html = html;
        el.innerHTML = html;
      }
    }

    function markdownView(key, text, streaming = false) {
      const el = view(key, "md", () => elem("div", "md"));
      if (el._text !== text) {
        el._text = text;
        el.innerHTML = renderMarkdown(text);
      }
      el.classList.toggle("streaming", streaming);
      return el;
    }

    function dotsView(key) {
      return view(key, "dots", () => {
        const el = elem("span", "thinking");
        el.textContent = "Waiting for the model…";
        el.dataset.since = Date.now();
        return el;
      });
    }

    function toolStep(owner, p, agentIdOverride = null) {
      const step = view(p, "tool", () => {
        const el = elem("div", "tool-step");
        const head = elem("button", "tool-head");
        head.type = "button";
        el.dataset.tool = p.name;
        head.innerHTML =
          `<svg class="tool-icon" width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">${TOOL_ICONS[p.name] || TOOL_ICONS.read}</svg>` +
          `<span class="tool-title"></span><span class="tool-meta"></span><span class="tool-state"></span>` +
          `<span class="tool-chevron">${CHEVRON_RIGHT_SVG}</span>`;
        head.addEventListener("click", () => {
          p.expanded = !el.classList.contains("open");
          setOpen(el, head, p.expanded);
        });
        el.append(head, fold(elem("div", "tool-details")));
        return el;
      });

      const aid = agentIdOverride ?? owner.agentId;
      const head = step.querySelector(":scope > .tool-head");
      // commands and code show their output without being asked
      const opened = p.expanded ?? ["shell", "sandbox"].includes(p.name);
      setOpen(step, head, opened);
      setText(head.querySelector(".tool-title"), toolTitle(p));
      const meta = toolMeta(p);
      const metaEl = head.querySelector(".tool-meta");
      setText(metaEl, meta.text);
      metaEl.classList.toggle("bad", !!meta.bad);

      if (step.dataset.status !== p.status) {
        if (step.dataset.status) step.classList.remove(`status-${step.dataset.status}`);
        step.classList.add(`status-${p.status}`);
        step.dataset.status = p.status;
        const state = head.querySelector(".tool-state");
        if (p.status === "running") state.textContent = ""; // the title already says it is running
        else if (STATE_LABELS[p.status]) state.textContent = STATE_LABELS[p.status];
        else state.innerHTML = `<span class="state-ok">${CHECK_SVG}</span><span class="sr-only">Done</span>`;
      }

      let box = step.querySelector(":scope > .approval");
      if (p.status !== "approval") {
        box?.remove();
      } else {
        if (!box) {
          box = elem("div", "approval");
          const actions = elem("div", "approval-actions");
          const deny = elem("button", "btn btn-secondary btn-sm");
          deny.type = "button";
          deny.textContent = "Deny";
          const allow = elem("button", "btn btn-primary btn-sm");
          allow.type = "button";
          allow.textContent = "Allow";
          const answer = async (ok) => {
            p.status = ok ? "running" : "denied";
            repaintMessage(owner);
            try {
              await api("POST", "/api/approve", { approval_id: p.approvalId, allow: ok });
            } catch (err) {
              console.error(err);
              toast("Couldn't send your answer to the app server");
            }
          };
          deny.addEventListener("click", () => answer(false));
          allow.addEventListener("click", () => answer(true));
          actions.append(deny, allow);
          const preview = toolPreview(p);
          box.append(elem("div", "approval-question"), ...(preview ? [preview] : []), actions);
          head.after(box);
        }
        setText(box.querySelector(".approval-question"), `Allow ${getName(agentById(aid))} to ${TOOL_VERBS[p.name] || (p.title ? `use ${p.title}` : "use this tool")}?`);
      }

      const details = step.querySelector(".tool-details");
      const fill = () => {
        const signature = `${p.status}\u0000${!!p.showAll}\u0000${JSON.stringify(p.args)}\u0000${p.output || ""}\u0000${p.live?.length || 0}`;
        if (details._signature === signature) return;
        details._signature = signature;
        // while it waits for an answer, the question already shows what it will do
        syncChildren(details, p.status === "approval" ? [] : toolBody(p, () => { fill(); schedulePersist(); }));
      };
      fill();

      // pictures made by the code sandbox stay visible, open or not
      const pictures = (p.images || []).filter((id) => /^[0-9a-f]{32}\.(png|jpg|gif|webp)$/.test(id));
      if (pictures.length && !step.querySelector(":scope > .tool-pictures")) {
        const strip = elem("div", "tool-pictures");
        pictures.forEach((id, i) => {
          const link = elem("a");
          link.href = `/api/files/${id}`;
          link.target = "_blank";
          link.rel = "noopener";
          const img = elem("img");
          img.src = link.href;
          img.alt = `Image ${i + 1} made by the code`;
          link.append(img);
          strip.append(link);
        });
        head.after(strip);
      }
      return step;
    }

    // The chat card already shows a sent message, and the checklist shows itself
    const quietStep = (p) => ["message_agent", "todo"].includes(p.name) && (p.status === "running" || p.status === "done");

    function stepRow(status, text, noteText = "", who = null) {
      const row = elem("div", `step-row ${status}`);
      const mark = elem("span", "step-mark");
      if (status === "done") mark.innerHTML = CHECK_SVG;
      if (status === "error") mark.innerHTML = ERR_X_SVG;
      const label = textNode("span", "step-text", text);
      label.dir = "auto";
      if (noteText) label.append(textNode("span", "step-note", noteText));
      row.append(mark, label);
      if (who != null) {
        const tag = elem("span", "step-who");
        tag.innerHTML = faceSvg(who, 16, 14);
        tag.append(getName(agentById(who)));
        row.append(tag);
      }
      return row;
    }

    function stepsCard(key, title, count, rows) {
      const card = view(key, "steps", () => elem("div", "steps"));
      const signature = `${title}${count}${rows.map((r) => r.className + r.textContent).join("|")}`;
      if (card._signature !== signature) {
        card._signature = signature;
        const head = elem("div", "steps-head");
        head.append(textNode("span", "", title), textNode("span", "", count));
        card.replaceChildren(head, ...rows);
      }
      return card;
    }

    function checklistView(p) {
      const done = p.items.filter((i) => i.status === "done").length;
      return stepsCard(p, "Checklist", `${done} of ${p.items.length} done`, p.items.map((i) => stepRow(i.status, i.text)));
    }

    function planView(plan) {
      const words = { waiting: "Waiting", running: "Working", done: "Done", error: "Failed", skipped: "Skipped" };
      const done = plan.tasks.filter((x) => x.status === "done").length;
      return stepsCard(plan, "Plan", `${done} of ${plan.tasks.length} done`, plan.tasks.map((task) => {
        const first = (task.after || []).map((key) => plan.tasks.find((x) => x.key === key)?.title).filter(Boolean);
        const detail = [words[task.status], first.length ? `after ${first.join(", ")}` : ""].filter(Boolean).join(" \u00b7 ");
        return stepRow(task.status, task.title, detail, Number(task.agent_id));
      }));
    }

    // Elder John isn't one of the user's bots: an old, bearded fellow drawn here
    const elderSvg = (size) =>
      `<svg class="elder" width="${size}" height="${size}" viewBox="0 0 40 40" aria-hidden="true">` +
      `<circle cx="20" cy="18" r="17" fill="#7c8191"/>` +
      `<path d="M8.500 12.500q4.500-4 9-1M22.500 11.500q4.500-3 9 1" fill="none" stroke="#fff" stroke-width="2.600" stroke-linecap="round"/>` +
      `<path d="M14.500 15.500v4M25.500 15.500v4" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/>` +
      `<path d="M5.500 23q4 1 7.500 0 3.500-2.500 7 .500 3.500-3 7-.500 3.500 1 7.500 0-.500 9-6 12-3 4-8.500 4.500-5.500-.500-8.500-4.500-5.500-3-6-12z" fill="#f4f4f5"/>` +
      `<path d="M14 26.500q3-2 6 .500 3-2.500 6-.500" fill="none" stroke="#b9bcc6" stroke-width="1.600" stroke-linecap="round"/></svg>`;

    const ELDER_LINES = [
      "adjusts his beard and opens the council.", "wakes from a nap and calls the council to order.",
      "bangs his walking stick twice. Silence.", "sips his tea and says: let us hear it.",
      "has seen a thousand arguments and is ready for one more.",
    ];
    const COUNCIL_STEPS = [
      ["Ideas", "Step 1: each bot pitches an idea. They can read your project and search the web first."],
      ["Campaign", "Step 2: each bot makes a speech to one colleague, by name."],
      ["Replies and votes", "Step 3: they answer the speeches aimed at them, then vote. Nobody votes for their own idea."],
      ["Your vote", "Step 4: your turn. Pick the idea you like best, or skip."],
      ["Verdict", "Step 5: Elder John decides, and may overrule everyone."],
    ];
    const pacers = new WeakMap(); // team message -> what is revealing it, while it runs

    // makes a bot the lead, from anywhere in the council
    function chooseLead(id) {
      leadId = String(id);
      teamIds.add(leadId);
      paintSelection();
      return rememberLineup();
    }

    function councilView(t) {
      const c = t.council;
      c.line ||= pickOne(ELDER_LINES);
      const card = view(c, "council", () => elem("div", "council"));
      const name = (id) => getName(agentById(id));
      const running = !t.finishedAt && !t.stopped;
      const redraw = () => {
        repaintMessage(t);
        persistTasks();
      };
      const nodes = [];

      nodes.push(view(c, "head", () => {
        const el = elem("div", "council-head");
        el.innerHTML = elderSvg(44);
        const text = elem("div");
        text.append(textNode("b", "", "Elder John"), textNode("span", "", c.line));
        el.append(text);
        return el;
      }));

      // where we are, in words: one step at a time
      const stage = c.stage || 1;
      const steps = view(c, "steps", () => elem("div", "council-steps"));
      const stepSignature = `${stage}|${running}`;
      if (steps._signature !== stepSignature) {
        steps._signature = stepSignature;
        const track = elem("div", "council-track");
        COUNCIL_STEPS.forEach(([label], i) => {
          track.append(textNode("span", i + 1 < stage ? "done" : i + 1 === stage ? "now" : "", tr(label)));
        });
        const says = stage > COUNCIL_STEPS.length ? tr("Done. The answer is below.") : tr(COUNCIL_STEPS[stage - 1][1]);
        steps.replaceChildren(track, textNode("p", "", says));
      }
      nodes.push(steps);

      const title = (key, text) => view(c, key, () => textNode("div", "council-title", tr(text)));

      if (c.looks.length) {
        nodes.push(title("looksTitle", "What they looked at"));
        c.looks.slice(-12).forEach((l) => nodes.push(view(l, "look", () => {
          const line = `${name(l.agentId)} · ${l.tool}${l.subject ? `: ${l.subject}` : ""}`;
          return textNode("div", "council-look", line);
        })));
      }

      if (c.proposals.length) nodes.push(title("ideasTitle", "The ideas"));
      c.proposals.forEach((p) => {
        const row = view(p, "proposal", () => {
          const el = elem("div", "motion");
          el.innerHTML = `<span class="motion-number"></span>${faceSvg(p.agentId, 28, 24)}<div><b></b><span dir="auto"></span></div>`;
          el.querySelector(".motion-number").textContent = p.number;
          el.querySelector("b").textContent = name(p.agentId);
          el.querySelector(":scope > div > span").textContent = p.text;
          const lead = elem("button", "lead-pill");
          lead.type = "button";
          lead.addEventListener("click", async () => {
            await chooseLead(p.agentId);
            redraw();
          });
          el.append(lead);
          return el;
        });
        row.classList.toggle("won", c.verdict?.winner === p.agentId);
        paintLeadPill(row.querySelector(".lead-pill"), String(p.agentId) === leadId);
        nodes.push(row);
      });

      // speeches and replies, each one addressed to someone
      if (c.banter.length) nodes.push(title("banterTitle", "Campaign and replies"));
      c.banter.forEach((b) => {
        const bubble = view(b, "banter", () => {
          const el = elem("div", "say");
          el.innerHTML = `${faceSvg(b.agentId, 26, 22)}<div class="say-box"><div class="say-name"></div><div class="banter-text" dir="auto"></div></div>`;
          el.querySelector(".say-name").textContent = name(b.agentId);
          if (b.to) el.querySelector(".say-name").append(textNode("span", "say-to", `→ ${name(b.to)}`));
          el.querySelector(".banter-text").textContent = b.text;
          return el;
        });
        if (c.verdict?.bestJoke === b.agentId && !bubble.querySelector(".joke-tag")) {
          bubble.querySelector(".say-box").append(textNode("div", "joke-tag", tr("Elder John’s favourite joke")));
        }
        nodes.push(bubble);
      });

      if (c.votes.length) {
        nodes.push(title("voteTitle", "The vote"));
        const tally = view(c, "tally", () => elem("div", "tally"));
        const signature = JSON.stringify([c.votes, c.proposals.length, c.verdict?.winner]);
        if (tally._signature !== signature) {
          tally._signature = signature;
          tally.replaceChildren(...c.proposals.map((p) => {
            const voters = c.votes.filter((v) => v.choice === p.agentId);
            const row = elem("div", c.verdict?.winner === p.agentId ? "tally-row won" : "tally-row");
            const bar = elem("span", "tally-bar");
            const fill = elem("i");
            fill.style.width = `${(voters.length / c.votes.length) * 100}%`;
            bar.append(fill);
            const who = elem("span", "tally-voters");
            voters.forEach((v) => {
              if (v.agentId === "you") who.append(textNode("em", "", tr("You")));
              else who.insertAdjacentHTML("beforeend", faceSvg(v.agentId, 16, 14));
            });
            row.append(textNode("span", "tally-name", name(p.agentId)), bar, textNode("span", "tally-count", String(voters.length)), who);
            return row;
          }));
        }
        nodes.push(tally);
      }

      if (c.asking && running) {
        nodes.push(view(c, `ask-${c.asking}`, () => {
          const el = elem("div", "your-vote");
          el.append(textNode("b", "", tr("Your turn. Which idea do you like?")));
          const choose = async (choice) => {
            const ask = c.asking;
            c.asking = null;
            redraw();
            try {
              await api("POST", "/api/council/vote", { ask_id: ask, choice });
            } catch (err) {
              toast(err.message);
            }
          };
          const row = elem("div", "your-choices");
          c.proposals.forEach((p) => {
            const b = elem("button", "vote-choice");
            b.type = "button";
            b.innerHTML = faceSvg(p.agentId, 20, 17);
            const label = textNode("span", "", `${p.number}. ${name(p.agentId)}`);
            label.dataset.keep = "";
            b.append(label);
            b.title = p.text;
            b.addEventListener("click", () => choose(String(p.agentId)));
            row.append(b);
          });
          const skip = textNode("button", "link-btn", tr("Skip my vote"));
          skip.type = "button";
          skip.addEventListener("click", () => choose(""));
          el.append(row, skip);
          return el;
        }));
      }

      c.silent.forEach((s) => nodes.push(view(s, "silent", () => note(`${name(s.agentId)} stayed silent: ${s.reason}`))));

      if (c.newLead) {
        nodes.push(view(c.newLead, "crown", () => {
          const el = elem("div", "new-lead");
          el.innerHTML = faceSvg(c.newLead.agentId, 38, 32);
          const text = elem("div");
          text.append(
            textNode("b", "", `${name(c.newLead.agentId)} is the new lead`),
            textNode("span", "", `${c.newLead.count} of ${c.newLead.of} bots voted for the change.`)
          );
          const undo = textNode("button", "outline-btn", tr("Undo"));
          undo.type = "button";
          undo.addEventListener("click", async () => {
            await chooseLead(c.newLead.previous);
            undo.disabled = true;
            redraw();
          });
          el.append(text, undo);
          return el;
        }));
      }

      if (c.carry) {
        nodes.push(view(c, "carry", () => {
          const el = elem("div", "carry");
          el.innerHTML = faceSvg(c.carry.agentId, 26, 22);
          const text = elem("div");
          text.append(textNode("b", "", tr("Carrying out the winning idea")), textNode("span", "", `${name(c.carry.agentId)}: ${c.carry.idea}`));
          el.append(text);
          return el;
        }));
      }

      const v = c.verdict;
      if (v) {
        nodes.push(view(v, "verdict", () => {
          const el = elem("div", v.overruled ? "verdict overruled" : "verdict");
          el.innerHTML = elderSvg(40);
          const text = elem("div");
          const headline = v.overruled ? "Overruled by Elder John"
            : v.tied ? "Elder John breaks the tie" : v.unanimous ? "Everyone agrees, even Elder John"
              : c.votes.length ? "Elder John agrees with the vote" : "Elder John has decided";
          text.append(textNode("b", "", tr(headline)));
          if (v.winner) text.append(textNode("small", "", tr(`Winning idea: ${name(v.winner)}`)));
          if (v.ruling) {
            const said = textNode("span", "", v.ruling);
            said.dir = "auto";
            text.append(said);
          }
          el.append(text);
          return el;
        }));
        nodes.push(view(v, "record", () => {
          const el = elem("div", "record");
          el.append(textNode("div", "council-title", tr("Council record")));
          c.proposals.forEach((p) => {
            const s = v.score?.[p.agentId] || {};
            const row = elem("div", "record-row");
            row.innerHTML = faceSvg(p.agentId, 18, 15);
            row.append(
              textNode("span", "record-name", name(p.agentId)),
              textNode("span", "", `${tr("Wins")}: ${s.wins || 0}`),
              textNode("span", "", `${tr("Best jokes")}: ${s.jokes || 0}`),
              textNode("span", "", `${tr("Overruled")}: ${s.overruled || 0}`)
            );
            el.append(row);
          });
          return el;
        }));
        if (!running) {
          nodes.push(view(v, "appeal", () => {
            const b = textNode("button", "outline-btn council-appeal", tr("Appeal this ruling"));
            b.type = "button";
            b.addEventListener("click", () => {
              input.value = `/council ${tr("I object to your ruling because")} `;
              autoResize();
              updateSendState();
              input.focus();
            });
            return b;
          }));
        }
      }

      if (running && stage < COUNCIL_STEPS.length + 1 && pacers.has(t) && !c.skip) {
        nodes.push(view(c, "hurry", () => {
          const b = textNode("button", "link-btn council-hurry", tr("Show it all faster"));
          b.type = "button";
          b.addEventListener("click", () => {
            c.skip = true;
            pacers.get(t)?.hurry();
            redraw();
          });
          return b;
        }));
      }
      syncChildren(card, nodes);
      return card;
    }

    // The bots answer at once; this shows one thing at a time so it can be read
    function councilPacer(t, signal) {
      const waits = {
        council_open: 2500, council_look: 700, council_proposal: 3500, council_speech: 3500,
        council_banter: 3500, council_vote: 1200, council_new_lead: 4500, council_ruling: 1500,
        council_carry_out: 1500, council_verdict: 4500,
      };
      const speed = () => ({ relaxed: 1.5, normal: 1, fast: 0.3 })[appSettings?.council?.pace] ?? 1;
      let handle = () => {};
      let timer = null;
      let paced = false;
      const queue = [];
      const finished = [];
      const settle = () => {
        if (!queue.length && !timer) finished.splice(0).forEach((done) => done());
      };
      const step = () => {
        timer = null;
        const ev = queue.shift();
        if (!ev) return settle();
        handle(ev);
        const wait = t.council?.skip ? 0 : (waits[ev.type] || 0) * speed();
        if (queue.length || wait) timer = setTimeout(step, wait);
        else settle();
      };
      const pacer = {
        serverDone: false,
        wrap(fn) {
          handle = fn;
          return (ev) => {
            if (ev.type === "done") pacer.serverDone = true;
            if (!paced && ev.type !== "council_open") return handle(ev);
            if (!paced) pacers.set(t, pacer);
            paced = true;
            queue.push(ev);
            if (!timer) step();
          };
        },
        hurry() {
          if (!timer) return;
          clearTimeout(timer);
          step();
        },
        flush() {
          clearTimeout(timer);
          timer = null;
          while (queue.length) handle(queue.shift());
          settle();
        },
        drained() {
          return new Promise((done) => {
            finished.push(done);
            settle();
          });
        },
        close() {
          pacers.delete(t);
        },
      };
      signal.addEventListener("abort", () => pacer.flush());
      return pacer;
    }

    function applyCouncilEvent(t, ev) {
      if (!String(ev.type).startsWith("council_")) return false;
      if (ev.type === "council_open") {
        t.council = {
          members: ev.members.map(Number), stage: 1, looks: [], proposals: [], banter: [], votes: [], silent: [],
          verdict: null, asking: null, newLead: null, carry: null, line: null,
        };
        t.open = true;
        return true;
      }
      const c = t.council;
      if (!c) return true;
      const agentId = ev.agent_id === "you" ? "you" : Number(ev.agent_id);
      if (ev.type === "council_look") {
        c.looks.push({ agentId, tool: ev.tool, subject: ev.subject });
        if (c.looks.length > 60) c.looks.splice(0, c.looks.length - 60);
      } else if (ev.type === "council_proposal") {
        c.proposals.push({ agentId, number: ev.number, text: ev.text });
        c.proposals.sort((a, b) => a.number - b.number);
        peep(agentId, 1);
      } else if (ev.type === "council_speech") {
        c.stage = Math.max(c.stage, 2);
        c.banter.push({ agentId, text: ev.text, to: Number(ev.to) });
        peep(agentId, 2);
      } else if (ev.type === "council_banter") {
        c.stage = Math.max(c.stage, 3);
        c.banter.push({ agentId, text: ev.text, to: ev.to ? Number(ev.to) : 0 });
        peep(agentId, 2);
      } else if (ev.type === "council_vote") {
        c.stage = Math.max(c.stage, 3);
        c.votes.push({ agentId, choice: Number(ev.choice) });
      } else if (ev.type === "council_your_vote") {
        c.stage = 4;
        c.asking = ev.ask_id;
        t.open = true;
        announce("Your vote is needed");
      } else if (ev.type === "council_your_vote_closed") c.asking = null;
      else if (ev.type === "council_ruling") c.stage = 5;
      else if (ev.type === "council_silent") c.silent.push({ agentId, reason: ev.reason });
      else if (ev.type === "council_new_lead") {
        c.newLead = { agentId, previous: Number(ev.previous), count: ev.count, of: ev.of };
        leadId = String(ev.agent_id); // the server has saved it already
        if (appSettings?.team) appSettings.team.lead = leadId;
        paintSelection();
        peep(agentId, 5);
        const box = document.querySelector(".council");
        if (box) confetti(box.getBoundingClientRect(), agentColor(agentId));
      } else if (ev.type === "council_carry_out") {
        c.carry = { agentId, idea: ev.idea };
        t.open = true;
      } else if (ev.type === "council_verdict") {
        c.stage = 6;
        c.asking = null;
        c.verdict = {
          winner: ev.winner ? Number(ev.winner) : 0, ruling: ev.ruling, overruled: ev.overruled, tied: ev.tied,
          unanimous: ev.unanimous, bestJoke: ev.best_joke ? Number(ev.best_joke) : 0, score: ev.score || {},
        };
        // the elder has spoken: the thinking above is finished
        t.leadParts.forEach((p) => {
          if (p.type === "reasoning") p.done = true;
        });
        peep(3, 4);
        if (ev.unanimous && !ev.overruled) {
          const box = document.querySelector(".council");
          if (box) confetti(box.getBoundingClientRect(), "#e8a317");
        }
      }
      return true;
    }

    function chatThread(owner, chat) {
      const card = view(chat, "chat", () => {
        const el = elem("div", "bot-chat");
        const head = elem("button", "bot-chat-head");
        head.type = "button";
        head.innerHTML = `<span class="bot-chat-faces"></span><span class="bot-chat-text"><span class="bot-chat-title"></span><span class="bot-chat-last" dir="auto"></span></span><span class="tool-chevron">${CHEVRON_RIGHT_SVG}</span>`;
        head.addEventListener("click", () => {
          chat.open = !el.classList.contains("open");
          setOpen(el, head, chat.open);
          persistTasks();
        });
        el.append(head, fold(elem("div", "bot-chat-body")));
        return el;
      });
      const head = card.querySelector(":scope > .bot-chat-head");
      setOpen(card, head, needsApproval(chat.items) || (chat.open ?? chat.typing != null));
      setHTML(head.querySelector(".bot-chat-faces"), chat.members.map((id) => faceSvg(id, 22, 19)).join(""));
      setText(head.querySelector(".bot-chat-title"), listOf(chat.members.map((id) => getName(agentById(id)))));
      const said = chat.items.filter((i) => i.type === "msg");
      setText(head.querySelector(".bot-chat-last"),
        chat.typing != null ? `${getName(agentById(chat.typing))} is replying\u2026`
          : `${said.length} ${said.length === 1 ? "message" : "messages"} \u00b7 ${(said[said.length - 1]?.text || "").replace(/[*`#]+/g, "").replace(/\s+/g, " ").slice(0, 120)}`);

      let speaker = null;
      const nodes = [];
      chat.items.forEach((item) => {
        if (item.type === "tool") {
          speaker = item.agentId;
          if (!quietStep(item)) nodes.push(toolStep(owner, item, item.agentId));
          return;
        }
        const row = view(item, "say", () => {
          const el = elem("div", "say");
          el.classList.toggle("mine", item.agentId === chat.members[0]);
          el.classList.toggle("failed", !!item.failed);
          el.innerHTML = `${faceSvg(item.agentId, 22, 19)}<div class="say-box"><div class="say-name"></div></div>`;
          el.querySelector(".say-name").textContent = getName(agentById(item.agentId));
          el.querySelector(".say-box").append(markdownBlock(item.text));
          return el;
        });
        nodes.push(row);
      });
      syncChildren(card.querySelector(".bot-chat-body"), nodes);
      return card;
    }

    // ---- events shared by solo and team replies ----
    function updateTool(p, kind, ev) {
      if (!p) return;
      if (kind === "approval") Object.assign(p, { status: "approval", approvalId: ev.approval_id });
      else if (kind === "tool_output") p.live = ((p.live || "") + ev.chunk).slice(-60000);
      else if (kind === "tool_result") {
        Object.assign(p, { status: ev.status, output: ev.output, images: ev.images, seconds: ev.seconds });
        delete p.live;
      }
    }

    // a model's thinking, gathered as it arrives
    function addThought(parts, delta) {
      if (!delta) return;
      let part = parts[parts.length - 1];
      if (part?.type !== "reasoning") parts.push((part = { type: "reasoning", text: "", startedAt: Date.now() }));
      part.text = (part.text + delta).slice(-20000);
      part.lastAt = Date.now();
    }

    function thoughtView(p, live) {
      const card = view(p, "thought", () => {
        const el = elem("div", "reasoning");
        const head = elem("button", "reasoning-head");
        head.type = "button";
        head.innerHTML = `<span class="reasoning-title"></span><span class="tool-chevron">${CHEVRON_RIGHT_SVG}</span>`;
        head.addEventListener("click", () => {
          p.open = !el.classList.contains("open");
          setOpen(el, head, p.open);
          persistTasks();
        });
        const text = elem("div", "reasoning-text");
        text.dir = "auto";
        el.append(head, fold(text));
        return el;
      });
      const head = card.querySelector(":scope > .reasoning-head");
      setOpen(card, head, p.open ?? live); // open while it happens, folded away afterwards
      const title = head.querySelector(".reasoning-title");
      const seconds = Math.max(1, Math.round(((live ? Date.now() : p.lastAt || p.startedAt) - p.startedAt) / 1000));
      if (live) title.dataset.since = p.startedAt;
      else delete title.dataset.since;
      setText(title, live ? `Thinking\u2026 ${seconds}s` : `Thought for ${seconds}s`);
      const text = card.querySelector(".reasoning-text");
      if (text.textContent !== p.text) {
        const atEnd = text.scrollHeight - text.scrollTop - text.clientHeight < 30;
        text.textContent = p.text;
        if (atEnd || live) text.scrollTop = text.scrollHeight;
      }
      return card;
    }

    function setChecklist(parts, ev) {
      const mine = parts.find((p) => p.type === "checklist" && p.agentId === ev.agent_id);
      if (mine) mine.items = ev.items;
      else parts.push({ type: "checklist", agentId: ev.agent_id, items: ev.items });
    }

    function setNotice(parts, text) {
      const last = parts[parts.length - 1];
      if (last?.type === "notice") last.text = text;
      else parts.push({ type: "notice", text });
    }

    // `list` is where chats live: a solo reply's parts, or a team reply's chats
    function applyChatEvent(list, ev) {
      if (!String(ev.type).startsWith("chat_")) return false;
      if (ev.type === "chat_open") {
        list.push({ type: "chat", id: ev.thread_id, members: ev.members.map(Number), items: [], typing: null });
        return true;
      }
      const chat = list.find((c) => c.type === "chat" && c.id === ev.thread_id);
      if (!chat) return true;
      if (ev.type === "chat_msg") {
        chat.typing = null;
        chat.items.push({ type: "msg", agentId: Number(ev.agent_id), text: ev.text || "", failed: !!ev.failed });
      } else if (ev.type === "chat_typing") {
        chat.typing = Number(ev.agent_id);
      } else if (ev.type === "chat_tool") {
        chat.items.push({ type: "tool", agentId: Number(ev.agent_id), id: ev.id, name: ev.name, title: ev.title, args: ev.args || {}, status: "running" });
      } else {
        updateTool(chat.items.find((i) => i.type === "tool" && i.id === ev.id), ev.type.slice(5), ev);
      }
      return true;
    }

    const actionIcon = (shapes, cls = "") =>
      `<svg class="${cls}" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${shapes}</svg>`;
    const COPY_SVG = actionIcon('<rect x="9" y="9" width="11" height="11" rx="2.5"/><path d="M15 9V6.5A2.5 2.5 0 0 0 12.5 4h-6A2.5 2.5 0 0 0 4 6.5v6A2.5 2.5 0 0 0 6.5 15H9"/>');
    const COPIED_SVG = actionIcon('<path pathLength="1" d="M5 12.5 10 17.5 19 7"/>', "act-done");
    const TEAM_SETTINGS_SVG = actionIcon('<path d="M4 7h9M18 7h2M4 17h2M11 17h9"/><circle cx="15.5" cy="7" r="2.5"/><circle cx="8.5" cy="17" r="2.5"/>');
    const RETRY_SVG = actionIcon('<path d="M4 12a8 8 0 1 0 2.4-5.7L4 8.6"/><path d="M4 4v4.6h4.6"/>');

    function replyActions(m) {
      const bar = elem("div", "msg-actions");
      const replyText = () => (m.role === "team" ? "" : m.text || partsText(m));

      if (replyText()) {
        const copy = elem("button", "msg-act");
        copy.type = "button";
        copy.innerHTML =
          `<span class="act-icon">${COPY_SVG}${COPIED_SVG}</span>` +
          `<span class="act-label" aria-hidden="true"><span>Copy</span><span class="act-done">Copied</span></span>`;
        const showCopied = (done) => {
          copy.classList.toggle("done", done);
          copy.setAttribute("aria-label", done ? "Copied" : "Copy reply");
        };
        showCopied(false);
        copy.addEventListener("click", async () => {
          try {
            await navigator.clipboard.writeText(replyText());
          } catch {
            return toast("Clipboard isn't available");
          }
          showCopied(true);
          clearTimeout(copy._timer);
          copy._timer = setTimeout(() => showCopied(false), 1600);
        });
        bar.appendChild(copy);
      }

      const retry = elem("button", "msg-act retry");
      retry.type = "button";
      retry.innerHTML = `<span class="act-icon">${RETRY_SVG}</span><span>Retry</span>`;
      retry.addEventListener("click", () => retryMessage(m));
      bar.appendChild(retry);

      if (m.role === "team" || teamOf.has(m)) {
        const customize = elem("button", "msg-act");
        customize.type = "button";
        customize.innerHTML = `<span class="act-icon">${TEAM_SETTINGS_SVG}</span><span>Customize team</span>`;
        customize.addEventListener("click", () => openSettings("team"));
        bar.appendChild(customize);
      }

      return bar;
    }

    function paintAgent(el, m, opts = {}) {
      const parts = m.parts || [];
      const isStreaming = !!m.streaming || m.text == null;
      const nodes = [];

      if (parts.length) {
        parts.forEach((p, i) => {
          if (p.type === "tool") {
            if (!quietStep(p)) nodes.push(toolStep(m, p));
          } else if (p.type === "reasoning") nodes.push(thoughtView(p, isStreaming && i === parts.length - 1));
          else if (p.type === "chat") nodes.push(chatThread(m, p));
          else if (p.type === "checklist") nodes.push(checklistView(p));
          else if (p.type === "notice") {
            if (isStreaming && i === parts.length - 1) nodes.push(view(p, "note", () => textBlock(p.text, "note")));
          } else if (p.text) nodes.push(markdownView(p, p.text, isStreaming && i === parts.length - 1));
        });
      } else if (m.text != null && !m.error && m.text !== "") {
        nodes.push(markdownView(m, m.text)); // replies saved before tools existed
      }

      if (m.error) {
        const err = view(m, "error", () => textBlock("", "error"));
        // the server's status number ("500: …") means nothing to the reader
        err.textContent = String(m.errorText ?? m.text ?? "Something went wrong.").replace(/^[45]\d\d:\s*/, "") + " ";
        if (m.error === "no_provider" || m.error === "provider_error") {
          const link = elem("button", "link-btn");
          link.type = "button";
          link.textContent = "Open settings";
          link.addEventListener("click", () => openSettings(m.error === "no_provider" ? "agents" : "providers"));
          err.appendChild(link);
        }
        nodes.push(err);
      }
      if (m.stopped) nodes.push(view(m, "stopped", () => textBlock("Stopped", "note")));

      const hasVisibleText =
        parts.some((p) => p.type === "text" && p.text && p.text.trim()) ||
        (m.text != null && m.text.trim() !== "");
      const hasActiveTool = parts.some((p) => p.type === "tool" && (p.status === "running" || p.status === "approval"));

      if (isStreaming) {
        const thinkingNow = parts[parts.length - 1]?.type === "reasoning";
        if (!hasVisibleText && !hasActiveTool && !thinkingNow && !m.error && !m.stopped) nodes.push(dotsView(m));
      } else if (opts.actions !== false) {
        const slot = hasVisibleText ? "actions" : "retryOnly";
        nodes.push(view(m, slot, () => replyActions(m)));
      }

      syncChildren(el, nodes);
    }

    const teamOf = new WeakMap(); // a member reply or final answer -> its team message
    const pendingRepaints = new Map(); // msg -> rafId

    function linkTeam(t) {
      (t.runs || []).forEach((r) => teamOf.set(r, t));
      if (t.final) teamOf.set(t.final, t);
    }

    function moodOf(m) {
      if (m.role === "team") {
        if (!m.finishedAt && !m.stopped) return teamHasApproval(m) ? "waiting" : "working";
        return m.final?.error ? "failed" : "idle";
      }
      if (needsApproval(m.parts)) return "waiting";
      if (m.streaming || m.text == null) return "working";
      return m.error ? "failed" : "idle";
    }

    function setMood(contentEl, m) {
      const msg = contentEl.closest(".msg-agent");
      if (!msg) return;
      msg._message = m;
      const next = moodOf(m);
      const previous = msg.dataset.mood;
      if (next === previous) return;
      msg.dataset.mood = next;
      ["working", "waiting", "failed"].forEach((mood) => msg.classList.toggle(mood, next === mood));
      const botId = m.role === "team" ? m.leadId : m.agentId;
      const who = m.role === "team" ? "The team" : `${getName(agentById(m.agentId))}`;
      if (next === "waiting") announce(`${who} is waiting for your approval`);
      if (!previous || previous === "idle" || (next !== "idle" && next !== "failed")) return;

      // play the ending on this reply and on the bot everywhere else
      const play = (state, ms, delay = 0) => {
        msg._reactions = queueReaction(msg._reactions || [], state, ms, delay);
        react(botId, state, ms, delay);
      };
      if (m.stopped || m.final?.stopped) {
        play("sad", 2200);
      } else if (next === "failed") {
        play("exclamation", 2400);
      } else {
        announce(`${who} finished`);
        play("burst", 750);
        play("happy", 1700, 750);
      }
    }

    function repaintMessage(m) {
      const team = teamOf.get(m);
      if (team) return repaintMessage(team);
      const raf = pendingRepaints.get(m);
      if (raf) {
        cancelAnimationFrame(raf);
        pendingRepaints.delete(m);
      }
      const el = messageEls.get(m);
      if (!el?.isConnected) return;
      const nearBottom = chat.scrollHeight - chat.scrollTop - chat.clientHeight < 140;
      if (m.role === "team") paintTeam(el, m);
      else paintAgent(el, m);
      setMood(el, m);
      paintStatus();
      if (nearBottom) chat.scrollTop = chat.scrollHeight;
      updateJump();
    }

    function scheduleRepaint(m, finalOnly = false) {
      const target = teamOf.get(m) || m;
      if (pendingRepaints.has(target)) return;
      const id = requestAnimationFrame(() => {
        pendingRepaints.delete(target);
        const el = messageEls.get(target);
        if (!el?.isConnected) return;
        const nearBottom = chat.scrollHeight - chat.scrollTop - chat.clientHeight < 140;
        if (finalOnly && target.role === "team" && target.final) {
          const finalEl = el.querySelector(".team-final");
          if (finalEl) {
            paintAgent(finalEl, target.final);
            if (nearBottom) chat.scrollTop = chat.scrollHeight;
            return;
          }
        }
        if (target.role === "team") paintTeam(el, target);
        else paintAgent(el, target);
        setMood(el, target);
        paintStatus();
        if (nearBottom) chat.scrollTop = chat.scrollHeight;
        updateJump();
      });
      pendingRepaints.set(target, id);
    }

    function runState(r) {
      if (r.text == null) {
        return (r.parts || []).some((p) => p.type === "tool" && p.status === "approval") ? "approval" : "running";
      }
      if (r.error) return "error";
      if (r.stopped) return "stopped";
      return "done";
    }

    function elapsedSecs(t) {
      if (!t.startedAt) return 0;
      const end = t.finishedAt || Date.now();
      return Math.max(1, Math.round((end - t.startedAt) / 1000));
    }

    function teamHasApproval(t) {
      if (t.v === 2) {
        if (needsApproval(t.leadParts) || needsApproval(t.chats)) return true;
        return (t.subtasks || []).some((st) => needsApproval(st.parts));
      }
      return (t.runs || []).some((r) => (r.parts || []).some((p) => p.type === "tool" && p.status === "approval"));
    }

    function teamStatusText(t) {
      if (t.stopped) {
        const secs = t.finishedAt && t.startedAt ? elapsedSecs(t) : 0;
        return { text: secs ? `Stopped after ${secs}s` : "Stopped", busy: false, approval: false };
      }

      if (t.v === 2) {
        if (t.finishedAt) {
          const hasErr = !!(t.final && t.final.error);
          if (hasErr && !(t.final.text && t.final.text.trim())) {
            return { text: "Failed", busy: false, approval: false };
          }
          const secs = t.startedAt ? elapsedSecs(t) : 0;
          return { text: secs ? `Completed in ${secs}s` : "Completed", busy: false, approval: false };
        }
        if (teamHasApproval(t)) {
          return { text: "Waiting for your approval", busy: true, approval: true };
        }
        const talking = (t.chats || []).find((c) => c.typing != null);
        if (talking) {
          return { text: `${listOf(talking.members.map((id) => getName(agentById(id))))} are talking\u2026`, busy: true, approval: false };
        }
        const liveRoom = (t.discussions || []).find((r) => !r.closed);
        if (liveRoom) {
          return { text: `Discussion: ${liveRoom.topic}`, busy: true, approval: false };
        }
        const runningSubtasks = (t.subtasks || []).filter((st) => st.status === "running");
        if (runningSubtasks.length > 0) {
          const n = runningSubtasks.length;
          const who = nameList([...new Set(runningSubtasks.map((st) => st.agentId))]);
          return { text: `${who} ${n === 1 ? "is" : "are"} working…`, busy: true, approval: false };
        }
        if (t.phase === "synthesizing") {
          return {
            text: t.phaseLabel || `${getName(agentById(t.leadId))} is writing the final answer…`,
            busy: true,
            approval: false,
          };
        }
        return {
          text: t.phaseLabel || `${getName(agentById(t.leadId))} is planning…`,
          busy: true,
          approval: false,
        };
      }

      // Legacy team messages saved before v2
      const runs = t.runs || [];
      const done = runs.filter((r) => r.text != null).length;
      if (t.final && t.final.text != null) {
        const secs = t.finishedAt && t.startedAt ? elapsedSecs(t) : 0;
        return { text: secs ? `Completed in ${secs}s` : "Completed", busy: false, approval: false };
      }
      if (done < runs.length) {
        return { text: `${runs.length} agents working · ${done} done`, busy: true, approval: teamHasApproval(t) };
      }
      return { text: `${getName(agentById(t.leadId))} is writing the final answer…`, busy: true, approval: false };
    }

    function subtaskState(st) {
      if ((st.parts || []).some((p) => p.type === "tool" && p.status === "approval")) return "approval";
      if (st.status === "running") return "running";
      if (st.status === "error" || st.error) return "error";
      if (st.status === "stopped") return "stopped";
      return "done";
    }

    function buildSubtaskCard(t, st) {
      const card = view(st, "card", () => {
        const el = elem("div", "subtask-card");
        const head = elem("button", "subtask-head");
        head.type = "button";
        head.innerHTML =
          faceSvg(st.agentId, 18, 15) +
          `<span class="subtask-agent"></span><span class="subtask-dot">·</span>` +
          `<span class="subtask-title" dir="auto"></span><span class="subtask-state"></span>` +
          `<span class="subtask-chev">${CHEVRON_RIGHT_SVG}</span>`;
        head.addEventListener("click", () => {
          st.open = !st.open;
          setOpen(el, head, st.open);
          repaintMessage(t);
          persistTasks();
        });
        el.append(head, fold(elem("div", "subtask-body")));
        return el;
      });
      card._subtask = st;

      const head = card.querySelector(":scope > .subtask-head");
      setOpen(card, head, !!st.open);
      setText(head.querySelector(".subtask-agent"), `${getName(agentById(st.agentId))}`);
      setText(head.querySelector(".subtask-title"), st.title || "Subtask");

      const stateKey = subtaskState(st);
      const state = head.querySelector(".subtask-state");
      if (state.dataset.key !== stateKey) {
        state.dataset.key = stateKey;
        state.className = `subtask-state ${stateKey}`;
        if (stateKey === "approval") state.innerHTML = `<span>Approval</span>`;
        else if (stateKey === "running") state.textContent = "Working";
        else if (stateKey === "done") state.innerHTML = `${CHECK_SVG}<span class="sr-only">Done</span>`;
        else if (stateKey === "error") state.innerHTML = `${ERR_X_SVG}<span class="sr-only">Failed</span>`;
        else state.textContent = "Stopped";
      }

      const nodes = [];
      if (st.instructions) {
        const instr = view(st, "instr", () => {
          const el = elem("div", "subtask-instr");
          el.dir = "auto";
          return el;
        });
        setText(instr, st.instructions);
        nodes.push(instr);
      }

      const parts = st.parts || [];
      parts.forEach((p, i) => {
        if (p.type === "tool") {
          if (!quietStep(p)) nodes.push(toolStep(t, p, st.agentId));
        } else if (p.type === "reasoning") {
          nodes.push(thoughtView(p, st.status === "running" && i === parts.length - 1));
        } else if (p.type === "checklist") {
          nodes.push(checklistView(p));
        } else if (p.type === "notice") {
          if (st.status === "running" && i === parts.length - 1) nodes.push(view(p, "note", () => textBlock(p.text, "note")));
        } else if (p.type === "followup") {
          nodes.push(
            view(p, "followup", () => {
              const callout = elem("div", "followup-callout");
              const fh = elem("div", "followup-head");
              fh.innerHTML = `${faceSvg(p.fromId ?? t.leadId, 14, 12)}<span></span>`;
              fh.querySelector("span").textContent = `${getName(agentById(p.fromId ?? t.leadId))} followed up`;
              const ft = elem("div", "followup-text");
              ft.dir = "auto";
              ft.textContent = p.text || "";
              callout.append(fh, ft);
              return callout;
            })
          );
        } else if (p.type === "text" && p.text) {
          nodes.push(markdownView(p, p.text, st.status === "running" && i === parts.length - 1));
        }
      });

      if (!parts.some((p) => p.type === "text" && p.text) && st.summary) {
        nodes.push(markdownView(st, st.summary));
      }

      if (st.error) {
        const err = view(st, "error", () => textBlock("", "error"));
        setText(err, st.error);
        nodes.push(err);
      }

      if (st.status === "running") {
        const last = parts[parts.length - 1];
        const waitingForText = !last || last.type === "followup" || (last.type === "tool" && last.status !== "running" && last.status !== "approval");
        // (a thinking block already shows that it is busy)
        if (waitingForText) nodes.push(dotsView(st));
      }

      syncChildren(card.querySelector(".subtask-body"), nodes);
      return card;
    }

    function buildRoomCard(t, room) {
      const card = view(room, "card", () => {
        const el = elem("div", "room-card");
        const head = elem("button", "room-head");
        head.type = "button";
        head.innerHTML =
          `<span class="room-icon">${ROOM_SVG}</span><span class="room-topic" dir="auto"></span>` +
          `<span class="stack-faces"></span><span class="room-tag"></span>` +
          `<span class="room-chev">${CHEVRON_RIGHT_SVG}</span>`;
        head.addEventListener("click", () => {
          room.open = !room.open;
          setOpen(el, head, room.open);
          repaintMessage(t);
          persistTasks();
        });
        el.append(head, fold(elem("div", "room-thread")));
        return el;
      });

      const head = card.querySelector(":scope > .room-head");
      setOpen(card, head, !!room.open);
      setText(head.querySelector(".room-topic"), room.topic || "Team discussion");

      const participants = room.participants?.length ? room.participants : t.members;
      setHTML(head.querySelector(".stack-faces"), participants.map((id) => faceSvg(id, 15, 12)).join(""));

      const isLive = !room.closed && !t.stopped && !t.finishedAt;
      const count = (room.messages || []).length;
      const tag = head.querySelector(".room-tag");
      tag.classList.toggle("live", isLive);
      setHTML(tag, isLive ? `<span>Live</span>` : `${count} ${count === 1 ? "message" : "messages"}`);

      const nodes = (room.messages || []).map((rm) =>
        view(rm, "msg", () => {
          const row = elem("div", "room-msg");
          row.innerHTML = faceSvg(rm.agentId, 18, 15);
          const body = elem("div", "room-msg-body");
          const author = elem("div", "room-msg-author");
          const nameEl = elem("span");
          nameEl.textContent = `${getName(agentById(rm.agentId))}`;
          author.appendChild(nameEl);
          if (String(rm.agentId) === String(room.leadId ?? t.leadId) || rm.role === "lead") {
            const leadTag = elem("span", "room-lead-tag");
            leadTag.textContent = "Lead";
            author.appendChild(leadTag);
          }
          body.append(author, markdownBlock(rm.text));
          row.appendChild(body);
          return row;
        })
      );

      if (room.typingAgentId != null && isLive) {
        const typing = view(room, "typing", () => elem("div", "room-typing"));
        if (typing.dataset.agent !== String(room.typingAgentId)) {
          typing.dataset.agent = String(room.typingAgentId);
          typing.innerHTML =
            `${faceSvg(room.typingAgentId, 18, 15)}<span></span>`;
          typing.querySelector("span").textContent = `${getName(agentById(room.typingAgentId))} is replying…`;
        }
        nodes.push(typing);
      }

      syncChildren(card.querySelector(".room-thread"), nodes);
      return card;
    }

    function paintLegacyTeam(el, t) {
      el.innerHTML = "";
      const card = document.createElement("div");
      card.className = "team-card" + (t.open ? " open" : "");

      const head = document.createElement("button");
      head.type = "button";
      head.className = "team-head";
      const status = teamStatusText(t);
      head.innerHTML =
        `<span class="stack-faces">${t.members.map((id) => faceSvg(id, 16, 13)).join("")}</span>` +
        `<span class="team-status${status.approval ? " approval" : ""}">${status.busy && !status.approval ? '<span class="spinner"></span>' : ""}<span></span></span>` +
        `<span class="team-chev">${CHEVRON_RIGHT_SVG}</span>`;
      head.querySelector(".team-status span:last-child").textContent = status.text;
      head.addEventListener("click", () => {
        t.open = !t.open;
        t.userToggled = true;
        repaintMessage(t);
        persistTasks();
      });
      card.appendChild(head);

      const body = document.createElement("div");
      body.className = "team-body";

      const tabs = document.createElement("div");
      tabs.className = "team-tabs";
      if (!t.runs.some((r) => r.agentId === t.selected)) t.selected = t.runs[0]?.agentId;
      t.runs.forEach((r) => {
        const tab = document.createElement("button");
        tab.type = "button";
        tab.className = "team-tab" + (r.agentId === t.selected ? " active" : "");
        const state = runState(r);
        let icon = "";
        if (state === "running") icon = '<span class="spinner"></span>';
        else if (state === "approval") icon = "!";
        else if (state === "done") icon = CHECK_SVG;
        else if (state === "error") icon = ERR_X_SVG;
        tab.innerHTML = `${faceSvg(r.agentId, 16, 13)}<span></span><span class="tab-state ${state}">${icon}</span>`;
        tab.querySelector("span").textContent = `${getName(agentById(r.agentId))}`;
        tab.addEventListener("click", () => {
          t.selected = r.agentId;
          repaintMessage(t);
        });
        tabs.appendChild(tab);
      });
      body.appendChild(tabs);

      const selected = t.runs.find((r) => r.agentId === t.selected);
      if (selected) {
        const panel = document.createElement("div");
        panel.className = "team-panel msg-content";
        paintAgent(panel, selected, { actions: false });
        body.appendChild(panel);
      }
      card.appendChild(body);
      el.appendChild(card);

      if (t.final) {
        const final = document.createElement("div");
        final.className = "team-final msg-content";
        paintAgent(final, t.final);
        el.appendChild(final);
      } else if (t.finishedAt || t.stopped) {
        el.appendChild(replyActions(t));
      }
    }

    function teamSection(t, slot, label, items) {
      const sec = view(t, slot, () => {
        const el = elem("div", "team-sec");
        el.append(elem("div", "team-sec-label"), elem("div", slot === "subSec" ? "subtasks-list" : "discussions-list"));
        return el;
      });
      setText(sec.firstElementChild, label);
      syncChildren(sec.lastElementChild, items);
      return sec;
    }

    // Teammates (not the lead) who actually did something
    function teamHelpers(t) {
      const ids = [
        ...(t.subtasks || []).map((st) => st.agentId),
        ...(t.discussions || []).flatMap((room) => (room.messages || []).map((m) => m.agentId)),
        ...(t.chats || []).flatMap((chat) => chat.members),
        ...(t.council?.members || []),
      ];
      return [...new Set(ids)].filter((id) => id !== t.leadId);
    }

    function nameList(ids) {
      if (ids.length > 2) return `${ids.length} teammates`;
      return listOf(ids.map((id) => getName(agentById(id))));
    }

    function paintTeam(el, t) {
      if (t.v !== 2 && Array.isArray(t.runs)) return paintLegacyTeam(el, t);

      const card = view(t, "card", () => {
        const c = elem("div", "team-card v2");
        const head = elem("button", "team-head");
        head.type = "button";
        head.innerHTML =
          `<span class="stack-faces"></span>` +
          `<span class="team-status"><span class="spinner"></span><span class="team-status-text"></span></span>` +
          `<span class="team-count"></span>` +
          `<span class="team-chev">${CHEVRON_RIGHT_SVG}</span>`;
        head.addEventListener("click", () => {
          t.open = !t.open;
          t.userToggled = true;
          setOpen(c, head, t.open);
          repaintMessage(t);
          persistTasks();
        });
        c.append(head, fold(elem("div", "team-body")));
        return c;
      });

      const leadParts = t.leadParts || [];
      const subtasks = t.subtasks || [];
      const discussions = t.discussions || [];
      const over = !!t.finishedAt || !!t.stopped;
      const chats = t.chats || [];
      const plans = t.plans || [];
      const hasWork = leadParts.length + subtasks.length + discussions.length + chats.length + plans.length > 0 || !!t.council;
      // a lead that answered (or failed) on its own needs no team line at all
      card.classList.toggle("empty", !!t.finishedAt && !t.stopped && !hasWork);

      const head = card.querySelector(":scope > .team-head");
      setOpen(card, head, !!t.open && hasWork);
      head.disabled = !hasWork;
      const status = teamStatusText(t);
      const helpers = teamHelpers(t);
      setHTML(head.querySelector(".stack-faces"), over ? helpers.map((id) => faceSvg(id, 18, 15)).join("") : "");

      // while working: what is happening; afterwards: who helped and how long it took
      let summary = status.text;
      if (over) {
        const time = t.startedAt && t.finishedAt ? ` · ${elapsedSecs(t)}s` : "";
        summary = t.stopped ? `Stopped${time}` : t.council ? `The council met${time}`
          : helpers.length ? `Worked with ${nameList(helpers)}${time}` : `Worked on it${time}`;
      }

      const statusEl = head.querySelector(".team-status");
      statusEl.classList.toggle("approval", status.approval);
      const spinner = statusEl.firstElementChild;
      spinner.hidden = !status.busy || status.approval;
      const statusText = statusEl.lastElementChild;
      if (statusText.textContent !== tr(summary)) {
        const changed = !!statusText.textContent;
        statusText.textContent = tr(summary);
        statusText.classList.remove("swap");
        if (changed) {
          void statusText.offsetWidth;
          statusText.classList.add("swap");
        }
      }
      const finished = subtasks.filter((st) => st.status !== "running").length;
      setText(head.querySelector(".team-count"), !over && subtasks.length > 1 ? `${finished} of ${subtasks.length}` : "");

      const body = [];
      if (t.council) body.push(councilView(t));
      if (leadParts.length) {
        const leadSec = view(t, "lead", () => elem("div", "lead-activity"));
        const items = [];
        leadParts.forEach((p) => {
          if (p.type === "tool") {
            if (!quietStep(p)) items.push(toolStep(t, p, t.leadId));
          } else if (p.type === "reasoning") {
            items.push(thoughtView(p, !over && !t.final && !p.done && p === leadParts[leadParts.length - 1]));
          } else if (p.type === "checklist") {
            items.push(checklistView(p));
          } else if (p.type === "notice") {
            if (!over) items.push(view(p, "note", () => textBlock(p.text, "note")));
          } else if (p.type === "text" && p.text) {
            items.push(
              view(p, "note", () => {
                const note = elem("div", "lead-note");
                note.appendChild(markdownBlock(p.text));
                return note;
              })
            );
          }
        });
        syncChildren(leadSec, items);
        body.push(leadSec);
      }

      if (plans.length) body.push(teamSection(t, "planSec", "Plans", plans.map(planView)));
      if (subtasks.length) body.push(teamSection(t, "subSec", "Tasks", subtasks.map((st) => buildSubtaskCard(t, st))));
      if (chats.length) body.push(teamSection(t, "chatSec", "Chats", chats.map((chat) => chatThread(t, chat))));
      if (discussions.length) {
        const label = discussions.length === 1 ? "Discussion" : "Discussions";
        body.push(teamSection(t, "roomSec", label, discussions.map((room) => buildRoomCard(t, room))));
      }

      syncChildren(card.querySelector(".team-body"), body);

      const nodes = [card];
      if (t.final) {
        const final = view(t, "final", () => elem("div", "team-final msg-content"));
        paintAgent(final, t.final);
        nodes.push(final);
      } else if (t.finishedAt || t.stopped) {
        nodes.push(view(t, "teamActions", () => replyActions(t)));
      }
      syncChildren(el, nodes);
    }

    // Renders a message; returns the content element for agent and team messages
    function renderMessage(m, animate) {
      const msg = document.createElement("div");
      msg.className = `msg ${m.role === "user" ? "msg-user" : "msg-agent"}`;
      if (animate) msg.classList.add("animate");

      if (m.role === "user") {
        if (m.files?.length) {
          const files = document.createElement("div");
          files.className = "msg-files";
          m.files.forEach((f) => files.appendChild(buildAttachmentCard(f)));
          msg.appendChild(files);
        }
        if (m.text) {
          const bubble = document.createElement("div");
          bubble.className = "bubble";
          bubble.dir = "auto";
          bubble.textContent = m.text;
          msg.appendChild(bubble);
        }
        chatInner.appendChild(msg);
        return null;
      }

      const isTeam = m.role === "team";
      if (isTeam) {
        msg.classList.add("msg-team");
        linkTeam(m);
      }
      const authorId = isTeam ? m.leadId : m.agentId;

      msg.style.setProperty("--agent", agentColor(authorId));

      const avatar = document.createElement("div");
      avatar.className = "msg-avatar";
      avatar.innerHTML = faceSvg(authorId);

      const body = document.createElement("div");
      body.className = "msg-body";

      const name = document.createElement("div");
      name.className = "msg-name";
      if (isTeam) {
        name.dir = "auto";
        name.textContent = `${m.teamName || tr("Team")} `;
        const sub = document.createElement("span");
        sub.className = "msg-name-sub";
        sub.textContent = `· led by ${getName(agentById(m.leadId))}`;
        name.appendChild(sub);
      } else {
        name.dataset.agentId = m.agentId;
        name.textContent = `${getName(agentById(m.agentId))}`;
      }

      const content = document.createElement("div");
      content.className = "msg-content";
      if (isTeam) paintTeam(content, m);
      else paintAgent(content, m);
      messageEls.set(m, content);

      body.append(name, content);
      msg.append(avatar, body);
      chatInner.appendChild(msg);
      setMood(content, m);
      if (animate) flyFace(msg);
      return content;
    }

    /* ---------- Backend ---------- */
    async function api(method, path, body) {
      let res;
      try {
        res = await fetch(path, {
          method,
          headers: body ? { "Content-Type": "application/json" } : undefined,
          body: body ? JSON.stringify(body) : undefined,
        });
      } catch {
        const err = new Error("Can't reach the app. Is start.bat still running?");
        err.code = "offline";
        throw err;
      }
      const data = await res.json().catch(() => ({}));
      if (!res.ok || data.error) {
        const err = new Error(data.error || `Request failed (${res.status})`);
        err.code = data.code || "error";
        throw err;
      }
      return data;
    }

    // Streams NDJSON events from a POST endpoint, exiting immediately on done/error
    async function streamEndpoint(url, body, onEvent, signal) {
      let res;
      try {
        res = await fetch(url, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
          signal,
        });
      } catch (e) {
        if (e.name === "AbortError") throw e;
        const err = new Error("Can't reach the app. Is start.bat still running?");
        err.code = "offline";
        throw err;
      }
      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        const err = new Error(data.error || `Request failed (${res.status})`);
        err.code = data.code || "error";
        throw err;
      }
      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";
      let finished = false;

      const handleLine = (raw) => {
        const line = raw.trim();
        if (!line) return false;
        let ev;
        try {
          ev = JSON.parse(line);
        } catch {
          return false;
        }
        if (ev.type === "ping") return false;
        onEvent(ev);
        if (ev.type === "done" || ev.type === "error") {
          finished = true;
          return true;
        }
        return false;
      };

      try {
        for (;;) {
          const { value, done } = await reader.read();
          if (done) break;
          buffer += decoder.decode(value, { stream: true });
          let idx;
          while ((idx = buffer.indexOf("\n")) >= 0) {
            const line = buffer.slice(0, idx);
            buffer = buffer.slice(idx + 1);
            if (handleLine(line)) {
              reader.cancel().catch(() => {});
              return;
            }
          }
        }
        buffer += decoder.decode();
        if (!finished && buffer.trim()) {
          handleLine(buffer);
        }
      } finally {
        if (finished) reader.cancel().catch(() => {});
      }
    }

    const TEXT_EXTS = new Set([
      "txt", "md", "json", "csv", "log", "xml", "yml", "yaml", "ini", "toml", "html", "css",
      "js", "ts", "jsx", "tsx", "py", "java", "c", "cpp", "h", "cs", "go", "rs", "php", "rb",
      "sh", "bat", "ps1", "sql",
    ]);

    const SENDABLE_IMAGES = ["image/png", "image/jpeg", "image/gif", "image/webp"];

    const readDataUrl = (blob) =>
      new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result);
        reader.onerror = () => reject(reader.error);
        reader.readAsDataURL(blob);
      });

    // Shrink huge pictures and convert unusual formats so providers accept them
    async function prepareImage(file) {
      const bitmap = await createImageBitmap(file);
      const longest = Math.max(bitmap.width, bitmap.height);
      if (SENDABLE_IMAGES.includes(file.type) && file.size <= 3.5 * 1024 * 1024 && longest <= 4096) {
        bitmap.close();
        return readDataUrl(file);
      }
      const scale = Math.min(1, 2048 / longest);
      const canvas = document.createElement("canvas");
      canvas.width = Math.max(1, Math.round(bitmap.width * scale));
      canvas.height = Math.max(1, Math.round(bitmap.height * scale));
      const ctx = canvas.getContext("2d");
      ctx.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
      let url = canvas.toDataURL("image/png");
      if (url.length > 4.5 * 1024 * 1024) {
        // too heavy as PNG: JPEG on a white background
        ctx.globalCompositeOperation = "destination-over";
        ctx.fillStyle = "#ffffff";
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        url = canvas.toDataURL("image/jpeg", 0.88);
      }
      bitmap.close();
      return url;
    }

    // Text files are sent inline so the model can read them, pictures are uploaded
    // (their ids land on userMsg.files), other files are listed by name.
    async function buildUserContent(text, items, userMsg) {
      let content = text || "";
      for (const [i, item] of items.entries()) {
        const ext = item.name.split(".").pop().toLowerCase();
        const isText = item.file && (item.file.type.startsWith("text/") || TEXT_EXTS.has(ext));
        if (item.isImage) {
          try {
            const { id } = await api("POST", "/api/files", { data: await prepareImage(item.file) });
            userMsg.files[i].fileId = id;
            content += `\n\n[Attached image: ${item.name}]`;
          } catch (err) {
            console.error(err);
            toast(`Couldn't send ${item.name}`);
            content += `\n\n[Attached image that could not be sent: ${item.name}]`;
          }
        } else if (isText && item.file.size <= 300 * 1024) {
          const body = await item.file.text();
          content += `\n\nFile: ${item.name}\n\`\`\`${ext}\n${body}\n\`\`\``;
        } else {
          content += `\n\n[Attached file: ${item.name}]`;
        }
      }
      return content.trim();
    }

    // What the model was sent for an earlier message (file contents included)
    function historyContent(m) {
      if (m.content) return m.content;
      const names = (m.files || []).map((f) => `[Attached file: ${f.name}]`).join("\n");
      return [m.text, names].filter(Boolean).join("\n\n");
    }

    // The conversation as one agent sees it: its own replies are "assistant",
    // replies from other agents arrive from the user side as "[Agent X]: ...".
    function buildMessagesFor(task, agentId, currentUserMsg, currentContent, stopAt = null) {
      const out = [];
      const add = (role, content, files) => {
        if (!content) return;
        const images = (files || []).map((f) => f.fileId).filter(Boolean);
        out.push(images.length ? { role, content, images } : { role, content });
      };
      for (const m of task.messages) {
        if (m === stopAt) break;
        if (m === currentUserMsg) {
          add("user", currentContent, m.files);
        } else if (m.role === "user") {
          add("user", historyContent(m), m.files);
        } else {
          const src = m.role === "team" ? m.final : m;
          if (!src) continue;
          const legacyError = src.error && !(src.parts || []).length;
          if (src.text == null || !src.text.trim() || legacyError) continue;
          const author = m.role === "team" ? m.leadId : src.agentId;
          if (String(author) === String(agentId)) add("assistant", src.text);
          else add("user", `[${getName(agentById(author))}]: ${src.text}`);
        }
      }
      return out;
    }

    function newRunId() {
      return Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 10);
    }

    function startRun(taskId) {
      const abortController = new AbortController();
      const runId = newRunId();
      currentRun = { abortController, runId, taskId };
      setBusy(true);
      return currentRun;
    }

    function stopCurrentRun() {
      if (!currentRun) return;
      const { abortController, runId } = currentRun;
      abortController.abort();
      fetch("/api/cancel", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ run_id: runId }),
      }).catch(() => {});
    }

    function denyPendingApprovals(parts) {
      (parts || []).forEach((p) => {
        if (p.type === "tool" && p.status === "approval" && p.approvalId) {
          api("POST", "/api/approve", { approval_id: p.approvalId, allow: false }).catch(() => {});
        }
        if (p.type === "chat") denyPendingApprovals(p.items);
      });
    }

    function appendTextDelta(parts, delta) {
      if (!delta) return;
      const last = parts[parts.length - 1];
      if (last && last.type === "text") last.text += delta;
      else parts.push({ type: "text", text: delta });
    }

    function agentRequest(task, agent, extra) {
      return {
        agent_id: Number(agent.dataset.id),
        agent_name: getName(agent),
        workspace: task.workspace || currentWorkspace,
        approval_mode: approvalMode,
        options: { ...menuOptions },
        ...extra,
      };
    }

    // Streams one Solo agent turn into reply object `m`
    async function streamInto(m, body, signal, onChange) {
      Object.assign(m, { text: null, parts: [], error: null, errorText: null, stopped: false, streaming: true });
      onChange(false);
      const findTool = (id) => m.parts.find((p) => p.type === "tool" && p.id === id);
      try {
        await streamEndpoint(
          "/api/chat",
          body,
          (ev) => {
            if (ev.type === "text_delta") {
              appendTextDelta(m.parts, ev.delta);
              m.text = partsText(m);
              onChange(true);
              return;
            }
            if (ev.type === "text") {
              if (ev.text) m.parts.push({ type: "text", text: ev.text });
            } else if (ev.type === "tool") {
              m.parts.push({ type: "tool", id: ev.id, name: ev.name, title: ev.title, args: ev.args, status: "running" });
            } else if (["approval", "tool_result", "tool_output"].includes(ev.type)) {
              updateTool(findTool(ev.id), ev.type, ev);
            } else if (ev.type === "reasoning_delta") {
              addThought(m.parts, ev.delta);
              onChange(true);
              return;
            } else if (ev.type === "checklist") {
              setChecklist(m.parts, ev);
            } else if (ev.type === "notice") {
              setNotice(m.parts, ev.text);
            } else if (applyChatEvent(m.parts, ev)) {
              // handled: the chat card lives among the reply's parts
            } else if (ev.type === "error") {
              m.error = ev.code || "error";
              m.errorText = ev.message;
            } else if (ev.type === "done") {
              m.streaming = false;
            } else {
              return;
            }
            onChange(false);
          },
          signal
        );
      } catch (err) {
        if (err.name === "AbortError") {
          m.stopped = true;
          denyPendingApprovals(m.parts);
        } else {
          m.error = err.code || "error";
          m.errorText = err.message;
          console.error(err);
        }
      }

      m.streaming = false;
      stopPendingParts(m.parts);
      m.text = partsText(m);
      if (!m.text && !m.error && !m.stopped && !m.parts.some((p) => p.type !== "reasoning")) {
        m.parts.push({ type: "text", text: "(empty response)" });
        m.text = "(empty response)";
      }
      onChange(false);
    }

    async function runSolo(task, agent, userMsg, content, signal, runId, existing = null) {
      let m = existing;
      if (!m) {
        m = { role: "agent", agentId: Number(agent.dataset.id), text: null, parts: [], streaming: true };
        task.messages.push(m);
        if (currentTaskId === task.id) {
          renderMessage(m, true);
          scrollChatToBottom();
        }
      }
      react(agent.id, "wide", 500);
      await streamInto(
        m,
        agentRequest(task, agent, {
          run_id: runId,
          role: "solo",
          messages: buildMessagesFor(task, m.agentId, userMsg, content, m),
        }),
        signal,
        (isDelta) => {
          if (isDelta) {
            scheduleRepaint(m);
            schedulePersist();
          } else {
            repaintMessage(m);
            persistTasks();
          }
        }
      );
    }

    // Team: Lead plans, delegates subtasks, follows up / opens discussion rooms, writes final answer
    async function runTeam(task, members, lead, userMsg, content, signal, runId, existing = null) {
      const freshState = {
        role: "team",
        v: 2,
        members: members.map((a) => Number(a.dataset.id)),
        leadId: Number(lead.dataset.id),
        phase: "planning",
        phaseLabel: `${getName(lead)} is planning…`,
        teamName: teamName(),
        roles: { ...(appSettings?.team?.roles || {}) },
        leadParts: [],
        subtasks: [],
        discussions: [],
        chats: [],
        plans: [],
        council: null,
        final: null,
        open: true,
        userToggled: false,
        startedAt: Date.now(),
        finishedAt: null,
        stopped: false,
      };

      let t = existing;
      if (t) {
        delete t.runs;
        delete t.selected;
        Object.assign(t, freshState);
        linkTeam(t);
        repaintMessage(t);
      } else {
        t = freshState;
        task.messages.push(t);
        linkTeam(t);
        if (currentTaskId === task.id) {
          renderMessage(t, true);
          scrollChatToBottom();
        }
      }
      persistTasks();
      members.forEach((a) => react(a.id, "wide", 500));

      const ensureFinal = () => {
        if (!t.final) {
          t.final = {
            role: "agent",
            agentId: t.leadId,
            text: null,
            parts: [],
            error: null,
            errorText: null,
            stopped: false,
            streaming: true,
          };
          teamOf.set(t.final, t);
        }
        return t.final;
      };

      const findLeadTool = (id) => t.leadParts.find((p) => p.type === "tool" && p.id === id);
      const findSubtask = (id) => t.subtasks.find((st) => st.id === id);
      const findSubtaskTool = (st, id) => (st?.parts || []).find((p) => p.type === "tool" && p.id === id);
      const findRoom = (id) => t.discussions.find((r) => r.id === id);

      const finishCleanup = (aborted) => {
        if (aborted) {
          t.stopped = true;
          denyPendingApprovals(t.leadParts);
          t.subtasks.forEach((st) => denyPendingApprovals(st.parts));
          denyPendingApprovals(t.chats);
        }
        stopPendingParts(t.leadParts);
        stopPendingParts(t.chats);
        t.plans.forEach((plan) => plan.tasks.forEach((x) => {
          if (x.status === "running" || x.status === "waiting") x.status = "skipped";
        }));
        t.subtasks.forEach((st) => {
          stopPendingParts(st.parts);
          if (st.status === "running") st.status = aborted ? "stopped" : "done";
        });
        t.discussions.forEach((r) => {
          r.typingAgentId = null;
          if (!r.closed) r.closed = true;
        });
        if (t.council) t.council.asking = null;
        t.phase = "done";
        if (!t.finishedAt) t.finishedAt = Date.now();
        if (t.final) {
          t.final.streaming = false;
          t.final.text = partsText(t.final);
          if (aborted) {
            if (t.final.text && t.final.text.trim()) {
              t.final.stopped = true;
            } else {
              t.final = null;
            }
          }
        }
      };

      const payload = {
        run_id: runId,
        lead_id: String(lead.dataset.id),
        member_ids: members.map((a) => String(a.dataset.id)),
        agent_names: Object.fromEntries(agents.map((a) => [String(a.dataset.id), getName(a)])),
        messages: buildMessagesFor(task, lead.dataset.id, userMsg, content, t),
        workspace: task.workspace || currentWorkspace,
        approval_mode: approvalMode,
        options: { ...menuOptions },
      };

      const pacer = councilPacer(t, signal);
      try {
        await streamEndpoint(
          "/api/team/chat",
          payload,
          pacer.wrap((ev) => {
            if (applyCouncilEvent(t, ev)) {
              const following = chat.scrollHeight - chat.scrollTop - chat.clientHeight < 200;
              repaintMessage(t);
              persistTasks();
              if (following && currentTaskId === task.id) requestAnimationFrame(scrollChatToBottom);
              return;
            }
            if (applyChatEvent(t.chats, ev)) {
              if (ev.type === "chat_approval") t.open = true;
              repaintMessage(t);
              schedulePersist();
              return;
            }
            switch (ev.type) {
              case "plan_board": {
                const plan = t.plans.find((x) => x.id === ev.board_id);
                if (plan) plan.tasks = ev.tasks;
                else t.plans.push({ id: ev.board_id, tasks: ev.tasks });
                repaintMessage(t);
                persistTasks();
                return;
              }

              case "checklist":
                setChecklist(t.leadParts, ev);
                repaintMessage(t);
                persistTasks();
                return;

              case "notice":
                setNotice(t.leadParts, ev.text);
                repaintMessage(t);
                return;

              case "lead_reasoning_delta":
                addThought(t.leadParts, ev.delta);
                scheduleRepaint(t);
                schedulePersist();
                return;

              case "subtask_reasoning_delta": {
                const st = findSubtask(ev.subtask_id);
                if (!st) return;
                addThought(st.parts, ev.delta);
                if (t.open && st.open) scheduleRepaint(t);
                schedulePersist();
                return;
              }

              case "lead_tool_output":
                updateTool(findLeadTool(ev.id), "tool_output", ev);
                scheduleRepaint(t);
                return;

              case "subtask_tool_output":
                updateTool(findSubtaskTool(findSubtask(ev.subtask_id), ev.id), "tool_output", ev);
                scheduleRepaint(t);
                return;

              case "subtask_checklist":
              case "subtask_notice": {
                const st = findSubtask(ev.subtask_id);
                if (!st) return;
                if (ev.type === "subtask_checklist") setChecklist(st.parts, ev);
                else setNotice(st.parts, ev.text);
                repaintMessage(t);
                persistTasks();
                return;
              }

              case "team_start":
                if (ev.lead_id != null) t.leadId = Number(ev.lead_id);
                return;

              case "phase":
                t.phase = ev.phase || t.phase;
                if (ev.label) t.phaseLabel = ev.label;
                repaintMessage(t);
                schedulePersist();
                return;

              case "lead_note":
                if (ev.text && ev.text.trim()) {
                  t.leadParts.push({ type: "text", text: ev.text });
                  repaintMessage(t);
                  persistTasks();
                }
                return;

              case "lead_tool":
                t.leadParts.push({
                  type: "tool",
                  id: ev.id,
                  name: ev.name,
                  title: ev.title,
                  args: ev.args || {},
                  status: ev.status || "running",
                });
                repaintMessage(t);
                persistTasks();
                return;

              case "lead_approval": {
                const p = findLeadTool(ev.id);
                if (p) Object.assign(p, { status: "approval", approvalId: ev.approval_id });
                t.open = true;
                repaintMessage(t);
                persistTasks();
                return;
              }

              case "lead_tool_result": {
                updateTool(findLeadTool(ev.id), "tool_result", ev);
                repaintMessage(t);
                persistTasks();
                return;
              }

              case "subtask_start": {
                if (!findSubtask(ev.subtask_id)) {
                  t.subtasks.push({
                    id: ev.subtask_id,
                    agentId: Number(ev.agent_id),
                    title: ev.title || "Subtask",
                    instructions: ev.instructions || "",
                    status: "running",
                    error: null,
                    parts: [],
                    open: false,
                  });
                }
                repaintMessage(t);
                persistTasks();
                return;
              }

              case "subtask_followup": {
                const st = findSubtask(ev.subtask_id);
                if (st) {
                  st.status = "running";
                  st.parts.push({
                    type: "followup",
                    fromId: Number(ev.from_id ?? t.leadId),
                    text: ev.message || "",
                  });
                  repaintMessage(t);
                  persistTasks();
                }
                return;
              }

              case "subtask_tool": {
                const st = findSubtask(ev.subtask_id);
                if (st) {
                  st.parts.push({
                    type: "tool",
                    id: ev.id,
                    name: ev.name,
                    title: ev.title,
                    args: ev.args || {},
                    status: ev.status || "running",
                  });
                  repaintMessage(t);
                  persistTasks();
                }
                return;
              }

              case "subtask_approval": {
                const st = findSubtask(ev.subtask_id);
                const p = findSubtaskTool(st, ev.id);
                if (p) Object.assign(p, { status: "approval", approvalId: ev.approval_id });
                t.open = true;
                if (st) st.open = true;
                repaintMessage(t);
                persistTasks();
                return;
              }

              case "subtask_tool_result": {
                const st = findSubtask(ev.subtask_id);
                updateTool(findSubtaskTool(st, ev.id), "tool_result", ev);
                repaintMessage(t);
                persistTasks();
                return;
              }

              case "subtask_text_delta": {
                const st = findSubtask(ev.subtask_id);
                if (st) {
                  appendTextDelta(st.parts, ev.delta);
                  if (t.open && st.open) scheduleRepaint(t);
                  schedulePersist();
                }
                return;
              }

              case "subtask_text": {
                const st = findSubtask(ev.subtask_id);
                if (st && ev.text) {
                  st.parts.push({ type: "text", text: ev.text });
                  repaintMessage(t);
                  persistTasks();
                }
                return;
              }

              case "subtask_done": {
                const st = findSubtask(ev.subtask_id);
                if (st) {
                  stopPendingParts(st.parts);
                  st.status = ev.status || (ev.error ? "error" : "done");
                  st.error = ev.error || null;
                  if (ev.summary && !st.parts.some((p) => p.type === "text" && p.text)) {
                    st.summary = ev.summary;
                  }
                  repaintMessage(t);
                  persistTasks();
                }
                return;
              }

              case "discussion_open": {
                if (!findRoom(ev.room_id)) {
                  t.discussions.push({
                    id: ev.room_id,
                    topic: ev.topic || "Team discussion",
                    leadId: Number(ev.lead_id ?? t.leadId),
                    participants: (ev.participants || t.members).map(Number),
                    open: true,
                    closed: false,
                    typingAgentId: null,
                    messages: [],
                  });
                }
                repaintMessage(t);
                persistTasks();
                return;
              }

              case "discussion_typing": {
                const room = findRoom(ev.room_id);
                if (room) {
                  room.typingAgentId = Number(ev.agent_id);
                  repaintMessage(t);
                }
                return;
              }

              case "discussion_msg": {
                const room = findRoom(ev.room_id);
                if (room) {
                  room.typingAgentId = null;
                  room.messages.push({
                    agentId: Number(ev.agent_id),
                    role: ev.role || "member",
                    round: ev.round || 1,
                    text: ev.text || "",
                  });
                  repaintMessage(t);
                  persistTasks();
                }
                return;
              }

              case "discussion_close": {
                const room = findRoom(ev.room_id);
                if (room) {
                  room.closed = true;
                  room.typingAgentId = null;
                  repaintMessage(t);
                  persistTasks();
                }
                return;
              }

              case "final_text_delta": {
                const hadFinal = !!t.final;
                const f = ensureFinal();
                f.streaming = true;
                appendTextDelta(f.parts, ev.delta);
                f.text = partsText(f);
                if (!hadFinal) repaintMessage(t);
                else scheduleRepaint(t, true);
                schedulePersist();
                return;
              }

              case "final_text": {
                const f = ensureFinal();
                if (ev.text) f.parts.push({ type: "text", text: ev.text });
                f.text = partsText(f);
                repaintMessage(t);
                persistTasks();
                return;
              }

              case "final_to_note": {
                if (t.final) {
                  const moved = (t.final.text || partsText(t.final) || "").trim();
                  if (moved) t.leadParts.push({ type: "text", text: moved });
                  t.final = null;
                  repaintMessage(t);
                  persistTasks();
                }
                return;
              }

              case "error": {
                const f = ensureFinal();
                f.streaming = false;
                f.error = ev.code || "error";
                f.errorText = ev.message || "Something went wrong.";
                f.text = partsText(f);
                t.phase = "done";
                t.finishedAt = Date.now();
                repaintMessage(t);
                persistTasks();
                return;
              }

              case "done": {
                finishCleanup(false);
                const hasErr = !!(t.final && t.final.error);
                if (!t.userToggled && !hasErr && !t.stopped && !t.council) t.open = false;
                repaintMessage(t);
                persistTasks();
                return;
              }
            }
          }),
          signal
        );
        await pacer.drained();
        pacer.close();
      } catch (err) {
        pacer.flush();
        pacer.close();
        if (err.name === "AbortError") {
          finishCleanup(true);
          repaintMessage(t);
          persistTasks();
          return;
        }
        const f = ensureFinal();
        f.streaming = false;
        f.error = err.code || "error";
        f.errorText = err.message || "Something went wrong.";
        f.text = partsText(f);
        console.error(err);
      }

      // stopping while a finished meeting is still being shown only skips ahead
      finishCleanup(signal.aborted && !pacer.serverDone);
      if (!t.stopped && !t.userToggled && !t.council && !(t.final && t.final.error)) {
        t.open = false;
      }
      repaintMessage(t);
      persistTasks();
    }

    async function retryMessage(m) {
      if (currentRun) return;
      const task = tasks.find((t) => t.id === currentTaskId);
      if (!task) return;
      const team = m.role === "team" ? m : teamOf.get(m);
      const anchor = team || m;
      const idx = task.messages.indexOf(anchor);
      if (idx === -1) return;
      let userMsg = null;
      for (let i = idx - 1; i >= 0; i--) {
        if (task.messages[i].role === "user") {
          userMsg = task.messages[i];
          break;
        }
      }
      if (!userMsg) return;

      const run = startRun(task.id);
      try {
        const content = historyContent(userMsg);
        if (team) {
          const teamMembers = (team.members || []).map(agentById).filter((a) => a !== MISSING_BOT);
          const lead = agentById(team.leadId);
          if (lead === MISSING_BOT) return toast("The bot that led this team was deleted");
          await runTeam(task, teamMembers, lead, userMsg, content, run.abortController.signal, run.runId, team);
        } else {
          await runSolo(task, agentById(m.agentId), userMsg, content, run.abortController.signal, run.runId, m);
        }
      } finally {
        currentRun = null;
        setBusy(false);
        finishRun(task.id);
      }
    }

    /* ---------- Send / stop ---------- */
    function setBusy(busy) {
      sendBtn.classList.toggle("stop", busy);
      sendBtn.setAttribute("aria-label", busy ? "Stop" : "Send message");
      sendBtn.title = busy ? "Stop" : "Send (Enter). Shift+Enter for a new line";
      updateSendState();
      paintRunning();
    }

    /* ---------- Input ---------- */
    input.addEventListener("input", () => {
      autoResize();
      updateSendState();
      lastTyped = performance.now();
      wake();
    });

    input.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        if (!currentRun && !sendBtn.disabled) form.requestSubmit();
      }
    });

    input.addEventListener("paste", (e) => {
      const files = Array.from(e.clipboardData?.items || [])
        .filter((i) => i.kind === "file")
        .map((i) => i.getAsFile())
        .filter(Boolean);
      if (files.length) {
        e.preventDefault();
        addFiles(files);
      }
    });

    fileInput.addEventListener("change", () => {
      if (fileInput.files.length) {
        addFiles(fileInput.files);
        fileInput.value = "";
      }
    });

    ["dragenter", "dragover"].forEach((evt) =>
      form.addEventListener(evt, (e) => {
        e.preventDefault();
        form.classList.add("drag-over");
        if (!draggingFiles) {
          draggingFiles = true;
          wake();
        }
      })
    );
    ["dragleave", "drop"].forEach((evt) =>
      form.addEventListener(evt, (e) => {
        e.preventDefault();
        // Moving between children of the form is not leaving it
        if (e.type === "dragleave" && form.contains(e.relatedTarget)) return;
        form.classList.remove("drag-over");
        draggingFiles = false;
        wake();
      })
    );
    form.addEventListener("drop", (e) => {
      if (e.dataTransfer?.files?.length) addFiles(e.dataTransfer.files);
    });

    form.addEventListener("submit", async (e) => {
      e.preventDefault();

      // While agents are working, the button is a stop button
      if (currentRun) {
        stopCurrentRun();
        return;
      }

      const message = input.value.trim();
      if (!message && attachedItems.length === 0) return;
      if (!agents.length) return openCreator();
      if (!teamMode && !agents.includes(activeAgent)) return toast("Pick a bot first");
      if (needsSetup()) {
        // keep what was typed and point at the card instead of failing in the chat
        setupCard.classList.remove("nudge");
        void setupCard.offsetWidth;
        setupCard.classList.add("nudge");
        selectedAgents().forEach((a) => react(a.id, "exclamation", 1500));
        announce("Connect a model before sending");
        return;
      }

      const chosen = selectedAgents();
      const isTeam = teamMode && chosen.length > 1;
      const agentIds = chosen.map((a) => Number(a.dataset.id));
      const items = attachedItems;

      // Create a task on the first message
      let task = tasks.find((t) => t.id === currentTaskId);
      let createdId = null;
      if (!task) {
        task = {
          id: Date.now().toString(36) + Math.random().toString(36).slice(2, 6),
          title: makeTitle(message, items),
          messages: [],
        };
        tasks.unshift(task);
        currentTaskId = task.id;
        createdId = task.id;
      } else {
        tasks = [task, ...tasks.filter((t) => t !== task)];
      }
      Object.assign(task, {
        agentId: agentIds[0],
        agentIds,
        team: isTeam,
        group: false,
        leadId: isTeam ? Number(leadId) : agentIds[0],
        workspace: currentWorkspace || task.workspace || "",
        updatedAt: Date.now(),
      });

      const userMsg = {
        role: "user",
        text: message,
        files: items.map(({ name, isImage, previewUrl }) => ({ name, isImage, previewUrl })),
      };
      task.messages.push(userMsg);
      persistTasks();
      renderSidebar(createdId);

      stage.classList.remove("no-intro");
      enterChatMode();
      renderMessage(userMsg, true);
      scrollChatToBottom();
      resetComposer();
      input.focus();

      const run = startRun(task.id);
      try {
        const content = await buildUserContent(message, items, userMsg);
        userMsg.content = content;
        persistTasks();
        if (run.abortController.signal.aborted) return; // stopped while uploading
        if (isTeam) {
          await runTeam(task, chosen, agentById(leadId), userMsg, content, run.abortController.signal, run.runId);
        } else {
          await runSolo(task, chosen[0], userMsg, content, run.abortController.signal, run.runId);
        }
      } finally {
        currentRun = null;
        setBusy(false);
        finishRun(task.id);
      }
    });

    /* ---------- Project folder + approval mode chips ---------- */
    const folderItem = document.getElementById("folderItem");
    const projectMenu = document.getElementById("projectMenu");
    const projectLabel = document.getElementById("projectLabel");
    const approvalWrap = document.getElementById("approvalWrap");
    const approvalChip = document.getElementById("approvalChip");
    const approvalMenu = document.getElementById("approvalMenu");
    const approvalLabel = document.getElementById("approvalLabel");
    const approvalIcon = document.getElementById("approvalIcon");

    const FOLDER_SVG = `<svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M2 6a2 2 0 0 1 2-2h5l2.5 3H20a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2z"/></svg>`;
    const APPROVAL_MODES = {
      all: {
        label: "Ask every step",
        desc: "You approve every tool a bot uses, even reading files.",
        icon: `<svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="5" y="4" width="5" height="16" rx="1.5"/><rect x="14" y="4" width="5" height="16" rx="1.5"/></svg>`,
      },
      changes: {
        label: "Ask for changes",
        desc: "Reading is automatic. You approve file edits and commands.",
        icon: `<svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path fill-rule="evenodd" d="M12 2a10 10 0 1 1 0 20 10 10 0 0 1 0-20zM12 5.4v13.2a6.6 6.6 0 0 0 0-13.2z"/></svg>`,
      },
      auto: {
        label: "Auto",
        desc: "Bots never ask. Every step runs on its own.",
        icon: `<svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M2.5 5.8v12.4a1 1 0 0 0 1.6.8l8-6.2a1 1 0 0 0 0-1.6l-8-6.2a1 1 0 0 0-1.6.8zM12.5 5.8v12.4a1 1 0 0 0 1.6.8l8-6.2a1 1 0 0 0 0-1.6l-8-6.2a1 1 0 0 0-1.6.8z"/></svg>`,
      },
    };

    function baseName(path) {
      const parts = String(path).replace(/[\\/]+$/, "").split(/[\\/]/);
      return parts[parts.length - 1] || path;
    }

    function renderProjectChip() {
      const folder = currentWorkspace ? baseName(currentWorkspace) : "";
      projectLabel.textContent = folder || "Choose";
      folderItem.title = currentWorkspace || "Choose a project folder";
      addBtn.title = folder ? `Add files or change folder (now: ${folder})` : "Add files or choose a folder";
    }

    function renderApprovalChip() {
      const mode = APPROVAL_MODES[approvalMode] || APPROVAL_MODES.changes;
      approvalLabel.textContent = mode.label;
      approvalIcon.innerHTML = mode.icon;
      approvalChip.title = mode.desc;
      approvalChip.dataset.mode = APPROVAL_MODES[approvalMode] ? approvalMode : "changes";
    }

    function closeChipMenus() {
      if (projectMenu.classList.contains("open")) setMenuOpen(false); // the folder list belongs to "+"
      [whoMenu, projectMenu, approvalMenu].forEach((m) => m.classList.remove("open"));
      [whoChip, approvalChip].forEach((c) => {
        c.classList.remove("open");
        c.setAttribute("aria-expanded", "false");
      });
    }

    function toggleChipMenu(chip, menu, render) {
      const open = !menu.classList.contains("open");
      closeChipMenus();
      setMenuOpen(false);
      if (!open) return;
      render();
      menu.classList.add("open");
      chip.classList.add("open");
      chip.setAttribute("aria-expanded", "true");
    }

    function menuButton({ icon, title, sub, subClass = "", checked = false, onClick }) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "menu-item" + (checked ? " checked" : "");
      b.setAttribute("role", "menuitemradio");
      b.setAttribute("aria-checked", String(checked));
      b.innerHTML =
        `<span class="menu-item-icon">${icon}</span>` +
        `<span class="menu-item-text"><span class="menu-item-title"></span>${sub ? `<span class="menu-item-sub ${subClass}"></span>` : ""}</span>` +
        `<span class="menu-item-check">${CHECK_SVG.replace('width="11" height="11"', 'width="15" height="15"')}</span>`;
      b.querySelector(".menu-item-title").textContent = title;
      if (sub) b.querySelector(".menu-item-sub").textContent = sub;
      b.addEventListener("click", onClick);
      return b;
    }

    // The folder list takes the place of the "+" menu, with a way back
    function openFolderMenu(byKeyboard) {
      closeChipMenus();
      setMenuOpen(false);
      renderProjectMenu();
      projectMenu.classList.add("open");
      addBtn.classList.add("open");
      addBtn.setAttribute("aria-expanded", "true");
      if (byKeyboard) focusFirstItem(projectMenu);
    }

    function renderProjectMenu() {
      projectMenu.innerHTML = "";
      const back = elem("button", "menu-item");
      back.type = "button";
      back.setAttribute("role", "menuitem");
      back.innerHTML =
        `<span class="menu-item-icon"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5.5 8.5 12l6.5 6.5"/></svg></span>` +
        `<span class="menu-item-label">Project folder</span>`;
      back.setAttribute("aria-label", "Back");
      back.addEventListener("click", (e) => {
        e.stopPropagation();
        closeChipMenus();
        setMenuOpen(true);
        if (e.detail === 0) folderItem.focus();
      });
      const rule = elem("div", "menu-divider");
      projectMenu.append(back, rule);
      const list = [...new Set([currentWorkspace, ...(appSettings?.recent_workspaces || [])].filter(Boolean))].slice(0, 8);
      list.forEach((path) => {
        projectMenu.appendChild(
          menuButton({
            icon: FOLDER_SVG,
            title: baseName(path),
            sub: path,
            subClass: "path",
            checked: path === currentWorkspace,
            onClick: () => {
              closeChipMenus();
              setProject(path);
            },
          })
        );
      });
      const divider = document.createElement("div");
      divider.className = "menu-divider";
      projectMenu.appendChild(divider);
      const choose = menuButton({
        icon: `<svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path fill-rule="evenodd" d="M2 6a2 2 0 0 1 2-2h5l2.5 3H20a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2zM10.8 9.8v2.4H8.4v2.6h2.4v2.4h2.4v-2.4h2.4v-2.6h-2.4V9.8z"/></svg>`,
        title: "Choose folder…",
        onClick: pickFolder,
      });
      choose.querySelector(".menu-item-check").remove();
      projectMenu.appendChild(choose);
    }

    function renderApprovalMenu() {
      approvalMenu.innerHTML = `<div class="pop-head">When bots use tools</div>`;
      Object.entries(APPROVAL_MODES).forEach(([key, mode]) => {
        const item = menuButton({
          icon: mode.icon,
          title: mode.label,
          sub: mode.desc,
          subClass: "wrap",
          checked: key === approvalMode,
          onClick: () => {
            closeChipMenus();
            setApprovalMode(key);
          },
        });
        item.dataset.mode = key;
        approvalMenu.appendChild(item);
      });
    }

    function applyWorkspace(path) {
      currentWorkspace = path;
      const task = tasks.find((t) => t.id === currentTaskId);
      if (task) {
        task.workspace = path;
        persistTasks();
      }
      renderProjectChip();
    }

    async function setProject(path) {
      try {
        appSettings = await api("PUT", "/api/tools", { workspace: path });
        applyWorkspace(appSettings.workspace);
      } catch (err) {
        toast(err.message);
      }
    }

    async function pickFolder() {
      closeChipMenus();
      projectLabel.textContent = "Choosing…";
      try {
        const res = await api("POST", "/api/pick-folder", { initial: currentWorkspace });
        if (!res.cancelled) {
          appSettings = res;
          applyWorkspace(res.workspace);
        }
      } catch (err) {
        console.error(err);
        toast(err.message);
      }
      renderProjectChip();
    }

    async function setApprovalMode(mode) {
      approvalMode = mode;
      renderApprovalChip();
      try {
        appSettings = await api("PUT", "/api/tools", { approval_mode: mode });
      } catch (err) {
        console.error(err);
      }
    }

    whoChip.addEventListener("click", (e) => {
      e.stopPropagation();
      toggleChipMenu(whoChip, whoMenu, paintWho);
      if (e.detail === 0 && whoMenu.classList.contains("open")) focusFirstItem(whoMenu);
    });
    approvalChip.addEventListener("click", (e) => {
      e.stopPropagation();
      toggleChipMenu(approvalChip, approvalMenu, renderApprovalMenu);
      if (e.detail === 0 && approvalMenu.classList.contains("open")) focusFirstItem(approvalMenu);
    });
    document.addEventListener("click", (e) => {
      const path = e.composedPath();
      if (![whoWrap, addMenuWrap, approvalWrap].some((el) => path.includes(el))) closeChipMenus();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        closeChipMenus();
      }
    });

    async function loadAppSettings({ quiet = false } = {}) {
      try {
        syncBots(await api("GET", "/api/settings"));
      } catch (err) {
        if (!quiet) toast(err.message);
        return false;
      }
      const task = tasks.find((t) => t.id === currentTaskId);
      currentWorkspace = task?.workspace || appSettings.workspace || "";
      approvalMode = appSettings.approval_mode || "changes";
      renderProjectChip();
      renderApprovalChip();
      return true;
    }

    // Names chosen in earlier versions lived in the browser
    async function adoptOldNames() {
      const names = readJSON(NAMES_KEY, null);
      if (!names) return;
      const changes = {};
      agents.forEach((a) => {
        if (a.name === `Bot ${a.id}`) changes[a.id] = { name: names[a.id] && names[a.id] !== a.id ? names[a.id] : `Agent ${a.id}` };
      });
      if (Object.keys(changes).length) syncBots(await api("PUT", "/api/agents", changes));
      localStorage.removeItem(NAMES_KEY);
    }

    /* ---------- Overlays: "not running" and first-run setup ---------- */
    const APP_ADDRESS = "http://127.0.0.1:8765/";
    const ONBOARDED_KEY = "agent-onboarded";
    const onboarding = document.getElementById("onboarding");
    const offline = document.getElementById("offline");

    function overlayOpen() {
      return !onboarding.hidden || !offline.hidden;
    }

    function setBehindOverlay(inert) {
      [document.getElementById("sidebar"), document.querySelector(".main")].forEach((el) => (el.inert = inert));
    }

    // Small DOM builder; text is always set as text, never as HTML
    function make(tag, props = {}, ...children) {
      const el = document.createElement(tag);
      Object.entries(props).forEach(([key, value]) => {
        if (key === "class") el.className = value;
        else if (key === "html") el.innerHTML = value; // only for our own icons
        else if (key.startsWith("on")) el.addEventListener(key.slice(2), value);
        else if (value !== false && value != null) el.setAttribute(key, value === true ? "" : value);
      });
      el.append(...children.filter((c) => c != null && c !== false));
      return el;
    }

    const faceRow = (bots, size) => make("div", { class: "ob-faces", html: bots.map((b) => botSvg(b, size, "look")).join("") });

    const stepList = (items) =>
      make(
        "ol",
        { class: "ob-list" },
        ...items.map(([title, detail], i) =>
          make("li", {}, make("span", { class: "ob-num" }, String(i + 1)), make("div", {}, make("strong", {}, title), make("span", { class: "sub" }, detail)))
        )
      );

    const servedByApp = () => location.protocol === "http:" || location.protocol === "https:";

    // ---- Shown when the page can't reach app.py (for example index.html opened directly)
    function showOffline() {
      const fromFile = !servedByApp();
      const body = document.getElementById("offlineBody");
      body.innerHTML = "";
      const steps = [
        ...(fromFile ? [["Unzip the folder.", "Open files from the extracted agent-app folder, not from inside the zip."]] : []),
        ["Double-click start.bat.", "It needs Python, from python.org."],
        ["Keep its window open.", "This page connects by itself once the app is up."],
      ];
      const command = make("div", { class: "cmd-line" }, make("code", {}, "python app.py"));
      command.append(copyButton("python app.py"));
      body.appendChild(
        make(
          "div",
          { class: "ob-step off" },
          make("div", { html: botSvg({ id: "0", color: "#3b82f6", shape: "circle" }, 64, "asleep") }),
          make("h1", { class: "ob-title", id: "offlineTitle" }, "Peep Bot isn't running"),
          make(
            "p",
            { class: "ob-text" },
            fromFile ? "You opened index.html on its own. It needs the app running behind it." : "This page lost contact with the app."
          ),
          make("ol", { class: "off-steps" }, ...steps.map(([title, detail]) => make("li", {}, make("strong", {}, title), ` ${detail}`))),
          make("div", { class: "off-terminal" }, make("span", {}, "Or run this in a terminal inside the folder:"), command),
          fromFile ? make("a", { class: "btn btn-primary", href: APP_ADDRESS }, "Open the app") : null
        )
      );
      offline.hidden = false;
      setBehindOverlay(true);
      wake();
      waitForServer(fromFile);
    }

    function waitForServer(fromFile) {
      setTimeout(async () => {
        try {
          if (fromFile) {
            // An opaque reply is enough to know something is listening
            await fetch(APP_ADDRESS, { mode: "no-cors", cache: "no-store" });
            location.replace(APP_ADDRESS);
          } else {
            const res = await fetch("/api/settings", { cache: "no-store" });
            if (!res.ok) throw new Error("not ready");
            location.reload();
          }
        } catch {
          waitForServer(fromFile);
        }
      }, 2000);
    }

    // ---- First-run setup
    const KEY_PAGES = {
      gemini: "https://aistudio.google.com/apikey",
      openai: "https://platform.openai.com/api-keys",
      anthropic: "https://console.anthropic.com/settings/keys",
      openrouter: "https://openrouter.ai/keys",
      groq: "https://console.groq.com/keys",
      ollama: "https://ollama.com/download",
    };
    const PROVIDER_HINTS = {
      gemini: "Google's models",
      openai: "GPT models",
      anthropic: "Claude models",
      openrouter: "Many models, one key",
      groq: "Very fast open models",
      ollama: "Runs on your computer, no key",
      custom: "Any OpenAI-style address",
    };
    const OB_STEPS = ["welcome", "model", "folder", "bot"];
    let obStep = 0;

    function openOnboarding(step = 0) {
      closeAllCustomMenus();
      onboarding.hidden = false;
      setBehindOverlay(true);
      showStep(step);
    }

    function closeOnboarding() {
      closeAllCustomMenus();
      onboarding.hidden = true;
      setBehindOverlay(false);
      writeJSON(ONBOARDED_KEY, true);
      paintSelection();
      if (creatorOpen()) botName.focus({ preventScroll: true });
      else input.focus();
    }

    function showStep(index) {
      closeAllCustomMenus();
      obStep = Math.max(0, Math.min(index, OB_STEPS.length - 1));
      const dots = document.getElementById("obDots");
      dots.textContent = `Step ${obStep + 1} of ${OB_STEPS.length}`;
      const view = { welcome: welcomeStep, model: modelStep, folder: folderStep, bot: botStep }[OB_STEPS[obStep]]();
      const scroll = document.getElementById("obScroll");
      scroll.innerHTML = "";
      scroll.appendChild(view);
      scroll.scrollTop = 0;
      (view.querySelector("[data-focus]") || view.querySelector(".btn-primary"))?.focus({ preventScroll: true });
      wake();
    }

    const backButton = () => make("button", { type: "button", class: "btn btn-secondary", onclick: () => showStep(obStep - 1) }, "Back");
    const primaryButton = (label, onclick, props = {}) => make("button", { type: "button", class: "btn btn-primary", onclick, ...props }, label);

    // One choice out of several, drawn as cards
    function choiceGroup(label, options, selected, onPick, extraClass = "") {
      const group = make("div", { class: `ob-grid ${extraClass}`, role: "radiogroup", "aria-label": label });
      options.forEach((o) => {
        const text = [make("b", {}, o.title), make("small", {}, o.detail)];
        const card = make(
          "button",
          { type: "button", class: `ob-choice${o.bot ? " with-bot" : ""}`, role: "radio", "aria-checked": String(o.value === selected) },
          ...(o.bot ? [make("i", { html: botSvg(o.bot, 38) }), make("span", {}, ...text)] : text)
        );
        card.addEventListener("click", () => {
          group.querySelectorAll(".ob-choice").forEach((el) => el.setAttribute("aria-checked", String(el === card)));
          onPick(o.value);
        });
        group.appendChild(card);
      });
      return group;
    }

    function welcomeStep() {
      return make(
        "div",
        { class: "ob-step" },
        faceRow(
          [
            { id: "0", color: "#f07030", shape: "hexagon" },
            { id: "0", color: "#3b82f6", shape: "circle" },
            { id: "0", color: "#ec4899", shape: "cloud" },
          ],
          76
        ),
        make("h1", { class: "ob-title" }, "Meet Peep Bot"),
        make("p", { class: "ob-text" }, "Setup takes about two minutes."),
        stepList([
          ["Connect a model", "Use your own key from Google, OpenAI, Anthropic and others, or run one locally."],
          ["Choose a folder", "Bots read and change files there. You decide when they have to ask first."],
          ["Create a bot", "Give it a face, a name and a job."],
        ]),
        make("div", { class: "ob-actions" }, primaryButton("Get started", () => showStep(1)))
      );
    }

    function modelStep() {
      const step = make("div", { class: "ob-step" });
      const connected = appSettings?.providers || [];
      let adding = !connected.length;

      const draw = () => {
        step.innerHTML = "";
        step.append(
          make("h1", { class: "ob-title" }, "Connect a model"),
          make("p", { class: "ob-text" }, "Your bots need an AI model to think with. Pick where it comes from.")
        );
        if (!adding) {
          step.append(
            make("ul", { class: "ob-list" }, ...connected.map((p) => make("li", {}, make("div", {}, make("strong", {}, p.name), make("span", { class: "sub" }, p.model || p.type_label))))),
            make(
              "div",
              { class: "ob-actions" },
              backButton(),
              make("button", { type: "button", class: "btn btn-secondary", onclick: () => { adding = true; draw(); } }, "Add another"),
              primaryButton("Continue", () => showStep(obStep + 1))
            )
          );
          return;
        }
        step.append(...providerForm());
      };

      // Pick a provider, check the key by listing its models, then save
      function providerForm() {
        const types = appSettings?.provider_types || [];
        let type = null;
        let checked = false;
        const fields = make("div", { class: "ob-stack" });
        const status = make("div", { class: "ob-status", role: "status" });
        const nextButton = primaryButton("Check connection", () => (checked ? save() : check()), { disabled: true });
        let keyInput, urlInput, model;

        const say = (text, kind = "") => {
          status.textContent = text;
          status.className = `ob-status ${kind}`;
        };
        const reset = () => {
          checked = false;
          nextButton.textContent = "Check connection";
          fields.querySelector(".ob-model")?.remove();
          model = null;
          say("");
        };

        const showModels = (models) => {
          model = createModelCombo({ placeholder: "Type a model name", emptyText: "No models listed. Type the name." });
          model.setOptions(models);
          const preferred = type.id === "gemini" ? models.find((m) => /flash/i.test(m) && !/image|tts|audio|live|embed/i.test(m)) : null;
          model.value = preferred || models[0] || "";
          fields.appendChild(make("div", { class: "field ob-model" }, make("span", { class: "field-label" }, "Model"), model.el));
        };

        const request = () => ({ type: type.id, base_url: urlInput?.value.trim() || type.base_url, api_key: keyInput?.value.trim() || "" });

        async function check() {
          if (type.needs_key && !keyInput.value.trim()) {
            say("Paste your API key first.", "error");
            return keyInput.focus();
          }
          nextButton.disabled = true;
          say("Checking…");
          reset();
          say("Checking…");
          try {
            const { models = [] } = await api("POST", "/api/models", request());
            showModels(models);
            say(models.length ? `Connected. ${models.length} models available.` : "Connected, but no models were listed.", "ok");
          } catch (err) {
            showModels([]);
            say(`${err.message} You can fix the key and try again, or type a model name and save anyway.`, "error");
            checked = true;
            nextButton.textContent = "Save anyway";
            nextButton.disabled = false;
            return;
          }
          checked = true;
          nextButton.textContent = "Save and continue";
          nextButton.disabled = false;
          nextButton.focus({ preventScroll: true });
        }

        async function save() {
          const name = model?.value.trim();
          if (!name) return say("Choose a model first.", "error");
          nextButton.disabled = true;
          try {
            syncBots(await api("POST", "/api/providers", { ...request(), name: type.label.replace(/\s*\(.*\)$/, ""), model: name }));
            showStep(obStep + 1);
          } catch (err) {
            say(err.message, "error");
            nextButton.disabled = false;
          }
        }

        const pick = (id) => {
          type = types.find((t) => t.id === id);
          fields.innerHTML = "";
          keyInput = urlInput = null;
          reset();
          if (id === "custom" || id === "ollama") {
            urlInput = make("input", { class: "input", autocomplete: "off", spellcheck: "false", value: type.base_url, placeholder: "https://…/v1" });
            urlInput.addEventListener("input", reset);
            fields.appendChild(make("label", { class: "field" }, make("span", { class: "field-label" }, "Address"), urlInput));
          }
          if (id !== "ollama") {
            keyInput = make("input", { class: "input", type: "password", autocomplete: "off", spellcheck: "false", placeholder: type.needs_key ? "Paste your key here" : "Optional" });
            keyInput.addEventListener("input", reset);
            keyInput.addEventListener("keydown", (e) => e.key === "Enter" && !nextButton.disabled && nextButton.click());
            fields.appendChild(
              make(
                "div",
                { class: "field" },
                make(
                  "div",
                  { class: "ob-field-row" },
                  make("span", { class: "field-label" }, "API key"),
                  KEY_PAGES[id] ? make("a", { class: "ob-link", href: KEY_PAGES[id], target: "_blank", rel: "noopener noreferrer" }, "Get a key") : null
                ),
                keyInput,
                make("span", { class: "ob-note" }, "Saved only on this computer, in data/settings.json.")
              )
            );
          } else {
            fields.appendChild(make("a", { class: "ob-link", href: KEY_PAGES.ollama, target: "_blank", rel: "noopener noreferrer" }, "Don't have Ollama? Download it"));
          }
          nextButton.disabled = false;
          (keyInput || urlInput)?.focus({ preventScroll: true });
        };

        const order = ["gemini", "openai", "anthropic", "openrouter", "groq", "ollama", "custom"];
        const options = order
          .map((id) => types.find((t) => t.id === id))
          .filter(Boolean)
          .map((t) => ({ value: t.id, title: t.label.replace(/\s*\(.*\)$/, ""), detail: PROVIDER_HINTS[t.id] || "" }));

        return [
          choiceGroup("Provider", options, null, pick),
          fields,
          status,
          make(
            "div",
            { class: "ob-actions" },
            backButton(),
            make("button", { type: "button", class: "btn btn-secondary", onclick: () => showStep(obStep + 1) }, "Later"),
            nextButton
          ),
        ];
      }

      draw();
      return step;
    }

    function folderStep() {
      const path = make("code", {}, currentWorkspace || "No folder chosen");
      const status = make("div", { class: "ob-status", role: "status" });
      let mode = approvalMode;

      const choose = make("button", { type: "button", class: "btn btn-secondary btn-sm" }, "Choose folder…");
      choose.addEventListener("click", async () => {
        choose.disabled = true;
        status.className = "ob-status";
        status.textContent = "A folder window has opened. It may be behind your browser.";
        try {
          const res = await api("POST", "/api/pick-folder", { initial: currentWorkspace });
          if (!res.cancelled) {
            appSettings = res;
            applyWorkspace(res.workspace);
            path.textContent = res.workspace;
          }
          status.textContent = "";
        } catch (err) {
          status.textContent = err.message;
          status.className = "ob-status error";
        }
        choose.disabled = false;
      });

      return make(
        "div",
        { class: "ob-step" },
        make("h1", { class: "ob-title" }, "Where can your bots work?"),
        make("p", { class: "ob-text" }, "Bots can read everything in this folder, so pick one project rather than your whole Downloads or user folder."),
        make("div", { class: "ob-path" }, path, choose),
        make("p", { class: "ob-text" }, "When should they ask you first?"),
        choiceGroup(
          "Approval",
          Object.entries(APPROVAL_MODES).map(([value, m]) => ({ value, title: m.label, detail: m.desc })),
          mode,
          (value) => (mode = value)
        ),
        status,
        make(
          "div",
          { class: "ob-actions" },
          backButton(),
          primaryButton("Continue", async () => {
            await setApprovalMode(mode);
            showStep(obStep + 1);
          })
        )
      );
    }

    function botStep() {
      if (agents.length) {
        return make(
          "div",
          { class: "ob-step" },
          faceRow(agents.slice(0, 4), 70),
          make("h1", { class: "ob-title" }, "You're all set"),
          make("p", { class: "ob-text" }, needsSetup() ? "Connect a model whenever you're ready, from Settings." : "Say hello to your bots."),
          make("div", { class: "ob-actions" }, backButton(), primaryButton("Start chatting", () => { closeOnboarding(); newTask(); }))
        );
      }
      let picked = SUGGESTIONS[0];
      const create = primaryButton("Create bot", async () => {
        create.disabled = true;
        try {
          const { name, color, shape, instructions } = picked;
          const data = await api("POST", "/api/agents", { name, color, shape, instructions });
          syncBots(data);
          closeOnboarding();
          openBot(agentById(data.created_id));
          toast(`${name} is ready`);
        } catch (err) {
          toast(err.message);
          create.disabled = false;
        }
      });
      return make(
        "div",
        { class: "ob-step" },
        make("h1", { class: "ob-title" }, "Create your first bot"),
        make("p", { class: "ob-text" }, "Start from one of these. You can change everything later."),
        choiceGroup(
          "First bot",
          SUGGESTIONS.map((s) => ({ value: s.name, title: s.name, detail: s.about, bot: s })),
          picked.name,
          (name) => (picked = SUGGESTIONS.find((s) => s.name === name)),
          "bots"
        ),
        make(
          "div",
          { class: "ob-actions" },
          backButton(),
          make("button", { type: "button", class: "btn btn-secondary", onclick: () => { closeOnboarding(); openCreator(); } }, "Design my own"),
          create
        )
      );
    }

    document.getElementById("obSkip").addEventListener("click", () => {
      closeOnboarding();
      if (!agents.length) openCreator();
    });
    document.getElementById("obScroll").addEventListener("scroll", () => closeAllCustomMenus());
    document.getElementById("rerunSetup").addEventListener("click", () => {
      closeSettings();
      openOnboarding(0);
    });

    async function boot() {
      const connected = servedByApp() && (await loadAppSettings({ quiet: true }));
      if (!connected) return showOffline();
      await adoptOldNames().catch((err) => console.error(err));
      await loadHistory();
      activeAgent = agents.find((a) => a.id === readJSON(LAST_BOT_KEY, "")) || agents[0] || MISSING_BOT;
      document.body.classList.remove("loading");
      if (!agents.length) openCreator();
      else newTask();
      const unfinished = !appSettings.providers.length || !agents.length;
      if (unfinished && !readJSON(ONBOARDED_KEY, false)) openOnboarding(0);
    }

    /* ---------- Custom flat select & searchable model combobox (portaled) ---------- */
    const CHEV_DOWN_SVG = `<svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6.5 9h11L12 15.5z" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/></svg>`;
    const SELECT_CHECK_SVG = `<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M9.4 19.4 2.6 12.6l3.2-3.2 3.6 3.6 8.8-8.8 3.2 3.2z"/></svg>`;

    const modelsCache = {}; // providerId -> string[]
    let activeCustomMenu = null; // { menu, anchor, close }

    function closeAllCustomMenus() {
      if (!activeCustomMenu) return;
      const cur = activeCustomMenu;
      activeCustomMenu = null;
      cur.close();
    }

    function positionPortalMenu(menu, anchor) {
      const r = anchor.getBoundingClientRect();
      const width = Math.min(Math.max(r.width, 190), window.innerWidth - 16);
      menu.style.width = `${width}px`;
      const left = Math.max(8, Math.min(r.left, window.innerWidth - width - 8));
      menu.style.left = `${left}px`;
      const spaceBelow = window.innerHeight - r.bottom - 10;
      const spaceAbove = r.top - 10;
      const menuH = Math.min(menu.scrollHeight || 200, 240);
      if (spaceBelow < Math.min(menuH, 160) && spaceAbove > spaceBelow) {
        menu.style.maxHeight = `${Math.min(240, Math.max(100, spaceAbove - 4))}px`;
        const h = Math.min(menu.scrollHeight || 200, parseInt(menu.style.maxHeight, 10));
        menu.style.top = `${Math.max(8, r.top - h - 4)}px`;
      } else {
        menu.style.maxHeight = `${Math.min(240, Math.max(100, spaceBelow - 4))}px`;
        menu.style.top = `${r.bottom + 4}px`;
      }
    }

    document.addEventListener("mousedown", (e) => {
      if (!activeCustomMenu) return;
      const path = e.composedPath();
      if (!path.includes(activeCustomMenu.menu) && !path.includes(activeCustomMenu.anchor)) {
        closeAllCustomMenus();
      }
    });
    window.addEventListener("resize", closeAllCustomMenus);
    document.querySelector(".modal-body").addEventListener("scroll", closeAllCustomMenus);

    function createCustomSelect({ options = [], value = "", placeholder = "Select…", onChange = null } = {}) {
      let opts = [...options];
      let current = String(value ?? "");
      let hiIndex = -1;
      let isOpen = false;

      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "cselect-btn";
      btn.setAttribute("aria-haspopup", "listbox");
      btn.setAttribute("aria-expanded", "false");

      const valEl = document.createElement("span");
      valEl.className = "cselect-val";
      const chev = document.createElement("span");
      chev.className = "cselect-chev";
      chev.innerHTML = CHEV_DOWN_SVG;
      btn.append(valEl, chev);

      const menu = document.createElement("div");
      menu.className = "cselect-menu";
      menu.setAttribute("role", "listbox");
      menu.addEventListener("mousedown", (e) => e.preventDefault());

      const paintLabel = () => {
        const found = opts.find((o) => String(o.value) === current);
        if (found) {
          valEl.textContent = found.label;
          valEl.classList.toggle("placeholder", !!found.muted);
        } else {
          valEl.textContent = placeholder;
          valEl.classList.add("placeholder");
        }
      };

      const renderMenu = () => {
        menu.innerHTML = "";
        if (!opts.length) {
          menu.innerHTML = `<div class="cselect-empty">No options</div>`;
          return;
        }
        opts.forEach((o, i) => {
          const item = document.createElement("button");
          item.type = "button";
          const selected = String(o.value) === current;
          item.className =
            "cselect-opt" +
            (selected ? " selected" : "") +
            (o.muted ? " muted-opt" : "") +
            (i === hiIndex ? " hi" : "");
          item.setAttribute("role", "option");
          item.setAttribute("aria-selected", String(selected));
          item.innerHTML = `<span class="cselect-opt-label"></span><span class="cselect-opt-check">${SELECT_CHECK_SVG}</span>`;
          item.querySelector(".cselect-opt-label").textContent = o.label;
          item.addEventListener("mouseenter", () => {
            hiIndex = i;
            menu.querySelectorAll(".cselect-opt").forEach((el, idx) => el.classList.toggle("hi", idx === i));
          });
          item.addEventListener("click", () => {
            const changed = current !== String(o.value);
            current = String(o.value);
            paintLabel();
            close();
            if (changed && onChange) onChange(current);
          });
          menu.appendChild(item);
        });
      };

      const close = () => {
        if (!isOpen) return;
        isOpen = false;
        btn.classList.remove("open");
        btn.setAttribute("aria-expanded", "false");
        menu.classList.remove("open");
        if (menu.parentNode) menu.remove();
        if (activeCustomMenu?.menu === menu) activeCustomMenu = null;
      };

      const open = () => {
        if (isOpen) return;
        closeAllCustomMenus();
        isOpen = true;
        hiIndex = Math.max(0, opts.findIndex((o) => String(o.value) === current));
        renderMenu();
        document.body.appendChild(menu);
        positionPortalMenu(menu, btn);
        requestAnimationFrame(() => {
          if (isOpen) menu.classList.add("open");
        });
        btn.classList.add("open");
        btn.setAttribute("aria-expanded", "true");
        activeCustomMenu = { menu, anchor: btn, close };
        const activeEl = menu.querySelector(".cselect-opt.selected");
        if (activeEl) activeEl.scrollIntoView({ block: "nearest" });
      };

      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        if (isOpen) close();
        else open();
      });

      btn.addEventListener("keydown", (e) => {
        if (e.key === "ArrowDown" || e.key === "ArrowUp") {
          e.preventDefault();
          if (!isOpen) {
            open();
            return;
          }
          if (!opts.length) return;
          hiIndex = (hiIndex + (e.key === "ArrowDown" ? 1 : -1) + opts.length) % opts.length;
          const items = menu.querySelectorAll(".cselect-opt");
          items.forEach((el, idx) => el.classList.toggle("hi", idx === hiIndex));
          items[hiIndex]?.scrollIntoView({ block: "nearest" });
        } else if (e.key === "Enter" || e.key === " ") {
          if (isOpen && hiIndex >= 0 && opts[hiIndex]) {
            e.preventDefault();
            const chosen = opts[hiIndex];
            const changed = current !== String(chosen.value);
            current = String(chosen.value);
            paintLabel();
            close();
            if (changed && onChange) onChange(current);
          } else if (!isOpen) {
            e.preventDefault();
            open();
          }
        } else if (e.key === "Escape" && isOpen) {
          e.preventDefault();
          e.stopPropagation();
          close();
        }
      });

      paintLabel();

      return {
        el: btn,
        get value() {
          return current;
        },
        set value(v) {
          current = String(v ?? "");
          paintLabel();
        },
        setOptions(nextOpts, nextVal) {
          opts = [...nextOpts];
          if (nextVal !== undefined) current = String(nextVal ?? "");
          else if (!opts.some((o) => String(o.value) === current) && opts.length) current = String(opts[0].value);
          paintLabel();
          if (isOpen) renderMenu();
        },
        close,
      };
    }

    function createModelCombo({
      id = "",
      value = "",
      placeholder = "Model",
      mono = true,
      emptyText = "No models available",
      getDefaultOption = null,
      loadOptions = null,
      onChange = null,
    } = {}) {
      let allOptions = [];
      let visibleOptions = [];
      let hiIndex = -1;
      let isOpen = false;
      let loading = false;
      let loadError = "";
      let lastSaved = String(value ?? "");

      const wrap = document.createElement("div");
      wrap.className = "mcombo";

      const inp = document.createElement("input");
      inp.type = "text";
      if (id) inp.id = id;
      inp.className = "mcombo-input";
      inp.autocomplete = "off";
      inp.spellcheck = false;
      inp.placeholder = placeholder;
      inp.value = lastSaved;
      inp.setAttribute("role", "combobox");
      inp.setAttribute("aria-autocomplete", "list");
      inp.setAttribute("aria-expanded", "false");

      const toggle = document.createElement("button");
      toggle.type = "button";
      toggle.className = "mcombo-toggle";
      toggle.tabIndex = -1;
      toggle.setAttribute("aria-label", "Show models");
      toggle.innerHTML = `<span class="cselect-chev">${CHEV_DOWN_SVG}</span>`;

      wrap.append(inp, toggle);

      const menu = document.createElement("div");
      menu.className = "cselect-menu";
      menu.setAttribute("role", "listbox");
      menu.addEventListener("mousedown", (e) => e.preventDefault());

      const commitIfChanged = () => {
        const next = inp.value.trim();
        if (next !== lastSaved) {
          lastSaved = next;
          if (onChange) onChange(next);
        }
      };

      const renderMenu = (filterQuery = "") => {
        menu.innerHTML = "";
        visibleOptions = [];

        if (loading) {
          menu.innerHTML = `<div class="cselect-empty">Loading models…</div>`;
          return;
        }
        if (loadError) {
          menu.innerHTML = `<div class="cselect-empty">${esc(loadError)}</div>`;
          return;
        }

        const q = filterQuery.trim().toLowerCase();
        const defOpt = getDefaultOption ? getDefaultOption() : null;
        if (defOpt && (!q || defOpt.label.toLowerCase().includes(q))) {
          visibleOptions.push({ value: "", label: defOpt.label, muted: true, isDefault: true });
        }

        const filtered = allOptions.filter((m) => !q || m.toLowerCase().includes(q));
        filtered.forEach((m) => visibleOptions.push({ value: m, label: m, muted: false }));

        if (!visibleOptions.length) {
          menu.innerHTML = `<div class="cselect-empty">${esc(q ? "No matching models" : emptyText)}</div>`;
          return;
        }

        let addedSep = false;
        visibleOptions.forEach((o, i) => {
          if (!o.isDefault && defOpt && visibleOptions[0]?.isDefault && !addedSep) {
            addedSep = true;
            const sep = document.createElement("div");
            sep.className = "cselect-sep";
            menu.appendChild(sep);
          }
          const item = document.createElement("button");
          item.type = "button";
          const selected = inp.value.trim() === o.value;
          item.className =
            "cselect-opt" +
            (mono && !o.muted ? " mono" : "") +
            (o.muted ? " muted-opt" : "") +
            (selected ? " selected" : "") +
            (i === hiIndex ? " hi" : "");
          item.setAttribute("role", "option");
          item.setAttribute("aria-selected", String(selected));
          item.innerHTML = `<span class="cselect-opt-label"></span><span class="cselect-opt-check">${SELECT_CHECK_SVG}</span>`;
          item.querySelector(".cselect-opt-label").textContent = o.label;
          item.addEventListener("mouseenter", () => {
            hiIndex = i;
            menu.querySelectorAll(".cselect-opt").forEach((el, idx) => el.classList.toggle("hi", idx === i));
          });
          item.addEventListener("click", () => {
            inp.value = o.value;
            close();
            commitIfChanged();
          });
          menu.appendChild(item);
        });
      };

      const close = () => {
        if (!isOpen) return;
        isOpen = false;
        wrap.classList.remove("open");
        inp.setAttribute("aria-expanded", "false");
        menu.classList.remove("open");
        if (menu.parentNode) menu.remove();
        if (activeCustomMenu?.menu === menu) activeCustomMenu = null;
      };

      const open = async ({ filter = false } = {}) => {
        if (!isOpen) {
          closeAllCustomMenus();
          isOpen = true;
          hiIndex = -1;
          document.body.appendChild(menu);
          wrap.classList.add("open");
          inp.setAttribute("aria-expanded", "true");
          activeCustomMenu = { menu, anchor: wrap, close };
        }
        loadError = "";
        if (loadOptions) {
          const cachedOrPromise = loadOptions();
          if (Array.isArray(cachedOrPromise)) {
            allOptions = cachedOrPromise;
            loading = false;
            renderMenu(filter ? inp.value : "");
            positionPortalMenu(menu, wrap);
            requestAnimationFrame(() => isOpen && menu.classList.add("open"));
            return;
          }
          if (cachedOrPromise && typeof cachedOrPromise.then === "function") {
            loading = true;
            renderMenu("");
            positionPortalMenu(menu, wrap);
            requestAnimationFrame(() => isOpen && menu.classList.add("open"));
            try {
              const res = await cachedOrPromise;
              allOptions = Array.isArray(res) ? res : [];
            } catch (err) {
              loadError = err?.message || "Couldn't load models";
              allOptions = [];
            } finally {
              loading = false;
              if (isOpen) {
                renderMenu(filter ? inp.value : "");
                positionPortalMenu(menu, wrap);
              }
            }
            return;
          }
        }
        renderMenu(filter ? inp.value : "");
        positionPortalMenu(menu, wrap);
        requestAnimationFrame(() => isOpen && menu.classList.add("open"));
      };

      toggle.addEventListener("mousedown", (e) => e.preventDefault());
      toggle.addEventListener("click", (e) => {
        e.stopPropagation();
        if (isOpen) close();
        else {
          inp.focus();
          open({ filter: false });
        }
      });

      inp.addEventListener("input", () => {
        if (!allOptions.length && loadOptions) {
          const maybeCached = loadOptions();
          if (Array.isArray(maybeCached)) allOptions = maybeCached;
        }
        if (isOpen || allOptions.length) {
          hiIndex = -1;
          if (!isOpen) open({ filter: true });
          else {
            renderMenu(inp.value);
            positionPortalMenu(menu, wrap);
          }
        }
      });

      inp.addEventListener("keydown", (e) => {
        if (e.key === "ArrowDown" || e.key === "ArrowUp") {
          e.preventDefault();
          if (!isOpen) {
            open({ filter: false });
            return;
          }
          if (!visibleOptions.length) return;
          hiIndex = (hiIndex + (e.key === "ArrowDown" ? 1 : -1) + visibleOptions.length) % visibleOptions.length;
          const items = menu.querySelectorAll(".cselect-opt");
          items.forEach((el, idx) => el.classList.toggle("hi", idx === hiIndex));
          items[hiIndex]?.scrollIntoView({ block: "nearest" });
        } else if (e.key === "Enter") {
          if (isOpen && hiIndex >= 0 && visibleOptions[hiIndex]) {
            e.preventDefault();
            inp.value = visibleOptions[hiIndex].value;
            close();
            commitIfChanged();
          } else if (isOpen) {
            close();
            commitIfChanged();
          }
        } else if (e.key === "Escape" && isOpen) {
          e.preventDefault();
          e.stopPropagation();
          close();
        }
      });

      inp.addEventListener("blur", () => {
        commitIfChanged();
      });

      return {
        el: wrap,
        input: inp,
        get value() {
          return inp.value;
        },
        set value(v) {
          const next = String(v ?? "");
          inp.value = next;
          lastSaved = next;
        },
        setPlaceholder(p) {
          inp.placeholder = p;
        },
        setOptions(list) {
          allOptions = Array.isArray(list) ? [...list] : [];
          loadError = "";
          if (isOpen) {
            renderMenu(inp.value);
            positionPortalMenu(menu, wrap);
          }
        },
        open: () => open({ filter: false }),
        close,
        focus: () => inp.focus(),
      };
    }

    /* ---------- Settings ---------- */
    const settingsModal = document.getElementById("settingsModal");
    const providerList = document.getElementById("providerList");
    const addProviderBtn = document.getElementById("addProviderBtn");
    const providerForm = document.getElementById("providerForm");
    const pfTypeMount = document.getElementById("pfTypeMount");
    const pfModelMount = document.getElementById("pfModelMount");
    const pfName = document.getElementById("pfName");
    const pfBaseUrl = document.getElementById("pfBaseUrl");
    const pfKey = document.getElementById("pfKey");
    const pfFetch = document.getElementById("pfFetch");
    const pfError = document.getElementById("pfError");
    const pfSave = document.getElementById("pfSave");
    const agentConfigList = document.getElementById("agentConfigList");
    const agentsSaved = document.getElementById("agentsSaved");

    let settings = { providers: [], agents: {}, provider_types: [] };

    const pfType = createCustomSelect({
      placeholder: "Select provider",
      onChange: () => applyTypeDefaults(),
    });
    pfTypeMount.appendChild(pfType.el);

    const pfModel = createModelCombo({
      id: "pfModel",
      placeholder: "Type or fetch a model",
      mono: true,
      emptyText: "Click 'Fetch models' to load models",
    });
    pfModelMount.appendChild(pfModel.el);

    const SETTINGS_PAGES = {
      providers: ["Providers", "The services your bots get their models from."],
      agents: ["Bots", "Each bot has its own model, abilities, skills and memory."],
      team: ["Team", "Who works together, and how."],
      tools: ["Tools", "What your bots may do, and when they ask you first."],
      data: ["Data", "Everything the app has saved on this computer."],
      look: ["Appearance", "Language and the font used for code."],
      skills: ["Skills", "Methods any bot can follow."],
      mcp: ["Connections", "Outside tools your bots can use."],
      schedules: ["Schedules", "Jobs your bots do on a timer."],
    };

    function setTab(tab) {
      closeAllCustomMenus();
      document.querySelectorAll(".set-tab").forEach((b) => {
        b.classList.toggle("active", b.dataset.tab === tab);
        b.setAttribute("aria-selected", String(b.dataset.tab === tab));
      });
      const [heading, about] = SETTINGS_PAGES[tab] || SETTINGS_PAGES.providers;
      setText(document.getElementById("setHeading"), heading);
      setText(document.getElementById("setSub"), about);
      document.querySelector(".modal-body").scrollTop = 0;
      document.querySelector(".set-tab.active")?.scrollIntoView({ block: "nearest", inline: "nearest" });
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.toggle("active", p.dataset.panel === tab));
    }

    document.querySelectorAll(".set-tab").forEach((b) => b.addEventListener("click", () => setTab(b.dataset.tab)));

    // While the dialog is open, keyboard focus can't wander behind it
    const behindModal = [document.getElementById("sidebar"), document.querySelector(".main")];
    let focusBeforeModal = null;

    async function openSettings(tab = "providers") {
      if (!settingsModal.classList.contains("open")) focusBeforeModal = document.activeElement;
      closeTaskMenu();
      settingsModal.classList.add("open");
      settingsModal.setAttribute("aria-hidden", "false");
      behindModal.forEach((el) => (el.inert = true));
      document.getElementById("settingsClose").focus({ preventScroll: true });
      setTab(tab);
      try {
        settings = await api("GET", "/api/settings");
      } catch (err) {
        providerList.innerHTML = `<p class="muted">${esc(err.message)}</p>`;
        addProviderBtn.style.display = "none";
        setTab("providers");
        return;
      }
      closeProviderForm();
      await loadCatalog().catch(() => {}); // for the logos
      renderProviders();
      renderAgentConfig();
      renderToolsTab();
      memberRows.clear();
      teamMembers.replaceChildren();
      renderTeamTab();
      renderSkills();
      renderConnections();
      prepareScheduleForm();
      renderSchedules();
      setTab(settings.providers.length ? tab : "providers");
      watchSettings();
    }

    function closeSettings() {
      if (settingsModal.contains(document.activeElement)) document.activeElement.blur(); // saves a field being typed in
      closeAllCustomMenus();
      settingsModal.classList.remove("open");
      settingsModal.setAttribute("aria-hidden", "true");
      behindModal.forEach((el) => (el.inert = false));
      focusBeforeModal?.focus?.({ preventScroll: true });
      closeProviderForm();
      teamSaving.then(() => loadAppSettings());
    }

    document.getElementById("settingsBtn").addEventListener("click", () => openSettings());
    document.getElementById("settingsClose").addEventListener("click", closeSettings);
    settingsModal.addEventListener("mousedown", (e) => {
      if (e.target === settingsModal) closeSettings();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        if (activeCustomMenu) {
          closeAllCustomMenus();
          return;
        }
        if (settingsModal.classList.contains("open")) closeSettings();
      }
    });

    let catalog = null; // the ready-made providers, fetched once
    let picked = null; // the one being added, or null for a custom provider
    const catalogView = document.getElementById("catalog");
    const catList = document.getElementById("catList");
    const catSearch = document.getElementById("catSearch");
    const TYPE_LOGOS = { openai: "openai", anthropic: "anthropic", gemini: "google", openrouter: "openrouter", groq: "groq" };

    async function loadCatalog() {
      if (!catalog) catalog = (await api("GET", "/api/catalog")).providers || [];
      return catalog;
    }

    // Logos are only ever shown as pictures, so nothing inside them can run
    function providerLogo(entry, name) {
      const tile = elem("span", "logo");
      tile.setAttribute("aria-hidden", "true");
      if (!entry?.logo) {
        tile.textContent = (name || entry?.name || "?").trim().charAt(0).toUpperCase();
        return tile;
      }
      const url = `data:image/svg+xml,${encodeURIComponent(entry.logo)}`;
      if (entry.mono) {
        const mark = elem("i");
        mark.style.webkitMaskImage = mark.style.maskImage = `url("${url}")`;
        tile.append(mark);
      } else {
        const picture = elem("img");
        picture.src = url;
        picture.alt = "";
        picture.loading = "lazy";
        tile.classList.add("colour");
        tile.append(picture);
      }
      return tile;
    }

    function renderProviders() {
      providerList.innerHTML = "";
      if (!settings.providers.length) {
        providerList.innerHTML = `<p class="muted">No providers yet. Add one to start chatting with your bots.</p>`;
        return;
      }
      settings.providers.forEach((p) => {
        const row = elem("div", "provider-row");
        const entry = catalog?.find((c) => c.id === (p.catalog || TYPE_LOGOS[p.type]));
        const info = elem("div", "provider-info");
        let host = p.base_url;
        try { host = new URL(p.base_url).host; } catch {}
        info.append(
          textNode("span", "provider-name", p.name),
          textNode("span", "provider-meta", [p.model || "No default model", host, p.key_hint].filter(Boolean).join(" \u00b7 "))
        );
        const del = elem("button", "ghost-btn");
        del.type = "button";
        del.setAttribute("aria-label", `Remove ${p.name}`);
        del.title = "Remove";
        del.innerHTML = `<svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M9 2h6l1 2h5v3H3V4h5zM5 9h14l-1 11a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2z"/></svg>`;
        // removing forgets the saved key, so it takes a second click
        del.addEventListener("click", async () => {
          if (!del.classList.contains("armed")) {
            del.classList.add("armed");
            del.textContent = "Remove?";
            setTimeout(() => del.isConnected && renderProviders(), 3500);
            return;
          }
          delete modelsCache[p.id];
          try {
            settings = await api("DELETE", `/api/providers/${p.id}`);
          } catch (err) {
            return toast(err.message);
          }
          renderProviders();
          renderAgentConfig();
        });
        row.append(providerLogo(entry, p.name), info, del);
        if (p.api === "openai") {
          const speed = elem("div", "speed");
          speed.setAttribute("role", "radiogroup");
          speed.setAttribute("aria-label", "Thinking");
          speed.append(textNode("span", "", "Thinking"));
          [["fast", "Fast"], ["normal", "Model's own"], ["deep", "Deep"]].forEach(([value, label]) => {
            const b = textNode("button", "", label);
            b.type = "button";
            b.setAttribute("role", "radio");
            b.setAttribute("aria-checked", String(p.thinking === value));
            b.addEventListener("click", async () => {
              if (await send("PUT", `/api/providers/${p.id}`, { thinking: value })) renderProviders();
            });
            speed.append(b);
          });
          row.append(speed);
        }
        providerList.appendChild(row);
      });
    }

    function renderCatalog() {
      const wanted = catSearch.value.trim().toLowerCase();
      const found = (catalog || []).filter((c) => !wanted || `${c.name} ${c.id}`.toLowerCase().includes(wanted));
      const section = (title, list) => {
        const grid = elem("div", "cat-grid");
        list.forEach((c) => {
          const tile = elem("button", "cat-tile");
          tile.type = "button";
          tile.title = c.base_url;
          tile.append(providerLogo(c), textNode("span", "", c.name));
          tile.addEventListener("click", () => openForm(c));
          grid.append(tile);
        });
        return [textNode("div", "cat-title", title), grid];
      };
      if (!found.length) {
        catList.replaceChildren(textNode("p", "muted", "No provider matches. Use Custom provider to add it by its address."));
      } else if (wanted) {
        catList.replaceChildren(...section(`${found.length} found`, found));
      } else {
        const popular = found.filter((c) => c.popular);
        const rest = found.filter((c) => !c.popular).sort((a, b) => a.name.localeCompare(b.name));
        catList.replaceChildren(...section("Popular", popular), ...section(`All others (${rest.length})`, rest));
      }
    }
    catSearch.addEventListener("input", renderCatalog);

    // ---- Add provider form ----
    function currentType() {
      return settings.provider_types.find((t) => t.id === pfType.value) || settings.provider_types[0];
    }

    function applyTypeDefaults() {
      const t = currentType();
      if (!t) return;
      pfName.value = t.label.replace(/\s*\(.*\)$/, "");
      pfBaseUrl.value = t.base_url;
      pfKey.placeholder = t.needs_key ? "Required" : "Optional";
      pfModel.value = "";
      pfModel.setOptions([]);
      pfError.textContent = "";
    }

    async function openProviderForm() {
      providerForm.classList.remove("open");
      addProviderBtn.style.display = "none";
      providerList.hidden = true;
      catalogView.hidden = false;
      catSearch.value = "";
      catList.replaceChildren(textNode("p", "muted", "Loading\u2026"));
      try {
        await loadCatalog();
      } catch (err) {
        catList.replaceChildren(textNode("p", "muted", err.message));
        return;
      }
      renderCatalog();
      catSearch.focus();
    }

    // The details of one provider: a listed one arrives filled in, a custom one is typed by hand
    function openForm(entry) {
      picked = entry;
      catalogView.hidden = true;
      pfType.setOptions(
        settings.provider_types.map((t) => ({ value: t.id, label: t.label })),
        entry ? { openai: "openai", anthropic: "anthropic", google: "gemini", openrouter: "openrouter", groq: "groq" }[entry.id]
          || (entry.api === "anthropic" ? "anthropic" : "custom") : "custom"
      );
      applyTypeDefaults();
      document.getElementById("pfTypeField").hidden = !!entry;
      setText(document.getElementById("pfTitle"), entry ? entry.name : "Custom provider");
      document.getElementById("pfLogo").replaceChildren(providerLogo(entry, entry ? entry.name : "+"));
      const doc = document.getElementById("pfDoc");
      doc.hidden = !entry?.doc;
      if (entry?.doc) doc.href = entry.doc;
      if (entry) {
        pfName.value = entry.name;
        pfBaseUrl.value = entry.base_url;
        const local = /^http:\/\/(localhost|127\.0\.0\.1)/.test(entry.base_url);
        pfKey.placeholder = local ? "Optional" : "Required";
        if (entry.base_url.includes("${")) pfError.textContent = "Replace the ${\u2026} part of the address with your own value.";
      }
      pfKey.value = "";
      providerForm.classList.add("open");
      (entry?.base_url.includes("${") ? pfBaseUrl : pfKey).focus();
    }

    function closeProviderForm() {
      closeAllCustomMenus();
      providerForm.classList.remove("open");
      catalogView.hidden = true;
      providerList.hidden = false;
      addProviderBtn.style.display = "";
      pfKey.value = "";
    }

    addProviderBtn.addEventListener("click", openProviderForm);
    document.getElementById("pfCancel").addEventListener("click", closeProviderForm);
    document.getElementById("catCancel").addEventListener("click", closeProviderForm);
    document.getElementById("catCustom").addEventListener("click", () => openForm(null));
    document.getElementById("pfBack").addEventListener("click", openProviderForm);

    pfFetch.addEventListener("click", async () => {
      pfError.textContent = "";
      pfFetch.disabled = true;
      pfFetch.textContent = "Fetching…";
      try {
        const { models } = await api("POST", "/api/models", {
          type: pfType.value,
          base_url: pfBaseUrl.value,
          api_key: pfKey.value,
        });
        pfModel.setOptions(models || []);
        if (models?.length && !pfModel.value) pfModel.value = models[0];
        pfError.textContent = models?.length ? "" : "No models returned.";
        pfModel.focus();
        if (models?.length) pfModel.open();
      } catch (err) {
        pfError.textContent = err.message;
      } finally {
        pfFetch.disabled = false;
        pfFetch.textContent = "Fetch models";
      }
    });

    providerForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      pfError.textContent = "";
      pfSave.disabled = true;
      try {
        settings = await api("POST", "/api/providers", {
          type: pfType.value,
          name: pfName.value,
          base_url: pfBaseUrl.value,
          api_key: pfKey.value,
          model: pfModel.value,
          catalog: picked?.id || "",
        });
        closeProviderForm();
        renderProviders();
        renderAgentConfig();
      } catch (err) {
        pfError.textContent = err.message;
      } finally {
        pfSave.disabled = false;
      }
    });

    // ---- Agents tab ----
    let savedTimer = null;

    async function fetchProviderModels(providerId) {
      if (!providerId) return [];
      if (modelsCache[providerId]) return modelsCache[providerId];
      const { models } = await api("POST", "/api/models", { provider_id: providerId });
      modelsCache[providerId] = Array.isArray(models) ? models : [];
      return modelsCache[providerId];
    }

    function renderAgentConfig() {
      closeAllCustomMenus();
      agentConfigList.innerHTML = "";
      const providerOptions = [
        { value: "", label: "No provider", muted: true },
        ...settings.providers.map((p) => ({ value: p.id, label: p.name })),
      ];

      if (!agents.length) agentConfigList.innerHTML = `<p class="muted">Create a bot first, then choose its model here.</p>`;

      agents.forEach((agent) => {
        const id = agent.dataset.id;
        const cfg = settings.agents[id] || { provider_id: null, model: "" };

        const row = elem("div", "agent-config");

        const label = elem("div", "agent-config-name");
        label.innerHTML = faceSvg(id, 40, 34);
        const who = elem("div", "agent-config-who");
        const job = elem("input", "agent-job");
        job.maxLength = 80;
        job.dir = "auto";
        job.autocomplete = "off";
        job.value = cfg.job || "";
        job.placeholder = "Add a job, for example: testing and quality";
        job.setAttribute("aria-label", `Job of ${getName(agent)}`);
        job.addEventListener("change", () => save());
        who.append(textNode("span", "", getName(agent)), job);
        label.appendChild(who);

        const instructions = document.createElement("textarea");
        instructions.dir = "auto";
        instructions.value = cfg.instructions || "";
        instructions.placeholder = `Instructions for ${getName(agent)} (optional). Example: You are our code reviewer. Answer in Egyptian Arabic.`;

        const save = async () => {
          settings = await api("PUT", "/api/agents", {
            [id]: {
              provider_id: providerSelect.value || null,
              model: modelCombo.value.trim(),
              instructions: instructions.value,
              job: job.value,
            },
          });
          agentsSaved.classList.add("show");
          clearTimeout(savedTimer);
          savedTimer = setTimeout(() => agentsSaved.classList.remove("show"), 1200);
        };

        const getProvider = () => settings.providers.find((x) => x.id === providerSelect.value) || null;

        const modelCombo = createModelCombo({
          value: cfg.model || "",
          placeholder: "Model",
          mono: true,
          emptyText: "Select a provider to fetch models",
          getDefaultOption: () => {
            const p = getProvider();
            if (!p) return null;
            return { value: "", label: p.model ? `Default: ${p.model}` : "Use provider default" };
          },
          loadOptions: () => {
            const pid = providerSelect.value;
            if (!pid) return [];
            if (modelsCache[pid]) return modelsCache[pid];
            return fetchProviderModels(pid);
          },
          onChange: () => save(),
        });

        const updateModelPlaceholder = () => {
          const p = getProvider();
          modelCombo.setPlaceholder(p?.model ? `Default: ${p.model}` : "Model");
          if (p && modelsCache[p.id]) modelCombo.setOptions(modelsCache[p.id]);
          else modelCombo.setOptions([]);
        };

        const providerSelect = createCustomSelect({
          options: providerOptions,
          value: cfg.provider_id || "",
          placeholder: "No provider",
          onChange: () => {
            updateModelPlaceholder();
            save();
          },
        });

        updateModelPlaceholder();
        instructions.addEventListener("change", save);

        row.append(label, providerSelect.el, modelCombo.el, instructions, ...agentMore(agent));
        agentConfigList.appendChild(row);
      });
    }

    // ---- what one bot can do and what it knows ----
    const openMinds = new Set();

    function agentMore(agent) {
      const id = agent.dataset.id;
      const toggle = elem("button", "mind-toggle");
      toggle.type = "button";
      const box = elem("div", "mind");
      const count = (m) => `Abilities, skills and memory \u00b7 ${plural(m?.skills || 0, "skill")}, ${plural(m?.memory || 0, "note")}`;
      toggle.innerHTML = `<span></span><span class="tool-chevron">${CHEVRON_RIGHT_SVG}</span>`;
      toggle.firstElementChild.textContent = count(settings.minds?.[id]);

      const show = (open) => {
        box.hidden = !open;
        toggle.setAttribute("aria-expanded", String(open));
        if (open) openMinds.add(id);
        else openMinds.delete(id);
      };

      const abilities = elem("div", "abilities");
      const paintAbilities = () => {
        const off = new Set(settings.agents[id]?.off_tools || []);
        abilities.replaceChildren(...(settings.tools || []).filter((t) => t.enabled).map((t) => {
          const chip = textNode("button", "ability", (TOOL_BLURBS[t.name] || [t.title])[0]);
          chip.type = "button";
          chip.title = (TOOL_BLURBS[t.name] || [t.title, t.description])[1];
          chip.setAttribute("aria-pressed", String(!off.has(t.name)));
          chip.addEventListener("click", async () => {
            if (off.has(t.name)) off.delete(t.name);
            else off.add(t.name);
            try {
              settings = await api("PUT", "/api/agents", { [id]: { off_tools: [...off] } });
            } catch (err) {
              return toast(err.message);
            }
            paintAbilities();
          });
          return chip;
        }), ...(settings.mcp || []).filter((c) => c.enabled).map((c) => {
          const key = `mcp:${c.id}`;
          const chip = textNode("button", "ability", c.name);
          chip.type = "button";
          chip.dataset.keep = "";
          chip.setAttribute("aria-pressed", String(!off.has(key)));
          chip.addEventListener("click", async () => {
            if (off.has(key)) off.delete(key);
            else off.add(key);
            if (await send("PUT", "/api/agents", { [id]: { off_tools: [...off] } })) paintAbilities();
          });
          return chip;
        }));
      };

      const skills = elem("div", "mind-list");
      const notes = elem("div", "mind-list");
      const change = async (body) => {
        try {
          paintMind(await api("PUT", `/api/agents/${id}/mind`, body));
          return true;
        } catch (err) {
          toast(err.message);
          return false;
        }
      };
      const item = (title, detail, body, remove) => {
        const el = elem("div", "mind-item");
        const text = elem("div", "mind-text");
        text.dir = "auto";
        if (title) text.append(textNode("b", "", title));
        text.append(textNode("span", "", detail));
        if (body) el.title = body;
        const del = textNode("button", "link-btn", "Delete");
        del.type = "button";
        del.addEventListener("click", () => {
          if (del.dataset.armed) return change(remove);
          del.dataset.armed = "1";
          del.textContent = "Click again to delete";
          setTimeout(() => { delete del.dataset.armed; del.textContent = "Delete"; }, 3500);
        });
        el.append(text, del);
        return el;
      };
      const paintMind = (mind) => {
        toggle.firstElementChild.textContent = count({ skills: mind.skills.length, memory: mind.memory.length });
        skills.replaceChildren(...(mind.skills.length
          ? mind.skills.map((s) => item(s.name, s.description || s.instructions.slice(0, 120), s.instructions, { action: "delete_skill", name: s.name }))
          : [textNode("p", "muted", "No skills yet. Add one here, or ask the bot to learn something.")]));
        notes.replaceChildren(...(mind.memory.length
          ? mind.memory.map((n) => item("", n.text, "", { action: "forget", id: n.id }))
          : [textNode("p", "muted", "Nothing remembered yet.")]));
      };

      const input = (placeholder, max, tag = "input") => {
        const el = elem(tag, "input");
        el.placeholder = placeholder;
        el.setAttribute("aria-label", placeholder);
        el.maxLength = max;
        el.dir = "auto";
        return el;
      };
      const skillName = input("Skill name", 48);
      const skillAbout = input("When to use it", 160);
      const skillSteps = input("The steps to follow", 6000, "textarea");
      const addSkill = textNode("button", "outline-btn", "Add skill");
      addSkill.type = "button";
      addSkill.addEventListener("click", async () => {
        const saved = await change({ action: "save_skill", name: skillName.value, description: skillAbout.value, instructions: skillSteps.value });
        if (saved) skillName.value = skillAbout.value = skillSteps.value = "";
      });
      const noteInput = input("Something it should remember", 400);
      const addNote = textNode("button", "outline-btn", "Remember");
      addNote.type = "button";
      addNote.addEventListener("click", async () => {
        if (await change({ action: "remember", note: noteInput.value })) noteInput.value = "";
      });
      const noteRow = elem("div", "mind-add");
      noteRow.append(noteInput, addNote);
      const form = elem("div", "mind-form");
      form.append(skillName, skillAbout, skillSteps, addSkill);

      box.append(
        textNode("span", "field-label", "Abilities (click to switch off for this bot)"), abilities,
        textNode("span", "field-label", "Skills"), skills, form,
        textNode("span", "field-label", "Memory"), notes, noteRow
      );

      const load = () => {
        paintAbilities();
        api("GET", `/api/agents/${id}/mind`).then(paintMind).catch((err) => toast(err.message));
      };
      toggle.addEventListener("click", () => {
        show(box.hidden);
        if (!box.hidden) load();
      });
      show(openMinds.has(id));
      if (openMinds.has(id)) load();
      return [toggle, box];
    }

    // ---- Team tab ----
    const teamForm = document.getElementById("teamForm");
    const teamNameInput = document.getElementById("teamNameInput");
    const teamRules = document.getElementById("teamRules");
    const teamStyles = document.getElementById("teamStyles");
    const teamMembers = document.getElementById("teamMembers");
    const memberRows = new Map(); // bot -> row, rebuilt each time the dialog opens
    const TEAM_STYLE_CHOICES = {
      auto: ["Lead decides", "The lead picks who helps, and with what."],
      all: ["Everyone answers", "Each teammate works on it, then the lead combines. Uses more of your model quota."],
      discuss: ["Talk it over", "Two rounds of discussion, then the lead answers. Uses more of your model quota."],
      council: ["Council", "Everyone proposes, they banter and vote, and Elder John has the last word."],
    };

    Object.entries(TEAM_STYLE_CHOICES).forEach(([key, [title, detail]]) => {
      const choice = elem("button", "style-choice");
      choice.type = "button";
      choice.dataset.style = key;
      choice.setAttribute("role", "radio");
      choice.append(textNode("b", "", title), textNode("small", "", detail));
      choice.addEventListener("click", () => {
        teamStyles.querySelectorAll(".style-choice").forEach((c) => c.setAttribute("aria-checked", String(c === choice)));
        saveTeam({ style: key });
      });
      teamStyles.appendChild(choice);
    });
    teamNameInput.addEventListener("change", () => saveTeam({ name: teamNameInput.value }));
    teamRules.addEventListener("change", () => saveTeam({ instructions: teamRules.value }));

    function buildMemberRow(agent) {
      const id = agent.id;
      const row = elem("div", "member-row");
      row.innerHTML = faceSvg(id, 28, 23);
      const text = elem("div", "team-row-text");
      text.append(textNode("span", "team-row-name", getName(agent)), textNode("span", "team-row-sub", agentModel(id) || "No model yet"));

      const lead = elem("button", "lead-pill");
      lead.type = "button";
      lead.addEventListener("click", () => {
        leadId = id;
        paintSelection();
        rememberLineup();
        renderTeamTab();
      });
      const sw = elem("button", "switch");
      sw.type = "button";
      sw.setAttribute("role", "switch");
      sw.setAttribute("aria-label", `Include ${getName(agent)} in the team`);
      sw.addEventListener("click", () => {
        toggleMember(agent);
        renderTeamTab();
      });
      const role = elem("input", "input");
      role.maxLength = 80;
      role.dir = "auto";
      role.autocomplete = "off";
      role.value = settings.team.roles[id] || "";
      role.placeholder = "Role in this team, for example: checks for mistakes";
      role.setAttribute("aria-label", `Role of ${getName(agent)}`);
      role.addEventListener("change", () => {
        const value = role.value;
        saveTeam(() => ({ roles: { ...appSettings.team.roles, [id]: value } }));
      });

      row.append(text, lead, sw, role);
      return { row, lead, sw };
    }

    function paintCouncilOptions() {
      const c = settings.council || { pace: "normal", your_vote: true, coups: true };
      document.querySelectorAll("#councilPace .seg-btn").forEach((b) => {
        b.classList.toggle("active", b.dataset.pace === c.pace);
        b.setAttribute("aria-checked", String(b.dataset.pace === c.pace));
      });
      document.getElementById("councilVote").setAttribute("aria-checked", String(c.your_vote));
      document.getElementById("councilCoups").setAttribute("aria-checked", String(c.coups));
      document.getElementById("councilCarry").setAttribute("aria-checked", String(c.carry_out !== false));
    }
    async function setCouncil(change) {
      if (await send("PUT", "/api/tools", { council: change })) paintCouncilOptions();
    }
    document.querySelectorAll("#councilPace .seg-btn").forEach((b) => b.addEventListener("click", () => setCouncil({ pace: b.dataset.pace })));
    document.getElementById("councilVote").addEventListener("click", () => setCouncil({ your_vote: !settings.council?.your_vote }));
    document.getElementById("councilCoups").addEventListener("click", () => setCouncil({ coups: !settings.council?.coups }));
    document.getElementById("councilCarry").addEventListener("click", () => setCouncil({ carry_out: settings.council?.carry_out === false }));

    function renderTeamTab() {
      paintCouncilOptions();
      const enough = agents.length > 1;
      document.getElementById("teamNeedsBots").hidden = enough;
      teamForm.hidden = !enough;
      if (!enough || !settings.team) return;
      if (teamIds.size < 2) {
        // start from the current bot and the next couple, until the user changes it
        teamIds = new Set([activeAgent, ...agents.filter((a) => a !== activeAgent)].slice(0, 3).map((a) => a.id));
      }
      if (!teamIds.has(leadId)) leadId = [...teamIds][0];

      if (document.activeElement !== teamNameInput) teamNameInput.value = settings.team.name;
      if (document.activeElement !== teamRules) teamRules.value = settings.team.instructions;
      teamStyles.querySelectorAll(".style-choice").forEach((c) =>
        c.setAttribute("aria-checked", String(c.dataset.style === settings.team.style))
      );
      syncChildren(
        teamMembers,
        agents.map((agent) => {
          let v = memberRows.get(agent);
          if (!v) memberRows.set(agent, (v = buildMemberRow(agent)));
          const on = teamIds.has(agent.id);
          const leads = on && agent.id === leadId;
          v.row.classList.toggle("off", !on);
          paintLeadPill(v.lead, leads);
          v.sw.setAttribute("aria-checked", String(on));
          v.sw.classList.toggle("locked", on && teamIds.size <= 2);
          return v.row;
        })
      );
    }

    document.getElementById("teamUse").addEventListener("click", () => {
      closeSettings();
      newTask();
      setTeamMode(true);
    });
    Object.entries(TEAM_STYLE_CHOICES).forEach(([key, [title, detail]]) => {
      const button = textNode("button", "", title);
      button.type = "button";
      button.dataset.style = key;
      button.title = detail;
      button.setAttribute("role", "radio");
      button.addEventListener("click", () => saveTeam({ style: key }));
      document.getElementById("whoStyle").appendChild(button);
    });
    document.getElementById("customizeTeam").addEventListener("click", () => {
      closeChipMenus();
      openSettings("team");
    });

    // ---- Tools tab ----
    const approvalSegButtons = Array.from(document.querySelectorAll("#approvalSeg .seg-btn"));
    const approvalHint = document.getElementById("approvalHint");
    const toolList = document.getElementById("toolList");

    async function saveTools(patch) {
      settings = await api("PUT", "/api/tools", patch);
      renderToolsTab();
    }

    const toolCards = new Map(); // tool name -> card, kept so switches can animate
    const TOOL_BLURBS = {
      read: ["Read files", "Open files in your project folder"],
      list: ["List folders", "See which files are there"],
      glob: ["Find files", "Look them up by name"],
      grep: ["Search text", "Look inside files"],
      write: ["Write files", "Create or replace a file"],
      edit: ["Edit files", "Change part of a file"],
      shell: ["Run commands", "PowerShell, on this computer"],
      webfetch: ["Read web pages", "Open a page by its address"],
      websearch: ["Search the web", "Find pages on a topic and read their summaries"],
      sandbox: ["Run code", "In an E2B cloud sandbox"],
      message_agent: ["Message other bots", "Chat, ask for help and hand over work"],
      todo: ["Keep a checklist", "Track the steps of a longer task"],
      use_skill: ["Use skills", "Read a saved skill and follow it"],
      save_skill: ["Create skills", "Save a method for next time"],
      delete_skill: ["Delete skills", "Remove one of its own skills"],
      remember: ["Remember", "Keep a note for later chats"],
      forget: ["Forget", "Remove a remembered note"],
    };
    const TOOL_GROUPS = { project: "Your project and the web", team: "Working together", self: "On their own" };
    const toolGroups = new Map(); // group -> [heading, grid]

    function buildToolCard(t) {
      const card = elem("div", "tool-card");
      card.innerHTML = `<svg class="tool-icon" width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">${TOOL_ICONS[t.name] || TOOL_ICONS.read}</svg>`;

      const [label, blurb] = TOOL_BLURBS[t.name] || [t.title, t.description];
      const text = elem("div", "tool-card-text");
      text.append(textNode("span", "tool-card-name", label), textNode("span", "tool-card-desc", blurb));
      card.title = blurb;

      const sw = elem("button", "switch");
      sw.type = "button";
      sw.setAttribute("role", "switch");
      sw.setAttribute("aria-label", `Enable ${label}`);
      sw.addEventListener("click", () => toggleTool(t.name));
      card.append(text, sw);
      return card;
    }

    // ---- E2B code sandbox ----
    const e2bKey = document.getElementById("e2bKey");
    const e2bError = document.getElementById("e2bError");
    const e2bSwitch = document.getElementById("e2bSwitch");
    const e2bRemove = document.getElementById("e2bRemove");

    function paintSandbox() {
      const box = settings.sandbox;
      if (!box) return;
      const command = `python -m pip install ${box.package}`;
      const ready = box.configured && box.installed;
      const tool = (settings.tools || []).find((t) => t.name === "sandbox");
      const needs = [!box.installed && "the package", !box.configured && "an API key"].filter(Boolean).join(" and ");
      setText(
        document.getElementById("e2bStatus"),
        !ready
          ? `Lets bots run code on E2B's cloud machines. Still needed: ${needs}.`
          : tool?.enabled
            ? "On. Bots can run code on E2B's cloud machines."
            : "Off. Bots can't run code."
      );
      document.getElementById("e2bInstall").hidden = box.installed;
      // the packaged .exe can't have packages added to it, so say so instead of asking
      const leftOut = box.exe && !box.installed;
      document.getElementById("e2bForm").hidden = leftOut;
      if (leftOut) {
        setText(document.getElementById("e2bStatus"), "Not included in the .exe version of Peep Bot.");
        document.getElementById("e2bInstall").hidden = true;
      }
      const holder = document.getElementById("e2bCommand");
      if (!holder.querySelector("button")) {
        holder.querySelector("code").textContent = command;
        holder.append(copyButton(command));
      }
      e2bSwitch.hidden = !ready;
      e2bSwitch.setAttribute("aria-checked", String(!!tool?.enabled));
      e2bRemove.hidden = !box.configured;
      e2bKey.placeholder = box.configured ? `Saved: ${box.key_hint}` : "e2b_…";
    }

    async function saveSandboxKey(key) {
      e2bError.textContent = "";
      try {
        await saveTools({ e2b_api_key: key });
        e2bKey.value = "";
        toast(key ? "E2B key saved" : "E2B key removed");
      } catch (err) {
        e2bError.textContent = err.message;
      }
    }

    document.getElementById("e2bForm").addEventListener("submit", (e) => {
      e.preventDefault();
      const key = e2bKey.value.trim();
      if (key) saveSandboxKey(key);
      else e2bError.textContent = "Paste a key first.";
    });
    e2bRemove.addEventListener("click", () => saveSandboxKey(""));
    e2bSwitch.addEventListener("click", () => toggleTool("sandbox"));

    function toggleTool(name) {
      const disabled = settings.tools.filter((x) => (x.name === name ? x.enabled : !x.enabled)).map((x) => x.name);
      saveTools({ disabled_tools: disabled }).catch((err) => toast(err.message));
    }

    // ---- Start fresh: erase saved data, only after a clear warning is confirmed ----
    const resetDialog = document.getElementById("resetDialog");
    const resetConfirm = document.getElementById("resetConfirm");
    const resetError = document.getElementById("resetError");
    document.getElementById("resetBtn").addEventListener("click", () => {
      resetError.textContent = "";
      resetDialog.showModal();
    });
    document.getElementById("resetCancel").addEventListener("click", () => resetDialog.close());
    // Escape closes only this dialog, not the settings behind it
    resetDialog.addEventListener("keydown", (e) => e.stopPropagation());
    resetConfirm.addEventListener("click", async () => {
      resetConfirm.disabled = true;
      try {
        await api("POST", "/api/reset", { confirm: "ERASE EVERYTHING" });
        // the window keeps a few things of its own: forget them too
        ["agent-onboarded", "agent-last-bot", "agent-tasks", "agent-names"].forEach((k) => {
          try { localStorage.removeItem(k); } catch {}
        });
        location.reload();
      } catch (err) {
        resetConfirm.disabled = false;
        resetError.textContent = err.message;
      }
    });

    // ---- Web search key ----
    const searchKey = document.getElementById("searchKey");
    const searchError = document.getElementById("searchError");
    const searchRemove = document.getElementById("searchRemove");

    function paintSearch() {
      const box = settings.search || { configured: false, key_hint: "" };
      const tool = (settings.tools || []).find((t) => t.name === "websearch");
      setText(
        document.getElementById("searchStatus"),
        !box.configured
          ? "Lets bots look things up on the web. Add a free key to turn it on."
          : tool?.enabled
            ? "On. Bots can search the web."
            : "Off. Bots can't search the web."
      );
      searchRemove.hidden = !box.configured;
      searchKey.placeholder = box.configured ? `Saved: ${box.key_hint}` : "Paste your key";
    }

    async function saveSearchKey(key) {
      searchError.textContent = "";
      try {
        await saveTools({ search_api_key: key });
        searchKey.value = "";
        toast(key ? "Search key saved" : "Search key removed");
      } catch (err) {
        searchError.textContent = err.message;
      }
    }

    document.getElementById("searchForm").addEventListener("submit", (e) => {
      e.preventDefault();
      const key = searchKey.value.trim();
      if (key) saveSearchKey(key);
      else searchError.textContent = "Paste a key first.";
    });
    searchRemove.addEventListener("click", () => saveSearchKey(""));

    function renderToolsTab() {
      paintSearch();
      paintSandbox();
      const mode = settings.approval_mode || "changes";
      approvalSegButtons.forEach((b) => b.classList.toggle("active", b.dataset.approval === mode));
      approvalHint.textContent = APPROVAL_MODES[mode]?.desc || "";

      const nodes = [];
      Object.entries(TOOL_GROUPS).forEach(([group, title]) => {
        const mine = (settings.tools || []).filter((t) => t.name !== "sandbox" && t.group === group);
        if (!mine.length) return;
        if (!toolGroups.has(group)) toolGroups.set(group, [textNode("div", "tool-group-title", title), elem("div", "tool-grid")]);
        const [heading, grid] = toolGroups.get(group);
        syncChildren(grid, mine.map((t) => {
          let card = toolCards.get(t.name);
          if (!card) toolCards.set(t.name, (card = buildToolCard(t)));
          card.classList.toggle("off", !t.enabled);
          card.querySelector(".switch").setAttribute("aria-checked", String(t.enabled));
          return card;
        }));
        nodes.push(heading, grid);
      });
      syncChildren(toolList, nodes);
    }

    approvalSegButtons.forEach((b) =>
      b.addEventListener("click", async () => {
        await saveTools({ approval_mode: b.dataset.approval });
        approvalMode = b.dataset.approval;
        renderApprovalChip();
      })
    );

    // ---- shared pieces of the three pages ----
    function choiceSeg(id, key, onPick) {
      const buttons = Array.from(document.querySelectorAll(`#${id} .seg-btn`));
      const pick = (value) => {
        buttons.forEach((b) => {
          b.classList.toggle("active", b.dataset[key] === value);
          b.setAttribute("aria-checked", String(b.dataset[key] === value));
        });
        onPick(value);
      };
      buttons.forEach((b) => b.addEventListener("click", () => pick(b.dataset[key])));
      return pick;
    }
    const showFor = (root, value) =>
      root.querySelectorAll("[data-for]").forEach((el) => (el.hidden = !el.dataset.for.split(" ").includes(value)));

    function smallButton(label, onClick, cls = "outline-btn") {
      const b = textNode("button", cls, label);
      b.type = "button";
      b.addEventListener("click", onClick);
      return b;
    }

    // deleting always takes a second click
    function deleteButton(onDelete) {
      const b = smallButton("Delete", () => {
        if (b.dataset.armed) return onDelete();
        b.dataset.armed = "1";
        b.textContent = "Click again to delete";
        setTimeout(() => {
          delete b.dataset.armed;
          b.textContent = "Delete";
        }, 3500);
      }, "link-btn danger-link");
      return b;
    }

    function itemCard({ title, detail, tag = "", state = "", enabled, onToggle, actions = [], extra = null }) {
      const card = elem("div", "item-card");
      const top = elem("div", "item-top");
      const text = elem("div", "item-text");
      const name = elem("div", "item-name");
      name.append(textNode("b", "", title));
      name.firstChild.dir = "auto";
      if (tag) name.append(textNode("span", "item-tag", tag));
      text.append(name);
      if (detail) {
        const line = textNode("div", "item-detail", detail);
        line.dir = "auto";
        text.append(line);
      }
      top.append(text);
      if (onToggle) {
        const sw = elem("button", "switch");
        sw.type = "button";
        sw.setAttribute("role", "switch");
        sw.setAttribute("aria-checked", String(!!enabled));
        sw.setAttribute("aria-label", `Enable ${title}`);
        sw.addEventListener("click", () => onToggle(!enabled));
        top.append(sw);
      }
      card.append(top);
      if (state) card.append(textNode("div", "item-state", state));
      if (extra) card.append(extra);
      if (actions.length) {
        const row = elem("div", "button-row");
        row.append(...actions);
        card.append(row);
      }
      return card;
    }

    async function send(method, url, body, error = null) {
      try {
        const data = await api(method, url, body);
        if (data.providers) settings = appSettings = data;
        return data;
      } catch (err) {
        if (error) error.textContent = err.message;
        else toast(err.message);
        return null;
      }
    }

    // ---- Skills ----
    const skillError = document.getElementById("skillError");
    const openSkills = new Map(); // id -> its instructions, while shown

    function renderSkills() {
      const list = settings.skills || [];
      document.getElementById("skillList").replaceChildren(...list.map((s) => {
        const shown = openSkills.has(s.id);
        let extra = null;
        if (shown) {
          extra = textNode("div", "plain item-code", openSkills.get(s.id));
          extra.dir = "auto";
        }
        const actions = [smallButton(shown ? "Hide steps" : "Show steps", async () => {
          if (shown) openSkills.delete(s.id);
          else {
            const full = await send("GET", `/api/skills/${s.id}`);
            if (!full) return;
            openSkills.set(s.id, full.instructions);
          }
          renderSkills();
        }, "link-btn")];
        if (!s.built_in) actions.push(deleteButton(async () => (await send("DELETE", `/api/skills/${s.id}`)) && renderSkills()));
        return itemCard({
          title: s.name,
          detail: s.description,
          tag: s.built_in ? "Built in" : "Added by you",
          enabled: s.enabled,
          onToggle: async (on) => (await send("PUT", `/api/skills/${s.id}`, { enabled: on })) && renderSkills(),
          actions,
          extra,
        });
      }));
    }

    document.getElementById("skillForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      skillError.textContent = "";
      const [name, about, steps] = ["skillName", "skillAbout", "skillSteps"].map((id) => document.getElementById(id));
      if (await send("POST", "/api/skills", { name: name.value, description: about.value, instructions: steps.value }, skillError)) {
        name.value = about.value = steps.value = "";
        openSkills.clear();
        renderSkills();
        toast("Skill added");
      }
    });
    const skillFile = document.getElementById("skillFile");
    document.getElementById("skillImport").addEventListener("click", () => skillFile.click());
    skillFile.addEventListener("change", async () => {
      skillError.textContent = "";
      let added = 0;
      for (const file of skillFile.files) {
        if (file.size > 100000) skillError.textContent = "That file is too large.";
        else if (await send("POST", "/api/skills", { file: await file.text(), filename: file.name }, skillError)) added++;
      }
      skillFile.value = "";
      openSkills.clear();
      renderSkills();
      if (added) toast("Skill added");
    });
    document.getElementById("skillFolder").addEventListener("click", () => send("POST", "/api/skills-folder", {}, skillError));

    // ---- Connections (MCP) ----
    const mcpError = document.getElementById("mcpError");
    const mcpForm = document.getElementById("mcpForm");
    let mcpKind = "stdio";
    choiceSeg("mcpKind", "kind", (value) => {
      mcpKind = value;
      mcpError.textContent = "";
      showFor(mcpForm, value);
    });
    showFor(mcpForm, mcpKind);

    const MCP_STATES = { ready: "Connected", connecting: "Connecting\u2026", error: "Failed", off: "Off" };
    let mcpShown = "";

    function renderConnections() {
      const list = settings.mcp || [];
      const signature = JSON.stringify(list);
      const holder = document.getElementById("mcpList");
      if (signature === mcpShown && holder.childElementCount) return; // don't redraw under the pointer
      mcpShown = signature;
      if (!list.length) return holder.replaceChildren(textNode("p", "muted", "No connections yet."));
      holder.replaceChildren(...list.map((c) => {
        const state = !c.enabled ? "off" : c.status;
        const card = itemCard({
          title: c.name,
          detail: c.secrets.length ? `${c.target}  (${c.secrets.join(", ")})` : c.target,
          tag: MCP_STATES[state] || state,
          state: state === "error" ? c.error : state === "ready" ? `Tools: ${c.tools.join(", ") || "none"}` : "",
          enabled: c.enabled,
          onToggle: async (on) => (await send("PUT", `/api/mcp/${c.id}`, { enabled: on })) && renderConnections(),
          actions: [
            smallButton(c.trusted ? tr("Trusted, no approval") : tr("Ask before each use"), async () => (await send("PUT", `/api/mcp/${c.id}`, { trusted: !c.trusted })) && renderConnections(), "link-btn"),
            ...(c.enabled ? [smallButton("Reconnect", async () => (await send("PUT", `/api/mcp/${c.id}`, { reconnect: true })) && renderConnections(), "link-btn")] : []),
            deleteButton(async () => (await send("DELETE", `/api/mcp/${c.id}`)) && renderConnections()),
          ],
        });
        card.dataset.state = state;
        card.querySelector(".item-detail")?.classList.add("ltr");
        return card;
      }));
    }

    mcpForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      mcpError.textContent = "";
      const value = (id) => document.getElementById(id).value;
      const body = mcpKind === "json" ? { config: value("mcpJson") }
        : mcpKind === "http" ? { name: value("mcpName"), url: value("mcpUrl"), headers: value("mcpHeaders") }
          : { name: value("mcpName"), command: value("mcpCommand"), env: value("mcpEnv") };
      if (mcpKind === "json" && !body.config.trim()) return (mcpError.textContent = "Paste the JSON first.");
      if (await send("POST", "/api/mcp", body, mcpError)) {
        ["mcpName", "mcpCommand", "mcpEnv", "mcpUrl", "mcpHeaders", "mcpJson"].forEach((id) => (document.getElementById(id).value = ""));
        renderConnections();
      }
    });

    // ---- Schedules ----
    const schError = document.getElementById("schError");
    const scheduleForm = document.getElementById("scheduleForm");
    const schBot = createCustomSelect({ placeholder: "Choose a bot" });
    document.getElementById("schBotMount").appendChild(schBot.el);
    let schRepeatValue = "daily";
    let schAccessValue = "read";
    choiceSeg("schRepeat", "repeat", (value) => {
      schRepeatValue = value;
      showFor(scheduleForm, value);
    });
    const ACCESS_HELP = {
      read: "It can read files and web pages and chat with other bots. It cannot change anything.",
      full: "It can change files and run commands without asking you. Use only for jobs you trust.",
    };
    const pickAccess = choiceSeg("schAccess", "access", (value) => {
      schAccessValue = value;
      const help = document.getElementById("schAccessHelp");
      setText(help, ACCESS_HELP[value]);
      help.classList.toggle("warning", value === "full");
    });
    showFor(scheduleForm, schRepeatValue);
    pickAccess("read");

    function prepareScheduleForm() {
      const current = agents.some((a) => a.id === schBot.value) ? schBot.value : agents[0]?.id || "";
      schBot.setOptions(agents.map((a) => ({ value: a.id, label: getName(a) })), current);
    }

    const WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
    const clockTime = (seconds) =>
      new Date(seconds * 1000).toLocaleString(LANG === "ar" ? "ar-u-nu-latn" : "en-GB", { weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });

    function scheduleWhen(s) {
      if (s.repeat === "daily") return `${tr("Every day")} · ${s.time}`;
      if (s.repeat === "weekly") return `${tr(WEEKDAYS[s.weekday])} · ${s.time}`;
      if (s.repeat === "interval") return tr(`Every ${s.minutes} minutes`);
      return `${tr("Once")} · ${s.at.replace("T", " ")}`;
    }

    function openResult(id) {
      closeSettings();
      openTask(id);
    }

    function renderSchedules() {
      const list = settings.schedules || [];
      const holder = document.getElementById("scheduleList");
      if (!list.length) return holder.replaceChildren(textNode("p", "muted", "No scheduled tasks yet."));
      holder.replaceChildren(...list.map((s) => {
        const next = s.running ? tr("Running now") : s.enabled && s.next_run ? `${tr("Next:")} ${clockTime(s.next_run)}` : tr("Paused");
        const last = !s.last_status ? "" : ` · ${tr("Last:")} ${tr({ done: "Done", error: "Failed", stopped: "Stopped" }[s.last_status])} ${clockTime(s.last_run)}`;
        const actions = [
          s.running
            ? smallButton("Stop", async () => (await send("PUT", `/api/schedules/${s.id}`, { stop: true })) && renderSchedules(), "link-btn")
            : smallButton("Run now", async () => {
                if (await send("POST", `/api/schedules/${s.id}/run`, {})) {
                  renderSchedules();
                  watchSettings();
                }
              }, "link-btn"),
        ];
        if (tasks.some((t) => t.id === s.last_task)) actions.push(smallButton("Open result", () => openResult(s.last_task), "link-btn"));
        actions.push(deleteButton(async () => (await send("DELETE", `/api/schedules/${s.id}`)) && renderSchedules()));
        return itemCard({
          title: s.name,
          detail: `${getName(agentById(s.agent_id))} · ${scheduleWhen(s)} · ${tr(s.access === "full" ? "Full access" : "Look only")}`,
          state: `${next}${last}${s.last_error ? ` · ${s.last_error}` : ""}`,
          enabled: s.enabled,
          onToggle: async (on) => (await send("PUT", `/api/schedules/${s.id}`, { enabled: on })) && renderSchedules(),
          actions,
        });
      }));
    }

    scheduleForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      schError.textContent = "";
      const value = (id) => document.getElementById(id).value;
      const body = {
        name: value("schName"), prompt: value("schPrompt"), agent_id: schBot.value, repeat: schRepeatValue, access: schAccessValue,
        time: value("schTime"), weekday: value("schDay"), minutes: value("schMinutes"), at: value("schAt"),
      };
      if (await send("POST", "/api/schedules", body, schError)) {
        document.getElementById("schName").value = document.getElementById("schPrompt").value = "";
        pickAccess("read");
        renderSchedules();
        toast("Task added");
      }
    });

    // while Settings is open, keep connection and task states current
    let watching = null;
    function watchSettings() {
      clearTimeout(watching);
      const busy = (settings.mcp || []).some((c) => c.enabled && c.status !== "ready" && c.status !== "error")
        || (settings.schedules || []).some((s) => s.running);
      watching = setTimeout(async () => {
        if (!settingsModal.classList.contains("open")) return;
        const tab = document.querySelector(".set-tab.active")?.dataset.tab;
        try {
          if (tab === "mcp") {
            settings.mcp = (await api("GET", "/api/mcp")).mcp;
            renderConnections();
          } else if (tab === "schedules" && busy) {
            settings.schedules = (await api("GET", "/api/schedules")).schedules;
            await collectScheduled();
            renderSchedules();
          }
        } catch {}
        watchSettings();
      }, busy ? 1500 : 4000);
    }

    // ---- results of scheduled tasks arrive in the chat list ----
    const collected = new Set(); // result ids already dealt with
    async function collectScheduled() {
      if (document.body.classList.contains("loading")) return;
      let schedules;
      try {
        schedules = (await api("GET", "/api/schedules")).schedules;
      } catch {
        return;
      }
      if (appSettings) appSettings.schedules = schedules;
      const fresh = schedules.filter((s) => s.last_task && !collected.has(s.last_task) && !tasks.some((t) => t.id === s.last_task));
      if (!fresh.length) return;
      let stored;
      try {
        stored = (await api("GET", "/api/tasks")).tasks;
      } catch {
        return;
      }
      fresh.forEach((s) => collected.add(s.last_task));
      const added = stored.filter((t) => t.scheduled && !tasks.some((x) => x.id === t.id));
      if (!added.length) return;
      added.forEach((t) => {
        repairTask(t);
        saved.set(t.id, serializeTask(t));
        collected.add(t.id);
      });
      tasks = [...added, ...tasks].sort((x, y) => (y.updatedAt || 0) - (x.updatedAt || 0));
      if (!taskList.querySelector(".task-title-input")) renderSidebar();
      renderBotList();
      const newest = added[0];
      peep(Number(newest.agentId) || 0);
      toast(`Scheduled task finished: ${newest.title}`, { action: "Open", onAction: () => (settingsModal.classList.contains("open") ? openResult(newest.id) : openTask(newest.id)) });
    }
    setInterval(collectScheduled, 15000);

    // ---- typing / in the message box lists the skills ----
    const slashMenu = document.getElementById("slashMenu");
    let slashItems = [];
    let slashAt = 0;
    const ownSkills = new Map(); // bot id -> its own skills

    function closeSlash() {
      slashMenu.classList.remove("open");
      slashItems = [];
    }

    const skillKey = (name) => String(name).trim().toLowerCase().replace(/[^\p{L}\p{N}_]+/gu, "-").replace(/^-+|-+$/g, "");

    function paintSlash() {
      const typed = /^\/([\p{L}\p{N}_-]*)$/u.exec(input.value);
      if (!typed) return closeSlash();
      const bot = teamMode ? leadId : activeAgent.id;
      if (!ownSkills.has(bot) && appSettings?.minds?.[bot]?.skills) {
        ownSkills.set(bot, []);
        api("GET", `/api/agents/${bot}/mind`).then((m) => {
          ownSkills.set(bot, m.skills);
          paintSlash();
        }).catch(() => {});
      }
      const wanted = typed[1].toLowerCase();
      const known = new Map((appSettings?.skills || []).filter((s) => s.enabled).map((s) => [s.id, s]));
      (ownSkills.get(bot) || []).forEach((s) => known.set(s.id, s));
      if (teamMode) known.set("council", { id: "council", name: "Council", description: tr("Elder John calls a vote on this") });
      slashItems = [...known.values()].filter((s) => s.id.includes(wanted) || skillKey(s.name).includes(wanted));
      if (!slashItems.length) return closeSlash();
      slashAt = Math.min(slashAt, slashItems.length - 1);
      slashMenu.replaceChildren(textNode("div", "pop-head", "Skills"), ...slashItems.map((s, i) => {
        const b = elem("button", i === slashAt ? "slash-item at" : "slash-item");
        b.type = "button";
        b.setAttribute("role", "option");
        b.setAttribute("aria-selected", String(i === slashAt));
        b.append(textNode("b", "", `/${s.id}`), textNode("span", "", s.description || s.name));
        b.addEventListener("mousedown", (e) => e.preventDefault());
        b.addEventListener("click", () => chooseSlash(i));
        return b;
      }));
      slashMenu.classList.add("open");
      slashMenu.querySelector(".at")?.scrollIntoView({ block: "nearest" });
    }

    function chooseSlash(i) {
      const skill = slashItems[i];
      if (!skill) return;
      input.value = `/${skill.id} `;
      closeSlash();
      input.focus();
      autoResize();
      updateSendState();
    }

    input.addEventListener("input", paintSlash);
    input.addEventListener("blur", closeSlash);
    // runs before the Enter-to-send handler
    window.addEventListener("keydown", (e) => {
      if (e.target !== input || !slashItems.length) return;
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        slashAt = (slashAt + (e.key === "ArrowDown" ? 1 : -1) + slashItems.length) % slashItems.length;
        paintSlash();
      } else if (e.key === "Enter" || e.key === "Tab") chooseSlash(slashAt);
      else if (e.key === "Escape") closeSlash();
      else return;
      e.preventDefault();
      e.stopPropagation();
    }, true);

    // ---- Appearance ----
    function paintChoices(selector, key, value) {
      document.querySelectorAll(`${selector} .seg-btn`).forEach((b) => {
        const on = b.dataset[key] === value;
        b.classList.toggle("active", on);
        b.setAttribute("aria-checked", String(on));
      });
    }
    function setLanguage(next) {
      if (next === LANG) return;
      if (currentRun) return toast("Wait for the reply to finish first");
      try {
        localStorage.setItem("agent-lang", next);
      } catch {}
      location.reload(); // the page is drawn again in the chosen language
    }
    document.querySelectorAll("#langSeg .seg-btn").forEach((b) => b.addEventListener("click", () => setLanguage(b.dataset.lang)));
    document.querySelectorAll("#fontSeg .seg-btn").forEach((b) =>
      b.addEventListener("click", () => {
        document.documentElement.dataset.codeFont = b.dataset.font;
        try {
          localStorage.setItem("agent-code-font", b.dataset.font);
        } catch {}
        paintChoices("#fontSeg", "font", b.dataset.font);
      })
    );
    paintChoices("#langSeg", "lang", LANG);
    paintChoices("#fontSeg", "font", document.documentElement.dataset.codeFont);
    // the first screen offers the other language too
    const obLang = document.getElementById("obLang");
    obLang.textContent = LANG === "ar" ? "English" : "العربية";
    obLang.addEventListener("click", () => setLanguage(LANG === "ar" ? "en" : "ar"));

    document.querySelectorAll(".mode-seg, .seg").forEach(initSlider);
    renderProjectChip();
    renderApprovalChip();
    boot();
    // Layout transitions switch on only after the first paint
    requestAnimationFrame(() => requestAnimationFrame(() => document.body.classList.remove("booting")));
  