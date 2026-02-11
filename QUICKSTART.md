# Quick Start Guide 🚀

## 5-Minute Setup

### 1️⃣ Install Python Packages
```bash
pip install -r requirements.txt
```

### 2️⃣ Get Telegram API Credentials
- Visit: https://my.telegram.org
- Login → API development tools
- Create app → Get `api_id` and `api_hash`

### 3️⃣ Run Configuration Setup
```bash
python setup_config.py
```
Fill in your details when prompted.

### 4️⃣ Choose How to Run

**Option A: Streamlit UI (recommended)**

```bash
streamlit run streamlit_app.py
```

Enter your API credentials and group list in the sidebar.

**Option B: Edit Bot Settings**

Open `placement_bot.py` and update (lines 395-403):

```python
API_ID = '12345678'  # Your api_id
API_HASH = 'abc123...'  # Your api_hash
PHONE_NUMBER = '+919876543210'  # Your number

GROUPS_TO_MONITOR = [
    'your_placement_group',  # Your group username
]
```

### 5️⃣ Run the Bot (CLI)
```bash
python placement_bot.py
```

Enter OTP from Telegram when prompted. Done! ✅

---

## Finding Group Username

**Method 1: Via Link**
1. Open group in Telegram
2. Click group name → ... → Copy Link
3. Link: `https://t.me/GROUP_USERNAME`
4. Use `GROUP_USERNAME` in config

**Method 2: Via Info**
1. Open group → Group name
2. Look for @username below group name
3. Use that username (without @)

**Method 3: For Private Groups**
If group has no public username, use the group ID:
```python
# In placement_bot.py, you can also use group ID
GROUPS_TO_MONITOR = [
    -1001234567890,  # Group ID (negative number)
]
```

To get group ID:
1. Add @getidsbot to your group
2. It will show the group ID
3. Remove the bot after

---

## Testing the Bot

### Test Message Format
Post this in your test group to see if bot detects it:

```
Dear Students,

Google is hiring for Software Engineer position!

Role: Software Development Engineer
CTC: 25 LPA
Eligibility:
- CGPA: 7.5 and above
- No active backlogs

Registration Link: https://forms.google.com/test
Deadline: 15/02/2026

All the best!
```

The bot should:
1. Detect the message
2. Parse the details
3. Check your eligibility
4. Send you a notification

---

## Common Issues

### Issue: "Phone number not registered"
**Fix:** Make sure your phone number includes country code
- India: `+919876543210`
- US: `+11234567890`

### Issue: "Session file not found"
**Fix:** This is normal on first run. Just enter the OTP.

### Issue: "Bot not detecting messages"
**Check:**
- Are you a member of the group?
- Is the group username correct?
- Is the bot running?

### Issue: "No module named 'telethon'"
**Fix:**
```bash
pip install -r requirements.txt
```

---

## Tips for Best Results

### 1. Configure Preferences Carefully
Set realistic minimum CTC and accurate CGPA to avoid missing opportunities.

### 2. Keep Bot Running
Run bot on:
- Your laptop (when on)
- Cloud server (24/7)
- Raspberry Pi (cheap 24/7 option)

### 3. Check Application Log
Review `applications_log.json` regularly to see what you've applied for.

### 4. Update Skills
Keep your skills list updated in `user_config.json` as you learn new technologies.

### 5. Monitor Multiple Groups
Add all your placement groups:
```python
GROUPS_TO_MONITOR = [
    'college_placements',
    'cs_department_jobs',
    'alumni_opportunities',
]
```

---

## Next Steps

Once running successfully:

1. ✅ Test with sample messages
2. ✅ Verify notifications work
3. ✅ Check application logging
4. ✅ Fine-tune preferences
5. ✅ Set up on cloud for 24/7 operation

---

## Need Help?

Check these in order:
1. README.md - Detailed documentation
2. Terminal output - Error messages
3. user_config.json - Verify settings
4. applications_log.json - See what's been detected

---

**Happy Job Hunting! 🎯**
