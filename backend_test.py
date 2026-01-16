import requests
import sys
from datetime import datetime

class AmberRealEstateAPITester:
    def __init__(self, base_url="https://amber-property.preview.emergentagent.com"):
        self.base_url = base_url
        self.tokens = {}
        self.users = {}
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name}")
        else:
            print(f"❌ {name} - {details}")
        
        self.test_results.append({
            "name": name,
            "success": success,
            "details": details
        })

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None, role=None):
        """Run a single API test"""
        url = f"{self.base_url}/api/{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        
        if role and role in self.tokens:
            test_headers['Authorization'] = f'Bearer {self.tokens[role]}'
        elif headers:
            test_headers.update(headers)

        print(f"\n🔍 Testing {name}...")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=test_headers, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers, timeout=10)

            success = response.status_code == expected_status
            details = f"Status: {response.status_code}"
            
            if not success:
                details += f" (Expected {expected_status})"
                try:
                    error_data = response.json()
                    details += f" - {error_data.get('detail', 'Unknown error')}"
                except:
                    details += f" - {response.text[:100]}"
            
            self.log_test(name, success, details)
            
            if success:
                try:
                    return response.json()
                except:
                    return {"status": "success"}
            return None

        except Exception as e:
            self.log_test(name, False, f"Error: {str(e)}")
            return None

    def test_authentication(self):
        """Test authentication for all roles"""
        print("\n=== AUTHENTICATION TESTS ===")
        
        # Test Super Admin Login
        response = self.run_test(
            "Super Admin Login",
            "POST",
            "auth/login",
            200,
            data={"email": "superadmin@amber.com", "password": "admin123"}
        )
        if response and 'token' in response:
            self.tokens['super_admin'] = response['token']
            self.users['super_admin'] = response['user']

        # Test Admin Login
        response = self.run_test(
            "Admin Login",
            "POST",
            "auth/login",
            200,
            data={"email": "admin@amber.com", "password": "admin123"}
        )
        if response and 'token' in response:
            self.tokens['admin'] = response['token']
            self.users['admin'] = response['user']

        # Test Client Login
        response = self.run_test(
            "Client Login",
            "POST",
            "auth/login",
            200,
            data={"email": "client1@example.com", "password": "client123"}
        )
        if response and 'token' in response:
            self.tokens['client'] = response['token']
            self.users['client'] = response['user']

        # Test Invalid Login
        self.run_test(
            "Invalid Login",
            "POST",
            "auth/login",
            401,
            data={"email": "invalid@test.com", "password": "wrongpass"}
        )

        # Test Forgot Password
        self.run_test(
            "Forgot Password",
            "POST",
            "auth/forgot-password",
            200,
            data={"email": "superadmin@amber.com"}
        )

    def test_user_management(self):
        """Test user management endpoints"""
        print("\n=== USER MANAGEMENT TESTS ===")
        
        # Test Get Users (Super Admin)
        self.run_test(
            "Get Users (Super Admin)",
            "GET",
            "users",
            200,
            role="super_admin"
        )

        # Test Get Users (Admin)
        self.run_test(
            "Get Users (Admin)",
            "GET",
            "users",
            200,
            role="admin"
        )

        # Test Get Users (Client - Should Fail)
        self.run_test(
            "Get Users (Client - Should Fail)",
            "GET",
            "users",
            403,
            role="client"
        )

        # Test Get Current User
        self.run_test(
            "Get Current User",
            "GET",
            "auth/me",
            200,
            role="super_admin"
        )

    def test_projects(self):
        """Test project management"""
        print("\n=== PROJECT MANAGEMENT TESTS ===")
        
        # Test Get Projects
        self.run_test(
            "Get Projects",
            "GET",
            "projects",
            200,
            role="super_admin"
        )

        # Test Create Project (Super Admin)
        project_data = {
            "name": "Test Project",
            "status": "ongoing",
            "description": "Test project description"
        }
        self.run_test(
            "Create Project (Super Admin)",
            "POST",
            "projects",
            200,
            data=project_data,
            role="super_admin"
        )

        # Test Create Project (Client - Should Fail)
        self.run_test(
            "Create Project (Client - Should Fail)",
            "POST",
            "projects",
            403,
            data=project_data,
            role="client"
        )

    def test_properties(self):
        """Test property management"""
        print("\n=== PROPERTY MANAGEMENT TESTS ===")
        
        # Test Get Properties (All roles)
        self.run_test(
            "Get Properties (Super Admin)",
            "GET",
            "properties",
            200,
            role="super_admin"
        )

        self.run_test(
            "Get Properties (Client)",
            "GET",
            "properties",
            200,
            role="client"
        )

    def test_payments(self):
        """Test payment management"""
        print("\n=== PAYMENT MANAGEMENT TESTS ===")
        
        # Test Get Payments
        self.run_test(
            "Get Payments (Super Admin)",
            "GET",
            "payments",
            200,
            role="super_admin"
        )

        self.run_test(
            "Get Payments (Client)",
            "GET",
            "payments",
            200,
            role="client"
        )

        # Test Get Installments
        self.run_test(
            "Get Installments",
            "GET",
            "installments",
            200,
            role="client"
        )

    def test_dashboard(self):
        """Test dashboard endpoints"""
        print("\n=== DASHBOARD TESTS ===")
        
        # Test Dashboard Stats
        self.run_test(
            "Dashboard Stats",
            "GET",
            "dashboard/stats",
            200,
            role="super_admin"
        )

        # Test Recent Activity
        self.run_test(
            "Recent Activity",
            "GET",
            "dashboard/recent-activity",
            200,
            role="admin"
        )

        # Test Overdue Payments
        self.run_test(
            "Overdue Payments",
            "GET",
            "dashboard/overdue-payments",
            200,
            role="super_admin"
        )

    def test_file_operations(self):
        """Test file upload and download operations"""
        print("\n=== FILE OPERATIONS TESTS ===")
        
        # Note: These are basic endpoint tests, actual file operations would need more setup
        # Test Download Statement (would need valid property ID)
        # This is expected to fail without proper property ID, but tests the endpoint exists
        self.run_test(
            "Download Statement Endpoint",
            "GET",
            "payments/statement/test-property-id",
            404,  # Expected to fail with 404 for invalid ID
            role="client"
        )

    def run_all_tests(self):
        """Run all test suites"""
        print("🚀 Starting Amber Real Estate API Tests")
        print(f"Testing against: {self.base_url}")
        
        self.test_authentication()
        
        if not self.tokens:
            print("❌ Authentication failed - cannot proceed with other tests")
            return False
            
        self.test_user_management()
        self.test_projects()
        self.test_properties()
        self.test_payments()
        self.test_dashboard()
        self.test_file_operations()
        
        return True

    def print_summary(self):
        """Print test summary"""
        print(f"\n📊 TEST SUMMARY")
        print(f"Tests Run: {self.tests_run}")
        print(f"Tests Passed: {self.tests_passed}")
        print(f"Tests Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run*100):.1f}%")
        
        if self.tests_passed < self.tests_run:
            print("\n❌ FAILED TESTS:")
            for result in self.test_results:
                if not result['success']:
                    print(f"  - {result['name']}: {result['details']}")
        
        return self.tests_passed == self.tests_run

def main():
    tester = AmberRealEstateAPITester()
    
    success = tester.run_all_tests()
    all_passed = tester.print_summary()
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())