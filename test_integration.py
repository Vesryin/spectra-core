#!/usr/bin/env python3
"""
Quick ecosystem integration test script.

This script provides a fast way to test spectra-core integration
with the other Spectra repositories during development.
"""

import sys
import json
from pathlib import Path

# Add current directory to Python path for testing
sys.path.insert(0, str(Path(__file__).parent))

try:
    from libs import EcosystemValidator
    
    def main():
        """Run quick integration test."""
        print("🔧 Running Spectra Ecosystem Integration Test...")
        print("=" * 50)
        
        with EcosystemValidator() as validator:
            # Run validation
            results = validator.run_full_validation()
            
            # Print summary
            print(f"📊 Overall Status: {'✅ PASS' if results['overall_status'] == 'success' else '❌ FAIL'}")
            print(f"📈 Checks: {results['summary']['passed_checks']}/{results['summary']['total_checks']} passed")
            
            if results['summary']['errors']:
                print(f"❌ Errors: {len(results['summary']['errors'])}")
                for error in results['summary']['errors']:
                    print(f"   • {error}")
            
            print("\n🔍 Detailed Results:")
            print("-" * 30)
            
            for validation_name, validation_result in results['validations'].items():
                status_icon = "✅" if validation_result['status'] == 'success' else "❌"
                print(f"{status_icon} {validation_name.replace('_', ' ').title()}")
                
                for check in validation_result.get('checks', []):
                    check_icon = "  ✓" if check.get('status') == 'pass' else "  ✗"
                    print(f"{check_icon} {check['name']}")
            
            print("\n" + "=" * 50)
            
            if results['overall_status'] == 'success':
                print("🎉 All integration tests passed!")
                print("✨ spectra-core is ready for ecosystem integration")
                return 0
            else:
                print("💥 Some integration tests failed")
                print("🔧 Please review the errors above and fix them")
                return 1

except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("💡 Make sure you've installed spectra-core dependencies:")
    print("   pip install -e .")
    sys.exit(1)
except Exception as e:
    print(f"❌ Unexpected Error: {e}")
    sys.exit(1)

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
