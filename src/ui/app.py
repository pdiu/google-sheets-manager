import streamlit as st
import os
import sys

# Add the parent directory to the path so we can import the google_sheets_manager package
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from google_sheets_manager.auth import get_credentials
from google_sheets_manager.client import get_drive_service, get_spreadsheets_list, delete_spreadsheet

# Configuration paths - adjust these based on your project structure
CONFIG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "config")
TOKEN_FILE = os.path.join(CONFIG_DIR, "token.json")
CREDENTIALS_FILE = os.path.join(CONFIG_DIR, "credentials.json")


def init_session_state():
    """Initialize session state variables."""
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    if "credentials" not in st.session_state:
        st.session_state.credentials = None
    if "spreadsheets" not in st.session_state:
        st.session_state.spreadsheets = []
    if "delete_confirmation" not in st.session_state:
        st.session_state.delete_confirmation = None


def check_existing_auth():
    """Check if valid credentials already exist."""
    if os.path.exists(TOKEN_FILE):
        try:
            creds = get_credentials(token_file=TOKEN_FILE, client_secrets_file=CREDENTIALS_FILE)
            if creds and creds.valid:
                st.session_state.credentials = creds
                st.session_state.authenticated = True
                return True
        except Exception:
            pass
    return False


def authenticate():
    """Handle the authentication flow."""
    try:
        creds = get_credentials(token_file=TOKEN_FILE, client_secrets_file=CREDENTIALS_FILE)
        if creds and creds.valid:
            st.session_state.credentials = creds
            st.session_state.authenticated = True
            return True
        else:
            st.error("Failed to obtain valid credentials.")
            return False
    except FileNotFoundError:
        st.error(f"Credentials file not found at {CREDENTIALS_FILE}. Please ensure it exists.")
        return False
    except Exception as e:
        st.error(f"Authentication failed: {str(e)}")
        return False


def fetch_spreadsheets(page_size=10):
    """Fetch spreadsheets from Google Drive."""
    if st.session_state.credentials:
        service = get_drive_service(st.session_state.credentials)
        if service:
            spreadsheets = get_spreadsheets_list(service, page_size=page_size)
            st.session_state.spreadsheets = spreadsheets if spreadsheets else []
            return True
    return False


def handle_delete(sheet_id: str, sheet_name: str):
    """Handle the delete action for a spreadsheet."""
    if st.session_state.credentials:
        service = get_drive_service(st.session_state.credentials)
        if service:
            success = delete_spreadsheet(service, sheet_id)
            if success:
                st.session_state.spreadsheets = [
                    s for s in st.session_state.spreadsheets if s.get('id') != sheet_id
                ]
                st.session_state.delete_confirmation = None
                st.success(f"Successfully deleted '{sheet_name}'")
                return True
            else:
                st.error(f"Failed to delete '{sheet_name}'")
    return False


def display_spreadsheets():
    """Display the list of spreadsheets in a nice format."""
    spreadsheets = st.session_state.spreadsheets
    
    if not spreadsheets:
        st.info("No spreadsheets found in your Google Drive.")
        return
    
    # Display each spreadsheet
    for sheet in spreadsheets:
        sheet_id = sheet.get('id', 'N/A')
        sheet_name = sheet.get('name', 'Unnamed')
        
        with st.container():
            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                # Display name with ID in tooltip to save vertical space
                st.markdown(f"**{sheet_name}**", help=f"ID: {sheet_id}")
            with col2:
                sheet_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}"
                st.link_button("Open", sheet_url, use_container_width=True)
            with col3:
                # Compact delete button
                if st.button("🗑️", key=f"delete_{sheet_id}", use_container_width=True, help="Delete Spreadsheet"):
                    st.session_state.delete_confirmation = sheet_id
            
            # Show confirmation dialog if this sheet is marked for deletion
            if st.session_state.delete_confirmation == sheet_id:
                st.warning(f"⚠️ Are you sure you want to delete '{sheet_name}'? This action cannot be undone.")
                confirm_col1, confirm_col2 = st.columns(2)
                with confirm_col1:
                    if st.button("✅ Yes, Delete", key=f"confirm_{sheet_id}", use_container_width=True, type="primary"):
                        handle_delete(sheet_id, sheet_name)
                        st.rerun()
                with confirm_col2:
                    if st.button("❌ Cancel", key=f"cancel_{sheet_id}", use_container_width=True):
                        st.session_state.delete_confirmation = None
                        st.rerun()
            
            # Compact divider
            st.markdown("<hr style='margin: 0.25em 0; opacity: 0.2;'>", unsafe_allow_html=True)


def logout():
    """Clear authentication and reset session state."""
    st.session_state.authenticated = False
    st.session_state.credentials = None
    st.session_state.spreadsheets = []
    # Optionally remove the token file
    if os.path.exists(TOKEN_FILE):
        os.remove(TOKEN_FILE)


def main():
    st.set_page_config(
        page_title="Google Sheets Manager",
        page_icon="📊",
        layout="centered"
    )
    
    init_session_state()
    
    st.title("📊 Google Sheets Manager")
    st.write("Manage your Google Sheets with ease.")
    
    # Sidebar for authentication status and controls
    with st.sidebar:
        st.header("Authentication")
        
        if st.session_state.authenticated:
            st.success("✅ Authenticated")
            if st.button("Logout", use_container_width=True):
                logout()
                st.rerun()
        else:
            st.warning("⚠️ Not authenticated")
            
            # Check for existing valid token
            if st.button("Check Existing Auth", use_container_width=True):
                if check_existing_auth():
                    st.rerun()
                else:
                    st.info("No valid existing credentials found.")
            
            st.divider()
            
            st.info(
                "Click 'Authenticate' to sign in with your Google account. "
                "A browser window will open for authentication."
            )
            if st.button("🔐 Authenticate", use_container_width=True, type="primary"):
                with st.spinner("Authenticating..."):
                    if authenticate():
                        st.rerun()
    
    # Main content area
    if st.session_state.authenticated:
        st.header("Your Spreadsheets")
        
        # Controls for fetching spreadsheets
        col1, col2 = st.columns([2, 1])
        with col1:
            page_size = st.slider("Number of spreadsheets to fetch", min_value=5, max_value=50, value=10)
        with col2:
            st.write("")  # Spacing
            st.write("")  # Spacing
            if st.button("🔄 Refresh", use_container_width=True):
                with st.spinner("Fetching spreadsheets..."):
                    fetch_spreadsheets(page_size=page_size)
        
        # Auto-fetch on first load if authenticated
        if not st.session_state.spreadsheets:
            with st.spinner("Loading your spreadsheets..."):
                fetch_spreadsheets(page_size=page_size)
        
        # Display the spreadsheets
        display_spreadsheets()
        
    else:
        st.info("👈 Please authenticate using the sidebar to view your Google Sheets.")
        
        # Show some helpful information
        with st.expander("ℹ️ How to use this app"):
            st.markdown("""
            1. **Authenticate**: Click the 'Authenticate' button in the sidebar
            2. **Sign in**: A browser window will open for Google sign-in
            3. **Grant access**: Allow the app to view your Google Drive files
            4. **View spreadsheets**: Once authenticated, your spreadsheets will be displayed
            
            **Note**: This app only requests read-only access to your Google Drive metadata.
            """)


if __name__ == "__main__":
    main()
