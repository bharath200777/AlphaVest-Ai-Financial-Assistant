"""
Tests for the memory layer: conversation memory and investor profiles.
"""

import os
import tempfile
import pytest

from models.schemas import InvestorProfile


class TestInvestorProfileStore:
    """Tests for the SQLite investor profile store."""

    @pytest.fixture
    def profile_store(self, tmp_path):
        """Create a profile store with a temporary SQLite database."""
        from config.settings import Settings
        from memory.investor_profile import InvestorProfileStore

        settings = Settings(
            sqlite_dir=str(tmp_path),
            openai_api_key="test-key",
        )
        return InvestorProfileStore(settings=settings)

    def test_save_and_get_profile(self, profile_store):
        profile = InvestorProfile(
            investor_name="John Doe",
            investment_interests=["tech", "energy"],
            preferred_industries=["Technology"],
            risk_profile="aggressive",
        )
        profile_store.save_profile(profile)

        retrieved = profile_store.get_profile("John Doe")
        assert retrieved is not None
        assert retrieved.investor_name == "John Doe"
        assert "tech" in retrieved.investment_interests
        assert retrieved.risk_profile == "aggressive"

    def test_get_nonexistent_profile(self, profile_store):
        result = profile_store.get_profile("Nobody")
        assert result is None

    def test_update_profile(self, profile_store):
        profile = InvestorProfile(investor_name="Jane", risk_profile="conservative")
        profile_store.save_profile(profile)

        # Update
        profile.risk_profile = "moderate"
        profile.investment_interests = ["healthcare"]
        profile_store.save_profile(profile)

        retrieved = profile_store.get_profile("Jane")
        assert retrieved.risk_profile == "moderate"
        assert "healthcare" in retrieved.investment_interests

    def test_list_profiles(self, profile_store):
        profile_store.save_profile(InvestorProfile(investor_name="Alice"))
        profile_store.save_profile(InvestorProfile(investor_name="Bob"))

        profiles = profile_store.list_profiles()
        assert len(profiles) == 2
        names = [p.investor_name for p in profiles]
        assert "Alice" in names
        assert "Bob" in names

    def test_delete_profile(self, profile_store):
        profile_store.save_profile(InvestorProfile(investor_name="ToDelete"))
        assert profile_store.delete_profile("ToDelete") is True
        assert profile_store.get_profile("ToDelete") is None

    def test_delete_nonexistent(self, profile_store):
        assert profile_store.delete_profile("Ghost") is False

    def test_update_researched_companies(self, profile_store):
        profile_store.update_researched_companies("NewUser", "Apple")
        profile = profile_store.get_profile("NewUser")
        assert "Apple" in profile.frequently_researched

        # Add another — no duplicates
        profile_store.update_researched_companies("NewUser", "Apple")
        profile = profile_store.get_profile("NewUser")
        assert profile.frequently_researched.count("Apple") == 1

        # Add different company
        profile_store.update_researched_companies("NewUser", "Google")
        profile = profile_store.get_profile("NewUser")
        assert "Google" in profile.frequently_researched

    def test_get_profile_context(self, profile_store):
        profile = InvestorProfile(
            investor_name="Context User",
            investment_interests=["bonds"],
            preferred_industries=["Finance"],
            risk_profile="conservative",
            frequently_researched=["JPMorgan"],
        )
        profile_store.save_profile(profile)

        context = profile_store.get_profile_context("Context User")
        assert "Context User" in context
        assert "bonds" in context
        assert "conservative" in context
        assert "JPMorgan" in context

    def test_get_context_no_profile(self, profile_store):
        context = profile_store.get_profile_context("Nobody")
        assert "No investor profile" in context
