import os.path
import logging
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

logger = logging.getLogger(__name__)

SCOPES = ["https://www.googleapis.com/auth/drive"]

def get_credentials(token_file="token.json", client_secrets_file="credentials.json"):
    """Gets valid user credentials from storage or initiates the OAuth flow."""
    creds = None
    if os.path.exists(token_file):
        logger.debug("Loading credentials from %s", token_file)
        try:
            creds = Credentials.from_authorized_user_file(token_file, SCOPES)
        except Exception as e:
            logger.warning(f"Failed to load token file {e}")
            creds = None
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            logger.info("Refreshing expired credentials")
            try:
                creds.refresh(Request())
            except Exception as e:
                logger.warning(f"Failed to refresh credentials: {e}. Re-initiating OAuth flow.")
        else:
            logger.info("Initiating OAuth flow")
            flow = InstalledAppFlow.from_client_secrets_file(client_secrets_file, SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open(token_file, "w") as token:
            token.write(creds.to_json())
            logger.debug("Saved credentials to %s", token_file)
            
    return creds