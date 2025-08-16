from twilio.rest import Client
from app import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_WHATSAPP_FROM, WHATSAPP_TO
client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

message = client.messages.create(
    body="Hello from your app!",
    from_=TWILIO_WHATSAPP_FROM,
    to=WHATSAPP_TO
)
print(message.sid)
