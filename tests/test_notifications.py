#!/usr/bin/env python3
"""
Test script for email and WhatsApp functionality
"""

import sys
from pathlib import Path
import os
from dotenv import load_dotenv

# Add the parent directory to Python path so we can import logic
sys.path.append(str(Path(__file__).parent.parent))

# Load environment variables from .env file
load_dotenv()

def test_email():
    """Test email functionality"""
    try:
        from logic.notifications import EmailNotifier
        import os
        print("Testing email functionality...")
        
        # Get credentials from environment variables
        email_address = os.getenv("EMAIL_ADDRESS")
        email_password = os.getenv("EMAIL_PASSWORD")
        
        if not email_address or not email_password:
            print("⚠️ Email credentials not found in environment variables")
            print("   Please set EMAIL_ADDRESS and EMAIL_PASSWORD in your .env file")
            return
        
        email_notifier = EmailNotifier(email_address, email_password)
        success = email_notifier.send_intervention_email(
            "test@example.com", 
            "Test Customer", 
            "Proactive Check-in"
        )
        
        if success:
            print("✅ Email test completed successfully!")
        else:
            print("❌ Email test failed - email not sent")
            
    except Exception as e:
        print(f"❌ Email test failed: {e}")

def test_whatsapp():
    """Test WhatsApp functionality"""
    try:
        from logic.notifications import WhatsAppNotifier
        import os
        print("Testing WhatsApp functionality...")
        
        # Get credentials from environment variables
        account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        from_number = os.getenv("TWILIO_WHATSAPP_FROM")
        
        if not account_sid or not auth_token or not from_number:
            print("⚠️ WhatsApp credentials not found in environment variables")
            print("   Please set TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, and TWILIO_WHATSAPP_FROM in your .env file")
            return
        
        whatsapp_notifier = WhatsAppNotifier(account_sid, auth_token, from_number)
        success = whatsapp_notifier.send_intervention_whatsapp(
            os.getenv("WHATSAPP_TO", "+1234567890"), 
            "Test Customer", 
            "Proactive Check-in"
        )
        
        if success:
            print("✅ WhatsApp test completed successfully!")
        else:
            print("❌ WhatsApp test failed - message not sent")
            
    except Exception as e:
        print(f"❌ WhatsApp test failed: {e}")

if __name__ == "__main__":
    print("Starting tests...\n")
    
    # Test email
    test_email()
    print()
    
    # Test WhatsApp
    test_whatsapp()
    
    print("\nTests completed!")
