# Google Sheets Manager

A Python application to manage and clean up Google Sheets associated with an authenticated user, featuring a Streamlit front-end.

## Project Structure

- `src/google_sheets_manager`: Core logic for Google Sheets API interaction.
- `src/ui`: Streamlit user interface code.
- `config`: Configuration files.
- `tests`: Unit and integration tests.

## Setup

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd google-sheets-manager
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv venv
    # Windows
    .\venv\Scripts\activate
    # Unix/MacOS
    source venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Environment Variables:**
    Copy `.env.example` to `.env` and fill in the required values.
    ```bash
    cp .env.example .env
    ```

5.  **Google Cloud Credentials:**
    Place your `credentials.json` (OAuth 2.0 Client ID) in the `config/` directory or as specified in your environment variables.

## Running the Application

To start the Streamlit application:

```bash
streamlit run src/ui/app.py
```
