# Deployment Guide - 24/7 Cloud Hosting 🚀

Your placement bot needs to run 24/7 to catch all job opportunities. Here are the best deployment options:

## Option 1: Google Cloud Platform (Free Tier) ⭐ RECOMMENDED

### Why GCP?
- Always free tier (e2-micro instance)
- 24/7 uptime
- Easy to set up
- Reliable

### Setup Steps:

#### 1. Create GCP Account
- Go to https://cloud.google.com
- Sign up with your email (₹300 free credit for new users)
- Go to Console → Compute Engine → VM Instances

#### 2. Create VM Instance
```
Name: placement-bot
Region: asia-south1 (Mumbai) or nearest
Machine type: e2-micro (free tier)
Boot disk: Ubuntu 22.04 LTS (10 GB)
Firewall: Allow HTTP, HTTPS
```

#### 3. SSH into Instance
Click "SSH" button in console, then run:

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python
sudo apt install python3 python3-pip git -y

# Clone your bot files (or upload via SCP)
# For now, we'll create a directory
mkdir placement-bot
cd placement-bot
```

#### 4. Upload Your Files
From your local machine:
```bash
# Upload all files
gcloud compute scp --recurse /path/to/your/bot/* your-instance-name:~/placement-bot/
```

Or use the web interface: Compute Engine → VM → Upload File

#### 5. Install Dependencies
On the VM:
```bash
cd ~/placement-bot
pip3 install -r requirements.txt

# For form filling (if using)
pip3 install playwright flask
playwright install
```

#### 6. Configure Bot
```bash
# Run setup
python3 setup_config.py

# Edit bot config
nano placement_bot.py
# Add your API credentials
```

#### 7. Run Bot with Screen (keeps running after logout)
```bash
# Install screen
sudo apt install screen -y

# Start a screen session
screen -S placement-bot

# Run the bot
python3 placement_bot.py

# Detach from screen: Press Ctrl+A then D
# Reattach later: screen -r placement-bot
```

#### 8. Optional: Run Dashboard
```bash
# In a new screen session
screen -S dashboard
python3 dashboard.py

# Access at: http://YOUR_VM_IP:5000
```

#### 9. Auto-start on Reboot
Create systemd service:
```bash
sudo nano /etc/systemd/system/placement-bot.service
```

Add:
```ini
[Unit]
Description=Telegram Placement Bot
After=network.target

[Service]
Type=simple
User=your-username
WorkingDirectory=/home/your-username/placement-bot
ExecStart=/usr/bin/python3 /home/your-username/placement-bot/placement_bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable:
```bash
sudo systemctl enable placement-bot
sudo systemctl start placement-bot
sudo systemctl status placement-bot
```

---

## Option 2: AWS Free Tier

### Setup (Similar to GCP):
1. Create AWS account (12 months free t2.micro)
2. Launch EC2 instance (Ubuntu)
3. Follow steps 3-9 from GCP guide

### Connect:
```bash
ssh -i your-key.pem ubuntu@your-ec2-ip
```

---

## Option 3: Heroku (Simple but Paid)

### Setup:
```bash
# Install Heroku CLI
# Create Procfile
echo "worker: python placement_bot.py" > Procfile

# Create runtime.txt
echo "python-3.10.0" > runtime.txt

# Deploy
heroku login
heroku create placement-bot-app
git push heroku main
heroku ps:scale worker=1
```

---

## Option 4: Raspberry Pi (Home Server)

### Advantages:
- One-time cost (~₹3000)
- Complete control
- No ongoing costs

### Setup:
```bash
# Install Raspberry Pi OS
# SSH into Pi
ssh pi@raspberrypi.local

# Install dependencies
sudo apt update
sudo apt install python3 python3-pip
pip3 install -r requirements.txt

# Use screen or systemd (same as GCP)
```

---

## Option 5: Replit (Quick & Easy)

### Setup:
1. Go to https://replit.com
2. Create new Repl → Import from GitHub
3. Upload your files
4. Click "Run"
5. Keep tab open or upgrade to Always On ($7/month)

---

## Monitoring Your Bot

### Check if Bot is Running:
```bash
# On cloud server
screen -r placement-bot

# Or check process
ps aux | grep placement_bot
```

### View Logs:
```bash
# If using systemd
sudo journalctl -u placement-bot -f

# If using screen
screen -r placement-bot
```

### Check Applications:
```bash
cat applications_log.json
```

### Dashboard:
Access your dashboard at:
- Local: http://localhost:5000
- Cloud: http://YOUR_SERVER_IP:5000

---

## Cost Comparison

| Platform | Cost | Ease | Reliability |
|----------|------|------|-------------|
| GCP Free Tier | FREE | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| AWS Free Tier | FREE (12mo) | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| Raspberry Pi | ₹3000 (one-time) | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| Heroku | $7/month | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| Replit | $7/month | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| Your PC/Laptop | FREE | ⭐⭐ | ⭐⭐ |

---

## Troubleshooting Deployment

### Bot stops running
**Solution:**
```bash
# Check if process exists
ps aux | grep placement_bot

# Restart
screen -r placement-bot
# Ctrl+C to stop
python3 placement_bot.py
```

### Out of memory
**Solution:** Upgrade instance or reduce headless browser usage

### Session disconnects
**Solution:** Use screen/tmux or systemd service

### Firewall blocking
**Solution:**
```bash
# GCP: Add firewall rule in console
# AWS: Edit security group
# Allow port 5000 for dashboard
```

---

## Security Best Practices

1. **Never commit API credentials**
   - Use environment variables
   - Add to .gitignore

2. **Use SSH keys** (not passwords)

3. **Keep system updated**
   ```bash
   sudo apt update && sudo apt upgrade
   ```

4. **Limit SSH access**
   ```bash
   # Edit SSH config
   sudo nano /etc/ssh/sshd_config
   # Set: PermitRootLogin no
   ```

5. **Use firewall**
   ```bash
   sudo ufw enable
   sudo ufw allow 22
   sudo ufw allow 5000
   ```

---

## My Recommendation 🌟

**For Students: GCP Free Tier**
- Completely free
- Professional setup
- Great learning experience
- Resume worthy!

**Setup Time:** 30-45 minutes
**Difficulty:** Intermediate
**Result:** Professional 24/7 bot!

---

## Quick Deploy Checklist

- [ ] Choose platform
- [ ] Create instance/server
- [ ] Upload bot files
- [ ] Install dependencies
- [ ] Configure credentials
- [ ] Run setup_config.py
- [ ] Test bot locally
- [ ] Set up screen/systemd
- [ ] Monitor for 24 hours
- [ ] Set up dashboard (optional)
- [ ] Create systemd service (recommended)

---

## Need Help?

Common issues and solutions in README.md

**Pro Tip:** Start with screen, then migrate to systemd once comfortable!
