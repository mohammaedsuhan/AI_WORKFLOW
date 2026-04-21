import json
import xml.etree.ElementTree as ET
from abc import ABC, abstractmethod
from typing import Dict, List
from pathlib import Path


class TestFrameworkAdapter(ABC):
    @abstractmethod
    def parse_results(self, result_file: Path) -> Dict:
        pass

    def standardize_results(self, raw_results: Dict) -> Dict:
        return {
            'framework': self.get_framework_name(),
            'tests': raw_results.get('tests', []),
            'statistics': raw_results.get('statistics', {}),
            'metadata': raw_results.get('metadata', {}),
            'generated_at': raw_results.get('generated_at', '')
        }

    def get_framework_name(self) -> str:
        pass


class RobotFrameworkAdapter(TestFrameworkAdapter):
    def get_framework_name(self) -> str:
        return "Robot Framework"

    def parse_results(self, result_file: Path) -> Dict:
        with open(result_file) as f:
            data = json.load(f)
        tests = []
        for test in data.get('tests', []):
            tests.append({
                'name': test.get('nodeid', 'unknown'),
                'status': 'PASS' if test.get('outcome') == 'passed' else 'FAIL',
                'message': test.get('call', {}).get('longrepr', ''),
                'duration': test.get('call', {}).get('duration', 0),
                'suite': test.get('location', [''])[0],
                'tags': test.get('keywords', []),
                'error_message': test.get('call', {}).get('longrepr', '') if test.get('outcome') else None
            })
        total = len(tests)
        passed = sum(1 for t in tests if t['status'] == 'PASS')
        failed = total - passed
        return {
            'tests': tests,
            'statistics': {
                'total': total,
                'passed': passed,
                'failed': failed,
                'pass_rate': (passed / total * 100) if total else 0,
            },
            'metadata': data.get('environment', {}),
            'generated_at': data.get('generated_at', '')
        }


class JUnitAdapter(TestFrameworkAdapter):
    def get_framework_name(self) -> str:
        return "JUnit"

    def parse_results(self, result_file: Path) -> Dict:
        tree = ET.parse(result_file)
        root = tree.getroot()
        tests = []
        for testcase in root.findall('.//testcase'):
            name = testcase.get('name', 'Unknown')
            classname = testcase.get('classname', '')
            time = float(testcase.get('time', 0))
            failure = testcase.find('failure')
            error = testcase.find('error')
            skipped = testcase.find('skipped')
            if failure is not None:
                status = 'FAIL'
                message = failure.get('message', '')
                error_msg = failure.text or message
            elif error is not None:
                status = 'FAIL'
                message = error.get('message', '')
                error_msg = error.get('message', '')
            elif skipped is not None:
                status = 'SKIP'
                message = 'skipped'
                error_msg = None
            else:
                status = 'PASS'
                message = 'Passed'
                error_msg = None
            tests.append({
                'name': name,
                'status': status,
                'message': message,
                'duration': time,
                'suite': classname,
                'tags': [],
                'error_message': error_msg,
            })
        total = len(tests)
        passed = sum(1 for t in tests if t['status'] == 'PASS')
        failed = sum(1 for t in tests if t['status'] == 'FAIL')
        skipped_count = sum(1 for t in tests if t['status'] == 'SKIP')

        return {
            'tests': tests,
            'statistics': {
                'total': total,
                'passed': passed,
                'failed': failed,
                'skipped': skipped_count,
                'pass_rate': (passed / total * 100) if total else 0
            },
            'metadata': {},
            'generated_at': ''
        }


class JestAdapter(TestFrameworkAdapter):
    def get_framework_name(self) -> str:
        return "Jest"

    def parse_results(self, result_file: Path) -> Dict:
        with open(result_file) as f:
            data = json.load(f)
        tests = []
        for suite in data.get('testResults', []):
            suite_name = suite.get('name', 'Unknown')
            for test in suite.get('assertionResults', []):
                tests.append({
                    'name': test.get('nodeid', 'unknown'),
                    'status': 'PASS' if test.get('status') == 'passed' else 'FAIL',
                    'message': test.get('failureMessages', [''])[0] if test.get('failureMessages', []) else '',
                    'duration': test.get('duration', 0) / 1000,
                    'suite': suite_name,
                    'tags': [],
                    'error_message': test.get('failureMessages', [])[0] if test.get('status') != 'passed' else None
                })
        total = len(tests)
        passed = sum(1 for t in tests if t['status'] == 'PASS')
        failed = total - passed
        return {
            'tests': tests,
            'statistics': {
                'total': total,
                'passed': passed,
                'failed': failed,
                'pass_rate': (passed / total * 100) if total else 0,
            },
            'metadata': {},
            'generated_at': data.get('generated_at', '')
        }


class FrameworkAdapterFactory:
    ADAPTERS = {
        'robot': RobotFrameworkAdapter,
        'pytest': JUnitAdapter,  # Placeholder since PytestAdapter not defined
        'junit': JUnitAdapter,
        'jest': JestAdapter,
        'test': JUnitAdapter,
        'mocha': JUnitAdapter,
    }

    @classmethod
    def create_adapter(cls, framework_type: str) -> TestFrameworkAdapter:
        adapter_class = cls.ADAPTERS.get(framework_type.lower())
        if not adapter_class:
            raise ValueError(f"Unsupported framework: {framework_type}. Supported: {list(cls.ADAPTERS.keys())}")
        return adapter_class()

    @classmethod
    def auto_detect_framework(cls, result_file: str) -> TestFrameworkAdapter:
        path = Path(result_file)
        try:
            tree = ET.parse(result_file)
            root = tree.getroot()
            if root.tag == 'robot':
                return cls.create_adapter('robot')
            if root.tag in ['testsuite', 'testsuites']:
                return cls.create_adapter('junit')
        except:
            pass
        if path.suffix == '.json':
            try:
                with open(result_file) as f:
                    data = json.load(f)
                if 'tests' in data and 'environment' in data:
                    return cls.create_adapter('pytest')
                if 'testResults' in data:
                    return cls.create_adapter('jest')
            except:
                pass
        raise ValueError(f"could not auto-detect framework from {result_file}")


if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        print("Usage: python3 framework_adapter.py result_file")
        print("Supported frameworks: robot, junit, jest, pytest, mocha")
        print("if framework_type is not provided, will attempt to auto-detect framework type")
        sys.exit(1)
    result_file = sys.argv[1]
    if len(sys.argv) > 2:
        framework_type = sys.argv[2]
        adapter = FrameworkAdapterFactory.create_adapter(framework_type)
    else:
        print("Auto-detecting framework...")
        adapter = FrameworkAdapterFactory.auto_detect_framework(result_file)
    print(f"Using adapter: {adapter.get_framework_name()}")
    results = adapter.parse_results(result_file)
    standardized = adapter.standardize_results(results)
    print("\n" + "=" * 60)
    print(f"Framework: {standardized['framework']}")
    print("=" * 60)
    stats = standardized['statistics']
    print(f"Total Tests: {stats['total']}")
    print(f"Passed: {stats['passed']}")
    print(f"Failed: {stats['failed']}")
    print(f"Pass Rate: {stats['pass_rate']:.1f}")
