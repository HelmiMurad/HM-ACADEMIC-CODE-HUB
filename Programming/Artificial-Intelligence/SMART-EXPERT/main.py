import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import json
import os

from inference_engine import forward_chaining, backward_chaining, validate_knowledge_base

# =========================================================
# APPLICATION CONFIG
# =========================================================

APP_TITLE = "SMART EXPERT | Intelligent Diagnosis"
HISTORY_FILE = "history.json"

ZOOM_LEVELS = [80, 90, 100, 110, 120, 130, 140, 150]
DEFAULT_ZOOM = 100


# =========================================================
# LIGHT THEME
# =========================================================

LIGHT = {
    "bg": "#F4F7FB",
    "card": "#FFFFFF",
    "sidebar": "#FFFFFF",
    "topbar": "#FFFFFF",
    "text": "#172033",
    "muted": "#64748B",
    "border": "#E2E8F0",

    "blue": "#2563EB",
    "blue_dark": "#1D4ED8",
    "blue_light": "#EFF6FF",

    "green": "#10B981",
    "green_light": "#ECFDF5",

    "orange": "#F59E0B",
    "orange_light": "#FFFBEB",

    "red": "#EF4444",
    "red_light": "#FEF2F2",

    "purple": "#7C3AED",
    "purple_light": "#F5F3FF",

    "input": "#F8FAFC",
    "white": "#FFFFFF",
}


# =========================================================
# DARK THEME
# =========================================================

DARK = {
    "bg": "#0F172A",
    "card": "#172033",
    "sidebar": "#111827",
    "topbar": "#172033",
    "text": "#F8FAFC",
    "muted": "#94A3B8",
    "border": "#334155",

    "blue": "#3B82F6",
    "blue_dark": "#2563EB",
    "blue_light": "#1E3A8A",

    "green": "#10B981",
    "green_light": "#064E3B",

    "orange": "#F59E0B",
    "orange_light": "#78350F",

    "red": "#EF4444",
    "red_light": "#7F1D1D",

    "purple": "#8B5CF6",
    "purple_light": "#4C1D95",

    "input": "#0F172A",
    "white": "#FFFFFF",
}


# =========================================================
# KNOWLEDGE BASE
# =========================================================

KNOWLEDGE_BASE = {

    "car": {
        "name": "نظام خبير للسيارات",
        "icon": "🚗",

        "facts": [
            ("engine_not_starting", "المحرك لا يعمل | Engine will not start"),
            ("lights_weak", "أنوار السيارة ضعيفة | Dim headlights"),
            ("battery_old", "البطارية قديمة | Old battery"),
            ("battery_good", "البطارية جيدة | Battery is healthy"),
            ("engine_overheating", "المحرك ترتفع حرارته | Engine overheating"),
            ("coolant_low", "سائل التبريد منخفض | Low coolant level"),
            ("brake_noise", "يوجد صوت في الفرامل | Brake noise"),
            ("brake_pedal_soft", "دواسة الفرامل ضعيفة | Soft brake pedal"),
            ("smoke_black", "خروج دخان أسود | Black exhaust smoke"),
            ("fuel_consumption_high", "استهلاك الوقود مرتفع | High fuel consumption"),
            ("oil_warning_light", "لمبة الزيت مضاءة | Oil warning light is on"),
            ("steering_vibration", "اهتزاز عجلة القيادة | Steering wheel vibration"),
            ("tire_pressure_low", "ضغط الإطارات منخفض | Low tire pressure"),
            ("exhaust_smell", "رائحة عادم غير طبيعية | Unusual exhaust smell")
        ],

        "rules": [

            {
                "id": "CAR-01",
                "conditions": [
                    "engine_not_starting",
                    "lights_weak"
                ],
                "result": "battery_problem",
                "name": "مشكلة في البطارية",
                "confidence": 0.90,
                "explanation":
                    "المحرك لا يعمل والأنوار ضعيفة، "
                    "وهذه مؤشرات على ضعف البطارية."
            },

            {
                "id": "CAR-02",
                "conditions": [
                    "battery_problem",
                    "battery_old"
                ],
                "result": "replace_battery",
                "name": "يُنصح بتغيير البطارية",
                "confidence": 0.95,
                "explanation":
                    "تم اكتشاف مشكلة في البطارية، "
                    "كما أن البطارية قديمة."
            },

            {
                "id": "CAR-03",
                "conditions": [
                    "engine_not_starting",
                    "battery_good"
                ],
                "result": "starter_problem",
                "name": "مشكلة محتملة في Starter",
                "confidence": 0.80,
                "explanation":
                    "المحرك لا يعمل رغم أن البطارية جيدة."
            },

            {
                "id": "CAR-04",
                "conditions": [
                    "engine_overheating",
                    "coolant_low"
                ],
                "result": "cooling_problem",
                "name": "مشكلة في نظام التبريد",
                "confidence": 0.90,
                "explanation":
                    "ارتفاع حرارة المحرك مع انخفاض سائل التبريد."
            },

            {
                "id": "CAR-05",
                "conditions": [
                    "cooling_problem",
                    "engine_overheating"
                ],
                "result": "check_radiator",
                "name": "فحص الرديتر",
                "confidence": 0.92,
                "explanation":
                    "تم اكتشاف مشكلة في نظام التبريد."
            },

            {
                "id": "CAR-06",
                "conditions": [
                    "brake_noise",
                    "brake_pedal_soft"
                ],
                "result": "brake_problem",
                "name": "مشكلة في نظام الفرامل",
                "confidence": 0.90,
                "explanation":
                    "وجود صوت في الفرامل مع ضعف دواسة الفرامل."
            },

            {
                "id": "CAR-08",
                "conditions": ["oil_warning_light"],
                "result": "oil_pressure_warning",
                "name": "تحذير ضغط زيت المحرك",
                "confidence": 0.94,
                "explanation": "إضاءة تحذير الزيت تستدعي إيقاف القيادة بأمان وفحص مستوى الزيت والضغط لدى مختص."
            },
            {
                "id": "CAR-09",
                "conditions": ["tire_pressure_low"],
                "result": "tire_pressure_issue",
                "name": "انخفاض ضغط الإطارات",
                "confidence": 0.93,
                "explanation": "انخفاض ضغط أحد الإطارات قد يؤثر في الثبات واستهلاك الوقود."
            },
            {
                "id": "CAR-10",
                "conditions": ["steering_vibration"],
                "result": "wheel_balance_issue",
                "name": "احتمال خلل في اتزان العجلات",
                "confidence": 0.72,
                "explanation": "اهتزاز عجلة القيادة قد يرتبط باتزان العجلات أو الإطارات أو أجزاء التعليق."
            },
            {
                "id": "CAR-07",
                "conditions": [
                    "smoke_black",
                    "fuel_consumption_high"
                ],
                "result": "fuel_system_problem",
                "name": "مشكلة محتملة في نظام الوقود",
                "confidence": 0.85,
                "explanation":
                    "الدخان الأسود مع ارتفاع استهلاك الوقود "
                    "قد يشير إلى مشكلة في نظام الوقود."
            }
        ]
    },

    "computer": {
        "name": "نظام خبير للكمبيوتر",
        "icon": "💻",

        "facts": [
            ("computer_slow", "الكمبيوتر بطيء | Computer is slow"),
            ("disk_full", "القرص ممتلئ | Disk is full"),
            ("computer_not_starting", "الكمبيوتر لا يعمل | Computer will not start"),
            ("no_lights", "لا توجد إضاءة | No power lights"),
            ("internet_not_working", "الإنترنت لا يعمل | Internet is unavailable"),
            ("wifi_connected", "الواي فاي متصل | Wi-Fi is connected"),
            ("router_off", "الراوتر مغلق | Router is powered off"),
            ("ram_low", "ذاكرة RAM منخفضة | Low available RAM"),
            ("computer_overheating", "الكمبيوتر ترتفع حرارته | Computer overheating"),
            ("fan_not_working", "المروحة لا تعمل | Cooling fan not working"),
            ("blue_screen", "ظهور الشاشة الزرقاء | Blue screen error"),
            ("driver_old", "التعريفات قديمة | Outdated drivers"),
            ("battery_not_charging", "البطارية لا تشحن | Battery is not charging"),
            ("storage_warning", "تحذير مساحة التخزين | Storage warning appears"),
            ("startup_apps_many", "برامج بدء التشغيل كثيرة | Too many startup apps"),
            ("unexpected_shutdown", "إيقاف تشغيل مفاجئ | Unexpected shutdown")
        ],

        "rules": [

            {
                "id": "PC-01",
                "conditions": [
                    "computer_slow",
                    "disk_full"
                ],
                "result": "clean_disk",
                "name": "تنظيف القرص",
                "confidence": 0.90,
                "explanation":
                    "بطء الكمبيوتر مع امتلاء القرص."
            },

            {
                "id": "PC-02",
                "conditions": [
                    "computer_not_starting",
                    "no_lights"
                ],
                "result": "power_problem",
                "name": "مشكلة في مصدر الطاقة",
                "confidence": 0.90,
                "explanation":
                    "الجهاز لا يعمل ولا توجد إضاءة."
            },

            {
                "id": "PC-03",
                "conditions": [
                    "internet_not_working",
                    "wifi_connected"
                ],
                "result": "network_problem",
                "name": "مشكلة في الشبكة",
                "confidence": 0.85,
                "explanation":
                    "الواي فاي متصل ولكن الإنترنت لا يعمل."
            },

            {
                "id": "PC-04",
                "conditions": [
                    "network_problem",
                    "router_off"
                ],
                "result": "turn_on_router",
                "name": "تشغيل الراوتر",
                "confidence": 0.95,
                "explanation":
                    "تم اكتشاف مشكلة شبكة والراوتر مغلق."
            },

            {
                "id": "PC-05",
                "conditions": [
                    "computer_slow",
                    "ram_low"
                ],
                "result": "upgrade_ram",
                "name": "زيادة ذاكرة RAM",
                "confidence": 0.85,
                "explanation":
                    "بطء الجهاز مع انخفاض الذاكرة."
            },

            {
                "id": "PC-06",
                "conditions": [
                    "computer_overheating",
                    "fan_not_working"
                ],
                "result": "fan_problem",
                "name": "مشكلة في المروحة",
                "confidence": 0.95,
                "explanation":
                    "ارتفاع حرارة الجهاز مع توقف المروحة."
            },

            {
                "id": "PC-08",
                "conditions": ["startup_apps_many", "computer_slow"],
                "result": "startup_overload",
                "name": "ازدحام برامج بدء التشغيل",
                "confidence": 0.88,
                "explanation": "كثرة البرامج التي تعمل تلقائياً قد تؤخر بدء التشغيل وتستهلك الموارد."
            },
            {
                "id": "PC-09",
                "conditions": ["storage_warning", "disk_full"],
                "result": "storage_cleanup",
                "name": "الحاجة إلى تحرير مساحة التخزين",
                "confidence": 0.96,
                "explanation": "تحذير التخزين مع امتلاء القرص يشير إلى ضرورة تحرير مساحة آمنة."
            },
            {
                "id": "PC-10",
                "conditions": ["battery_not_charging"],
                "result": "charging_issue",
                "name": "مشكلة محتملة في الشحن",
                "confidence": 0.78,
                "explanation": "عدم شحن البطارية قد ينتج عن الشاحن أو المنفذ أو البطارية أو إعدادات الطاقة."
            },
            {
                "id": "PC-07",
                "conditions": [
                    "blue_screen",
                    "driver_old"
                ],
                "result": "driver_problem",
                "name": "مشكلة في التعريفات",
                "confidence": 0.80,
                "explanation":
                    "الشاشة الزرقاء مع وجود تعريفات قديمة."
            }
        ]
    },

    "network": {
        "name": "نظام خبير للشبكات",
        "icon": "🌐",

        "facts": [
            ("internet_not_working", "الإنترنت لا يعمل | Internet is unavailable"),
            ("wifi_connected", "الواي فاي متصل | Wi-Fi is connected"),
            ("router_off", "الراوتر مغلق | Router is powered off"),
            ("router_lights_off", "لمبات الراوتر مغلقة | Router indicators are off"),
            ("slow_internet", "الإنترنت بطيء | Slow internet"),
            ("many_users", "عدد المستخدمين كبير | Many connected users"),
            ("ping_high", "Ping مرتفع | High ping"),
            ("packet_loss", "فقدان حزم البيانات | Packet loss"),
            ("dns_problem", "مشكلة DNS | DNS issue"),
            ("websites_not_opening", "المواقع لا تفتح | Websites will not load"),
            ("one_device_affected", "جهاز واحد فقط متأثر | Only one device is affected"),
            ("all_devices_affected", "كل الأجهزة متأثرة | All devices are affected"),
            ("ethernet_works", "الاتصال السلكي يعمل | Ethernet works")
        ],

        "rules": [

            {
                "id": "NET-01",
                "conditions": [
                    "internet_not_working",
                    "wifi_connected"
                ],
                "result": "network_problem",
                "name": "مشكلة في الشبكة",
                "confidence": 0.85,
                "explanation":
                    "الاتصال بالواي فاي موجود ولكن الإنترنت لا يعمل."
            },

            {
                "id": "NET-02",
                "conditions": [
                    "network_problem",
                    "router_off"
                ],
                "result": "turn_on_router",
                "name": "تشغيل الراوتر",
                "confidence": 0.95,
                "explanation":
                    "الراوتر مغلق مما يمنع الاتصال."
            },

            {
                "id": "NET-03",
                "conditions": [
                    "router_off",
                    "router_lights_off"
                ],
                "result": "power_router",
                "name": "فحص طاقة الراوتر",
                "confidence": 0.95,
                "explanation":
                    "الراوتر مغلق ولمباته لا تعمل."
            },

            {
                "id": "NET-04",
                "conditions": [
                    "slow_internet",
                    "many_users"
                ],
                "result": "network_congestion",
                "name": "ازدحام الشبكة",
                "confidence": 0.88,
                "explanation":
                    "عدد المستخدمين الكبير قد يسبب ازدحام الشبكة."
            },

            {
                "id": "NET-05",
                "conditions": [
                    "slow_internet",
                    "ping_high"
                ],
                "result": "high_latency",
                "name": "ارتفاع زمن الاستجابة",
                "confidence": 0.90,
                "explanation":
                    "بطء الإنترنت مع ارتفاع Ping."
            },

            {
                "id": "NET-06",
                "conditions": [
                    "ping_high",
                    "packet_loss"
                ],
                "result": "connection_instability",
                "name": "عدم استقرار الاتصال",
                "confidence": 0.92,
                "explanation":
                    "ارتفاع Ping مع فقدان الحزم."
            },

            {
                "id": "NET-08",
                "conditions": ["one_device_affected", "ethernet_works"],
                "result": "device_wifi_issue",
                "name": "مشكلة اتصال خاصة بالجهاز",
                "confidence": 0.86,
                "explanation": "عمل الاتصال السلكي وتأثر جهاز واحد فقط يرجح أن المشكلة في إعدادات ذلك الجهاز أو محول Wi-Fi."
            },
            {
                "id": "NET-09",
                "conditions": ["all_devices_affected", "router_lights_off"],
                "result": "router_or_isp_issue",
                "name": "مشكلة في الراوتر أو مزود الخدمة",
                "confidence": 0.87,
                "explanation": "تأثر جميع الأجهزة مع انطفاء مؤشرات الراوتر يستدعي فحص الطاقة وخدمة المزود."
            },
            {
                "id": "NET-07",
                "conditions": [
                    "dns_problem",
                    "websites_not_opening"
                ],
                "result": "dns_solution",
                "name": "فحص إعدادات DNS",
                "confidence": 0.90,
                "explanation":
                    "المواقع لا تفتح مع وجود مشكلة DNS."
            }
        ]
    }
}


# =========================================================
# RESULT DATA
# =========================================================

RESULT_ICONS = {
    "battery_problem": "🔋",
    "replace_battery": "🔧",
    "starter_problem": "⚙️",
    "cooling_problem": "🌡️",
    "check_radiator": "🔧",
    "brake_problem": "🛑",
    "fuel_system_problem": "⛽",

    "clean_disk": "💾",
    "power_problem": "⚡",
    "network_problem": "🌐",
    "turn_on_router": "📡",
    "upgrade_ram": "🧠",
    "fan_problem": "🌀",
    "driver_problem": "🖥️",

    "power_router": "🔌",
    "network_congestion": "🚦",
    "high_latency": "⏱️",
    "connection_instability": "📶",
    "dns_solution": "🌐",
    "oil_pressure_warning": "🛢️",
    "tire_pressure_issue": "🛞",
    "wheel_balance_issue": "⚙️",
    "startup_overload": "🚀",
    "storage_cleanup": "💽",
    "charging_issue": "🔋",
    "device_wifi_issue": "📶",
    "router_or_isp_issue": "📡"
}

RESULT_NAMES = {
    "battery_problem": "مشكلة في البطارية",
    "replace_battery": "يُنصح بتغيير البطارية",
    "starter_problem": "مشكلة محتملة في Starter",
    "cooling_problem": "مشكلة في نظام التبريد",
    "check_radiator": "يُنصح بفحص الرديتر",
    "brake_problem": "مشكلة محتملة في نظام الفرامل",
    "fuel_system_problem": "مشكلة محتملة في نظام الوقود",

    "clean_disk": "يُنصح بتنظيف القرص",
    "power_problem": "مشكلة في مصدر الطاقة",
    "network_problem": "مشكلة في الشبكة",
    "turn_on_router": "تحقق من تشغيل الراوتر",
    "upgrade_ram": "يُنصح بزيادة ذاكرة RAM",
    "fan_problem": "مشكلة في مروحة التبريد",
    "driver_problem": "مشكلة في تعريفات الجهاز",

    "power_router": "افحص مصدر طاقة الراوتر",
    "network_congestion": "يوجد ازدحام في الشبكة",
    "high_latency": "يوجد ارتفاع في زمن الاستجابة",
    "connection_instability": "الاتصال غير مستقر",
    "dns_solution": "يُنصح بفحص إعدادات DNS",
    "oil_pressure_warning": "تحذير ضغط زيت المحرك",
    "tire_pressure_issue": "انخفاض ضغط الإطارات",
    "wheel_balance_issue": "احتمال خلل في اتزان العجلات",
    "startup_overload": "ازدحام برامج بدء التشغيل",
    "storage_cleanup": "الحاجة إلى تحرير مساحة التخزين",
    "charging_issue": "مشكلة محتملة في الشحن",
    "device_wifi_issue": "مشكلة اتصال خاصة بالجهاز",
    "router_or_isp_issue": "مشكلة في الراوتر أو مزود الخدمة"
}


# =========================================================
# SOLUTION KNOWLEDGE + BILINGUAL RESULT CONTENT
# =========================================================

SOLUTION_GUIDE = {
    "battery_problem": ("افحص أقطاب البطارية وتوصيلاتها، واطلب اختبار البطارية والشحن لدى فني.", "Inspect battery terminals and connections; have the battery and charging system tested."),
    "replace_battery": ("استبدل البطارية بمواصفات مطابقة لدليل السيارة بعد تأكيد نتيجة الفحص.", "Replace it with a manufacturer-compatible battery after confirming the test result."),
    "starter_problem": ("اطلب فحص بادئ الحركة والتوصيلات الكهربائية؛ لا تستبدل القطع قبل الاختبار.", "Have the starter motor and electrical connections tested before replacing parts."),
    "cooling_problem": ("أوقف السيارة في مكان آمن واترك المحرك يبرد. لا تفتح غطاء سائل التبريد وهو ساخن، واطلب فحص التسرب.", "Stop safely and let the engine cool. Never open a hot coolant cap; arrange a leak inspection."),
    "check_radiator": ("افحص الرديتر والخراطيم ومستوى سائل التبريد بعد أن يبرد المحرك.", "After the engine cools, inspect the radiator, hoses, and coolant level."),
    "brake_problem": ("لا تواصل القيادة عند ضعف الفرامل. اطلب فحصاً فورياً لنظام الفرامل لدى مختص.", "Do not continue driving with weak brakes. Arrange an immediate professional brake inspection."),
    "fuel_system_problem": ("اطلب فحص فلتر الهواء والبخاخات وحساسات المحرك لدى فني.", "Ask a technician to inspect the air filter, injectors, and engine sensors."),
    "clean_disk": ("احذف الملفات غير الضرورية بعد مراجعتها، وأفرغ سلة المحذوفات وانقل الملفات الكبيرة إلى تخزين موثوق.", "Review and remove unnecessary files, empty the recycle bin, and move large files to trusted storage."),
    "power_problem": ("تحقق من مصدر الكهرباء والكابل والمحول بطريقة آمنة، ثم اطلب فحص مزود الطاقة.", "Safely check the outlet, cable, and adapter, then have the power supply inspected."),
    "network_problem": ("تحقق من حالة الراوتر ومؤشرات الاتصال، ثم أعد تشغيله وفق تعليمات الشركة.", "Check router status and indicators, then restart it according to the manufacturer's guidance."),
    "turn_on_router": ("تحقق من توصيل الراوتر بمصدر الطاقة وتشغيله، وانتظر استقرار مؤشرات الاتصال.", "Check the router's power connection, turn it on, and wait for connection indicators to stabilize."),
    "upgrade_ram": ("تحقق من استهلاك الذاكرة أولاً، ثم قارن التوافق والسعة قبل التفكير في ترقية RAM.", "Check memory usage first, then verify compatibility and capacity before considering a RAM upgrade."),
    "fan_problem": ("أوقف الجهاز إذا ارتفعت حرارته بشدة، وافحص المروحة لدى فني ولا تواصل استخدامه تحت حرارة مرتفعة.", "Shut down if severely overheating and have the fan inspected; avoid continued use at high temperatures."),
    "driver_problem": ("حدّث التعريفات من موقع الشركة المصنعة أو أداة النظام الرسمية، وأنشئ نقطة استعادة عند الإمكان.", "Update drivers using the manufacturer's site or official system tools; create a restore point when possible."),
    "power_router": ("تحقق من المقبس ومحول الطاقة والكابل، واستخدم محولاً مطابقاً للمواصفات فقط.", "Check the outlet, power adapter, and cable; use only a correctly rated replacement adapter."),
    "network_congestion": ("قلل التنزيلات المتزامنة، وافصل الأجهزة غير المستخدمة، وراجع سرعة الباقة.", "Reduce simultaneous downloads, disconnect unused devices, and review the service plan speed."),
    "high_latency": ("اختبر الاتصال في أوقات مختلفة، واستخدم اتصالاً سلكياً للمقارنة، وتواصل مع المزود عند استمرار المشكلة.", "Test at different times, compare with a wired connection, and contact the provider if it persists."),
    "connection_instability": ("افحص جودة الإشارة والكابلات، وراقب تكرار فقدان الحزم قبل التواصل مع المزود.", "Check signal quality and cables, and record packet-loss frequency before contacting the provider."),
    "dns_solution": ("تحقق من إعداد DNS، واستخدم إعدادات موثوقة موصى بها من مزود الخدمة أو مسؤول الشبكة.", "Review DNS settings and use trusted settings recommended by your provider or network administrator."),
    "oil_pressure_warning": ("أوقف القيادة بأمان وأطفئ المحرك. لا تتابع السير مع بقاء تحذير الزيت؛ اطلب مساعدة فنية.", "Stop safely and switch off the engine. Do not continue driving while the oil warning remains; seek professional help."),
    "tire_pressure_issue": ("قِس ضغط الإطارات وهي باردة واضبطه حسب ملصق السيارة، وافحص وجود ثقب أو تلف.", "Measure cold tire pressure and set it to the vehicle placard specification; inspect for damage."),
    "wheel_balance_issue": ("افحص الإطارات واتزان العجلات وأجزاء التعليق لدى مركز مختص، خاصة إذا كان الاهتزاز مستمراً.", "Have tires, wheel balance, and suspension inspected, especially if vibration persists."),
    "startup_overload": ("راجع تطبيقات بدء التشغيل وعطّل غير الضروري فقط، مع الإبقاء على برامج الحماية والتعريفات الأساسية.", "Review startup apps and disable only nonessential items; keep security and essential driver services enabled."),
    "storage_cleanup": ("استخدم أداة تنظيف النظام، وراجع الملفات قبل حذفها، وتجنب حذف ملفات النظام.", "Use the system cleanup utility, review files before removal, and avoid deleting system files."),
    "charging_issue": ("جرّب شاحناً معتمداً ومتوافقاً وافحص المنفذ؛ أوقف الاستخدام إذا ظهرت حرارة أو انتفاخ غير طبيعي واطلب فحصاً مختصاً.", "Try a certified compatible charger and inspect the port; stop use if unusual heat or swelling appears and seek service."),
    "device_wifi_issue": ("أعد تشغيل محول Wi-Fi، وتحقق من وضع الطيران والتعريفات وإعدادات الشبكة على الجهاز المتأثر.", "Restart the Wi-Fi adapter and check airplane mode, drivers, and network settings on the affected device."),
    "router_or_isp_issue": ("تحقق من الكهرباء وكابلات الخدمة ومؤشرات الراوتر، ثم تواصل مع مزود الإنترنت إذا استمرت المشكلة.", "Check power, service cables, and router indicators; contact the ISP if the issue continues.")
}

ENGLISH_RESULTS = {
    "battery_problem": "Possible battery problem", "replace_battery": "Battery replacement may be needed",
    "starter_problem": "Possible starter motor problem", "cooling_problem": "Cooling system problem",
    "check_radiator": "Radiator inspection recommended", "brake_problem": "Possible brake system problem",
    "fuel_system_problem": "Possible fuel system problem", "clean_disk": "Disk cleanup recommended",
    "power_problem": "Possible power supply problem", "network_problem": "Network connectivity issue",
    "turn_on_router": "Check router power", "upgrade_ram": "Consider a RAM upgrade",
    "fan_problem": "Cooling fan problem", "driver_problem": "Possible driver issue",
    "power_router": "Check router power source", "network_congestion": "Network congestion",
    "high_latency": "High network latency", "connection_instability": "Unstable connection",
    "dns_solution": "Review DNS settings", "oil_pressure_warning": "Engine oil pressure warning",
    "tire_pressure_issue": "Low tire pressure", "wheel_balance_issue": "Possible wheel balance issue",
    "startup_overload": "Too many startup applications", "storage_cleanup": "Free up storage space",
    "charging_issue": "Possible charging issue", "device_wifi_issue": "Device-specific Wi-Fi issue",
    "router_or_isp_issue": "Router or ISP issue"
}


# =========================================================
# MAIN CLASS
# =========================================================

class ExpertSystemApp:

    def __init__(self, root):

        self.root = root

        self.theme = LIGHT
        self.dark_mode = False

        self.zoom = DEFAULT_ZOOM

        self.current_system = "car"

        self.fact_vars = {}

        self.history = self.load_history()

        self.root.title(APP_TITLE)
        self.root.geometry("1350x820")
        self.root.minsize(1100, 700)

        self.create_styles()
        self.create_main_window()

        self.show_dashboard()

    # =====================================================
    # STYLES
    # =====================================================

    def create_styles(self):

        self.style = ttk.Style()

        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass

        self.normal_font = ("Arial", self.scaled(11))
        self.small_font = ("Arial", self.scaled(9))
        self.button_font = ("Arial", self.scaled(11), "bold")
        self.title_font = ("Arial", self.scaled(23), "bold")
        self.subtitle_font = ("Arial", self.scaled(11))

        self.style.configure(
            "Treeview",
            font=self.normal_font,
            rowheight=self.scaled(36),
            background=self.theme["card"],
            fieldbackground=self.theme["card"],
            foreground=self.theme["text"]
        )

        self.style.configure(
            "Treeview.Heading",
            font=("Arial", self.scaled(10), "bold"),
            background=self.theme["blue"],
            foreground="white",
            relief="flat"
        )

    def scaled(self, value):

        return max(
            8,
            int(value * self.zoom / 100)
        )

    # =====================================================
    # MAIN WINDOW
    # =====================================================

    def create_main_window(self):

        self.root.configure(
            bg=self.theme["bg"]
        )

        # Main
        self.main = tk.Frame(
            self.root,
            bg=self.theme["bg"]
        )

        self.main.pack(
            fill="both",
            expand=True
        )

        # =================================================
        # SIDEBAR
        # =================================================

        self.sidebar = tk.Frame(
            self.main,
            bg=self.theme["sidebar"],
            width=self.scaled(245)
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.sidebar.pack_propagate(False)

        # Logo
        logo = tk.Frame(
            self.sidebar,
            bg=self.theme["sidebar"]
        )

        logo.pack(
            fill="x",
            pady=self.scaled(22)
        )

        tk.Label(
            logo,
            text="🤖",
            bg=self.theme["sidebar"],
            fg=self.theme["blue"],
            font=("Arial", self.scaled(28))
        ).pack()

        tk.Label(
            logo,
            text="EXPERT AI",
            bg=self.theme["sidebar"],
            fg=self.theme["text"],
            font=("Arial", self.scaled(16), "bold")
        ).pack()

        tk.Label(
            logo,
            text="SMART EXPERT | منصة الأنظمة الخبيرة الذكية",
            bg=self.theme["sidebar"],
            fg=self.theme["muted"],
            font=self.small_font
        ).pack(
            pady=3
        )

        # Separator
        tk.Frame(
            self.sidebar,
            bg=self.theme["border"],
            height=1
        ).pack(
            fill="x",
            padx=20,
            pady=10
        )

        self.nav_items = []

        self.add_nav(
            "🏠",
            "الرئيسية",
            self.show_dashboard
        )

        self.add_nav(
            "🚗",
            "نظام السيارات",
            lambda: self.select_system("car")
        )

        self.add_nav(
            "💻",
            "نظام الكمبيوتر",
            lambda: self.select_system("computer")
        )

        self.add_nav(
            "🌐",
            "نظام الشبكات",
            lambda: self.select_system("network")
        )

        self.add_nav(
            "📋",
            "سجل التشخيص",
            self.show_history
        )

        tk.Frame(
            self.sidebar,
            bg=self.theme["border"],
            height=1
        ).pack(
            fill="x",
            padx=20,
            pady=14
        )

        self.add_nav(
            "⚙️",
            "الإعدادات",
            self.show_settings
        )

        self.add_nav(
            "ℹ️",
            "حول النظام",
            self.show_about
        )

        # Footer
        tk.Label(
            self.sidebar,
            text="Python • Tkinter\nArtificial Intelligence",
            bg=self.theme["sidebar"],
            fg=self.theme["muted"],
            font=self.small_font,
            justify="center"
        ).pack(
            side="bottom",
            pady=18
        )

        # =================================================
        # RIGHT MAIN
        # =================================================

        self.right = tk.Frame(
            self.main,
            bg=self.theme["bg"]
        )

        self.right.pack(
            side="right",
            fill="both",
            expand=True
        )

        # TOPBAR
        self.topbar = tk.Frame(
            self.right,
            bg=self.theme["topbar"],
            height=self.scaled(70)
        )

        self.topbar.pack(
            fill="x"
        )

        self.topbar.pack_propagate(False)

        self.page_title = tk.Label(
            self.topbar,
            text="لوحة التحكم",
            bg=self.theme["topbar"],
            fg=self.theme["text"],
            font=self.title_font
        )

        self.page_title.pack(
            side="left",
            padx=25
        )

        # Zoom
        self.zoom_label = tk.Label(
            self.topbar,
            text=f"Zoom {self.zoom}%",
            bg=self.theme["topbar"],
            fg=self.theme["muted"],
            font=self.small_font
        )

        self.zoom_label.pack(
            side="right",
            padx=8
        )

        self.create_icon_button(
            self.topbar,
            "➕",
            self.zoom_in,
            self.theme["blue"]
        ).pack(
            side="right",
            padx=3
        )

        self.create_icon_button(
            self.topbar,
            "➖",
            self.zoom_out,
            "#475569"
        ).pack(
            side="right",
            padx=3
        )

        # Status
        tk.Label(
            self.topbar,
            text="● النظام يعمل",
            bg=self.theme["green_light"],
            fg=self.theme["green"],
            font=self.small_font,
            padx=12,
            pady=6
        ).pack(
            side="right",
            padx=15
        )

        # CONTENT
        self.content = tk.Frame(
            self.right,
            bg=self.theme["bg"]
        )

        self.content.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=22
        )

    # =====================================================
    # NAV BUTTON
    # =====================================================

    def add_nav(self, icon, text, command):

        button = tk.Button(
            self.sidebar,
            text=f"{icon}   {text}",
            command=command,
            bg=self.theme["sidebar"],
            fg=self.theme["muted"],
            activebackground=self.theme["blue_light"],
            activeforeground=self.theme["blue"],
            relief="flat",
            bd=0,
            anchor="w",
            font=self.button_font,
            padx=20,
            pady=12,
            cursor="hand2"
        )

        button.pack(
            fill="x",
            padx=12,
            pady=3
        )

        self.nav_items.append(button)

        # Hover
        self.add_hover(
            button,
            self.theme["sidebar"],
            self.theme["blue_light"]
        )

    # =====================================================
    # HOVER
    # =====================================================

    def add_hover(self, widget, normal, hover):

        widget.bind(
            "<Enter>",
            lambda e: widget.configure(
                bg=hover,
                fg=self.theme["blue"]
            )
        )

        widget.bind(
            "<Leave>",
            lambda e: widget.configure(
                bg=normal,
                fg=self.theme["muted"]
            )
        )

    # =====================================================
    # BUTTON
    # =====================================================

    def create_icon_button(
        self,
        parent,
        text,
        command,
        bg
    ):

        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg="white",
            activebackground=bg,
            activeforeground="white",
            relief="flat",
            font=("Arial", self.scaled(11), "bold"),
            width=4,
            pady=5,
            cursor="hand2"
        )

        return button

    # =====================================================
    # CARD
    # =====================================================

    def card(
        self,
        parent,
        width=None,
        height=None
    ):

        frame = tk.Frame(
            parent,
            bg=self.theme["card"],
            highlightbackground=self.theme["border"],
            highlightthickness=1
        )

        if width:
            frame.configure(width=width)

        if height:
            frame.configure(height=height)

        return frame

    # =====================================================
    # CLEAR
    # =====================================================

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

    # =====================================================
    # DASHBOARD
    # =====================================================

    def show_dashboard(self):

        self.clear_content()

        self.page_title.configure(
            text="لوحة التحكم"
        )

        # Welcome Card
        welcome = tk.Frame(
            self.content,
            bg=self.theme["blue"],
            height=self.scaled(165)
        )

        welcome.pack(
            fill="x",
            pady=(0, 18)
        )

        welcome.pack_propagate(False)

        tk.Label(
            welcome,
            text="مرحبًا بك في Expert AI 👋",
            bg=self.theme["blue"],
            fg="white",
            font=("Arial", self.scaled(24), "bold")
        ).pack(
            anchor="w",
            padx=30,
            pady=(27, 5)
        )

        tk.Label(
            welcome,
            text=(
                "منصة عملية لتطبيق الأنظمة الخبيرة "
                "وقواعد المعرفة ومحركات الاستدلال."
            ),
            bg=self.theme["blue"],
            fg="#DBEAFE",
            font=self.subtitle_font
        ).pack(
            anchor="w",
            padx=30
        )

        # Stats
        stats = tk.Frame(
            self.content,
            bg=self.theme["bg"]
        )

        stats.pack(
            fill="x",
            pady=6
        )

        total_rules = sum(
            len(KNOWLEDGE_BASE[x]["rules"])
            for x in KNOWLEDGE_BASE
        )

        self.stat_card(
            stats,
            "🧠",
            "الأنظمة",
            "3",
            self.theme["blue"],
            0
        )

        self.stat_card(
            stats,
            "📚",
            "القواعد",
            str(total_rules),
            self.theme["purple"],
            1
        )

        self.stat_card(
            stats,
            "🔍",
            "التشخيصات",
            str(len(self.history)),
            self.theme["green"],
            2
        )

        self.stat_card(
            stats,
            "⚡",
            "Inference",
            "Active",
            self.theme["orange"],
            3
        )

        # Section
        tk.Label(
            self.content,
            text="الأنظمة المتاحة",
            bg=self.theme["bg"],
            fg=self.theme["text"],
            font=("Arial", self.scaled(17), "bold")
        ).pack(
            anchor="w",
            pady=(23, 12)
        )

        systems = tk.Frame(
            self.content,
            bg=self.theme["bg"]
        )

        systems.pack(
            fill="x"
        )

        self.system_card(
            systems,
            "🚗",
            "نظام السيارات",
            "تشخيص البطارية والتبريد والفرامل والوقود.",
            self.theme["blue"],
            lambda: self.select_system("car"),
            0
        )

        self.system_card(
            systems,
            "💻",
            "نظام الكمبيوتر",
            "تحليل مشاكل الطاقة والقرص والذاكرة والشبكة.",
            self.theme["purple"],
            lambda: self.select_system("computer"),
            1
        )

        self.system_card(
            systems,
            "🌐",
            "نظام الشبكات",
            "تحليل مشاكل الإنترنت والراوتر وPing.",
            self.theme["green"],
            lambda: self.select_system("network"),
            2
        )

        # Information
        info = self.card(
            self.content,
            height=self.scaled(82)
        )

        info.pack(
            fill="x",
            pady=20
        )

        tk.Label(
            info,
            text=(
                "🧠 Knowledge Base    "
                "⚙️ Inference Engine    "
                "🔗 Forward / Backward    "
                "📖 Explanation    "
                "🎯 Confidence"
            ),
            bg=self.theme["card"],
            fg=self.theme["text"],
            font=self.button_font
        ).pack(
            pady=25
        )

    # =====================================================
    # STAT CARD
    # =====================================================

    def stat_card(
        self,
        parent,
        icon,
        title,
        value,
        color,
        column
    ):

        frame = self.card(
            parent,
            height=self.scaled(105)
        )

        frame.grid(
            row=0,
            column=column,
            sticky="ew",
            padx=6
        )

        parent.grid_columnconfigure(
            column,
            weight=1
        )

        tk.Label(
            frame,
            text=icon,
            bg=color,
            fg="white",
            font=("Arial", self.scaled(18)),
            width=4,
            height=2
        ).pack(
            side="left",
            padx=12,
            pady=15
        )

        body = tk.Frame(
            frame,
            bg=self.theme["card"]
        )

        body.pack(
            side="left",
            pady=15
        )

        tk.Label(
            body,
            text=title,
            bg=self.theme["card"],
            fg=self.theme["muted"],
            font=self.small_font
        ).pack(
            anchor="w"
        )

        tk.Label(
            body,
            text=value,
            bg=self.theme["card"],
            fg=self.theme["text"],
            font=("Arial", self.scaled(20), "bold")
        ).pack(
            anchor="w"
        )

    # =====================================================
    # SYSTEM CARD
    # =====================================================

    def system_card(
        self,
        parent,
        icon,
        title,
        description,
        color,
        command,
        column
    ):

        frame = self.card(
            parent,
            height=self.scaled(230)
        )

        frame.grid(
            row=0,
            column=column,
            sticky="nsew",
            padx=7
        )

        parent.grid_columnconfigure(
            column,
            weight=1
        )

        # Icon
        tk.Label(
            frame,
            text=icon,
            bg=self.theme["blue_light"],
            fg=color,
            font=("Arial", self.scaled(34)),
            width=4
        ).pack(
            anchor="w",
            padx=18,
            pady=(18, 12)
        )

        tk.Label(
            frame,
            text=title,
            bg=self.theme["card"],
            fg=self.theme["text"],
            font=("Arial", self.scaled(14), "bold")
        ).pack(
            anchor="w",
            padx=18
        )

        tk.Label(
            frame,
            text=description,
            bg=self.theme["card"],
            fg=self.theme["muted"],
            font=self.small_font,
            wraplength=250,
            justify="left"
        ).pack(
            anchor="w",
            padx=18,
            pady=8
        )

        btn = tk.Button(
            frame,
            text="فتح النظام  →",
            command=command,
            bg=color,
            fg="white",
            activebackground=color,
            activeforeground="white",
            relief="flat",
            bd=0,
            font=self.button_font,
            padx=15,
            pady=8,
            cursor="hand2"
        )

        btn.pack(
            anchor="w",
            padx=18,
            pady=5
        )

    # =====================================================
    # SELECT SYSTEM
    # =====================================================

    def select_system(self, system):

        self.current_system = system

        self.show_diagnosis()

    # =====================================================
    # DIAGNOSIS
    # =====================================================

    def show_diagnosis(self):

        self.clear_content()

        data = KNOWLEDGE_BASE[
            self.current_system
        ]

        self.page_title.configure(
            text=f"{data['icon']}  {data['name']}"
        )

        # Header
        header = self.card(
            self.content,
            height=self.scaled(78)
        )

        header.pack(
            fill="x",
            pady=(0, 15)
        )

        tk.Label(
            header,
            text=f"{data['icon']}  {data['name']}",
            bg=self.theme["card"],
            fg=self.theme["text"],
            font=("Arial", self.scaled(17), "bold")
        ).pack(
            side="left",
            padx=20
        )

        self.selected_label = tk.Label(
            header,
            text="0 مشكلة محددة",
            bg=self.theme["blue_light"],
            fg=self.theme["blue"],
            font=self.small_font,
            padx=12,
            pady=6
        )

        self.selected_label.pack(
            side="right",
            padx=20
        )

        # Main
        main = tk.Frame(
            self.content,
            bg=self.theme["bg"]
        )

        main.pack(
            fill="both",
            expand=True
        )

        # LEFT
        left = self.card(main)

        left.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 8)
        )

        # RIGHT
        right = self.card(main)

        right.pack(
            side="right",
            fill="both",
            expand=True,
            padx=(8, 0)
        )

        # =====================
        # LEFT HEADER
        # =====================

        tk.Label(
            left,
            text="اختيار المشكلات / Facts",
            bg=self.theme["card"],
            fg=self.theme["text"],
            font=("Arial", self.scaled(16), "bold")
        ).pack(
            anchor="w",
            padx=20,
            pady=(18, 4)
        )

        tk.Label(
            left,
            text="حدد الأعراض التي تنطبق على الحالة",
            bg=self.theme["card"],
            fg=self.theme["muted"],
            font=self.small_font
        ).pack(
            anchor="w",
            padx=20
        )

        # Buttons
        selector_buttons = tk.Frame(
            left,
            bg=self.theme["card"]
        )

        selector_buttons.pack(
            fill="x",
            padx=20,
            pady=12
        )

        self.make_small_button(
            selector_buttons,
            "تحديد الكل",
            self.select_all,
            self.theme["blue"]
        ).pack(
            side="left",
            padx=3
        )

        self.make_small_button(
            selector_buttons,
            "إلغاء الكل",
            self.deselect_all,
            "#64748B"
        ).pack(
            side="left",
            padx=3
        )

        # Facts area
        facts_holder = tk.Frame(
            left,
            bg=self.theme["card"]
        )

        facts_holder.pack(
            fill="both",
            expand=True,
            padx=18
        )

        self.fact_vars = {}

        facts = data["facts"]

        for i, (key, label) in enumerate(facts):

            var = tk.BooleanVar()

            self.fact_vars[key] = var

            frame = tk.Frame(
                facts_holder,
                bg=self.theme["white"],
                highlightbackground=self.theme["border"],
                highlightthickness=1
            )

            frame.grid(
                row=i // 2,
                column=i % 2,
                sticky="ew",
                padx=4,
                pady=4
            )

            facts_holder.grid_columnconfigure(
                0,
                weight=1
            )

            facts_holder.grid_columnconfigure(
                1,
                weight=1
            )

            # Checkbox - white with blue selected color
            check = tk.Checkbutton(
                frame,
                text=label,
                variable=var,
                bg=self.theme["white"],
                fg=self.theme["text"],
                activebackground=self.theme["white"],
                activeforeground=self.theme["blue"],
                selectcolor=self.theme["blue"],
                font=self.small_font,
                padx=10,
                pady=9,
                anchor="w",
                cursor="hand2",
                command=self.update_selected_count
            )

            check.pack(
                fill="x"
            )

        # Actions
        actions = tk.Frame(
            left,
            bg=self.theme["card"]
        )

        actions.pack(
            fill="x",
            padx=20,
            pady=18
        )

        self.make_action_button(
            actions,
            "🔍  تشخيص Forward",
            self.run_forward,
            self.theme["blue"]
        ).pack(
            side="left",
            padx=4
        )

        self.make_action_button(
            actions,
            "🎯  Backward",
            self.run_backward,
            self.theme["purple"]
        ).pack(
            side="left",
            padx=4
        )

        self.make_action_button(
            actions,
            "🗑  مسح",
            self.clear_diagnosis,
            self.theme["red"]
        ).pack(
            side="right",
            padx=4
        )

        # =====================
        # RIGHT
        # =====================

        tk.Label(
            right,
            text="نتيجة النظام الخبير",
            bg=self.theme["card"],
            fg=self.theme["text"],
            font=("Arial", self.scaled(16), "bold")
        ).pack(
            anchor="w",
            padx=20,
            pady=(18, 5)
        )

        self.result_area = tk.Frame(
            right,
            bg=self.theme["input"]
        )

        self.result_area.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=12
        )

        self.show_empty_result()

    # =====================================================
    # CHECK COUNT
    # =====================================================

    def update_selected_count(self):

        total = sum(
            1
            for var in self.fact_vars.values()
            if var.get()
        )

        self.selected_label.configure(
            text=f"{total} مشكلة محددة"
        )

    # =====================================================
    # SELECT ALL
    # =====================================================

    def select_all(self):

        for var in self.fact_vars.values():
            var.set(True)

        self.update_selected_count()

    # =====================================================
    # DESELECT ALL
    # =====================================================

    def deselect_all(self):

        for var in self.fact_vars.values():
            var.set(False)

        self.update_selected_count()

    # =====================================================
    # EMPTY RESULT
    # =====================================================

    def show_empty_result(self):

        for widget in self.result_area.winfo_children():
            widget.destroy()

        box = tk.Frame(
            self.result_area,
            bg=self.theme["input"]
        )

        box.pack(
            fill="both",
            expand=True
        )

        tk.Label(
            box,
            text="🧠",
            bg=self.theme["input"],
            fg=self.theme["blue"],
            font=("Arial", self.scaled(45))
        ).pack(
            pady=(60, 10)
        )

        tk.Label(
            box,
            text="النظام جاهز للتشخيص",
            bg=self.theme["input"],
            fg=self.theme["text"],
            font=("Arial", self.scaled(16), "bold")
        ).pack()

        tk.Label(
            box,
            text=(
                "حدد المشكلات من القائمة، ثم اختر\n"
                "Forward أو Backward للحصول على النتيجة."
            ),
            bg=self.theme["input"],
            fg=self.theme["muted"],
            font=self.small_font,
            justify="center"
        ).pack(
            pady=8
        )

    # =====================================================
    # GET FACTS
    # =====================================================

    def get_facts(self):

        return {
            key
            for key, var in self.fact_vars.items()
            if var.get()
        }

    # =====================================================
    # FORWARD
    # =====================================================

    def run_forward(self):

        facts = self.get_facts()

        if not facts:

            messagebox.showwarning(
                "تنبيه",
                "حدد مشكلة واحدة على الأقل."
            )

            return

        rules = KNOWLEDGE_BASE[self.current_system]["rules"]
        _inferred, applied = forward_chaining(facts, rules)

        self.display_results(
            "Forward Chaining",
            facts,
            applied
        )

    # =====================================================
    # BACKWARD
    # =====================================================

    def run_backward(self):

        facts = self.get_facts()

        if not facts:

            messagebox.showwarning(
                "تنبيه",
                "حدد مشكلة واحدة على الأقل."
            )

            return

        rules = KNOWLEDGE_BASE[self.current_system]["rules"]
        goals = [rule["result"] for rule in rules]
        results = backward_chaining(goals, facts, rules)

        self.display_results(
            "Backward Chaining",
            facts,
            results
        )

    # =====================================================
    # BACKWARD CHECK
    # =====================================================

    def backward_check(
        self,
        goal,
        facts,
        rules,
        visited
    ):

        if goal in facts:
            return True

        if goal in visited:
            return False

        visited.add(goal)

        for rule in rules:

            if rule["result"] == goal:

                return all(
                    self.backward_check(
                        condition,
                        facts,
                        rules,
                        visited.copy()
                    )
                    for condition in rule["conditions"]
                )

        return False

    # =====================================================
    # DISPLAY RESULTS
    # =====================================================

    def display_results(
        self,
        method,
        facts,
        rules
    ):

        for widget in self.result_area.winfo_children():
            widget.destroy()

        # Header
        header = tk.Frame(
            self.result_area,
            bg=self.theme["input"]
        )

        header.pack(
            fill="x",
            padx=15,
            pady=(15, 5)
        )

        tk.Label(
            header,
            text=f"⚡ {method}",
            bg=self.theme["input"],
            fg=self.theme["blue"],
            font=("Arial", self.scaled(14), "bold")
        ).pack(
            side="left"
        )

        tk.Label(
            header,
            text=f"{len(rules)} Rule",
            bg=self.theme["blue_light"],
            fg=self.theme["blue"],
            font=self.small_font,
            padx=10,
            pady=5
        ).pack(
            side="right"
        )

        if not rules:

            tk.Label(
                self.result_area,
                text="❌ لم تتحقق أي قاعدة.\n"
                     "جرّب اختيار أعراض إضافية.",
                bg=self.theme["input"],
                fg=self.theme["red"],
                font=self.button_font,
                justify="center"
            ).pack(
                pady=60
            )

            return

        # Scroll area
        canvas = tk.Canvas(
            self.result_area,
            bg=self.theme["input"],
            highlightthickness=0
        )

        scrollbar = ttk.Scrollbar(
            self.result_area,
            orient="vertical",
            command=canvas.yview
        )

        scroll_frame = tk.Frame(
            canvas,
            bg=self.theme["input"]
        )

        scroll_frame.bind(
            "<Configure>",
            lambda e:
            canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas.create_window(
            (0, 0),
            window=scroll_frame,
            anchor="nw"
        )

        canvas.configure(
            yscrollcommand=scrollbar.set
        )

        canvas.pack(
            side="left",
            fill="both",
            expand=True,
            padx=12,
            pady=8
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        max_confidence = 0

        for rule in rules:

            confidence = int(
                rule["confidence"] * 100
            )

            max_confidence = max(
                max_confidence,
                confidence
            )

            self.result_card(
                scroll_frame,
                rule,
                confidence
            )

        # Final Confidence Card
        final = tk.Frame(
            scroll_frame,
            bg=self.theme["blue"],
            padx=15,
            pady=15
        )

        final.pack(
            fill="x",
            padx=5,
            pady=12
        )

        tk.Label(
            final,
            text="🎯 أعلى درجة ثقة بالقاعدة | Top Rule Confidence",
            bg=self.theme["blue"],
            fg="white",
            font=self.button_font
        ).pack(
            anchor="w"
        )

        tk.Label(
            final,
            text=f"{max_confidence}%",
            bg=self.theme["blue"],
            fg="white",
            font=("Arial", self.scaled(25), "bold")
        ).pack(
            anchor="w",
            pady=3
        )

        tk.Label(
            final,
            text="مؤشر إرشادي لقوة القاعدة، وليس احتمالاً إحصائياً مؤكداً.\nHeuristic rule score, not a calibrated statistical probability.",
            bg=self.theme["blue"],
            fg="#E0F2FE",
            font=self.small_font,
            justify="left",
            wraplength=520
        ).pack(anchor="w", pady=(4, 0))

        # Save
        self.save_history(
            method,
            rules
        )

    # =====================================================
    # RESULT CARD
    # =====================================================

    def result_card(
        self,
        parent,
        rule,
        confidence
    ):

        card = tk.Frame(
            parent,
            bg=self.theme["card"],
            highlightbackground=self.theme["border"],
            highlightthickness=1,
            padx=15,
            pady=15
        )

        card.pack(
            fill="x",
            padx=5,
            pady=6
        )

        icon = RESULT_ICONS.get(
            rule["result"],
            "✅"
        )

        tk.Label(
            card,
            text=icon,
            bg=self.theme["blue_light"],
            fg=self.theme["blue"],
            font=("Arial", self.scaled(22)),
            width=3
        ).pack(
            side="left",
            padx=(0, 12)
        )

        body = tk.Frame(
            card,
            bg=self.theme["card"]
        )

        body.pack(
            side="left",
            fill="both",
            expand=True
        )

        tk.Label(
            body,
            text=rule["name"],
            bg=self.theme["card"],
            fg=self.theme["text"],
            font=("Arial", self.scaled(13), "bold")
        ).pack(
            anchor="w"
        )

        tk.Label(
            body,
            text=f"Rule: {rule['id']}",
            bg=self.theme["card"],
            fg=self.theme["muted"],
            font=self.small_font
        ).pack(
            anchor="w",
            pady=2
        )

        tk.Label(
            body,
            text=rule["explanation"],
            bg=self.theme["card"],
            fg=self.theme["muted"],
            font=self.small_font,
            wraplength=450,
            justify="left"
        ).pack(
            anchor="w",
            pady=3
        )

        english_name = ENGLISH_RESULTS.get(rule["result"], rule["result"].replace("_", " ").title())
        solution_ar, solution_en = SOLUTION_GUIDE.get(
            rule["result"],
            ("اجمع معلومات إضافية أو استشر مختصاً قبل اتخاذ إجراء.", "Gather more information or consult a specialist before taking action.")
        )

        tk.Label(
            body,
            text=f"EN: {english_name}",
            bg=self.theme["card"],
            fg=self.theme["blue"],
            font=self.small_font,
            wraplength=450,
            justify="left"
        ).pack(anchor="w", pady=(3, 1))

        tk.Label(
            body,
            text=f"الحل المقترح | Suggested action: {solution_ar}\n{solution_en}",
            bg=self.theme["green_light"],
            fg=self.theme["text"],
            font=self.small_font,
            wraplength=450,
            justify="left",
            padx=8,
            pady=7
        ).pack(anchor="w", fill="x", pady=(5, 2))

        # Confidence
        confidence_box = tk.Frame(
            card,
            bg=self.theme["card"]
        )

        confidence_box.pack(
            side="right",
            padx=10
        )

        tk.Label(
            confidence_box,
            text=f"{confidence}%",
            bg=self.theme["green_light"],
            fg=self.theme["green"],
            font=("Arial", self.scaled(12), "bold"),
            padx=10,
            pady=5
        ).pack()

    # =====================================================
    # SMALL BUTTON
    # =====================================================

    def make_small_button(
        self,
        parent,
        text,
        command,
        color
    ):

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg="white",
            activebackground=color,
            activeforeground="white",
            relief="flat",
            bd=0,
            font=self.small_font,
            padx=12,
            pady=6,
            cursor="hand2"
        )

    # =====================================================
    # ACTION BUTTON
    # =====================================================

    def make_action_button(
        self,
        parent,
        text,
        command,
        color
    ):

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg="white",
            activebackground=color,
            activeforeground="white",
            relief="flat",
            bd=0,
            font=self.button_font,
            padx=15,
            pady=9,
            cursor="hand2"
        )

    # =====================================================
    # RESET
    # =====================================================

    def clear_diagnosis(self):

        for var in self.fact_vars.values():
            var.set(False)

        self.update_selected_count()

        self.show_empty_result()

    # =====================================================
    # HISTORY LOAD
    # =====================================================

    def load_history(self):

        if not os.path.exists(HISTORY_FILE):
            return []

        try:

            with open(
                HISTORY_FILE,
                "r",
                encoding="utf-8"
            ) as file:

                return json.load(file)

        except (OSError, json.JSONDecodeError):

            return []

    # =====================================================
    # HISTORY SAVE
    # =====================================================

    def save_history(
        self,
        method,
        rules
    ):

        if not rules:
            return

        record = {
            "date":
                datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),

            "system":
                KNOWLEDGE_BASE[
                    self.current_system
                ]["name"],

            "method":
                method,

            "results":
                [
                    RESULT_NAMES.get(
                        rule["result"],
                        rule["result"]
                    )
                    for rule in rules
                ]
        }

        self.history.append(record)

        try:

            with open(
                HISTORY_FILE,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    self.history,
                    file,
                    ensure_ascii=False,
                    indent=4
                )

        except OSError as error:

            print(
                "History Error:",
                error
            )

    # =====================================================
    # HISTORY PAGE
    # =====================================================

    def show_history(self):

        self.clear_content()

        self.page_title.configure(
            text="📋 سجل التشخيص"
        )

        tk.Label(
            self.content,
            text="سجل عمليات التشخيص",
            bg=self.theme["bg"],
            fg=self.theme["text"],
            font=self.title_font
        ).pack(
            anchor="w",
            pady=(0, 15)
        )

        card = self.card(
            self.content
        )

        card.pack(
            fill="both",
            expand=True
        )

        columns = (
            "date",
            "system",
            "method",
            "result"
        )

        tree = ttk.Treeview(
            card,
            columns=columns,
            show="headings"
        )

        tree.heading(
            "date",
            text="التاريخ"
        )

        tree.heading(
            "system",
            text="النظام"
        )

        tree.heading(
            "method",
            text="الاستدلال"
        )

        tree.heading(
            "result",
            text="النتيجة"
        )

        tree.column(
            "date",
            width=160
        )

        tree.column(
            "system",
            width=190
        )

        tree.column(
            "method",
            width=170
        )

        tree.column(
            "result",
            width=420
        )

        tree.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        for record in reversed(
            self.history
        ):

            tree.insert(
                "",
                "end",
                values=(
                    record.get(
                        "date",
                        ""
                    ),

                    record.get(
                        "system",
                        ""
                    ),

                    record.get(
                        "method",
                        ""
                    ),

                    ", ".join(
                        record.get(
                            "results",
                            []
                        )
                    )
                )
            )

        self.make_action_button(
            self.content,
            "🗑 حذف جميع السجلات",
            self.clear_history,
            self.theme["red"]
        ).pack(
            anchor="e",
            pady=10
        )

    # =====================================================
    # DELETE HISTORY
    # =====================================================

    def clear_history(self):

        if not messagebox.askyesno(
            "تأكيد",
            "هل تريد حذف جميع السجلات؟"
        ):
            return

        self.history = []

        if os.path.exists(
            HISTORY_FILE
        ):

            try:
                os.remove(
                    HISTORY_FILE
                )
            except OSError:
                pass

        self.show_history()

    # =====================================================
    # SETTINGS
    # =====================================================

    def show_settings(self):

        self.clear_content()

        self.page_title.configure(
            text="⚙️ الإعدادات"
        )

        tk.Label(
            self.content,
            text="إعدادات النظام",
            bg=self.theme["bg"],
            fg=self.theme["text"],
            font=self.title_font
        ).pack(
            anchor="w",
            pady=(0, 15)
        )

        card = self.card(
            self.content
        )

        card.pack(
            fill="x"
        )

        # Zoom
        row1 = tk.Frame(
            card,
            bg=self.theme["card"],
            height=80
        )

        row1.pack(
            fill="x",
            padx=20,
            pady=8
        )

        tk.Label(
            row1,
            text="🔍",
            bg=self.theme["blue_light"],
            fg=self.theme["blue"],
            font=("Arial", self.scaled(19)),
            width=3
        ).pack(
            side="left",
            padx=8
        )

        tk.Label(
            row1,
            text="حجم الواجهة",
            bg=self.theme["card"],
            fg=self.theme["text"],
            font=self.button_font
        ).pack(
            side="left"
        )

        self.settings_zoom_label = tk.Label(
            row1,
            text=f"{self.zoom}%",
            bg=self.theme["card"],
            fg=self.theme["blue"],
            font=self.button_font
        )

        self.settings_zoom_label.pack(
            side="right"
        )

        self.make_action_button(
            row1,
            "➕ تكبير",
            self.zoom_in,
            self.theme["blue"]
        ).pack(
            side="right",
            padx=5
        )

        self.make_action_button(
            row1,
            "➖ تصغير",
            self.zoom_out,
            "#475569"
        ).pack(
            side="right",
            padx=5
        )

        # Theme
        row2 = tk.Frame(
            card,
            bg=self.theme["card"],
            height=80
        )

        row2.pack(
            fill="x",
            padx=20,
            pady=8
        )

        tk.Label(
            row2,
            text="🎨",
            bg=self.theme["purple_light"],
            fg=self.theme["purple"],
            font=("Arial", self.scaled(19)),
            width=3
        ).pack(
            side="left",
            padx=8
        )

        tk.Label(
            row2,
            text="مظهر النظام",
            bg=self.theme["card"],
            fg=self.theme["text"],
            font=self.button_font
        ).pack(
            side="left"
        )

        self.make_action_button(
            row2,
            "☀️ فاتح",
            self.set_light_mode,
            self.theme["blue"]
        ).pack(
            side="right",
            padx=4
        )

        self.make_action_button(
            row2,
            "🌙 ليلي",
            self.set_dark_mode,
            self.theme["purple"]
        ).pack(
            side="right",
            padx=4
        )

    # =====================================================
    # THEME
    # =====================================================

    def set_light_mode(self):

        self.dark_mode = False

        self.theme = LIGHT

        self.rebuild()

    def set_dark_mode(self):

        self.dark_mode = True

        self.theme = DARK

        self.rebuild()

    # =====================================================
    # REBUILD
    # =====================================================

    def rebuild(self):

        self.main.destroy()

        self.create_styles()
        self.create_main_window()

        self.show_dashboard()

    # =====================================================
    # ZOOM
    # =====================================================

    def zoom_in(self):

        if self.zoom < ZOOM_LEVELS[-1]:

            index = ZOOM_LEVELS.index(
                self.zoom
            )

            self.zoom = ZOOM_LEVELS[
                index + 1
            ]

            self.rebuild()

    def zoom_out(self):

        if self.zoom > ZOOM_LEVELS[0]:

            index = ZOOM_LEVELS.index(
                self.zoom
            )

            self.zoom = ZOOM_LEVELS[
                index - 1
            ]

            self.rebuild()

    # =====================================================
    # ABOUT
    # =====================================================

    def show_about(self):

        self.clear_content()

        self.page_title.configure(
            text="ℹ️ حول النظام"
        )

        card = self.card(
            self.content
        )

        card.pack(
            fill="both",
            expand=True
        )

        tk.Label(
            card,
            text="🤖",
            bg=self.theme["card"],
            fg=self.theme["blue"],
            font=("Arial", self.scaled(60))
        ).pack(
            pady=(45, 10)
        )

        tk.Label(
            card,
            text="SMART EXPERT",
            bg=self.theme["card"],
            fg=self.theme["text"],
            font=("Arial", self.scaled(25), "bold")
        ).pack()

        tk.Label(
            card,
            text="Intelligent Diagnosis & Decision Support | نظام التشخيص ودعم القرار الذكي",
            bg=self.theme["card"],
            fg=self.theme["muted"],
            font=self.subtitle_font
        ).pack(
            pady=8
        )

        features = (
            "Knowledge Base\n"
            "Facts + Rules\n"
            "Inference Engine\n"
            "Forward Chaining\n"
            "Backward Chaining\n"
            "Explanation Facility\n"
            "Confidence & Explanation | الثقة والتفسير\n"
            "Bilingual Knowledge Base | قاعدة معرفة ثنائية اللغة\n"
            "Solutions & Recommendations | الحلول والتوصيات\n"
            "History | سجل التشخيصات"
        )

        tk.Label(
            card,
            text=features,
            bg=self.theme["card"],
            fg=self.theme["text"],
            font=self.normal_font,
            justify="center"
        ).pack(
            pady=25
        )


# =========================================================
# RUN
# =========================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = ExpertSystemApp(root)

    root.mainloop()