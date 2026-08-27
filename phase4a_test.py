"""
Phase 4A — Main Test Runner (Correction Round)
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def run_all_tests():
    """Jalankan semua tests."""
    print("=" * 70)
    print("PHASE 4A — COMPOSITION CORE TEST SUITE (CORRECTION ROUND)")
    print("=" * 70)
    
    results = {}
    
    # Import and run all test modules
    test_modules = [
        ('composition', 'tests.test_composition'),
        ('timeline', 'tests.test_timeline'),
        ('clip', 'tests.test_clip'),
        ('transition', 'tests.test_transition'),
        ('overlap', 'tests.test_overlap'),
        ('audio', 'tests.test_audio'),
        ('text_overlay', 'tests.test_text_overlay'),
        ('planner', 'tests.test_planner'),
        ('font_resolver', 'tests.test_font_resolver'),
        ('negative_cases', 'tests.test_negative_cases'),
    ]
    
    for test_name, module_path in test_modules:
        try:
            module = __import__(module_path, fromlist=['run_all'])
            module.run_all()
            results[test_name] = True
        except Exception as e:
            print(f"✗ {test_name} tests FAILED: {e}")
            import traceback
            traceback.print_exc()
            results[test_name] = False
    
    # Regression tests
    try:
        from tests.test_regression import run_all as run_regression
        regression_passed = run_regression()
        results['regression'] = regression_passed
    except Exception as e:
        print(f"✗ Regression tests FAILED: {e}")
        results['regression'] = False
    
    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {test_name:20s} : {status}")
    
    print("=" * 70)
    
    if all(results.values()):
        print("\n🎉 ALL TESTS PASSED — Phase 4A Correction Round COMPLETE")
        return True
    else:
        print("\n❌ SOME TESTS FAILED — Review failures above")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)