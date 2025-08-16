"""
Email and WhatsApp notification logic for customer intervention agent.
"""

import smtplib
from email.message import EmailMessage
from twilio.rest import Client
import os
from typing import Dict, List, Optional, Union
from datetime import datetime
import logging
import pandas as pd

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmailNotifier:
    """Handles email notifications for customer interventions."""
    
    def __init__(self, email_address: str, email_password: str):
        """
        Initialize email notifier.
        
        Args:
            email_address: Gmail address for sending emails
            email_password: App password for Gmail
        """
        self.email_address = email_address
        self.email_password = email_password
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 465
    
    def send_intervention_email(self, 
                              to_email: str, 
                              customer_name: str, 
                              intervention_type: str,
                              urgency: str = "Medium") -> bool:
        """
        Send intervention email to customer.
        
        Args:
            to_email: Customer's email address
            customer_name: Customer's name
            intervention_type: Type of intervention
            urgency: Urgency level (Low, Medium, High)
            
        Returns:
            True if email sent successfully, False otherwise
        """
        try:
            # Create email message
            msg = EmailMessage()
            
            # Set email content based on intervention type
            subject, body = self._create_intervention_content(
                customer_name, intervention_type, urgency
            )
            
            msg.set_content(body)
            msg["Subject"] = subject
            msg["From"] = self.email_address
            msg["To"] = to_email
            
            # Send email
            with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port) as smtp:
                smtp.login(self.email_address, self.email_password)
                smtp.send_message(msg)
            
            logger.info(f"Intervention email sent to {to_email} for {intervention_type}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {e}")
            return False
    
    def _create_intervention_content(self, 
                                   customer_name: str, 
                                   intervention_type: str,
                                   urgency: str) -> tuple[str, str]:
        """
        Create email subject and body based on intervention type.
        
        Args:
            customer_name: Customer's name
            intervention_type: Type of intervention
            urgency: Urgency level
            
        Returns:
            Tuple of (subject, body)
        """
        urgency_emoji = {"Low": "📧", "Medium": "⚠️", "High": "🚨"}
        emoji = urgency_emoji.get(urgency, "📧")
        
        if intervention_type == "Re-engagement Campaign":
            subject = f"{emoji} We miss you, {customer_name}! Let's reconnect"
            body = f"""
Dear {customer_name},

We noticed you haven't been active with our platform recently, and we'd love to help you get back on track!

Our team is here to support you and ensure you're getting the most value from our services. 

Would you be interested in a quick 15-minute call to discuss how we can better serve your needs?

Best regards,
Your Success Team
            """
            
        elif intervention_type == "Account Review Call":
            subject = f"{emoji} Important: Account Review for {customer_name}"
            body = f"""
Dear {customer_name},

We'd like to schedule an important account review call to discuss your current usage and explore opportunities to maximize your success with our platform.

This call will help us understand your goals and ensure we're providing the right support and resources.

Please let us know when would be a convenient time for you.

Best regards,
Your Account Manager
            """
            
        elif intervention_type == "Success Plan Review":
            subject = f"{emoji} Let's optimize your success plan, {customer_name}"
            body = f"""
Dear {customer_name},

We'd like to review and optimize your current success plan to ensure you're achieving your goals with our platform.

Let's schedule a call to discuss your objectives and create a tailored plan that drives results.

Best regards,
Your Success Manager
            """
            
        elif intervention_type == "Support Follow-up":
            subject = f"{emoji} Following up on your recent support request, {customer_name}"
            body = f"""
Dear {customer_name},

We wanted to follow up on your recent support request and ensure everything has been resolved to your satisfaction.

Is there anything else we can help you with? We're committed to providing excellent support.

Best regards,
Your Support Team
            """
            
        elif intervention_type == "Feedback Collection":
            subject = f"{emoji} We value your feedback, {customer_name}"
            body = f"""
Dear {customer_name},

Your feedback is incredibly valuable to us as we continue to improve our platform and services.

We'd love to hear about your experience and any suggestions you might have for improvement.

Best regards,
Your Product Team
            """
            
        else:  # Proactive Check-in
            subject = f"{emoji} Quick check-in with {customer_name}"
            body = f"""
Dear {customer_name},

We wanted to check in and see how things are going with our platform.

Is there anything we can do to help you succeed or any questions you might have?

Best regards,
Your Success Team
            """
        
        return subject, body.strip()


class WhatsAppNotifier:
    """Handles WhatsApp notifications for customer interventions."""
    
    def __init__(self, account_sid: str, auth_token: str, from_number: str):
        """
        Initialize WhatsApp notifier.
        
        Args:
            account_sid: Twilio account SID
            auth_token: Twilio auth token
            from_number: WhatsApp number to send from
        """
        self.client = Client(account_sid, auth_token)
        self.from_number = from_number
    
    def send_intervention_whatsapp(self, 
                                 to_number: str, 
                                 customer_name: str, 
                                 intervention_type: str,
                                 urgency: str = "Medium") -> bool:
        """
        Send intervention WhatsApp message to customer.
        
        Args:
            to_number: Customer's WhatsApp number
            customer_name: Customer's name
            intervention_type: Type of intervention
            urgency: Urgency level (Low, Medium, High)
            
        Returns:
            True if message sent successfully, False otherwise
        """
        try:
            # Create message content
            message_body = self._create_intervention_message(
                customer_name, intervention_type, urgency
            )
            
            # Send WhatsApp message
            message = self.client.messages.create(
                body=message_body,
                from_=self.from_number,
                to=to_number
            )
            
            logger.info(f"WhatsApp intervention message sent to {to_number} for {intervention_type}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send WhatsApp to {to_number}: {e}")
            return False
    
    def _create_intervention_message(self, 
                                   customer_name: str, 
                                   intervention_type: str,
                                   urgency: str) -> str:
        """
        Create WhatsApp message content based on intervention type.
        
        Args:
            customer_name: Customer's name
            intervention_type: Type of intervention
            urgency: Urgency level
            
        Returns:
            Message body text
        """
        urgency_emoji = {"Low": "📧", "Medium": "⚠️", "High": "🚨"}
        emoji = urgency_emoji.get(urgency, "📧")
        
        if intervention_type == "Re-engagement Campaign":
            return f"""{emoji} Hi {customer_name}! 

We miss you and want to help you get back on track with our platform.

Would you be interested in a quick 15-min call to discuss how we can better serve you?

Reply with your preferred time!"""
            
        elif intervention_type == "Account Review Call":
            return f"""{emoji} Hi {customer_name}!

We'd like to schedule an important account review call to discuss your current usage and explore opportunities.

When would be a convenient time for you?

Best regards,
Your Account Manager"""
            
        elif intervention_type == "Success Plan Review":
            return f"""{emoji} Hi {customer_name}!

Let's optimize your success plan to ensure you're achieving your goals.

Can we schedule a call to discuss your objectives?

Best regards,
Your Success Manager"""
            
        elif intervention_type == "Support Follow-up":
            return f"""{emoji} Hi {customer_name}!

We wanted to follow up on your recent support request.

Is everything resolved to your satisfaction? Anything else we can help with?

Best regards,
Your Support Team"""
            
        elif intervention_type == "Feedback Collection":
            return f"""{emoji} Hi {customer_name}!

Your feedback is incredibly valuable to us!

We'd love to hear about your experience and any suggestions for improvement.

Best regards,
Your Product Team"""
            
        else:  # Proactive Check-in
            return f"""{emoji} Hi {customer_name}!

Quick check-in - how are things going with our platform?

Any questions or anything we can help you with?

Best regards,
Your Success Team"""


class NotificationManager:
    """Manages both email and WhatsApp notifications."""
    
    def __init__(self):
        """Initialize notification manager with environment variables."""
        self.email_notifier = EmailNotifier(
            os.getenv("EMAIL_ADDRESS"),
            os.getenv("EMAIL_PASSWORD")
        )
        
        self.whatsapp_notifier = WhatsAppNotifier(
            os.getenv("TWILIO_ACCOUNT_SID"),
            os.getenv("TWILIO_AUTH_TOKEN"),
            os.getenv("TWILIO_WHATSAPP_FROM")
        )
    
    def send_intervention_notification(self, 
                                     customer_data: Dict,
                                     intervention_type: str,
                                     urgency: str = "Medium",
                                     channels: List[str] = ["email"]) -> Dict:
        """
        Send intervention notification through specified channels.
        
        Args:
            customer_data: Dictionary with customer information
            intervention_type: Type of intervention
            urgency: Urgency level
            channels: List of channels to use (email, whatsapp)
            
        Returns:
            Dictionary with notification results
        """
        results = {
            "customer_id": customer_data.get("id"),
            "customer_name": customer_data.get("name"),
            "intervention_type": intervention_type,
            "channels_attempted": channels,
            "results": {}
        }
        
        # Send email notification
        if "email" in channels and customer_data.get("email"):
            email_success = self.email_notifier.send_intervention_email(
                customer_data["email"],
                customer_data["name"],
                intervention_type,
                urgency
            )
            results["results"]["email"] = {
                "success": email_success,
                "address": customer_data["email"]
            }
        
        # Send WhatsApp notification
        if "whatsapp" in channels and customer_data.get("phone"):
            whatsapp_success = self.whatsapp_notifier.send_intervention_whatsapp(
                customer_data["phone"],
                customer_data["name"],
                intervention_type,
                urgency
            )
            results["results"]["whatsapp"] = {
                "success": whatsapp_success,
                "number": customer_data["phone"]
            }
        
        return results
    
    def send_bulk_interventions(self, 
                               customers_df: pd.DataFrame,
                               intervention_column: str = "recommended_intervention",
                               urgency_column: str = "intervention_urgency") -> List[Dict]:
        """
        Send bulk intervention notifications to multiple customers.
        
        Args:
            customers_df: DataFrame with customer data and intervention recommendations
            intervention_column: Column name containing intervention types
            urgency_column: Column name containing urgency levels
            
        Returns:
            List of notification results
        """
        results = []
        
        for _, customer in customers_df.iterrows():
            if customer.get(intervention_column) and customer.get(intervention_column) != "None":
                result = self.send_intervention_notification(
                    customer.to_dict(),
                    customer[intervention_column],
                    customer.get(urgency_column, "Medium"),
                    ["email", "whatsapp"]
                )
                results.append(result)
        
        return results
