import os
import sys

from dotenv import load_dotenv

load_dotenv()


class Settings:
    SUPABASE_URL = os.getenv("SUPABASE_URL", "")
    SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")
    PORT = int(os.getenv("PORT", "8000"))

    def validate(self):
        # Better to crash now with a clear message than to crash later on the
        # first request with a confusing one.
        missing = [
            k for k in ("SUPABASE_URL", "SUPABASE_KEY") if not getattr(self, k)
        ]
        if missing:
            print("Missing env vars: " + ", ".join(missing), file=sys.stderr)
            print("Copy .env.example to .env and fill in your Supabase values.", file=sys.stderr)
            sys.exit(1)


settings = Settings()
