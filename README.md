# OperateIQ

Small-business operations dashboard built with Streamlit.

## Share with someone (free link)

Deploy to **[Streamlit Community Cloud](https://share.streamlit.io)** so anyone can open it in a browser.

1. Push this folder to a **GitHub** repo (public or private).
2. Go to [share.streamlit.io](https://share.streamlit.io) → **Create app**.
3. Pick your repo, branch `main`, main file path: **`app.py`**.
4. Click **Deploy**. You get a URL like `https://your-app-name.streamlit.app` — send that link.

**What they get**

- Their own session: data they enter stays in *their* browser session (not shared with you unless you add a database later).
- They add their own Anthropic API key in the sidebar for AI insights (or you set `anthropic_api_key` in Streamlit Cloud **Secrets**).

**Other options**

| Method | Best for |
|--------|----------|
| Streamlit Cloud | Permanent link, no server to maintain |
| Run on your Mac + send ZIP | One person, local only |
| [ngrok](https://ngrok.com) + `streamlit run app.py` | Quick temporary demo while your laptop is on |

## Run locally

```bash
cd ~/Projects/operateiq
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Add your Anthropic API key in the sidebar to enable **AI Insights**.

## Data

- Manual entry or CSV upload (`date`, `revenue`, `expenses`, `transactions`, `top_product`, `staff_hours`, `shift`, `notes`)
- Set a **monthly revenue target** in the sidebar to track goal progress
- **Export weekly PDF** from the dashboard for partners or accountants
- Demo data is shown until you log your own sales
