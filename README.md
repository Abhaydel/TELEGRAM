# Telegram Placement Bot 🤖

Automate your college placement applications! This bot monitors your Telegram placement group 24/7, identifies job opportunities, checks eligibility, and applies on your behalf with your approval.

## 🎯 Features

- ✅ **24/7 Monitoring**: Continuously watches your college placement groups
- 🔍 **Smart Parsing**: Extracts company details, CTC, eligibility criteria from messages
- ✓ **Auto Eligibility Check**: Matches your profile against job requirements (CGPA, backlogs, etc.)
- 🔔 **Real-time Notifications**: Sends you job alerts with eligibility status
- 👍 **Approval System**: Asks for your confirmation before applying
- 📝 **Auto Application**: Automatically fills and submits applications
- 📊 **Application Tracking**: Maintains a log of all applications

## 📋 Prerequisites

Before you start, you'll need:

1. **Python 3.8 or higher**
2. **Telegram Account**
3. **Telegram API Credentials** (we'll get these in setup)

## 🚀 Installation

### Step 1: Clone or Download

Download all the files to a folder on your computer.

### Step 2: Install Dependencies

Open terminal/command prompt in the project folder and run:

```bash
pip install -r requirements.txt
```

### Step 3: Get Telegram API Credentials

1. Go to https://my.telegram.org
2. Log in with your phone number
3. Click on "API development tools"
4. Fill in the form (you can use any app name)
5. You'll get:
   - `api_id` (a number like 12345678)
   - `api_hash` (a string like "abcdef1234567890")

**Keep these credentials safe!**

### Step 4: Configure Your Profile

Run the setup script:

```bash
python setup_config.py
```

This will ask you for:
- Personal details (name, email, college, etc.)
- Academic info (CGPA, 10th/12th marks, backlogs)
- Skills
- Preferences (minimum CTC, preferred roles/locations)
- Resume path

All this information is stored locally in `user_config.json`.

### Step 5: Choose How You Want to Run the Bot

**Option A: Streamlit UI (recommended)**

Run the UI and enter your API credentials and groups there:

```bash
streamlit run streamlit_app.py
```

**Option B: Edit the Python file**

Open `placement_bot.py` and update these lines (around line 395):

```python
API_ID = 'YOUR_API_ID'  # Replace with your api_id from Step 3
API_HASH = 'YOUR_API_HASH'  # Replace with your api_hash from Step 3
PHONE_NUMBER = '+919876543210'  # Your phone number with country code

GROUPS_TO_MONITOR = [
    'placement_group_name',  # Replace with your group username
]
```

**How to find group username:**
1. Open the group in Telegram
2. Click on group name → "..." → "Copy Link"
3. The link looks like: `https://t.me/placement_group_name`
4. Use the part after `t.me/` (e.g., `placement_group_name`)

## 🎮 Usage

### Running the Bot (Streamlit UI)

```bash
streamlit run streamlit_app.py
```

Use the sidebar to enter your API credentials and group list, then click **Start Bot**.

### Running the Bot (CLI)

```bash
python placement_bot.py
```

**First time:**
- You'll receive an OTP on Telegram
- Enter it when prompted
- The bot will start monitoring!

**Subsequent runs:**
- Just run the command, no OTP needed
- Bot starts monitoring immediately

### How It Works

1. **Message Detection**: Bot scans all messages in monitored groups
2. **Job Identification**: Looks for keywords like "recruitment", "hiring", "CTC"
3. **Information Extraction**: Parses company name, role, CTC, eligibility
4. **Eligibility Check**: Compares with your profile
5. **Notification**: Sends you a formatted message with job details
6. **Approval**: Waits for your YES/NO response
7. **Application**: If approved, applies automatically

### Example Notification

```
🔔 NEW JOB OPPORTUNITY FOUND!

🏢 Company: Google
💼 Role: Software Engineer
💰 CTC: 25 LPA
📅 Deadline: 15/02/2026

Eligibility Check:
✅ You are ELIGIBLE!

  ✓ CGPA: 8.5 >= 7.5
  ✓ Backlogs: 0 allowed
  ✓ CTC: 25 LPA meets your requirement

🔗 Link: https://forms.google.com/...

Do you want to apply?
Reply: YES or NO
```

## 📁 Project Structure

```
placement-bot/
│
├── placement_bot.py       # Main bot script
├── streamlit_app.py        # Streamlit UI
├── setup_config.py        # Configuration setup
├── requirements.txt       # Dependencies
├── user_config.json       # Your profile (auto-generated)
├── applications_log.json  # Application history (auto-generated)
└── placement_session.session  # Telegram session (auto-generated)
```

## ⚙️ Configuration Options

Edit `user_config.json` to customize:

### Personal Info
- Full name, email, phone
- College, department, roll number

### Academic Info
- CGPA, 10th%, 12th%
- Active backlogs
- Skills list

### Preferences
- `min_ctc`: Minimum CTC in LPA (e.g., 5)
- `preferred_roles`: List of roles (e.g., ["Software Engineer", "Data Analyst"])
- `preferred_locations`: List of cities
- `auto_apply_no_criteria`: 
  - `false`: Ask before applying if no criteria found (recommended)
  - `true`: Auto-apply to all jobs

### Resume
- Path to your resume file (will be used for auto-application)

## 🛡️ Safety & Privacy

- ✅ All data stored **locally** on your device
- ✅ No data sent to external servers
- ✅ You control when to apply (approval system)
- ✅ Can review all applications in `applications_log.json`
- ⚠️ Keep your API credentials private
- ⚠️ Don't share `placement_session.session` file

## 🔧 Troubleshooting

### "FloodWaitError"
- You're sending too many requests
- Wait for the specified time
- Solution: Add delays between operations

### "SessionPasswordNeededError"
- Your account has 2FA enabled
- Enter your 2FA password when prompted

### Bot not detecting messages
- Check if group username is correct
- Ensure you're a member of the group
- Verify the group is in `GROUPS_TO_MONITOR` list

### "Module not found" error
```bash
pip install -r requirements.txt --upgrade
```

### Bot stops after some time
- Use `screen` or `tmux` on Linux/Mac
- Use `pythonw` instead of `python` on Windows
- Or deploy on a cloud server (AWS, Heroku, etc.)

## 📈 Future Enhancements

Planned features:
- [ ] Advanced form filling (Google Forms, custom forms)
- [ ] OCR for image-based job postings
- [ ] ML-based job matching
- [ ] Multi-group priority system
- [ ] Web dashboard for monitoring
- [ ] Email notifications
- [ ] Integration with college portals

## 🤝 Contributing

Want to improve this bot? Great! You can:
1. Add better parsing patterns
2. Improve eligibility matching
3. Add support for more form types
4. Create a GUI interface

## ⚠️ Disclaimer

- This bot is for **educational purposes** and to help students
- Always verify the application before final submission
- Some companies may have anti-bot measures
- Use responsibly and ethically
- The developer is not responsible for any misuse

## 📞 Support

If you face any issues:
1. Check the troubleshooting section
2. Review the logs in terminal
3. Verify your configuration in `user_config.json`
4. Make sure all prerequisites are met

## 📄 License

Free to use for personal and educational purposes.

---

**Made with ❤️ for students by students**

Good luck with your placements! 🎓✨
