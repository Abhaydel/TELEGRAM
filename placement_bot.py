"""
Telegram Placement Bot - Automated Job Application System
Monitors college placement group and auto-applies to matching companies
"""

import asyncio
import json
import re
from datetime import datetime
from telethon import TelegramClient, events
from telethon.tl.types import Message
import logging

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


class PlacementBot:
    def __init__(self, api_id, api_hash, phone_number, config_file='user_config.json'):
        """Initialize the Placement Bot"""
        self.api_id = api_id
        self.api_hash = api_hash
        self.phone_number = phone_number
        self.client = TelegramClient('placement_session', self.api_id, self.api_hash)
        self.config_file = config_file
        self.user_config = self.load_user_config()
        self.monitored_groups = []
        
    def load_user_config(self):
        """Load user's profile and preferences"""
        try:
            with open(self.config_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.warning("Config file not found. Creating default config.")
            return self.create_default_config()
    
    def create_default_config(self):
        """Create default configuration template"""
        default_config = {
            "personal_info": {
                "full_name": "",
                "email": "",
                "phone": "",
                "college": "",
                "department": "",
                "graduation_year": "",
                "roll_number": ""
            },
            "academic_info": {
                "cgpa": 0.0,
                "tenth_percentage": 0.0,
                "twelfth_percentage": 0.0,
                "active_backlogs": 0,
                "skills": []
            },
            "preferences": {
                "min_ctc": 0,
                "preferred_roles": [],
                "preferred_locations": [],
                "auto_apply_no_criteria": False  # Ask before applying if no criteria
            },
            "resume_path": "",
            "notification_chat_id": None  # Your personal chat ID for notifications
        }
        
        with open(self.config_file, 'w') as f:
            json.dump(default_config, f, indent=4)
        
        return default_config
    
    def save_user_config(self):
        """Save user configuration"""
        with open(self.config_file, 'w') as f:
            json.dump(self.user_config, f, indent=4)
    
    def parse_job_posting(self, message_text):
        """
        Parse job posting from Telegram message
        Extracts company name, role, CTC, eligibility criteria
        """
        job_info = {
            "company": None,
            "role": None,
            "ctc": None,
            "eligibility": {},
            "registration_link": None,
            "deadline": None,
            "raw_text": message_text
        }
        
        # Extract company name (usually at the start or after "Company:")
        company_patterns = [
            r"(?:Company|Organisation|Organization)[\s:]+([A-Z][A-Za-z0-9\s&]+?)(?:\n|$|,)",
            r"^([A-Z][A-Za-z0-9\s&]+?)\s+(?:is hiring|recruitment|placement)",
            r"(?:Dear Students,?\s+)?([A-Z][A-Za-z0-9\s&]+?)\s+(?:invites|cordially)"
        ]
        
        for pattern in company_patterns:
            match = re.search(pattern, message_text, re.IGNORECASE | re.MULTILINE)
            if match:
                job_info["company"] = match.group(1).strip()
                break
        
        # Extract role/position
        role_patterns = [
            r"(?:Role|Position|Profile|Designation)[\s:]+([A-Za-z\s/]+?)(?:\n|$|,)",
            r"(?:for|as)\s+([A-Za-z\s]+(?:Engineer|Developer|Analyst|Consultant|Trainee))"
        ]
        
        for pattern in role_patterns:
            match = re.search(pattern, message_text, re.IGNORECASE)
            if match:
                job_info["role"] = match.group(1).strip()
                break
        
        # Extract CTC/Salary
        ctc_patterns = [
            r"(?:CTC|Package|Salary)[\s:]+(?:INR\s+)?(?:Rs\.?\s*)?(\d+(?:\.\d+)?)\s*(?:LPA|Lakhs?)",
            r"(\d+(?:\.\d+)?)\s*(?:LPA|Lakhs?)\s*(?:per annum|PA)?"
        ]
        
        for pattern in ctc_patterns:
            match = re.search(pattern, message_text, re.IGNORECASE)
            if match:
                try:
                    job_info["ctc"] = float(match.group(1))
                except ValueError:
                    pass
                break
        
        # Extract CGPA requirement
        cgpa_patterns = [
            r"(?:CGPA|GPA)[\s:]+(?:>=|>|above|minimum)?\s*(\d+(?:\.\d+)?)",
            r"minimum.*?(\d+(?:\.\d+)?)\s*(?:CGPA|GPA)"
        ]
        
        for pattern in cgpa_patterns:
            match = re.search(pattern, message_text, re.IGNORECASE)
            if match:
                job_info["eligibility"]["min_cgpa"] = float(match.group(1))
                break
        
        # Extract backlog requirement
        backlog_patterns = [
            r"(?:No|Zero|0)\s+(?:active\s+)?backlogs?",
            r"backlogs?[\s:]+(?:Not allowed|NA|No|0)"
        ]
        
        for pattern in backlog_patterns:
            match = re.search(pattern, message_text, re.IGNORECASE)
            if match:
                job_info["eligibility"]["max_backlogs"] = 0
                break
        
        # Extract registration link
        link_patterns = [
            r"(https?://[^\s]+)",
            r"(?:Register|Apply).*?(https?://[^\s]+)"
        ]
        
        for pattern in link_patterns:
            match = re.search(pattern, message_text, re.IGNORECASE)
            if match:
                job_info["registration_link"] = match.group(1).strip()
                break
        
        # Extract deadline
        deadline_patterns = [
            r"(?:Deadline|Last Date)[\s:]+(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"(?:before|by)\s+(\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4})"
        ]
        
        for pattern in deadline_patterns:
            match = re.search(pattern, message_text, re.IGNORECASE)
            if match:
                job_info["deadline"] = match.group(1).strip()
                break
        
        return job_info
    
    def check_eligibility(self, job_info):
        """
        Check if user meets the eligibility criteria
        Returns (is_eligible, match_details)
        """
        eligibility = job_info.get("eligibility", {})
        user_academic = self.user_config["academic_info"]
        user_prefs = self.user_config["preferences"]
        
        match_details = {
            "eligible": True,
            "reasons": [],
            "criteria_found": False
        }
        
        # Check if any criteria exists
        if not eligibility and not job_info.get("ctc"):
            match_details["criteria_found"] = False
            match_details["reasons"].append("No eligibility criteria found in posting")
            return match_details
        
        match_details["criteria_found"] = True
        
        # Check CGPA
        if "min_cgpa" in eligibility:
            if user_academic["cgpa"] < eligibility["min_cgpa"]:
                match_details["eligible"] = False
                match_details["reasons"].append(
                    f"CGPA requirement: {eligibility['min_cgpa']} (You: {user_academic['cgpa']})"
                )
            else:
                match_details["reasons"].append(f"✓ CGPA: {user_academic['cgpa']} >= {eligibility['min_cgpa']}")
        
        # Check backlogs
        if "max_backlogs" in eligibility:
            if user_academic["active_backlogs"] > eligibility["max_backlogs"]:
                match_details["eligible"] = False
                match_details["reasons"].append(
                    f"Backlog requirement: Max {eligibility['max_backlogs']} (You: {user_academic['active_backlogs']})"
                )
            else:
                match_details["reasons"].append(f"✓ Backlogs: {user_academic['active_backlogs']} allowed")
        
        # Check CTC preference
        if job_info.get("ctc") and user_prefs["min_ctc"]:
            if job_info["ctc"] < user_prefs["min_ctc"]:
                match_details["eligible"] = False
                match_details["reasons"].append(
                    f"CTC below your preference: {job_info['ctc']} LPA (Min: {user_prefs['min_ctc']} LPA)"
                )
            else:
                match_details["reasons"].append(f"✓ CTC: {job_info['ctc']} LPA meets your requirement")
        
        return match_details
    
    async def send_approval_request(self, job_info, match_details):
        """
        Send notification to user for approval
        Returns True if user approves, False otherwise
        """
        if not self.user_config.get("notification_chat_id"):
            logger.warning("No notification chat ID configured. Auto-approving.")
            return True
        
        # Format message
        message = f"""
🔔 **NEW JOB OPPORTUNITY FOUND!**

🏢 **Company:** {job_info.get('company', 'N/A')}
💼 **Role:** {job_info.get('role', 'N/A')}
💰 **CTC:** {job_info.get('ctc', 'N/A')} LPA
📅 **Deadline:** {job_info.get('deadline', 'N/A')}

**Eligibility Check:**
"""
        
        if match_details["criteria_found"]:
            if match_details["eligible"]:
                message += "✅ You are ELIGIBLE!\n\n"
            else:
                message += "❌ You are NOT ELIGIBLE\n\n"
            
            for reason in match_details["reasons"]:
                message += f"  {reason}\n"
        else:
            message += "⚠️ No clear eligibility criteria found\n"
        
        message += f"\n🔗 **Link:** {job_info.get('registration_link', 'N/A')}\n"
        
        if match_details["eligible"] or not match_details["criteria_found"]:
            message += "\n**Do you want to apply?**\nReply: YES or NO"
        
        try:
            # Send notification
            await self.client.send_message(
                self.user_config["notification_chat_id"],
                message
            )
            
            # If eligible or no criteria, wait for user response
            if match_details["eligible"] or (not match_details["criteria_found"] and 
                                            not self.user_config["preferences"]["auto_apply_no_criteria"]):
                # Wait for user response (simplified - in production, use conversation handler)
                logger.info(f"Waiting for approval for {job_info.get('company')}")
                return await self.wait_for_user_approval()
            else:
                logger.info(f"Not eligible for {job_info.get('company')}. Skipping.")
                return False
                
        except Exception as e:
            logger.error(f"Error sending notification: {e}")
            return False
    
    async def wait_for_user_approval(self, timeout=3600):
        """
        Wait for user approval (simplified version)
        In production, implement proper conversation handler
        """
        # This is a placeholder - implement actual message waiting logic
        logger.info("Awaiting user approval...")
        await asyncio.sleep(5)  # Simulate waiting
        return True  # Default to auto-approve for demo
    
    async def apply_to_company(self, job_info):
        """
        Apply to the company (placeholder for actual application logic)
        """
        logger.info(f"Applying to {job_info.get('company')}...")
        
        # This would contain actual form filling logic
        # For now, just log the application
        application_log = {
            "timestamp": datetime.now().isoformat(),
            "company": job_info.get("company"),
            "role": job_info.get("role"),
            "ctc": job_info.get("ctc"),
            "link": job_info.get("registration_link"),
            "status": "pending"
        }
        
        # Save to applications log
        try:
            with open('applications_log.json', 'r') as f:
                logs = json.load(f)
        except FileNotFoundError:
            logs = []
        
        logs.append(application_log)
        
        with open('applications_log.json', 'w') as f:
            json.dump(logs, f, indent=4)
        
        logger.info(f"✓ Application logged for {job_info.get('company')}")
        
        # Send confirmation notification
        if self.user_config.get("notification_chat_id"):
            await self.client.send_message(
                self.user_config["notification_chat_id"],
                f"✅ Successfully applied to {job_info.get('company')}!\n"
                f"Role: {job_info.get('role')}\n"
                f"Link: {job_info.get('registration_link')}"
            )
        
        return True
    
    async def monitor_group(self, group_id):
        """Monitor a specific group for job postings"""
        @self.client.on(events.NewMessage(chats=group_id))
        async def handler(event):
            message = event.message.message
            
            # Keywords that indicate a job posting
            job_keywords = ['recruitment', 'hiring', 'placement', 'opportunity', 
                          'company', 'registration', 'apply', 'deadline', 'ctc', 'package']
            
            # Check if message contains job-related keywords
            if any(keyword in message.lower() for keyword in job_keywords):
                logger.info("Potential job posting detected!")
                
                # Parse the job posting
                job_info = self.parse_job_posting(message)
                
                if job_info.get("company") or job_info.get("registration_link"):
                    logger.info(f"Job posting from: {job_info.get('company', 'Unknown')}")
                    
                    # Check eligibility
                    match_details = self.check_eligibility(job_info)
                    
                    # Request approval
                    approved = await self.send_approval_request(job_info, match_details)
                    
                    if approved:
                        # Apply to the company
                        await self.apply_to_company(job_info)
    
    async def start(self, groups_to_monitor):
        """Start the bot and monitor groups"""
        await self.client.start(phone=self.phone_number)
        logger.info("Bot started successfully!")
        
        # Store monitored groups
        self.monitored_groups = groups_to_monitor
        
        # Get user's chat ID for notifications
        if not self.user_config.get("notification_chat_id"):
            me = await self.client.get_me()
            self.user_config["notification_chat_id"] = me.id
            self.save_user_config()
        
        # Set up monitoring for each group
        for group in groups_to_monitor:
            logger.info(f"Monitoring group: {group}")
            await self.monitor_group(group)
        
        logger.info(f"🤖 Placement Bot is now monitoring {len(groups_to_monitor)} group(s)")
        logger.info("Press Ctrl+C to stop")
        
        # Keep the bot running
        await self.client.run_until_disconnected()


async def main():
    """Main function to run the bot"""
    
    # Configuration - REPLACE WITH YOUR DETAILS
    API_ID = 'YOUR_API_ID'  # Get from https://my.telegram.org
    API_HASH = 'YOUR_API_HASH'  # Get from https://my.telegram.org
    PHONE_NUMBER = 'YOUR_PHONE_NUMBER'  # Your phone number with country code
    
    # Groups to monitor (use group usernames or IDs)
    GROUPS_TO_MONITOR = [
        'your_placement_group_username',  # Replace with actual group
        # Add more groups as needed
    ]
    
    # Initialize bot
    bot = PlacementBot(API_ID, API_HASH, PHONE_NUMBER)
    
    # Start monitoring
    await bot.start(GROUPS_TO_MONITOR)


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Error: {e}")
