from test_report import build_report

TESTS = ["test_functions.py", "test_library.py"]
results, summary, trace = build_report("EduLibrary v1", "library_app", TESTS, REQUIREMENTS, "reports/v1")
