import logging
from google_sheets_manager.auth import get_credentials
from google_sheets_manager.client import get_drive_service, get_spreadsheets_list
from pathlib import Path

# Global variables
ROOT_DIR = Path(__file__).parent.parent.parent
CONFIG_DIR = ROOT_DIR / "config"
TOKEN_FILE = CONFIG_DIR / "token.json"
CREDENTIALS_FILE = CONFIG_DIR / "credentials.json"

def setup_logging(level=logging.INFO):
    """Configure logging for the application."""
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

def main():
    setup_logging(level=logging.DEBUG)
    logger = logging.getLogger(__name__)

    logger.info("Starting Google Sheets Manager")

    try:
        logger.info("Obtaining credentials")
        creds = get_credentials(token_file=TOKEN_FILE, client_secrets_file=CREDENTIALS_FILE)
        logger.info("Obtaining Google Drive service")
        service = get_drive_service(creds)
        if service:
            logger.info("Fetching spreadsheets list...")
            spreadsheets = get_spreadsheets_list(service, page_size=20)
            for sheet in spreadsheets:
                logger.info(f"Spreadsheet ID: {sheet['id']}, Name: {sheet['name']}")
    except Exception as e:
        logger.error(f"An error occurred in main: {e}")

if __name__ == "__main__":
    main()