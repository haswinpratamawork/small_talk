#!/usr/bin/env python
"""
Test Runner Script
Runs all unit tests with coverage reporting
"""

import unittest
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def run_all_tests(verbosity=2):
    """
    Discover and run all tests in the tests directory
    
    Args:
        verbosity: Level of test output (0=quiet, 1=normal, 2=verbose)
    
    Returns:
        bool: True if all tests passed, False otherwise
    """
    # Discover tests
    loader = unittest.TestLoader()
    start_dir = project_root / 'tests'
    
    if not start_dir.exists():
        print(f"Error: Tests directory not found at {start_dir}")
        return False
    
    suite = loader.discover(start_dir, pattern='test_*.py')
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=verbosity)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Skipped: {len(result.skipped)}")
    print("="*70)
    
    # Return success status
    return result.wasSuccessful()


def run_specific_test(test_module, verbosity=2):
    """
    Run a specific test module
    
    Args:
        test_module: Name of the test module (e.g., 'test_guardrails')
        verbosity: Level of test output
    
    Returns:
        bool: True if tests passed, False otherwise
    """
    loader = unittest.TestLoader()
    start_dir = project_root / 'tests'
    
    try:
        suite = loader.loadTestsFromName(f'tests.{test_module}')
        runner = unittest.TextTestRunner(verbosity=verbosity)
        result = runner.run(suite)
        return result.wasSuccessful()
    except Exception as e:
        print(f"Error loading test module '{test_module}': {e}")
        return False


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Run unit tests')
    parser.add_argument(
        '--module',
        type=str,
        help='Run specific test module (e.g., test_guardrails)',
        default=None
    )
    parser.add_argument(
        '--verbosity',
        type=int,
        choices=[0, 1, 2],
        default=2,
        help='Test output verbosity (0=quiet, 1=normal, 2=verbose)'
    )
    
    args = parser.parse_args()
    
    if args.module:
        success = run_specific_test(args.module, args.verbosity)
    else:
        success = run_all_tests(args.verbosity)
    
    sys.exit(0 if success else 1)
