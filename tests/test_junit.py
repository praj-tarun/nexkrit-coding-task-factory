import shutil
import tempfile
import unittest
from pathlib import Path

from task_factory.results.junit import TestOutcome, read_reports, summarise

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


class Reports(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)

    def write(self, name: str, xml: str) -> Path:
        path = self.dir / name
        path.write_text(xml)
        return path


class JUnitParsing(Reports):
    def test_pytest_report_gives_one_outcome_per_test(self):
        results, _ = read_reports([self.write("junit.xml", PYTEST_XML)])
        self.assertEqual(results["tests.test_cart::test_total"], TestOutcome.PASSED)
        self.assertEqual(results["tests.test_cart::test_discount"], TestOutcome.FAILED)
        self.assertEqual(results["tests.test_cart::test_slow"], TestOutcome.SKIPPED)
        # A module that cannot be imported is an error, not an assertion failure.
        self.assertEqual(results["tests.test_coupon::tests.test_coupon"], TestOutcome.ERROR)
        self.assertEqual(summarise(results), {"passed": 1, "failed": 1, "error": 1, "skipped": 1, "total": 4})

    def test_repeated_test_id_keeps_the_worst_outcome(self):
        results, _ = read_reports([self.write("TEST-owner.xml", SUREFIRE_XML)])
        self.assertEqual(results, {"org.example.OwnerTests::shouldFindOwner": TestOutcome.FAILED})

    def test_several_files_are_merged(self):
        results, _ = read_reports([self.write("a.xml", PYTEST_XML), self.write("b.xml", SUREFIRE_XML)])
        self.assertEqual(len(results), 5)

    def test_unreadable_xml_is_no_result_not_an_empty_one(self):
        good, bad = self.write("a.xml", PYTEST_XML), self.write("b.xml", "<testsuite><testcase")
        self.assertEqual(read_reports([good, bad]), (None, {}))


class FailureMessages(Reports):
    def test_first_line_only_and_no_traceback(self):
        xml = """<testsuite><testcase classname="t.a" name="ok"/>
          <testcase classname="t.a" name="bad"><failure message="AssertionError: assert 303 == 200&#10; +  where 303 = r.status">
          Traceback (most recent call last): File "flaskr/blog.py", line 69, in create
            secret = reference_line()</failure></testcase>
          <testcase classname="t.a" name="boom"><error>NameError: name 'q' is not defined
          File "flaskr/blog.py", line 70</error></testcase></testsuite>"""
        path = self.write("junit.xml", xml)
        _, messages = read_reports([path])
        self.assertEqual(messages, {"t.a::bad": "AssertionError: assert 303 == 200",
                                    "t.a::boom": "NameError: name 'q' is not defined"})
        self.assertEqual(len(read_reports([path], limit=10)[1]["t.a::bad"]), 10)


if __name__ == "__main__":
    unittest.main()
