import os
from dotenv import load_dotenv
load_dotenv()

import logging
import random

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputMediaPhoto
)

from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes
)

# ---------------- LOGGING ----------------

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

logger = logging.getLogger(__name__)

# ---------------- TOKEN ----------------

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN not found in .env")

# ---------------- AI MESSAGES ----------------

friendly_messages = {
    "luxor": [
        "✨ A very cozy and modern apartment in the city center.",
        "🏡 Perfect for a comfortable and stress-free lifestyle.",
        "💙 Great option if you want convenience and modern living."
    ],

    "miracle": [
        "🌿 Peaceful atmosphere with a balanced lifestyle.",
        "🏡 Excellent for families and calm living.",
        "✨ Green surroundings make this place very relaxing."
    ],

    "victory": [
        "🏛 Unique apartment with historic charm.",
        "✨ Full of personality and strong future potential.",
        "💡 Great opportunity for creative renovation ideas."
    ]
}
guide_messages = {
    "luxor": [
        "📊 Excellent downtown location with stable property value.",
        "📍 Strong infrastructure and transport accessibility.",
        "💰 Good option for buyers seeking convenience."
    ],

    "miracle": [
        "📊 Family-oriented neighborhood with green zones.",
        "📍 Parking and recent renovation increase livability.",
        "💰 Strong balance between comfort and price."
    ],

    "victory": [
        "📊 Strong investment potential after renovation.",
        "📍 Historic district increases long-term value.",
        "💰 Attractive option for long-term investors."
    ]
}
expert_messages = {
    "luxor": [
        "🧠 Low-risk premium real estate asset.",
        "📊 Strong liquidity in central business district.",
        "🏗 Stable long-term appreciation potential."
    ],

    "miracle": [
        "🧠 Balanced growth profile with medium risk.",
        "📊 Green-zone demand improves market stability.",
        "🏗 Suitable for lifestyle-focused portfolios."
    ],

    "victory": [
        "🧠 High-risk, high-reward investment opportunity.",
        "📊 Renovation arbitrage potential is significant.",
        "🏗 Scarcity in historic areas supports future growth."
    ]
}

# ---------------- APARTMENTS ----------------

apartments = {
    "luxor": {
        "title": "Luxor Apartment",
        "location": "Downtown Austin",
        "price": "$300,000", "size": "82 m²",

        "description": (
            "Modern apartment in the business center with modern interior design.\n" 
            "Move-in ready, no renovation required.\n\n" 
            "✅ Free high-speed Wi-Fi included\n" 
            "✅ Metro and transport nearby" ),

        "photos": [
            "photos/Luxor/Luxor_01.jpeg",
            "photos/Luxor/Luxor_02.jpeg",
            "photos/Luxor/Luxor_03.jpeg"
        ]
    },

    "miracle": {
        "title": "Miracle Garden Apartment",
        "location": "Downtown Austin",
        "price": "$295,000",
        "size": "85 m²",

        "description": (
            "Apartment near central park in a quiet and green neighborhood.\n" 
            "School nearby. Renovation completed one year ago.\n\n" 
            "✅ Free resident parking\n" 
            "✅ Modern and practical layout"
        ),

        "photos": [
            "photos/Miracle Garden/Miracle Garden_01.jpeg",
            "photos/Miracle Garden/Miracle Garden_02.jpeg",
            "photos/Miracle Garden/Miracle Garden_03.jpeg"
        ]
    },

    "victory": {
        "title": "Victory Mansion",
        "location": "Downtown Austin",
        "price": "$282,000", "size": "80 m²",

        "description": (
            "Historic city center apartment close to attractions.\n" 
            "Requires renovation but has strong potential.\n\n" 
            "✅ Free daily bread and milk delivery\n" 
            "✅ Nearby bakery and farmers market" ),

        "photos": [
            "photos/Victory Mansion/Victory Mansion_01.jpeg",
            "photos/Victory Mansion/Victory Mansion_02.jpeg",
            "photos/Victory Mansion/Victory Mansion_03.jpeg"
        ]
    }
}

# ---------------- HELPERS ----------------

def get_user_data(context):
    if context.user_data is None:
        context.user_data = {}
    return context.user_data

# ---------------- START ----------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_data = get_user_data(context)
    user_data.clear()

    keyboard = [
        [InlineKeyboardButton("🤖 Friendly Assistant", callback_data="assistant_friendly")],
        [InlineKeyboardButton("📊 Guide Assistant", callback_data="assistant_guide")],
        [InlineKeyboardButton("🧠 Expert Assistant", callback_data="assistant_expert")]
    ]

    await update.message.reply_text(
        "🏡 AI Housing Assistant\n\n"
        
        "I’ll help you find the right apartment in Austin step by step.",

        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ---------------- SEND APARTMENT ----------------

async def send_apartment(update: Update, context: ContextTypes.DEFAULT_TYPE, key: str):

    apartment = apartments[key]
    query = update.callback_query
    chat_id = query.message.chat.id if query else update.effective_chat.id

    # --- PHOTOS ---
    media = []
    files = []

    try:
        for p in apartment["photos"]:
            f = open(p, "rb")
            files.append(f)
            media.append(InputMediaPhoto(f))

        await context.bot.send_media_group(chat_id=chat_id, media=media)

    finally:
        for f in files:
            f.close()

    # --- AI MESSAGE ---
    user_data = get_user_data(context)
    mode = user_data.get("assistant_type", "friendly")

    if mode == "friendly":
        msg = random.choice(friendly_messages[key])
    elif mode == "guide":
        msg = random.choice(guide_messages[key])
    else:
        msg = random.choice(expert_messages[key])

    text = (
        f"🏢 {apartment['title']}\n"
        f"📍 {apartment['location']}\n"
        f"💰 {apartment['price']}\n"
        f"📐 {apartment['size']}\n\n"
        f"{apartment['description']}\n\n"
        f"💡 AI Insight:\n{msg}"
    )

    await context.bot.send_message(chat_id=chat_id, text=text)

# ---------------- CALLBACKS ----------------

async def handle_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query
    await query.answer()

    data = query.data
    user_data = get_user_data(context)

    # -------- ASSISTANT --------
    if data.startswith("assistant_"):

        user_data["assistant_type"] = data.split("_")[1]

        keyboard = [[InlineKeyboardButton(

            "🏙 Austin", callback_data="city_austin")]]

        await query.message.edit_text(

            "🏙 Step 1: Choose city",

            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    # -------- CITY --------
    elif data.startswith("city_"):

        keyboard = [[InlineKeyboardButton(

            "📍 Downtown", callback_data="area_downtown")]]

        await query.message.edit_text(

            "📍 Step 2: Choose area",

            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    # -------- AREA --------
    elif data.startswith("area_"):

        keyboard = [[InlineKeyboardButton(

            "🏦 Mortgage", callback_data="payment_mortgage")]]

        await query.message.edit_text(

            "💳 Step 3: Payment method",

            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    # -------- PAYMENT --------
    elif data.startswith("payment_"):

        await query.message.edit_text(

            "🏙 I found 3 apartments in Downtown Austin\n"
            "💰 Price range: $282k – $300k"
        )

        await send_apartment(update, context, "luxor")
        await send_apartment(update, context, "miracle")
        await send_apartment(update, context, "victory")

        keyboard = [
            [InlineKeyboardButton(
                "🏢 Luxor Apartment", callback_data="choose_luxor")],
            [InlineKeyboardButton(
                "🌿 Miracle Garden", callback_data="choose_miracle")],
            [InlineKeyboardButton(
                "🏛 Victory Mansion", callback_data="choose_victory")],
            [InlineKeyboardButton(
                "🤔 Help me choose", callback_data="help_choose")]
        ]

        await context.bot.send_message(
            chat_id=query.message.chat.id,
            text=
            "🏡 Which apartment would you like?",

            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    # -------- CHOOSE APARTMENT --------
    elif data == "choose_luxor":

        await query.message.reply_text(

            "✨ I’d say Luxor is a really great choice if you want a modern,"
            " comfortable place to live — it feels very easy and practical.\n\n"

            "It’s located in the business center, which makes everyday life much simpler, "
            "and free high-speed Wi-Fi is already included."
        )

        keyboard = [
            [InlineKeyboardButton(
                "🌿 View Miracle Garden",
                callback_data="choose_miracle"
            )],

            [InlineKeyboardButton(
                "🏛 View Victory Mansion",
                callback_data="choose_victory"
            )],

            [InlineKeyboardButton(
                "🔁 Show All Apartments Again",
                callback_data="repeat"
            )],

            [InlineKeyboardButton(
                "🏁 Finish",
                callback_data="finish"
            )]
        ]

        await query.message.reply_text(

            "👉 What would you like to explore next?",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data == "choose_miracle":

        await query.message.reply_text(

            "🌿 Miracle Garden is a wonderful option if you prefer a calm and peaceful lifestyle — "
            "the whole area feels very relaxed and comfortable for everyday living.\n\n"

            "There’s a nearby school, beautiful green surroundings, "
            "and free resident parking, which is a really valuable advantage in city life."
        )

        keyboard = [

            [InlineKeyboardButton(
                "🏢 View Luxor Apartment",
                callback_data="choose_luxor"
            )],

            [InlineKeyboardButton(
                "🏛 View Victory Mansion",
                callback_data="choose_victory"
            )],

            [InlineKeyboardButton(
                "🔁 Show All Apartments Again",
                callback_data="repeat"
            )],

            [InlineKeyboardButton(
                "🏁 Finish",
                callback_data="finish"
            )]
        ]

        await query.message.reply_text(

            "👉 What would you like to explore next?",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )


    elif data == "choose_victory":

        await query.message.reply_text(

            "🏛 Victory Mansion is a great option "
            "if you're thinking about long-term value and investment potential.\n\n"

            "It has a strong character, a friendly and stable community of neighbors, "
            "and a warm atmosphere that makes the building feel very welcoming.\n\n"

            "One of the unique highlights here is a daily free delivery of bread and milk, "
            "which adds a really cozy and special touch to everyday living."
        )

        keyboard = [

            [InlineKeyboardButton(
                "🏢 View Luxor Apartment",
                callback_data="choose_luxor"
            )],

            [InlineKeyboardButton(
                "🌿 View Miracle Garden",
                callback_data="choose_miracle"
            )],

            [InlineKeyboardButton(
                "🔁 Show All Apartments Again",
                callback_data="repeat"
            )],

            [InlineKeyboardButton(
                "🏁 Finish",
                callback_data="finish"
            )]
        ]

        await query.message.reply_text(

            "👉 What would you like to explore next?",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data == "help_choose":

        await query.message.reply_text(

            "💡 Here’s a simple guide to help you decide:\n\n"

            "🏢 Luxor Apartment\n"
            "A great option if you want modern comfort and easy everyday living. "
            "Located in the business center with free Wi-Fi included, "
            "it feels practical and move-in ready.\n\n"

            "🌿 Miracle Garden Apartment\n"
            "Perfect if you prefer a calm and balanced lifestyle. "
            "The area feels peaceful and green, there’s a nearby school, "
            "and free parking makes daily city life much easier.\n\n"

            "🏛 Victory Mansion\n"
            "Best suited for long-term potential and future value. "
            "It has a unique historic atmosphere, friendly neighbors, "
            "and even free bread & milk delivery for residents."
        )

        keyboard = [

            [InlineKeyboardButton(
                "🏢 View Luxor Apartment",
                callback_data="choose_luxor"
            )],

            [InlineKeyboardButton(
                "🌿 View Miracle Garden",
                callback_data="choose_miracle"
            )],

            [InlineKeyboardButton(
                "🏛 View Victory Mansion",
                callback_data="choose_victory"
            )],

            [InlineKeyboardButton(
                "🏁 Finish",
                callback_data="finish"
            )]
        ]

        await query.message.reply_text(

            "👉 Which apartment would you like to explore next?",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )





    # -------- FINAL --------
    elif data == "repeat":
        await query.message.reply_text("🔄 Showing apartments again...")
        await send_apartment(update, context, "luxor")
        await send_apartment(update, context, "miracle")
        await send_apartment(update, context, "victory")

    elif data == "finish":

        keyboard = [
            [InlineKeyboardButton("📞 Contact Agent", callback_data="contact_agent")],
            [InlineKeyboardButton("🏦 Mortgage Consultation", callback_data="mortgage_help")],
            [InlineKeyboardButton("🔄 Compare Apartments Again", callback_data="repeat")]
        ]

        await query.message.reply_text(
            "✨ Thank you for using AI Housing Assistant!\n\n"
            "🏡 Your selection process is complete.\n"
            
            "If you’ve made a decision, you can take the next step below.\n\n"
            
            "I’m always here if you need more options or comparisons.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

# ---------------- NEXT STEP ----------------
async def send_next_step(update, context):
    keyboard = [
        [InlineKeyboardButton("🏢 View Apartments Again", callback_data="repeat")],
        [InlineKeyboardButton("🤔 Help me choose", callback_data="help_choose")],
        [InlineKeyboardButton("🏁 Finish", callback_data="finish")]
    ]

    await context.bot.send_message(
        chat_id=update.effective_chat.id,

        text="👉 What would you like to do next?",

        reply_markup=InlineKeyboardMarkup(keyboard)
    )
# ---------------- MAIN ----------------

def main():

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(handle_buttons))

    print("Bot started...")
    app.run_polling()

# ---------------- RUN ----------------

if __name__ == "__main__":
    main()