#!/usr/bin/env python3
"""
Backend API tests for BOOKERVERSE Phase 5
Tests: Rankings system, #1 Contender matches, and regression tests
"""
import requests
import sys
from datetime import datetime

BASE_URL = "https://wrestling-revamp.preview.emergentagent.com/api"

class BookerverseAPITester:
    def __init__(self):
        self.session = requests.Session()  # Use session to maintain cookies
        self.tests_run = 0
        self.tests_passed = 0
        self.failures = []
        self.state = None

    def log(self, msg, level="INFO"):
        prefix = {"INFO": "ℹ️", "PASS": "✅", "FAIL": "❌", "WARN": "⚠️"}
        print(f"{prefix.get(level, '•')} {msg}")

    def run_test(self, name, method, endpoint, expected_status, data=None, check_fn=None):
        """Run a single API test with optional validation function"""
        url = f"{BASE_URL}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        self.log(f"Testing {name}...", "INFO")
        
        try:
            if method == 'GET':
                response = self.session.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = self.session.post(url, json=data, headers=headers, timeout=10)
            elif method == 'PUT':
                response = self.session.put(url, json=data, headers=headers, timeout=10)
            else:
                raise ValueError(f"Unsupported method: {method}")

            success = response.status_code == expected_status
            
            if success and check_fn:
                try:
                    result = response.json() if response.text else {}
                    check_result = check_fn(result)
                    if not check_result:
                        success = False
                        self.failures.append(f"{name}: Validation failed")
                        self.log(f"Failed - Validation check failed", "FAIL")
                except Exception as e:
                    success = False
                    self.failures.append(f"{name}: Validation error - {str(e)}")
                    self.log(f"Failed - Validation error: {str(e)}", "FAIL")
            
            if success:
                self.tests_passed += 1
                self.log(f"Passed - Status: {response.status_code}", "PASS")
                return True, response.json() if response.text else {}
            else:
                self.failures.append(f"{name}: Expected {expected_status}, got {response.status_code}")
                self.log(f"Failed - Expected {expected_status}, got {response.status_code}", "FAIL")
                if response.text:
                    try:
                        err = response.json()
                        self.log(f"  Error: {err.get('detail', err)}", "WARN")
                    except:
                        self.log(f"  Response: {response.text[:200]}", "WARN")
                return False, {}

        except Exception as e:
            self.failures.append(f"{name}: Exception - {str(e)}")
            self.log(f"Failed - Error: {str(e)}", "FAIL")
            return False, {}

    def test_login(self):
        """Test login with booker1@test.com"""
        self.log("\n=== AUTHENTICATION ===", "INFO")
        success, response = self.run_test(
            "Login",
            "POST",
            "auth/login",
            200,
            data={"email": "booker1@test.com", "password": "test123"}
        )
        if success:
            # Cookies are automatically stored in session
            self.log("Login successful - cookies stored in session", "PASS")
            return True
        return False

    def test_get_state(self):
        """Test GET /api/game/state and validate Phase 5 fields"""
        self.log("\n=== GAME STATE & RANKINGS ===", "INFO")
        
        def validate_state(data):
            # Check roster has rank fields
            if not data.get("roster"):
                self.log("No roster found", "FAIL")
                return False
            
            signed_wrestlers = [w for w in data["roster"] if not w.get("is_locked")]
            if not signed_wrestlers:
                self.log("No signed wrestlers found", "WARN")
                return True  # Not a failure, just empty
            
            # Check each signed wrestler has rank, rank_score, momentum
            for w in signed_wrestlers:
                if "rank" not in w:
                    self.log(f"Wrestler {w.get('name')} missing 'rank' field", "FAIL")
                    return False
                if "rank_score" not in w:
                    self.log(f"Wrestler {w.get('name')} missing 'rank_score' field", "FAIL")
                    return False
                if "momentum" not in w:
                    self.log(f"Wrestler {w.get('name')} missing 'momentum' field", "FAIL")
                    return False
                
                # Rank should be > 0 for signed wrestlers
                if w["rank"] <= 0:
                    self.log(f"Wrestler {w.get('name')} has invalid rank: {w['rank']}", "FAIL")
                    return False
            
            # Check belts have contender_id field
            belts = data.get("belts", [])
            for belt in belts:
                if "contender_id" not in belt:
                    self.log(f"Belt {belt.get('name')} missing 'contender_id' field", "FAIL")
                    return False
            
            self.log(f"Found {len(signed_wrestlers)} signed wrestlers with proper ranking fields", "PASS")
            self.log(f"Found {len(belts)} belts with contender_id field", "PASS")
            return True
        
        success, response = self.run_test(
            "Get Game State",
            "GET",
            "game/state",
            200,
            check_fn=validate_state
        )
        
        if success:
            self.state = response
            return True
        return False

    def test_contender_match_validation(self):
        """Test #1 Contender match booking validation (PPV week requirement)"""
        self.log("\n=== #1 CONTENDER MATCH VALIDATION ===", "INFO")
        
        if not self.state:
            self.log("No state available, skipping contender tests", "WARN")
            return False
        
        current_week = self.state.get("week", 1)
        is_ppv_week = (current_week % 4 == 0)
        
        self.log(f"Current week: {current_week}, PPV week: {is_ppv_week}", "INFO")
        
        # Get a singles belt
        belts = self.state.get("belts", [])
        singles_belts = [b for b in belts if b.get("type") != "tag"]
        
        if not singles_belts:
            self.log("No singles belts found, skipping contender tests", "WARN")
            return True
        
        belt_id = singles_belts[0]["id"]
        
        # Get signed wrestlers
        signed = [w for w in self.state.get("roster", []) if not w.get("is_locked")]
        if len(signed) < 2:
            self.log("Not enough signed wrestlers, skipping contender tests", "WARN")
            return True
        
        # Try to book a #1 contender match
        match_data = {
            "segments": [{
                "type": "match",
                "stipulation": "Singles",
                "side_a": [signed[0]["id"]],
                "side_b": [signed[1]["id"]],
                "contender_for": belt_id,
                "belt_id": None,
                "scripted_winner": None
            }]
        }
        
        if is_ppv_week:
            # Should succeed on PPV week
            success, _ = self.run_test(
                "Book #1 Contender Match (PPV Week - Should Succeed)",
                "POST",
                "game/book-show",
                200,
                data=match_data
            )
            return success
        else:
            # Should fail on non-PPV week
            success, response = self.run_test(
                "Book #1 Contender Match (Non-PPV Week - Should Fail)",
                "POST",
                "game/book-show",
                400,
                data=match_data
            )
            
            # Check error message mentions PPV
            if success:
                detail = response.get("detail", "")
                if "PPV" in detail or "ppv" in detail.lower():
                    self.log(f"Correct error message: {detail}", "PASS")
                    return True
                else:
                    self.log(f"Error message doesn't mention PPV: {detail}", "WARN")
                    return True
            return success

    def test_advance_to_ppv_week(self):
        """Advance weeks until we reach a PPV week"""
        self.log("\n=== ADVANCING TO PPV WEEK ===", "INFO")
        
        if not self.state:
            self.log("No state available", "FAIL")
            return False
        
        current_week = self.state.get("week", 1)
        
        # If already on PPV week, we're good
        if current_week % 4 == 0:
            self.log(f"Already on PPV week {current_week}", "PASS")
            return True
        
        # Calculate how many weeks to advance
        weeks_to_ppv = 4 - (current_week % 4)
        self.log(f"Need to advance {weeks_to_ppv} weeks to reach PPV", "INFO")
        
        # Get signed wrestlers for booking
        signed = [w for w in self.state.get("roster", []) if not w.get("is_locked")]
        if len(signed) < 2:
            self.log("Not enough signed wrestlers to book matches", "WARN")
            return False
        
        # Advance weeks
        for i in range(weeks_to_ppv):
            # Book a simple match
            match_data = {
                "segments": [{
                    "type": "match",
                    "stipulation": "Singles",
                    "side_a": [signed[0]["id"]],
                    "side_b": [signed[1]["id"]],
                    "belt_id": None,
                    "contender_for": None,
                    "scripted_winner": None
                }]
            }
            
            # Book the show
            success, _ = self.run_test(
                f"Book Show (Week {current_week + i})",
                "POST",
                "game/book-show",
                200,
                data=match_data
            )
            
            if not success:
                self.log(f"Failed to book show for week {current_week + i}", "FAIL")
                return False
            
            # Advance week
            success, response = self.run_test(
                f"Advance Week {current_week + i}",
                "POST",
                "game/advance-week",
                200
            )
            
            if not success:
                self.log(f"Failed to advance week {current_week + i}", "FAIL")
                return False
            
            # Update state
            if response.get("state"):
                self.state = response["state"]
        
        # Verify we're on PPV week now
        new_week = self.state.get("week", 1)
        if new_week % 4 == 0:
            self.log(f"Successfully reached PPV week {new_week}", "PASS")
            return True
        else:
            self.log(f"Failed to reach PPV week, at week {new_week}", "FAIL")
            return False

    def test_contender_match_on_ppv(self):
        """Test booking and running a #1 contender match on PPV week"""
        self.log("\n=== #1 CONTENDER MATCH ON PPV ===", "INFO")
        
        if not self.state:
            self.log("No state available", "FAIL")
            return False
        
        current_week = self.state.get("week", 1)
        if current_week % 4 != 0:
            self.log(f"Not on PPV week (week {current_week}), skipping", "WARN")
            return False
        
        # Get a singles belt
        belts = self.state.get("belts", [])
        singles_belts = [b for b in belts if b.get("type") != "tag"]
        
        if not singles_belts:
            self.log("No singles belts found", "WARN")
            return False
        
        belt = singles_belts[0]
        belt_id = belt["id"]
        belt_name = belt["name"]
        
        # Get signed wrestlers
        signed = [w for w in self.state.get("roster", []) if not w.get("is_locked")]
        if len(signed) < 2:
            self.log("Not enough signed wrestlers", "WARN")
            return False
        
        winner_id = signed[0]["id"]
        winner_name = signed[0]["name"]
        
        # Book a #1 contender match with scripted winner
        match_data = {
            "segments": [{
                "type": "match",
                "stipulation": "Singles",
                "side_a": [winner_id],
                "side_b": [signed[1]["id"]],
                "contender_for": belt_id,
                "belt_id": None,
                "scripted_winner": 0  # Side A wins
            }]
        }
        
        # Book the show
        success, _ = self.run_test(
            "Book #1 Contender Match on PPV",
            "POST",
            "game/book-show",
            200,
            data=match_data
        )
        
        if not success:
            return False
        
        # Advance week to run the show
        def validate_contender_result(data):
            show = data.get("show", {})
            results = show.get("results", [])
            
            if not results:
                self.log("No match results found", "FAIL")
                return False
            
            match_result = results[0]
            
            # Check is_contender_match flag
            if not match_result.get("is_contender_match"):
                self.log("Match not marked as contender match", "FAIL")
                return False
            
            # Check new_contender field
            new_contender = match_result.get("new_contender")
            if not new_contender:
                self.log("No new_contender field in result", "FAIL")
                return False
            
            self.log(f"New contender: {new_contender.get('wrestler')} for {new_contender.get('belt')}", "PASS")
            
            # Check state update
            state = data.get("state", {})
            updated_belt = next((b for b in state.get("belts", []) if b["id"] == belt_id), None)
            
            if not updated_belt:
                self.log("Belt not found in updated state", "FAIL")
                return False
            
            if updated_belt.get("contender_id") != winner_id:
                self.log(f"Belt contender_id not updated correctly. Expected {winner_id}, got {updated_belt.get('contender_id')}", "FAIL")
                return False
            
            self.log(f"Belt {belt_name} contender_id correctly set to {winner_name}", "PASS")
            
            # Check momentum boost
            winner = next((w for w in state.get("roster", []) if w["id"] == winner_id), None)
            if winner:
                momentum = winner.get("momentum", 0)
                self.log(f"Winner momentum: {momentum}", "INFO")
            
            return True
        
        success, response = self.run_test(
            "Run #1 Contender Match",
            "POST",
            "game/advance-week",
            200,
            check_fn=validate_contender_result
        )
        
        if success:
            self.state = response.get("state")
        
        return success

    def test_rankings_computation(self):
        """Test that rankings are computed correctly"""
        self.log("\n=== RANKINGS COMPUTATION ===", "INFO")
        
        if not self.state:
            success, response = self.run_test(
                "Get State for Rankings",
                "GET",
                "game/state",
                200
            )
            if success:
                self.state = response
            else:
                return False
        
        signed = [w for w in self.state.get("roster", []) if not w.get("is_locked")]
        
        if not signed:
            self.log("No signed wrestlers to rank", "WARN")
            return True
        
        # Check that ranks are sequential from 1
        ranks = sorted([w["rank"] for w in signed])
        expected_ranks = list(range(1, len(signed) + 1))
        
        if ranks != expected_ranks:
            self.log(f"Ranks not sequential. Expected {expected_ranks}, got {ranks}", "FAIL")
            return False
        
        self.log(f"Rankings are sequential 1-{len(signed)}", "PASS")
        
        # Check that rank_score exists and is numeric
        for w in signed:
            if not isinstance(w.get("rank_score"), (int, float)):
                self.log(f"Wrestler {w['name']} has invalid rank_score: {w.get('rank_score')}", "FAIL")
                return False
        
        self.log("All wrestlers have valid rank_score", "PASS")
        
        # Check that higher ranks have higher or equal scores
        sorted_by_rank = sorted(signed, key=lambda x: x["rank"])
        for i in range(len(sorted_by_rank) - 1):
            if sorted_by_rank[i]["rank_score"] < sorted_by_rank[i + 1]["rank_score"]:
                self.log(f"Rank order inconsistent: #{sorted_by_rank[i]['rank']} has lower score than #{sorted_by_rank[i+1]['rank']}", "FAIL")
                return False
        
        self.log("Rank scores are properly ordered", "PASS")
        return True

    def run_all_tests(self):
        """Run all tests in sequence"""
        self.log("=" * 60, "INFO")
        self.log("BOOKERVERSE PHASE 5 BACKEND TESTS", "INFO")
        self.log("=" * 60, "INFO")
        
        # Login first
        if not self.test_login():
            self.log("\n❌ Login failed, cannot continue tests", "FAIL")
            return False
        
        # Get initial state and validate Phase 5 fields
        if not self.test_get_state():
            self.log("\n❌ Failed to get game state", "FAIL")
            return False
        
        # Test rankings computation
        self.test_rankings_computation()
        
        # Test #1 contender match validation
        self.test_contender_match_validation()
        
        # Try to advance to PPV week if needed
        current_week = self.state.get("week", 1)
        if current_week % 4 != 0:
            self.test_advance_to_ppv_week()
        
        # Test #1 contender match on PPV week
        if self.state and self.state.get("week", 1) % 4 == 0:
            self.test_contender_match_on_ppv()
        
        return True

    def print_summary(self):
        """Print test summary"""
        self.log("\n" + "=" * 60, "INFO")
        self.log("TEST SUMMARY", "INFO")
        self.log("=" * 60, "INFO")
        self.log(f"Tests Run: {self.tests_run}", "INFO")
        self.log(f"Tests Passed: {self.tests_passed}", "PASS")
        self.log(f"Tests Failed: {self.tests_run - self.tests_passed}", "FAIL" if self.tests_run > self.tests_passed else "INFO")
        
        if self.failures:
            self.log("\nFailed Tests:", "FAIL")
            for failure in self.failures:
                self.log(f"  - {failure}", "FAIL")
        
        success_rate = (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0
        self.log(f"\nSuccess Rate: {success_rate:.1f}%", "INFO")
        
        return self.tests_passed == self.tests_run


def main():
    tester = BookerverseAPITester()
    tester.run_all_tests()
    success = tester.print_summary()
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
