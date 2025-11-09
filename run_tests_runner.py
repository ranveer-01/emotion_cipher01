import runpy, sys, os

# Ensure project base on sys.path
BASE = os.path.dirname(__file__)
if BASE not in sys.path:
    sys.path.insert(0, BASE)

# Execute test file directly
runpy.run_path(os.path.join(BASE, 'tests', 'test_api.py'), run_name='__main__')
