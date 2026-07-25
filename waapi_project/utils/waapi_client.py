# project/waapi_project/utils/waapi_client.py
import os
import requests
from dotenv import load_dotenv
import logging
load_dotenv()
# Set up logger
logger = logging.getLogger(__name__)

BASE_URL = os.getenv("WAAPI_BASE_URL")
INSTANCE_ID = os.getenv("WAAPI_INSTANCE_ID")
TOKEN = os.getenv("WAAPI_TOKEN")

# BASE_URL = f"https://waapi.app/api/v1/instances/{INSTANCE_ID}/"
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json",
    "Accept": "application/json"
}

def send_text_message(phone_number: str, message: str, reference_id: str = "not ai generated"):

    if "@c.us" not in phone_number:
        chat_id = f"{phone_number}@c.us"
    else:
        chat_id = phone_number

    payload = {
        "to": chat_id,
        "body": message,
        "type": "text",
        "token": TOKEN,
        'referenceId': reference_id,  # Optional, can be used to track AI-generated messages
    }

    func_url = BASE_URL + "messages/chat"
    try:
        print("Sending payload:", payload)  # Optional debug
        response = requests.post(func_url, headers=HEADERS, json=payload)
        response.raise_for_status()
        print(f"Response status: {response.status_code}, Response body: {response.text}, response: {response}")  # Optional debug
        try:
            return response.json()
        except requests.JSONDecodeError:
            return {"error": "Invalid JSON response"}
    except requests.RequestException as e:
        return {"error": str(e)}

    except Exception as e:
        return {"error": str(e)}





def fetch_messages_from_chat(phone_number: str, limit: int = 10):
    payload = {
        "chatId": f"{phone_number}@c.us",
        "limit": limit
    }

    func_url = f"{BASE_URL}/client/action/fetch-messages"

    try:
        # Use POST method instead of GET if the API expects a POST request
        response = requests.post(func_url, headers=HEADERS, json=payload)
        logger.info(f"Response status: {response.status_code}, Response body: {response.text}")
        response.raise_for_status()

        try:
            return response.json()
        except requests.JSONDecodeError:
            return {"error": "Invalid JSON response from the server"}

    except requests.RequestException as e:
        logger.error(f"Request exception: {str(e)}")
        return {"error": str(e)}

