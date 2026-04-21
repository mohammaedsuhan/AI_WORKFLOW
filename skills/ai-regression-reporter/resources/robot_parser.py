import xml.etree.ElementTree as ET
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict



@dataclass
class TestCase:
    """Represents a single test case"""
    name: str
    status: str # PASS or FAIL
    message: str
    start_time: str
    end_time: str
    duration: float
    tags: List[str]
    suite: str
    error_message: Optional[str] = None
    error_type: Optional[str] = None
    keywords: Optional[List[str]] = None

@dataclass
class TestSuite:
    """Represents a test suite"""
    name: str
    status: str
    tests: List[TestCase]
    total: int
    passed: int
    failed: int
    start_time: str
    end_time: str
    duration: float

class RobotResultParser:
    """Parser for Robot Framework output.xml files"""

    def parse_output_xml(self, xml_path: str) -> Dict:
        """Parse Robot Framework output.xml and return structured results"""

        print(f"📄 Parsing: {xml_path}")

        tree = ET.parse(xml_path)
        root = tree.getroot()

        # Parse test suites
        suites = []
        all_tests = []

        for suite_elem in root.findall('.//suite'):
            suite, tests = self._parse_suite(suite_elem)
            if suite:
                suites.append(suite)
                all_tests.extend(tests)

        # Calculate overall statistics
        statistics = self._calculate_statistics(all_tests)

        # Extract metadata
        metadata = self._extract_metadata(root)

        results = {
            'suites': [asdict(s) for s in suites],
            'tests': [asdict(t) for t in all_tests],
            'statistics': statistics,
            'metadata': metadata,
            'generated_at': datetime.now().isoformat()
        }

        print(f"✅ Parsed {statistics['total']} tests from {len(suites)} suites")

        return results

    def _parse_suite(self, suite_elem) -> tuple:
        """Parse a test suite element"""

        suite_name = suite_elem.get('name', 'Unknown Suite')

        # Parse all test cases in this suite
        tests = []
        for test_elem in suite_elem.findall('.//test'):
            test = self._parse_test(test_elem, suite_name)
            if test:
                tests.append(test)

        if not tests:
            return None, []

        # Calculate suite statistics
        passed = sum(1 for t in tests if t.status == 'PASS')
        failed = sum(1 for t in tests if t.status == 'FAIL')

        # Get suite timing
        status_elem = suite_elem.find('status')
        start_time = status_elem.get('starttime', '') if status_elem is not None else ''
        end_time = status_elem.get('endtime', '') if status_elem is not None else ''

        # Calculate duration
        duration = sum(t.duration for t in tests)

        suite = TestSuite(
            name=suite_name,
            status='PASS' if failed == 0 else 'FAIL',
            tests=tests,
            total=len(tests),
            passed=passed,
            failed=failed,
            start_time=start_time,
            end_time=end_time,
            duration=duration
        )

        return suite, tests

    def _parse_test(self, test_elem, suite_name: str) -> Optional[TestCase]:
        """Parse a single test case element"""

        test_name = test_elem.get('name', 'Unknown Test')

        # Get status
        status_elem = test_elem.find('status')
        if status_elem is None:
            return None

        status = status_elem.get('status', 'UNKNOWN')
        message = status_elem.text or ''
        start_time = status_elem.get('starttime', '')
        end_time = status_elem.get('endtime', '')

        # Calculate duration (in seconds)
        duration = self._calculate_duration(start_time, end_time)

        # Get tags
        tags = [tag.text for tag in test_elem.findall('.//tag') if tag.text]

        # Get error information for failed tests
        error_message = None
        error_type = None
        if status == 'FAIL':
            error_message = message
            error_type = self._categorize_error(message)

        # Get keywords
        keywords = [kw.get('name', '') for kw in test_elem.findall('.//kw')]

        test = TestCase(
            name=test_name,
            status=status,
            message=message,
            start_time=start_time,
            end_time=end_time,
            duration=duration,
            tags=tags,
            suite=suite_name,
            error_message=error_message,
            error_type=error_type,
            keywords=keywords
        )

        return test

    def _calculate_duration(self, start_time: str, end_time: str) -> float:
        """Calculate duration in seconds from Robot Framework timestamps"""
        try:
            # Robot Framework format: 20240415 09:30:45.123
            fmt = '%Y%m%d %H:%M:%S.%f'
            start = datetime.strptime(start_time, fmt)
            end = datetime.strptime(end_time, fmt)
            return (end - start).total_seconds()
        except:
            return 0.0

    def _categorize_error(self, error_message: str) -> str:
        """Categorize error type based on message"""
        error_lower = error_message.lower()

        if 'timeout' in error_lower:
            return 'Timeout'
        elif 'assertion' in error_lower or 'expected' in error_lower:
            return 'Assertion'
        elif 'connection' in error_lower or 'network' in error_lower:
            return 'Connection'
        elif 'not found' in error_lower or 'missing' in error_lower:
            return 'NotFound'
        elif 'permission' in error_lower or 'access denied' in error_lower:
            return 'Permission'
        else:
            return 'Unknown'

    def _calculate_statistics(self, tests: List[TestCase]) -> Dict:
        """Calculate overall test statistics"""

        total = len(tests)
        passed = sum(1 for t in tests if t.status == 'PASS')
        failed = sum(1 for t in tests if t.status == 'FAIL')
        skipped = sum(1 for t in tests if t.status not in ['PASS', 'FAIL'])

        pass_rate = (passed / total * 100) if total > 0 else 0

        # Calculate total duration
        total_duration = sum(t.duration for t in tests)

        # Group failures by error type
        error_types = {}
        for test in tests:
            if test.status == 'FAIL' and test.error_type:
                error_types[test.error_type] = error_types.get(test.error_type, 0) + 1
        return {
            'total': total,
            'passed': passed,
            'failed': failed,
            'skipped': skipped,
            'pass_rate': pass_rate,
            'total_duration': total_duration,
            'error_types': error_types
        }

    def _extract_metadata(self, root) -> Dict:
        """Extract metadata from Robot Framework output"""

        metadata = {}

        # Get generator info
        generator = root.get('generator', 'Unknown')
        metadata['generator'] = generator

        # Get suite metadata
        for meta_elem in root.findall('.//metadata/item'):
            name = meta_elem.get('name', '')
            value = meta_elem.text or ''
            if name:
                metadata[name] = value

        return metadata


if __name__ == "_main_":
    # Test parser
    import sys

    if len(sys.argv) < 2:
        print("Usage: python robot_parser.py <output.xml>")
        sys.exit(1)

    parser = RobotResultParser()
    results = parser.parse_output_xml(sys.argv[1])

    print("\n" + "="*60)
    print("STATISTICS:")
    print("="*60)
    stats = results['statistics']
    print(f"Total Tests: {stats['total']}")
    print(f"Passed: {stats['passed']}")
    print(f"Failed: {stats['failed']}")
    print(f"Pass Rate: {stats['pass_rate']:.1f}%")
    print(f"Duration: {stats['total_duration']:.2f}s")

    if stats['error_types']:
        print("\nError Types:")
        for error_type, count in stats['error_types'].items():
            print(f"- {error_type}: {count}")