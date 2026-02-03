import telebot
from telebot import types
import random
import time
from datetime import datetime
from flask import Flask
from threading import Thread

# ==========================================
# ⚙️ إعدادات البوت (عدل البيانات دي)
# ==========================================
TOKEN = '8397197290:AAGlrGfFm9ZY5Mylc0DpSQgjMLmpPcb8inI'   # 👈 حط التوكن هنا
OWNER_ID = 7225672213            # 👈 حط الـ ID بتاعك هنا

bot = telebot.TeleBot(TOKEN)

# ==========================================
# 🌐 سيرفر وهمي (عشان Render يفضل شغال)
# ==========================================
app = Flask('')

@app.route('/')
def home():
    return "<b>🤖 Bot is running successfully!</b>"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# ==========================================
# 🗄️ قاعدة البيانات (الذاكرة)
# ==========================================
data = {
    "admins": [],         
    "users": set(),       
    "channels": [],       # قنوات الاشتراك
    "last_card_request": {}, 
    
    "cards": {
        "vodafone": [],
        "orange": [],
        "we": [],
        "etisalat": []
    },

    "hikam": [
        "🕌 قال رسول الله ﷺ: «من صام رمضان إيماناً واحتساباً غُفر له ما تقدم من ذنبه».",
        "🕌 قال رسول الله ﷺ: «تسحَّروا فإن في السحور بركة».",
        "🕌 قال رسول الله ﷺ: «الصيام والقرآن يشفعان للعبد يوم القيامة».",
        "🕌 قال رسول الله ﷺ: «عمرة في رمضان تعدل حجة».",
        "🕌 قال رسول الله ﷺ: «لخلوف فم الصائم أطيب عند الله من ريح المسك».",
        "🕌 قال رسول الله ﷺ: «ثلاثة لا تُرد دعوتهم: الصائم حتى يفطر، والإمام العادل، ودعوة المظلوم».",
        "🌙 رمضان فرصة لتربية النفس على الصبر، فابدأ بترك عادة سيئة.",
        "💡 لا تجعل يوم صومك ويوم فطرك سواء.",
        "✨ ربّ ركعة في ظلام الليل أحيت قلباً قد مات.",
        "🤲 اللهم إنك عفو تحب العفو فاعف عنا.",
        "📖 القرآن هو ربيع القلوب في رمضان، لا تهجره.",
        "🤐 الصيام ليس عن الطعام والشراب فقط، بل عن الغيبة والنميمة.",
        "❤️ جبر الخواطر في رمضان عبادة عظيمة، تصدق ولو بابتسامة.",
        "🕰️ الوقت أغلى ما تملك في رمضان، لا تضيعه في المسلسلات.",
        "🚶 صلة الرحم تزيد في العمر وتبارك في الرزق، ابدأ بأهلك.",
        "🌟 ليلة القدر خير من ألف شهر، تحرّها في العشر الأواخر.",
        "🍗 لا تسرف في الطعام، وتذكر أن هناك من لا يجد لقمة الإفطار.",
        "💧 قطرة ماء تروي ظمأ الصائم، وكلمة طيبة تروي ظمأ القلوب.",
        "🧠 درب عقلك على ذكر الله كما تدرب معدتك على الجوع.",
        "🚪 أبواب السماء مفتوحة، فأكثروا من الدعاء.",
        "🥀 المعاصي تنقص من أجر الصيام، فاحذر أن يكون حظك من صيامك الجوع والعطش.",
        "💪 الانتصار الحقيقي هو الانتصار على النفس والهوى.",
        "🌙 مرحباً بمطهر الذنوب، مرحباً بشهر التوبة.",
        "🤝 سامح من أساء إليك، فالمسامح كريم والله أكرم.",
        "📿 السبحة رفيقة الصائم، اجعل لسانك رطباً بذكر الله.",
        "🍞 إفطار صائم لك مثل أجره، فلا تفوت هذه الفرصة.",
        "🕋 العيد مكافأة لمن اجتهد في الطاعة، لا لمن لبس الجديد.",
        "🔚 العبرة بالخواتيم، فاجتهد حتى آخر لحظة في رمضان."
    ]
}

# 🖼️ روابط الصور
IMAGES = {
    "welcome": "https://i.pinimg.com/564x/87/09/39/870939527027376c968af5526df6daed.jpg", 
    "wait": "https://media.tenor.com/images/30c776077553f1737f59d99727409c9f/tenor.gif",
    "ramadan_logo": "https://cdn-icons-png.flaticon.com/512/4258/4258169.png"
}

# 📞 أكواد الاتصال السريع
USSD_CODES = {
    "vodafone": "*858*",
    "orange": "*102*",
    "etisalat": "*556*", 
    "we": "*555*"
}

# ==========================================
# 🛠️ دوال مساعدة
# ==========================================
def get_missing_channels(user_id):
    missing = []
    for channel in data["channels"]:
        try:
            member = bot.get_chat_member(channel, user_id)
            if member.status not in ['creator', 'administrator', 'member']:
                missing.append(channel)
        except: continue
    return missing

def get_countdown():
    target_date = datetime(2026, 2, 17) 
    now = datetime.now()
    remaining = target_date - now
    if remaining.days > 0:
        return f"⏳ فاضل على رمضان: {remaining.days} يوم و {remaining.seconds//3600} ساعة! 🏮"
    elif remaining.days > -30:
        return "🌙 رمضان كريم!"
    else:
        return "🎉 كل سنة وانت طيب!"

# ==========================================
# 🎮 القوائم (Keyboards)
# ==========================================
def user_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn1 = types.InlineKeyboardButton("🎁 اشحن كارتك", callback_data="choose_network")
    btn2 = types.InlineKeyboardButton("📜 حكمة أو حديث", callback_data="get_hikma")
    btn3 = types.InlineKeyboardButton("⏳ فاضل قد إيه؟", callback_data="countdown")
    btn4 = types.InlineKeyboardButton("📩 تواصل معنا", callback_data="contact")
    markup.add(btn1) 
    markup.add(btn2, btn3)
    markup.add(btn4)
    return markup

def network_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    v = "✅" if data["cards"]["vodafone"] else "❌"
    o = "✅" if data["cards"]["orange"] else "❌"
    w = "✅" if data["cards"]["we"] else "❌"
    e = "✅" if data["cards"]["etisalat"] else "❌"

    markup.add(
        types.InlineKeyboardButton(f"فودافون {v}", callback_data="get:vodafone"),
        types.InlineKeyboardButton(f"أورانج {o}", callback_data="get:orange"),
        types.InlineKeyboardButton(f"وي (WE) {w}", callback_data="get:we"),
        types.InlineKeyboardButton(f"اتصالات {e}", callback_data="get:etisalat")
    )
    markup.add(types.InlineKeyboardButton("🔙 رجوع", callback_data="back_home"))
    return markup

def owner_panel():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(types.InlineKeyboardButton("➕ إضافة كروت", callback_data="admin_add_cards"),
               types.InlineKeyboardButton("📊 المخزن", callback_data="stats"))
    markup.add(types.InlineKeyboardButton("📺 إضافة قناة", callback_data="add_channel"),
               types.InlineKeyboardButton("🗑️ حذف قناة", callback_data="del_channel_menu"))
    markup.add(types.InlineKeyboardButton("➕ تعيين أدمن", callback_data="add_admin"),
               types.InlineKeyboardButton("📢 إذاعة", callback_data="broadcast"))
    markup.add(types.InlineKeyboardButton("❌ إغلاق", callback_data="close_panel"))
    return markup

# ==========================================
# 🚀 Handlers
# ==========================================
@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_id = message.from_user.id
    name = message.from_user.first_name
    data["users"].add(user_id)

    missing = get_missing_channels(user_id)
    if missing:
        markup = types.InlineKeyboardMarkup(row_width=1)
        for ch in missing:
            markup.add(types.InlineKeyboardButton(f"اشترك هنا 📢 {ch}", url=f"https://t.me/{ch.replace('@', '')}"))
        markup.add(types.InlineKeyboardButton("✅ تم الاشتراك", callback_data="verify_sub"))
        bot.send_photo(message.chat.id, IMAGES["ramadan_logo"], caption=f"✋ أهلاً يا {name}!\nاشترك في القنوات عشان تستلم الكارت.", reply_markup=markup)
        return

    text = f"🌙 **أهلاً بك في بوت الخير** 🌙\n\nمنورنا يا {name} ❤️\nاختار هديتك من تحت:"
    bot.send_photo(message.chat.id, IMAGES["welcome"], caption=text, reply_markup=user_menu(), parse_mode="Markdown")

@bot.message_handler(commands=['admin', 'owner'])
def dashboard(message):
    if message.from_user.id == OWNER_ID:
        bot.send_message(message.chat.id, "🕴️ **لوحة المالك**", reply_markup=owner_panel())
    elif message.from_user.id in data["admins"]:
        bot.send_message(message.chat.id, "👮 **لوحة الأدمن**", reply_markup=owner_panel()) # (ممكن تعمل لوحة منفصلة للأدمن)

# ==========================================
# 🔘 Callbacks
# ==========================================
@bot.callback_query_handler(func=lambda call: True)
def callback_manager(call):
    user_id = call.from_user.id
    
    if call.data == "verify_sub":
        if not get_missing_channels(user_id):
            bot.delete_message(call.message.chat.id, call.message.message_id)
            send_welcome(call.message)
        else:
            bot.answer_callback_query(call.id, "❌ لسة مشتركش!", show_alert=True)

    elif call.data == "back_home":
        bot.edit_message_caption("القائمة الرئيسية:", call.message.chat.id, call.message.message_id, reply_markup=user_menu())

    elif call.data == "choose_network":
        bot.edit_message_caption("📱 **اختار شبكتك:**", call.message.chat.id, call.message.message_id, reply_markup=network_menu())

    elif call.data.startswith("get:"):
        network = call.data.split(":")[1]
        is_admin = (user_id == OWNER_ID) or (user_id in data["admins"])
        last = data["last_card_request"].get(user_id, 0)
        
        if not is_admin and (time.time() - last < 86400):
            rem = 86400 - (time.time() - last)
            h, m = int(rem//3600), int((rem%3600)//60)
            bot.send_animation(call.message.chat.id, IMAGES["wait"], caption=f"⛔ **فاضل ليك {h} ساعة و {m} دقيقة**")
            bot.answer_callback_query(call.id, "ميعادك لسة مجاش", show_alert=False)
            return

        if len(data["cards"][network]) > 0:
            code = data["cards"][network].pop(0) 
            data["last_card_request"][user_id] = time.time()
            
            # Deep Link Logic
            prefix = USSD_CODES.get(network, "")
            tel_link = f"tel:{prefix}{code}%23"
            
            markup = types.InlineKeyboardMarkup()
            markup.add(types.InlineKeyboardButton(f"📞 اشحن {network} فوراً", url=tel_link))
            
            msg = f"🎉 **مبروك الكارت!**\n📱 الشبكة: {network}\n🔢 الكود: `{code}`"
            bot.send_message(call.message.chat.id, msg, reply_markup=markup, parse_mode="Markdown")
            bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=network_menu())
        else:
            bot.answer_callback_query(call.id, f"❌ كروت {network} خلصت!", show_alert=True)

    elif call.data == "get_hikma":
        bot.send_message(call.message.chat.id, f"💡 {random.choice(data['hikam'])}")

    elif call.data == "countdown":
        bot.answer_callback_query(call.id, get_countdown(), show_alert=True)

    # --- Admin Actions ---
    elif call.data == "admin_add_cards":
        if user_id == OWNER_ID or user_id in data["admins"]:
            markup = types.InlineKeyboardMarkup()
            for net in ["vodafone", "orange", "we", "etisalat"]:
                markup.add(types.InlineKeyboardButton(net, callback_data=f"add:{net}"))
            bot.send_message(call.message.chat.id, "اختار الشبكة:", reply_markup=markup)

    elif call.data.startswith("add:"):
        net = call.data.split(":")[1]
        msg = bot.send_message(call.message.chat.id, f"📝 ابعت أكواد {net} مفصولة بفاصلة (,):")
        bot.register_next_step_handler(msg, lambda m: data["cards"][net].extend([c.strip() for c in m.text.split(",") if c.strip()]) or bot.reply_to(m, "تم!"))

    elif call.data == "stats":
        if user_id == OWNER_ID:
            msg = f"👥 يوزرز: {len(data['users'])}\n"
            for k, v in data["cards"].items(): msg += f"- {k}: {len(v)}\n"
            bot.send_message(call.message.chat.id, msg)

    elif call.data == "broadcast" and user_id == OWNER_ID:
        msg = bot.send_message(call.message.chat.id, "📢 ابعت رسالة الإذاعة:")
        bot.register_next_step_handler(msg, process_broadcast)
        
    elif call.data == "add_channel" and user_id == OWNER_ID:
        msg = bot.send_message(call.message.chat.id, "📝 هات يوزر القناة (@Channel):")
        bot.register_next_step_handler(msg, lambda m: data["channels"].append(m.text) or bot.reply_to(m, "تم"))

    elif call.data == "del_channel_menu" and user_id == OWNER_ID:
        markup = types.InlineKeyboardMarkup()
        for ch in data["channels"]: markup.add(types.InlineKeyboardButton(f"حذف {ch}", callback_data=f"d:{ch}"))
        bot.send_message(call.message.chat.id, "احذف:", reply_markup=markup)

    elif call.data.startswith("d:"):
        ch = call.data.split(":")[1]
        if ch in data["channels"]: data["channels"].remove(ch)
        bot.answer_callback_query(call.id, "تم الحذف")

    elif call.data == "close_panel":
        bot.delete_message(call.message.chat.id, call.message.message_id)

    elif call.data == "add_admin" and user_id == OWNER_ID:
        msg = bot.send_message(call.message.chat.id, "📝 ابعت ID الأدمن:")
        bot.register_next_step_handler(msg, lambda m: data["admins"].append(int(m.text)) or bot.reply_to(m, "تم"))

def process_broadcast(message):
    for u in data["users"]:
        try: bot.copy_message(u, message.chat.id, message.message_id); time.sleep(0.05)
        except: pass
    bot.reply_to(message, "✅ تمت الإذاعة.")

# ==========================================
# 🔥 التشغيل
# ==========================================
keep_alive() # تشغيل سيرفر Flask
print("🤖 Bot started...")
bot.infinity_polling()
