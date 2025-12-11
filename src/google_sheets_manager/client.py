import logging
from typing import List
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

logger = logging.getLogger(__name__)

def get_drive_service(credentials):
    """Builds and returns the Google Sheets API service."""
    try:
        logger.info("Building Google Drive service")
        service = build('drive', 'v3', credentials=credentials)
        return service
    except HttpError as e:
        logger.error(f"An error occurred while building the Drive service: {e}")
        return None
    
def get_spreadsheets_list(service, page_size=10) -> List[dict]:
    """
    Docstring for get_spreadsheets_list
    
    :param page_size: Description
    """
    try:
        logger.info("Fetching list of spreadsheets")
        results = (
            service.files()
            .list(
                pageSize = page_size
                , fields = "nextPageToken, files(id, name)"
                , q="mimeType='application/vnd.google-apps.spreadsheet'"
            )
            .execute()
        )
        items = results.get('files', [])

        if not items:
            logger.info("No spreadsheets found.")
            return []
        
        return items
    
    except HttpError as e:
        logger.error(f"An error occurred while fetching spreadsheets: {e}")
        return []


def delete_spreadsheet(service, file_id: str) -> bool:
    """
    Delete a spreadsheet from Google Drive.
    
    :param service: The Google Drive service instance
    :param file_id: The ID of the spreadsheet to delete
    :return: True if deletion was successful, False otherwise
    """
    try:
        logger.info(f"Deleting spreadsheet with ID: {file_id}")
        service.files().delete(fileId=file_id).execute()
        logger.info(f"Successfully deleted spreadsheet: {file_id}")
        return True
    except HttpError as e:
        logger.error(f"An error occurred while deleting spreadsheet: {e}")
        return False