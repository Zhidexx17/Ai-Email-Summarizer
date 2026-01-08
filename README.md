# 📧 AI Email Summarizer for LINE

A smart, automated bot that fetches unread emails, summarizes them using LLMs (Groq/Llama 3 or Google Gemini), and sends a neat digest to your LINE app. Designed to run serverless via **GitHub Actions**.

![Python](https://img.shields.io/badge/Python-3.10-blue?style=for-the-badge&logo=python&logoColor=white)
![Groq](https://img.shields.io/badge/AI-Groq_%7C_Gemini-orange?style=for-the-badge)
![LINE](https://img.shields.io/badge/LINE-Messaging_API-00C300?style=for-the-badge&logo=line&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/Deploy-GitHub_Actions-2088FF?style=for-the-badge&logo=github-actions&logoColor=white)

---

## ✨ Key Features

* **🧠 Flexible AI Brain:** Switch easily between **Groq (Llama-3)** or **Google Gemini** just by changing one config variable.
* **📅 Weekly Recap Logic:** Automatically fetches emails from the last **7 days** only.
* **📦 Smart Batching:** Processes emails in batches of 5 to avoid API rate limits and ensure LINE message delivery.
* **🛡️ Spam Filter:** Built-in logic to ignore specific senders or subjects (e.g., LMS notifications) before they reach the AI.
* **📋 Final Digest:** Sends a consolidated list of all email titles at the end of the process.
* **🤖 Fully Automated:** Runs on a schedule (Cron) using GitHub Actions—no server required.

---

## 🛠️ Prerequisites

Before you begin, ensure you have:

1.  **Gmail App Password:** You cannot use your regular password. Enable 2FA on Google and generate an [App Password](https://myaccount.google.com/apppasswords).
2.  **LINE Messaging API:** Create a channel on the [LINE Developers Console](https://developers.line.biz/) to get your `Channel Access Token` and `User ID`.
3.  **AI API Key:**
    * **Groq:** [Get Key Here](https://console.groq.com/keys) (Recommended for speed).
    * **Gemini:** [Get Key Here](https://aistudio.google.com/app/apikey).

---

## 🚀 Local Installation

1.  **Clone the Repository**
    ```bash
    git clone [https://github.com/your-username/your-repo-name.git](https://github.com/your-username/your-repo-name.git)
    cd your-repo-name
    ```

2.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure Environment**
    Duplicate the example file and rename it to `.env`:
    ```bash
    cp .env.example .env
    ```
    Fill in your credentials in `.env`:
    ```env
    EMAIL_USER=your_email@gmail.com
    EMAIL_PASS=your_16_digit_app_password
    LINE_CHANNEL_ACCESS_TOKEN=your_long_token
    LINE_USER_ID=U123456...
    GROQ_API_KEY=gsk_...
    AI_PROVIDER=groq
    ```

4.  **Run the Bot**
    ```bash
    python main.py
    ```

---

## ☁️ Deployment (GitHub Actions)

This project is configured to run automatically (e.g., every Monday morning).

1.  **Push your code** to GitHub (Ensure `.env` is ignored via `.gitignore`).
2.  Go to your Repository **Settings** > **Secrets and variables** > **Actions**.
3.  Add the following **Repository Secrets**:

| Secret Name | Description |
| :--- | :--- |
| `EMAIL_USER` | Your Gmail address |
| `EMAIL_PASS` | Your Gmail App Password |
| `LINE_CHANNEL_ACCESS_TOKEN` | LINE Bot Token |
| `LINE_USER_ID` | Your LINE User ID |
| `GROQ_API_KEY` | (Optional) If using Groq |
| `GEMINI_API_KEY` | (Optional) If using Gemini |

4.  **Customize Schedule:**
    Open `.github/workflows/jadwal_bot.yml` and edit the cron schedule:
    ```yaml
    - cron: '0 0 * * 1' # Runs every Monday at 00:00 UTC (07:00 WIB)
    ```

---

## ⚙️ Configuration & Customization

### 1. Switching AI Models
You don't need to change the code. Just set the `AI_PROVIDER` secret/env variable:
* `groq` (Default)
* `gemini`

### 2. Modifying Filters (Blacklist)
Edit `main.py` inside the `get_unread_emails_list` function to add ignored senders or subjects:
```python
IGNORED_SENDERS = ["noreply@spam.com", "newsletter@shop.com"]
IGNORED_SUBJECTS = ["Payment Receipt", "Automatic Reply"]