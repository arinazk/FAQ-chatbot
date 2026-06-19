import os
import re
import glob
import pickle
import random
from dotenv import load_dotenv
from flask import Flask, request, abort
from linebot.v3 import WebhookHandler
from linebot.v3.exceptions import InvalidSignatureError
from linebot.v3.messaging import (
    Configuration, ApiClient, MessagingApi,
    ReplyMessageRequest, TextMessage
)
from linebot.v3.webhooks import MessageEvent, TextMessageContent

from indexing import load_faq 
from retrieval import build_index, answer_query
from context import extract_entity, resolve_query
load_dotenv()

app = Flask(__name__)
handler = WebhookHandler(os.environ["LINE_CHANNEL_SECRET"])
configuration = Configuration(access_token=os.environ["LINE_CHANNEL_ACCESS_TOKEN"])

INDEX_PATH = "index.pkl"
FAQ_PATH = "faq.json"
if os.path.exists(INDEX_PATH):
    with open(INDEX_PATH, "rb") as f:
        INDEX = pickle.load(f)
else:
    INDEX = build_index(load_faq(FAQ_PATH), with_embeddings=True)
    with open(INDEX_PATH, "wb") as f:
        pickle.dump(INDEX, f)
        
USER_CONTEXT = {}

CONVERSATIONAL_PATTERNS = [
    (re.compile(r"^\s*(hai|halo|hi|hello)\b", re.IGNORECASE),
     ["Halo! Saya chatbot e-commerce, silakan tanyakan tentang produk, pesanan, atau pengiriman."]),

    (re.compile(r"(terima\s*kasih|makasih)", re.IGNORECASE),
     ["Sama-sama! Jika ada pertanyaan tentang pesanan, silakan tanyakan kapan saja."]),

    (re.compile(r"(kamu\s+siapa|siapa\s+kamu)", re.IGNORECASE),
     ["Saya chatbot yang membantu informasi seputar e-commerce seperti produk, pembayaran, dan pengiriman."])
]


def match_conversational(query):
    for pattern, responses in CONVERSATIONAL_PATTERNS:
        if pattern.search(query):
            return random.choice(responses)
    return None


@app.route("/callback", methods=["POST"])
def callback():
    signature = request.headers["X-Line-Signature"]
    body = request.get_data(as_text=True)
    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        abort(400)
    return "OK"


@handler.add(MessageEvent, message=TextMessageContent)
def handle_message(event):
    query = event.message.text
    user_id = getattr(event.source, "user_id", "unknown")

    conversational_reply = match_conversational(query)
    if conversational_reply:
        reply_text = conversational_reply
    else:
        last_entity = USER_CONTEXT.get(user_id)
        resolved_query = resolve_query(query, last_entity)

        reply_text = answer_query(resolved_query, INDEX)
        if reply_text is None:
            reply_text = random.choice([
                "Hmm, aku belum nemu info soal itu di dokumen. Coba pakai kata kunci lain?",
                "Maaf, gak ketemu yang cocok. Bisa dijelasin lagi maksudnya gimana?"
            ])

        entity = extract_entity(query)
        if entity:
            USER_CONTEXT[user_id] = entity

    with ApiClient(configuration) as api_client:
        MessagingApi(api_client).reply_message(
            ReplyMessageRequest(
                reply_token=event.reply_token,
                messages=[TextMessage(text=reply_text)]
            )
        )


if __name__ == "__main__":
    app.run(port=8000)