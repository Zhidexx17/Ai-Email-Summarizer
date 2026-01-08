import os
import sys
import time
from datetime import date, timedelta
from dotenv import load_dotenv
from imap_tools import MailBox, AND
from linebot import LineBotApi
from linebot.models import TextSendMessage
from ai_engine import ask_ai 

# 1. LOAD CONFIGURATION
load_dotenv()
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")
LINE_TOKEN = os.getenv("LINE_CHANNEL_ACCESS_TOKEN")
LINE_USER_ID = os.getenv("LINE_USER_ID")

if not LINE_TOKEN or not LINE_USER_ID:
    print("Error: LINE Token or User ID is missing in .env")
    sys.exit()

line_bot_api = LineBotApi(LINE_TOKEN)

def get_unread_emails_list():
    print("Fetching emails from the last 7 days (Max 50)...")
    email_list = []
    
    # --- BLACKLIST FILTERS (Customize this list) ---
    # Example: ["noreply@spam.com", "marketing@shop.com"]
    IGNORED_SENDERS = [] 
    # Example: ["Payment Success", "Newsletter"]
    IGNORED_SUBJECTS = []
    
    try:
        with MailBox('imap.gmail.com').login(EMAIL_USER, EMAIL_PASS) as mailbox:
            
            # --- DATE LOGIC (TODAY - 7 DAYS) ---
            cutoff_date = date.today() - timedelta(days=7)
            
            # Criteria: Unread AND Date >= 7 days ago
            criteria = AND(seen=False, date_gte=cutoff_date)
            
            # Fetch limit 50
            for msg in mailbox.fetch(criteria, limit=50, reverse=True, mark_seen=True):
                
                # --- APPLY FILTERS ---
                sender_match = any(x in msg.from_.lower() for x in IGNORED_SENDERS)
                subject_match = any(x in msg.subject for x in IGNORED_SUBJECTS)
                
                if sender_match or subject_match:
                    print(f" [X] Skipped (Filter): {msg.subject[:30]}...")
                    continue 
                
                # Process Body
                body = msg.text or msg.html or ""
                # Limit chars to avoid token overflow
                clean_body = body[:2500].replace("\r\n", "\n").replace("\n\n", "\n")
                
                email_data = {
                    "sender": msg.from_,
                    "subject": msg.subject,
                    "body": clean_body
                }
                email_list.append(email_data)
                print(f"   -> Fetched: {msg.subject[:20]}...")

    except Exception as e:
        print(f"Email Error: {e}")
        return []

    return email_list

def send_line(message):
    try:
        line_bot_api.push_message(LINE_USER_ID, TextSendMessage(text=message))
        print("Message sent to LINE.")
    except Exception as e:
        print(f"Failed to send LINE message: {e}")

# --- MAIN EXECUTION ---
if __name__ == "__main__":
    # 1. Calculate Date Range
    today = date.today()
    start_date = today - timedelta(days=7)
    
    str_today = today.strftime("%d/%m/%y")
    str_start = start_date.strftime("%d/%m/%y")
    
    # 2. Get Emails
    all_emails = get_unread_emails_list()
    total_emails = len(all_emails)
    
    # CONDITION A: EMAILS FOUND
    if total_emails > 0:
        print(f"Total {total_emails} valid emails found. Processing batches...")
        
        BATCH_SIZE = 5 
        total_batches = (total_emails + BATCH_SIZE - 1) // BATCH_SIZE
        
        # --- BATCH LOOP (AI Summary) ---
        for i in range(0, total_emails, BATCH_SIZE):
            batch = all_emails[i : i + BATCH_SIZE]
            current_batch_num = (i // BATCH_SIZE) + 1
            
            print(f"\n⚡ Processing Batch {current_batch_num}/{total_batches}...")
            
            text_for_ai = ""
            for idx, mail in enumerate(batch, 1):
                real_number = i + idx 
                text_for_ai += f"EMAIL #{real_number}\n"
                text_for_ai += f"SENDER: {mail['sender']}\n"
                text_for_ai += f"SUBJECT: {mail['subject']}\n"
                text_for_ai += f"BODY: {mail['body']}\n"
                text_for_ai += "-" * 30 + "\n"
            
            summary = ask_ai(text_for_ai)
            
            header = f"📦 [BATCH {current_batch_num}/{total_batches}]\n(Period: {str_start} - {str_today})\n"
            send_line(header + "\n" + summary)
            
            if i + BATCH_SIZE < total_emails:
                print("⏳ Sleeping for 5 seconds to respect rate limits...")
                time.sleep(5)

        # --- FINAL RECAP (Full Titles) ---
        print("\n📝 Generating final recap...")
        
        rekap_msg = "📋 **WEEKLY EMAIL RECAP**\n"
        rekap_msg += f"Total: {total_emails} Emails\n"
        rekap_msg += "----------------------------\n"
        
        for idx, email in enumerate(all_emails, 1):
            # Show Full Title
            judul_full = email['subject']
            
            # Shorten Sender Name for readability
            sender_pendek = email['sender'].split('<')[0].strip()[:20] 
            
            rekap_msg += f"{idx}. {judul_full}\n   └ {sender_pendek}\n"
        
        rekap_msg += "\n Done! Have a productive week!"
        
        # Send Recap
        send_line(rekap_msg)

    # CONDITION B: NO EMAILS
    else:
        print("📭 Inbox is empty/clean.")
        pesan_kosong = (
            f"**WEEKLY REPORT: CLEAN**\n"
            f"Period: {str_start} - {str_today}\n\n"
            f"Hello! No important emails found in your inbox this week.\n"
            f"Enjoy your day!"
        )
        send_line(pesan_kosong)