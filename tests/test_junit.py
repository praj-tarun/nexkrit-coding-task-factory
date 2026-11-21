import unittest

from task_factory.results.junit import TestOutcome, parse_junit, summarise

PYTEST_XML = """<?xml version="1.0" encoding="utf-8"?>
<testsuites><testsuite name="pytest" errors="1" failures="1" skipped="1" tests="4">
  <testcase classname="tests.test_cart" name="test_total" time="0.001"/>
  <testcase classname="tests.test_cart" name="test_discount" time="0.001"><failure message="assert 90 == 100">boom</failure></testcase>
  <testcase classname="tests.test_cart" name="test_slow" time="0.0"><skipped type="pytest.skip" message="slow"/></testcase>
  <testcase classname="tests.test_coupon" name="tests.test_coupon" time="0.0"><error message="collection failure">ImportError</error></testcase>
</testsuite></testsuites>"""

SUREFIRE_XML = """<?xml version="1.0" encoding="UTF-8"?>
<testsuite name="org.example.OwnerTests" tests="2" errors="0" skipped="0" failures="0">
  <testcase name="shouldFindOwner" classname="org.example.OwnerTests" time="0.01"/>
  <testcase name="shouldFindOwner" classname="org.example.OwnerTests" time="0.01"><failure>second run failed</failure></testcase>
</testsuite>"""


class JUnitParsing(unittest.TestCase):
    def test_pytest_report_gives_one_outcome_per_test(self):
        results = parse_junit(PYTEST_XML)
        self.assertEqual(results["tests.test_cart::test_total"], TestOutcome.PASSED)
        self.assertEqual(results["tests.test_cart::test_discount"], TestOutcome.FAILED)
        self.assertEqual(results["tests.test_cart::test_slow"], TestOutcome.SKIPPED)
        # A module that cannot be imported is an error, not an assertion failure.
        self.assertEqual(results["tests.test_coupon::tests.test_coupon"], TestOutcome.ERROR)
        self.assertEqual(summarise(results), {"passed": 1, "failed": 1, "error": 1, "skipped": 1, "total": 4})

    def test_repeated_test_id_keeps_the_worst_outcome(self):
        results = parse_junit(SUREFIRE_XML)
        self.assertEqual(results, {"org.example.OwnerTests::shouldFindOwner": TestOutcome.FAILED})

    def test_unreadable_xml_is_an_error_not_an_empty_result(self):
        with self.assertRaises(ValueError):
            parse_junit("<testsuite><testcase")


class FailureMessages(unittest.TestCase):
    def test_first_line_only_and_no_traceback(self):
        import tempfile
        from pathlib import Path
        from task_factory.results.junit import failure_messages

        xml = """<testsuite><testcase classname="t.a" name="ok"/>
          <testcase classname="t.a" name="bad"><failure message="AssertionError: assert 303 == 200&#10; +  where 303 = r.status">
          Traceback (most recent call last): File "flaskr/blog.py", line 69, in create
            secret = reference_line()</failure></testcase>
          <testcase classname="t.a" name="boom"><error>NameError: name 'q' is not defined
          File "flaskr/blog.py", line 70</error></testcase></testsuite>"""
        path = Path(tempfile.mkdtemp()) / "junit.xml"
        path.write_text(xml)
        messages = failure_messages([path])
        self.assertEqual(messages, {"t.a::bad": "AssertionError: assert 303 == 200",
                                    "t.a::boom": "NameError: name 'q' is not defined"})
        self.assertEqual(len(failure_messages([path], limit=10)["t.a::bad"]), 10)


if __name__ == "__main__":
    unittest.main()
