from supabase import Client, create_client
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

load_dotenv()

supabase_key = os.getenv("SUPABASE_KEY")
supabase_url = os.getenv("SUPABASE_URL")
datebase_url = os.getenv("DATABASE_URL")

supabase_client: Client = create_client(
    supabase_key=supabase_key,
    supabase_url=supabase_url
)

engine = create_engine(
    url=datebase_url
)

session = sessionmaker(
    autoflush= False,
    autocommit = False,
    bind= engine
)

