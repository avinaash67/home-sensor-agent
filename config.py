from dotenv import load_dotenv # dotenv module is used to load environment variables from a .env file
import os # os module is used to access environment variables

load_dotenv()  # Load environment variables from .env file

def get_api_key():
    # Read GEMINI_API_KEY from the environment
    api_key = os.getenv("GEMINI_API_KEY")
    # return the key
    return api_key


if __name__ == "__main__":
    try:
        api_key = get_api_key()
        print(f"Last 4 characters of the API key: {api_key[-4:]}")     
    except ValueError as e:
        print(f"Error: {e}")
    except TypeError as e:
        print(f"Type Error: {e}")
