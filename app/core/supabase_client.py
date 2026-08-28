from supabase import create_client

from app.core.config import settings

settings.validate()

# One client, created once, shared by all the routes.
# This uses the anon key, so it can only do what a normal browser client could:
# sign people up, sign them in, and ask Supabase to check a token.
supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
