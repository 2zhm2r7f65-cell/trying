#!/usr/bin/env python3
"""
BOOKERVERSE Backend API Test Suite
Tests Phase 2 features: AI portraits, costume variants, and all existing functionality
"""
import requests
import sys
from datetime import datetime

# Public endpoint from frontend/.env
BASE_URL = "https://wrestling-revamp.preview.emergentagent.com/api"

class BookerverseAPITester:
    def __init__(self):
        self.base_url = BASE_URL
        self.session = requests.Session()  # Use session to persist cookies
        self.tests_run = 0
        self.tests_passed = 0
        self.user_id = None
        self.game_state = None

    def run_test(self, name, method, endpoint, expected_status, data=None, json_response=True):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        
        try:
            if method == 'GET':
                response = self.session.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                response = self.session.post(url, json=data, headers=headers, timeout=30)
            elif method == 'PUT':
                response = self.session.put(url, json=data, headers=headers, timeout=30)
            
            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                if json_response:
                    try:
                        return success, response.json()
                    except:
                        return success, {}
                else:
                    return success, response.content
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:200]}")
                return False, {}
        
        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_login(self, email, password):
        """Test login and store cookies"""
        success, response = self.run_test(
            "Login",
            "POST",
            "auth/login",
            200,
            data={"email": email, "password": password}
        )
        if success:
            self.user_id = response.get('id')
            # Store cookies from response
            print(f"   Logged in as: {response.get('email')}")
            return True
        return False

    def test_auth_me(self):
        """Test /api/auth/me endpoint"""
        success, response = self.run_test(
            "Auth Me",
            "GET",
            "auth/me",
            200
        )
        return success and response.get('email')

    def test_get_game_state(self):
        """Get game state"""
        success, response = self.run_test(
            "Get Game State",
            "GET",
            "game/state",
            200
        )
        if success:
            self.game_state = response
            print(f"   Week: {response.get('week')}, Cash: ${response.get('cash'):,}, Fans: {response.get('fans'):,}")
            print(f"   Roster size: {len(response.get('roster', []))}")
        return success

    def test_portrait_status(self):
        """Test GET /api/game/portrait-status"""
        success, response = self.run_test(
            "Portrait Status",
            "GET",
            "game/portrait-status",
            200
        )
        if success:
            ready = response.get('ready', 0)
            total = response.get('total', 0)
            pending = response.get('pending', [])
            print(f"   Portraits: {ready}/{total} ready, {len(pending)} pending")
            return True
        return False

    def test_portraits_ensure(self):
        """Test POST /api/game/portraits-ensure"""
        success, response = self.run_test(
            "Portraits Ensure",
            "POST",
            "game/portraits-ensure",
            200
        )
        if success:
            queued = response.get('queued', 0)
            print(f"   Queued {queued} portraits for generation")
            return True
        return False

    def test_portrait_image(self, slug):
        """Test GET /api/portraits/img/{slug}.png"""
        success, content = self.run_test(
            f"Portrait Image ({slug})",
            "GET",
            f"portraits/img/{slug}.png",
            200,
            json_response=False
        )
        if success and content:
            print(f"   Image size: {len(content)} bytes")
            return True
        return False

    def test_upgrade_wrestler(self):
        """Test wrestler upgrade"""
        if not self.game_state:
            print("❌ No game state available")
            return False
        
        # Find a signed wrestler
        signed = [w for w in self.game_state.get('roster', []) if not w.get('is_locked')]
        if not signed:
            print("❌ No signed wrestlers to upgrade")
            return False
        
        wrestler = signed[0]
        success, response = self.run_test(
            "Upgrade Wrestler",
            "POST",
            "game/upgrade",
            200,
            data={"wrestler_id": wrestler['id'], "stat": "pop"}
        )
        if success:
            print(f"   Upgraded {wrestler['name']}'s POP stat")
        return success

    def test_book_show(self):
        """Test booking a show"""
        if not self.game_state:
            print("❌ No game state available")
            return False
        
        # Find two signed wrestlers
        signed = [w for w in self.game_state.get('roster', []) if not w.get('is_locked')]
        if len(signed) < 2:
            print("❌ Need at least 2 signed wrestlers")
            return False
        
        segments = [{
            "type": "match",
            "stipulation": "Singles",
            "side_a": [signed[0]['id']],
            "side_b": [signed[1]['id']],
            "side_c": [],
            "belt_id": None,
            "scripted_winner": None
        }]
        
        success, response = self.run_test(
            "Book Show",
            "POST",
            "game/book-show",
            200,
            data={"segments": segments}
        )
        if success:
            print(f"   Booked match: {signed[0]['name']} vs {signed[1]['name']}")
        return success

    def test_advance_week(self):
        """Test advancing the week"""
        success, response = self.run_test(
            "Advance Week",
            "POST",
            "game/advance-week",
            200
        )
        if success:
            show = response.get('show', {})
            state = response.get('state', {})
            print(f"   Advanced to Week {state.get('week')}")
            print(f"   Show had {len(show.get('results', []))} segments")
        return success

    def test_shop_packs(self):
        """Test getting shop packs"""
        success, response = self.run_test(
            "Shop Packs",
            "GET",
            "shop/packs",
            200
        )
        if success:
            packs = response.get('packs', [])
            print(f"   Available packs: {len(packs)}")
        return success

    def test_shop_belts(self):
        """Test getting buyable belts"""
        success, response = self.run_test(
            "Shop Belts",
            "GET",
            "shop/belts",
            200
        )
        if success:
            presets = response.get('presets', [])
            print(f"   Available belts: {len(presets)}")
        return success

    def test_equip_costume(self):
        """Test equipping a costume variant"""
        if not self.game_state:
            print("❌ No game state available")
            return False
        
        # Find a wrestler with variants
        with_variants = [w for w in self.game_state.get('roster', []) 
                        if not w.get('is_locked') and w.get('variants') and len(w.get('variants', [])) > 0]
        
        if not with_variants:
            print("⚠️  No signed wrestlers with costume variants")
            return True  # Not a failure, just no data
        
        wrestler = with_variants[0]
        # Equip base look
        success, response = self.run_test(
            "Equip Costume (Base)",
            "POST",
            "game/equip-costume",
            200,
            data={"wrestler_id": wrestler['id'], "variant_index": -1}
        )
        if success:
            print(f"   Equipped base look for {wrestler['name']}")
        return success

    def test_stock_trade(self):
        """Test stock trading"""
        if not self.game_state:
            print("❌ No game state available")
            return False
        
        # Find a wrestler with unlocked stock
        unlocked = [w for w in self.game_state.get('roster', []) 
                   if not w.get('is_locked') and w.get('stock_unlocked')]
        
        if not unlocked:
            print("⚠️  No wrestlers with unlocked stocks")
            return True  # Not a failure
        
        wrestler = unlocked[0]
        success, response = self.run_test(
            "Stock Trade (Buy)",
            "POST",
            "game/stock-trade",
            200,
            data={"wrestler_id": wrestler['id'], "shares": 1}
        )
        if success:
            print(f"   Bought 1 share of {wrestler['name']}")
        return success

    def test_create_custom_wrestler(self):
        """Test creating a custom wrestler"""
        timestamp = datetime.now().strftime('%H%M%S')
        success, response = self.run_test(
            "Create Custom Wrestler",
            "POST",
            "game/create-custom",
            200,
            data={
                "name": f"Test Hero {timestamp}",
                "archetype": "Test Gimmick",
                "style": "All-Rounder",
                "color": "#7C3AED"
            }
        )
        if success:
            wrestler_id = response.get('wrestler_id')
            print(f"   Created custom wrestler with ID: {wrestler_id}")
        return success

    def test_sign_wrestler(self):
        """Test signing a free agent"""
        if not self.game_state:
            print("❌ No game state available")
            return False
        
        # Find a market free agent
        market = [w for w in self.game_state.get('roster', []) 
                 if w.get('source') == 'market' and w.get('is_locked')]
        
        if not market:
            print("⚠️  No market free agents available")
            return True  # Not a failure
        
        wrestler = market[0]
        # Check if we have enough cash
        if self.game_state.get('cash', 0) < wrestler.get('signing_cost', 0):
            print(f"⚠️  Not enough cash to sign {wrestler['name']}")
            return True  # Not a failure
        
        success, response = self.run_test(
            "Sign Free Agent",
            "POST",
            "game/sign",
            200,
            data={"wrestler_id": wrestler['id']}
        )
        if success:
            print(f"   Signed {wrestler['name']}")
        return success

def main():
    print("=" * 60)
    print("BOOKERVERSE BACKEND API TEST SUITE")
    print("Testing Phase 2: AI Portraits & Costume Variants")
    print("=" * 60)
    
    tester = BookerverseAPITester()
    
    # Test credentials from review request
    test_email = "booker1@test.com"
    test_password = "test123"
    
    print(f"\n📋 Using test account: {test_email}")
    
    # Auth tests
    print("\n" + "=" * 60)
    print("AUTHENTICATION TESTS")
    print("=" * 60)
    
    if not tester.test_login(test_email, test_password):
        print("\n❌ Login failed - cannot continue tests")
        return 1
    
    if not tester.test_auth_me():
        print("\n❌ Auth /me endpoint failed")
        return 1
    
    # Game state
    print("\n" + "=" * 60)
    print("GAME STATE TESTS")
    print("=" * 60)
    
    if not tester.test_get_game_state():
        print("\n❌ Failed to get game state")
        return 1
    
    # Portrait tests (Phase 2 feature)
    print("\n" + "=" * 60)
    print("PORTRAIT API TESTS (PHASE 2)")
    print("=" * 60)
    
    tester.test_portrait_status()
    tester.test_portraits_ensure()
    
    # Test portrait image for a known wrestler
    if tester.game_state and tester.game_state.get('roster'):
        signed = [w for w in tester.game_state['roster'] if not w.get('is_locked')]
        if signed:
            tester.test_portrait_image(signed[0]['slug'])
    
    # Roster & upgrade tests
    print("\n" + "=" * 60)
    print("ROSTER & UPGRADE TESTS")
    print("=" * 60)
    
    tester.test_upgrade_wrestler()
    
    # Booking tests
    print("\n" + "=" * 60)
    print("BOOKING & SHOW TESTS")
    print("=" * 60)
    
    tester.test_book_show()
    tester.test_advance_week()
    
    # Refresh game state after advance
    tester.test_get_game_state()
    
    # Shop tests
    print("\n" + "=" * 60)
    print("SHOP TESTS")
    print("=" * 60)
    
    tester.test_shop_packs()
    tester.test_shop_belts()
    tester.test_equip_costume()  # Phase 2 feature
    tester.test_create_custom_wrestler()
    tester.test_sign_wrestler()
    
    # Stocks tests
    print("\n" + "=" * 60)
    print("STOCKS TESTS")
    print("=" * 60)
    
    tester.test_stock_trade()
    
    # Print results
    print("\n" + "=" * 60)
    print("TEST RESULTS")
    print("=" * 60)
    print(f"📊 Tests passed: {tester.tests_passed}/{tester.tests_run}")
    success_rate = (tester.tests_passed / tester.tests_run * 100) if tester.tests_run > 0 else 0
    print(f"📈 Success rate: {success_rate:.1f}%")
    
    if tester.tests_passed == tester.tests_run:
        print("\n✅ ALL TESTS PASSED!")
        return 0
    else:
        print(f"\n⚠️  {tester.tests_run - tester.tests_passed} test(s) failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())
