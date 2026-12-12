"""One-time first-administrator bootstrap command."""
import os
from sam_runtime.config import Settings
from sam_runtime.reviewer_auth import create_first_admin

def main():
    settings=Settings.from_env()
    username=os.environ.get("SAM_REVIEW_ADMIN_USERNAME","")
    display=os.environ.get("SAM_REVIEW_ADMIN_DISPLAY_NAME","")
    password=os.environ.get("SAM_REVIEW_ADMIN_PASSWORD","")
    if not all((username,display,password)):
        raise SystemExit("Set SAM_REVIEW_ADMIN_USERNAME, SAM_REVIEW_ADMIN_DISPLAY_NAME, and SAM_REVIEW_ADMIN_PASSWORD")
    user_id=create_first_admin(settings.database_url,username=username,display_name=display,password=password)
    print(f"Initial reviewer administrator created: {user_id}")

if __name__=="__main__": main()
