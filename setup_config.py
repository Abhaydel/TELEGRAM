"""
Configuration Setup Script for Placement Bot
Run this to set up your profile and preferences
"""

import json
import os


def setup_user_config():
    """Interactive setup for user configuration"""
    print("=" * 60)
    print("TELEGRAM PLACEMENT BOT - CONFIGURATION SETUP")
    print("=" * 60)
    print("\nThis will help you set up your profile for auto-applications.\n")
    
    config = {
        "personal_info": {},
        "academic_info": {},
        "preferences": {},
        "resume_path": "",
        "notification_chat_id": None
    }
    
    # Personal Information
    print("\n📋 PERSONAL INFORMATION")
    print("-" * 40)
    config["personal_info"]["full_name"] = input("Full Name: ").strip()
    config["personal_info"]["email"] = input("Email: ").strip()
    config["personal_info"]["phone"] = input("Phone Number: ").strip()
    config["personal_info"]["college"] = input("College Name: ").strip()
    config["personal_info"]["department"] = input("Department/Branch: ").strip()
    config["personal_info"]["graduation_year"] = input("Graduation Year: ").strip()
    config["personal_info"]["roll_number"] = input("Roll Number: ").strip()
    
    # Academic Information
    print("\n📚 ACADEMIC INFORMATION")
    print("-" * 40)
    config["academic_info"]["cgpa"] = float(input("Current CGPA (e.g., 8.5): ").strip())
    config["academic_info"]["tenth_percentage"] = float(input("10th Percentage: ").strip())
    config["academic_info"]["twelfth_percentage"] = float(input("12th Percentage: ").strip())
    config["academic_info"]["active_backlogs"] = int(input("Active Backlogs (0 if none): ").strip())
    
    # Skills
    print("\nSkills (comma-separated, e.g., Python, Java, React):")
    skills_input = input("> ").strip()
    config["academic_info"]["skills"] = [s.strip() for s in skills_input.split(",") if s.strip()]
    
    # Preferences
    print("\n⚙️ PREFERENCES")
    print("-" * 40)
    min_ctc = input("Minimum CTC in LPA (0 for no preference): ").strip()
    config["preferences"]["min_ctc"] = float(min_ctc) if min_ctc else 0
    
    print("\nPreferred Roles (comma-separated, e.g., Software Engineer, Data Analyst):")
    roles_input = input("> ").strip()
    config["preferences"]["preferred_roles"] = [r.strip() for r in roles_input.split(",") if r.strip()]
    
    print("\nPreferred Locations (comma-separated, e.g., Bangalore, Hyderabad):")
    locations_input = input("> ").strip()
    config["preferences"]["preferred_locations"] = [l.strip() for l in locations_input.split(",") if l.strip()]
    
    print("\nIf no eligibility criteria found, should I ask before applying?")
    ask_approval = input("(yes/no) [yes]: ").strip().lower()
    config["preferences"]["auto_apply_no_criteria"] = (ask_approval == "no")
    
    # Resume
    print("\n📄 RESUME")
    print("-" * 40)
    resume_path = input("Resume file path (leave empty to set later): ").strip()
    config["resume_path"] = resume_path if resume_path else ""
    
    # Save configuration
    with open('user_config.json', 'w') as f:
        json.dump(config, f, indent=4)
    
    print("\n✅ Configuration saved successfully!")
    print("\nYour profile has been set up. You can edit 'user_config.json' anytime.")
    
    return config


def display_config():
    """Display current configuration"""
    try:
        with open('user_config.json', 'r') as f:
            config = json.load(f)
        
        print("\n" + "=" * 60)
        print("CURRENT CONFIGURATION")
        print("=" * 60)
        
        print("\n📋 Personal Info:")
        for key, value in config["personal_info"].items():
            print(f"  {key.replace('_', ' ').title()}: {value}")
        
        print("\n📚 Academic Info:")
        for key, value in config["academic_info"].items():
            if key == "skills":
                print(f"  Skills: {', '.join(value)}")
            else:
                print(f"  {key.replace('_', ' ').title()}: {value}")
        
        print("\n⚙️ Preferences:")
        print(f"  Minimum CTC: {config['preferences']['min_ctc']} LPA")
        print(f"  Preferred Roles: {', '.join(config['preferences']['preferred_roles']) or 'Any'}")
        print(f"  Preferred Locations: {', '.join(config['preferences']['preferred_locations']) or 'Any'}")
        print(f"  Auto-apply (no criteria): {'Yes' if config['preferences']['auto_apply_no_criteria'] else 'No'}")
        
        print(f"\n📄 Resume: {config['resume_path'] or 'Not set'}")
        print("=" * 60)
        
    except FileNotFoundError:
        print("\n❌ No configuration found. Please run setup first.")


def main():
    """Main menu"""
    while True:
        print("\n" + "=" * 60)
        print("PLACEMENT BOT SETUP")
        print("=" * 60)
        print("\n1. Initial Setup (Create new configuration)")
        print("2. View Current Configuration")
        print("3. Exit")
        
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == "1":
            setup_user_config()
        elif choice == "2":
            display_config()
        elif choice == "3":
            print("\nGoodbye! 👋")
            break
        else:
            print("\n❌ Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
