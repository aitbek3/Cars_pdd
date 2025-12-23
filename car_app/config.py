from dotenv import load_dotenv
import os
import torch


load_dotenv()
SECRET_KEY = os.getenv('SECRET_KEY')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60
REFRESH_TOKEN_EXPIRE_DAYS = 3
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
