"""
Alerts — send notifications when signals trigger.
Discord webhook is free and works great. Twilio is if you want actual SMS.
"""
import requests
import config


def send_discord(message: str):
    if not config.DISCORD_WEBHOOK:
        return
    requests.post(config.DISCORD_WEBHOOK, json={"content": message}, timeout=5)


def send_sms(message: str):
    if not all([config.TWILIO_SID, config.TWILIO_TOKEN, config.TWILIO_FROM, config.TWILIO_TO]):
        return
    from twilio.rest import Client
    client = Client(config.TWILIO_SID, config.TWILIO_TOKEN)
    client.messages.create(body=message, from_=config.TWILIO_FROM, to=config.TWILIO_TO)


def alert(message: str):
    """Send to all configured channels."""
    print(f"[ALERT] {message}")
    try:
        send_discord(message)
    except Exception as e:
        print(f"Discord failed: {e}")
    try:
        send_sms(message)
    except Exception as e:
        print(f"SMS failed: {e}")
