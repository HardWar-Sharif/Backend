"""Google Sheets service for purchase notifications"""
import os
import json
import logging

# Try to import Google packages, but handle cases where they're not installed
try:
    from google.oauth2 import service_account
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False

from django.conf import settings

logger = logging.getLogger(__name__)

class GoogleSheetsService:
    """Service for interacting with Google Sheets API"""
    
    def __init__(self):
        self.spreadsheet_id = os.getenv('GOOGLE_SHEET_ID')
        self.creds = None
        self.service = None
        self._setup_service()
    
    def _setup_service(self):
        """Setup the Google Sheets API service"""
        if not GOOGLE_AVAILABLE:
            logger.warning("Google API packages not installed. Google Sheets integration disabled.")
            return
            
        try:
            # Check if credentials file path is set
            creds_file = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
            
            if not creds_file or not os.path.exists(creds_file):
                logger.warning("Google credentials file not found or not configured")
                return
            
            # Load credentials from the service account file
            self.creds = service_account.Credentials.from_service_account_file(
                creds_file,
                scopes=['https://www.googleapis.com/auth/spreadsheets']
            )
            
            # Build the service
            self.service = build('sheets', 'v4', credentials=self.creds)
            
        except Exception as e:
            logger.error(f"Error setting up Google Sheets service: {str(e)}")
    
    def add_purchase_notification(self, team_name, component_name, quantity):
        """
        Add a new purchase notification to the Google Sheet
        
        Args:
            team_name (str): The name of the team
            component_name (str): The name of the component
            quantity (int): The quantity purchased
        
        Returns:
            bool: True if successful, False otherwise
        """
        if not GOOGLE_AVAILABLE:
            logger.warning("Google API packages not installed. Purchase notification not sent to Google Sheets.")
            # Log the purchase for debugging
            logger.info(f"PURCHASE: Team: {team_name}, Component: {component_name}, Quantity: {quantity}, Delivered: FALSE")
            return False
            
        if not self.service or not self.spreadsheet_id:
            logger.warning("Google Sheets service not properly configured")
            # Log the purchase for debugging
            logger.info(f"PURCHASE: Team: {team_name}, Component: {component_name}, Quantity: {quantity}, Delivered: FALSE")
            return False
        
        try:
            # Prepare the values to be inserted
            values = [
                [
                    team_name,
                    component_name,
                    quantity,
                    "FALSE"  # delivered status is initially False
                ]
            ]
            
            body = {
                'values': values
            }
            
            # Append to the sheet - assumes the first sheet in the spreadsheet
            result = self.service.spreadsheets().values().append(
                spreadsheetId=self.spreadsheet_id,
                range='Sheet1!A:D',  # Adjust based on your sheet name
                valueInputOption='RAW',
                insertDataOption='INSERT_ROWS',
                body=body
            ).execute()
            
            logger.info(f"Purchase notification added to Google Sheet: {result.get('updates', {}).get('updatedCells')} cells updated")
            return True
            
        except Exception as e:
            logger.error(f"Error adding purchase notification to Google Sheet: {str(e)}")
            # Log the purchase for debugging
            logger.info(f"PURCHASE: Team: {team_name}, Component: {component_name}, Quantity: {quantity}, Delivered: FALSE")
            return False 