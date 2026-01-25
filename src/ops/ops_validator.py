"""
OPS Validator - Validate OPS v1.0 format personas
"""

import json
from pathlib import Path
from typing import Dict, List, Tuple
from pydantic import ValidationError
from .ops_schema import OPSPersona


class OPSValidator:
    """Validate OPS v1.0 format personas"""

    @staticmethod
    def validate_dict(data: Dict) -> Tuple[bool, List[str]]:
        """
        Validate a dictionary against OPS schema

        Args:
            data: Dictionary to validate

        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []

        try:
            OPSPersona(**data)
            return True, []
        except ValidationError as e:
            for error in e.errors():
                field = " -> ".join(str(x) for x in error["loc"])
                message = error["msg"]
                errors.append(f"{field}: {message}")
            return False, errors

    @staticmethod
    def validate_file(filepath: Path) -> Tuple[bool, List[str]]:
        """
        Validate a JSON file against OPS schema

        Args:
            filepath: Path to JSON file

        Returns:
            Tuple of (is_valid, error_messages)
        """
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            return OPSValidator.validate_dict(data)
        except json.JSONDecodeError as e:
            return False, [f"Invalid JSON: {str(e)}"]
        except Exception as e:
            return False, [f"Error reading file: {str(e)}"]

    @staticmethod
    def validate_batch(directory: Path) -> Dict[str, List[str]]:
        """
        Validate all OPS files in a directory

        Args:
            directory: Directory containing OPS JSON files

        Returns:
            Dict mapping filename to list of errors (empty list if valid)
        """
        results = {}

        for filepath in directory.glob("*.json"):
            is_valid, errors = OPSValidator.validate_file(filepath)
            if not is_valid:
                results[filepath.name] = errors

        return results

    @staticmethod
    def check_ops_version(data: Dict) -> Tuple[bool, str]:
        """
        Check if data has correct OPS version

        Args:
            data: Dictionary to check

        Returns:
            Tuple of (is_correct_version, message)
        """
        if "ops_version" not in data:
            return False, "Missing ops_version field"

        version = data["ops_version"]
        if version != "1.0":
            return False, f"Unsupported OPS version: {version} (expected 1.0)"

        return True, "Valid OPS v1.0"

    @staticmethod
    def validate_and_report(filepath: Path) -> None:
        """
        Validate file and print human-readable report

        Args:
            filepath: Path to OPS JSON file
        """
        print(f"Validating: {filepath.name}")

        is_valid, errors = OPSValidator.validate_file(filepath)

        if is_valid:
            print("✅ Valid OPS v1.0 persona")
        else:
            print(f"❌ Invalid OPS format ({len(errors)} errors):")
            for i, error in enumerate(errors, 1):
                print(f"  {i}. {error}")

    @staticmethod
    def validate_batch_and_report(directory: Path) -> None:
        """
        Validate all files in directory and print summary

        Args:
            directory: Directory containing OPS JSON files
        """
        print(f"\nValidating OPS personas in: {directory}")
        print("=" * 60)

        results = OPSValidator.validate_batch(directory)

        total_files = len(list(directory.glob("*.json")))
        invalid_count = len(results)
        valid_count = total_files - invalid_count

        print(f"\nTotal files: {total_files}")
        print(f"✅ Valid: {valid_count}")
        print(f"❌ Invalid: {invalid_count}")

        if results:
            print("\nInvalid files:")
            for filename, errors in results.items():
                print(f"\n  {filename}:")
                for error in errors:
                    print(f"    - {error}")
        else:
            print("\n🎉 All personas are valid OPS v1.0 format!")
