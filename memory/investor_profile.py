"""
Long-term investor profile storage (SQLite).

Stores and retrieves investor preferences: name, investment interests,
preferred industries, risk profile, and frequently researched companies.
"""

import json
import sqlite3
from pathlib import Path
from typing import Optional

from models.schemas import InvestorProfile
from config.settings import get_settings


class InvestorProfileStore:
    """CRUD operations for investor profiles in SQLite."""

    TABLE_DDL = """
        CREATE TABLE IF NOT EXISTS investor_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            investor_name TEXT UNIQUE NOT NULL,
            investment_interests TEXT DEFAULT '[]',
            preferred_industries TEXT DEFAULT '[]',
            risk_profile TEXT DEFAULT 'moderate',
            frequently_researched TEXT DEFAULT '[]',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """

    def __init__(self, settings=None):
        self.settings = settings or get_settings()
        self.settings.ensure_directories()
        self.db_path = self.settings.profiles_db_path
        self._init_db()

    def _init_db(self) -> None:
        """Create the profiles table if it doesn't exist."""
        conn = sqlite3.connect(self.db_path)
        conn.execute(self.TABLE_DDL)
        conn.commit()
        conn.close()

    def _get_conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    # ── Read ────────────────────────────────────────────────────────────

    def get_profile(self, investor_name: str) -> Optional[InvestorProfile]:
        """Retrieve a profile by investor name."""
        conn = self._get_conn()
        row = conn.execute(
            "SELECT * FROM investor_profiles WHERE investor_name = ?",
            (investor_name,),
        ).fetchone()
        conn.close()

        if not row:
            return None

        return InvestorProfile(
            investor_name=row["investor_name"],
            investment_interests=json.loads(row["investment_interests"]),
            preferred_industries=json.loads(row["preferred_industries"]),
            risk_profile=row["risk_profile"],
            frequently_researched=json.loads(row["frequently_researched"]),
        )

    def list_profiles(self) -> list[InvestorProfile]:
        """Return all stored investor profiles."""
        conn = self._get_conn()
        rows = conn.execute(
            "SELECT * FROM investor_profiles ORDER BY investor_name"
        ).fetchall()
        conn.close()

        return [
            InvestorProfile(
                investor_name=row["investor_name"],
                investment_interests=json.loads(row["investment_interests"]),
                preferred_industries=json.loads(row["preferred_industries"]),
                risk_profile=row["risk_profile"],
                frequently_researched=json.loads(row["frequently_researched"]),
            )
            for row in rows
        ]

    # ── Create / Update ────────────────────────────────────────────────

    def save_profile(self, profile: InvestorProfile) -> None:
        """Insert or update an investor profile."""
        conn = self._get_conn()
        conn.execute(
            """
            INSERT INTO investor_profiles
                (investor_name, investment_interests, preferred_industries,
                 risk_profile, frequently_researched, updated_at)
            VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(investor_name) DO UPDATE SET
                investment_interests = excluded.investment_interests,
                preferred_industries = excluded.preferred_industries,
                risk_profile = excluded.risk_profile,
                frequently_researched = excluded.frequently_researched,
                updated_at = CURRENT_TIMESTAMP
            """,
            (
                profile.investor_name,
                json.dumps(profile.investment_interests),
                json.dumps(profile.preferred_industries),
                profile.risk_profile,
                json.dumps(profile.frequently_researched),
            ),
        )
        conn.commit()
        conn.close()

    def update_researched_companies(
        self, investor_name: str, company: str
    ) -> None:
        """
        Add a company to the frequently_researched list if not already present.
        Creates a default profile if the investor doesn't exist.
        """
        profile = self.get_profile(investor_name)

        if profile is None:
            profile = InvestorProfile(
                investor_name=investor_name,
                frequently_researched=[company],
            )
        else:
            if company not in profile.frequently_researched:
                profile.frequently_researched.append(company)

        self.save_profile(profile)

    # ── Delete ──────────────────────────────────────────────────────────

    def delete_profile(self, investor_name: str) -> bool:
        """Delete a profile by name. Returns True if a row was deleted."""
        conn = self._get_conn()
        cursor = conn.execute(
            "DELETE FROM investor_profiles WHERE investor_name = ?",
            (investor_name,),
        )
        conn.commit()
        deleted = cursor.rowcount > 0
        conn.close()
        return deleted

    # ── Helpers ─────────────────────────────────────────────────────────

    def get_profile_context(self, investor_name: str) -> str:
        """
        Return a natural-language summary of the investor's profile
        suitable for injection into LLM system prompts.
        """
        profile = self.get_profile(investor_name)

        if not profile:
            return "No investor profile found. This appears to be a new user."

        parts = [f"Investor: {profile.investor_name}"]

        if profile.investment_interests:
            parts.append(f"Interests: {', '.join(profile.investment_interests)}")
        if profile.preferred_industries:
            parts.append(
                f"Preferred Industries: {', '.join(profile.preferred_industries)}"
            )
        parts.append(f"Risk Profile: {profile.risk_profile}")
        if profile.frequently_researched:
            parts.append(
                f"Frequently Researched: {', '.join(profile.frequently_researched)}"
            )

        return "\n".join(parts)
