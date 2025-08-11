"""
Cross-repository integration utilities for the Spectra ecosystem.

This module provides utilities to validate and test integration
between spectra-core and its dependent repositories.
"""

import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
import tempfile
import shutil
import os

from libs.api_schemas import ChatRequest, ChatResponse, ProviderType
from libs.web_integration import generate_typescript_types, generate_openapi_spec


class EcosystemValidator:
    """Validates cross-repository integration for the Spectra ecosystem."""
    
    def __init__(self, core_path: Optional[Path] = None):
        """Initialize validator with spectra-core path."""
        self.core_path = core_path or Path.cwd()
        self.temp_dir = None
        
    def __enter__(self):
        """Context manager entry."""
        self.temp_dir = Path(tempfile.mkdtemp())
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - cleanup temp directory."""
        if self.temp_dir and self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)
    
    def validate_api_integration(self) -> Dict[str, Any]:
        """
        Validate that spectra-core can be properly integrated with spectra-api.
        
        Returns:
            Dict containing validation results
        """
        results = {
            "status": "success",
            "checks": [],
            "errors": []
        }
        
        try:
            # Test API schema validation
            request = ChatRequest(
                message="Test integration",
                provider=ProviderType.OPENAI
            )
            
            results["checks"].append({
                "name": "API Schema Creation",
                "status": "pass",
                "details": f"Created ChatRequest with provider {request.provider}"
            })
            
            # Test response schema
            response = ChatResponse(
                response="Test response",
                conversation_id="test-convo-1",
                provider=ProviderType.HUGGINGFACE,
                model="teknium/OpenHermes-2.5-Mistral-7B",
                token_usage={
                    "input_tokens": 5,
                    "output_tokens": 5,
                    "total_tokens": 10
                },
                duration_ms=123.4,
                cached=False
            )
            results["checks"].append({
                "name": "API Response Schema",
                "status": "pass", 
                "details": f"Created ChatResponse with {response.token_usage.total_tokens} tokens"
            })
            
            # Test JSON serialization
            request_json = request.model_dump_json()
            response_json = response.model_dump_json()
            
            results["checks"].append({
                "name": "JSON Serialization",
                "status": "pass",
                "details": "Successfully serialized request and response to JSON"
            })
            
        except Exception as e:
            results["status"] = "error"
            results["errors"].append(f"API integration validation failed: {str(e)}")
            
        return results
    
    def validate_web_integration(self) -> Dict[str, Any]:
        """
        Validate that spectra-core can generate assets for spectra-web.
        
        Returns:
            Dict containing validation results
        """
        results = {
            "status": "success", 
            "checks": [],
            "errors": []
        }
        
        try:
            # Test TypeScript generation
            if self.temp_dir:
                ts_output_dir = self.temp_dir / "typescript"
                ts_files = generate_typescript_types(str(ts_output_dir))
                
                results["checks"].append({
                    "name": "TypeScript Generation",
                    "status": "pass",
                    "details": f"Generated {len(ts_files)} TypeScript files: {list(ts_files.keys())}"
                })
                
                # Verify files exist
                for filename in ts_files.keys():
                    file_path = ts_output_dir / filename
                    if file_path.exists():
                        results["checks"].append({
                            "name": f"TypeScript File: {filename}",
                            "status": "pass",
                            "details": f"File created with {file_path.stat().st_size} bytes"
                        })
                    else:
                        results["errors"].append(f"TypeScript file {filename} was not created")
                
                # Test OpenAPI generation
                openapi_file = self.temp_dir / "openapi.json"
                openapi_spec = generate_openapi_spec(str(openapi_file))
                
                results["checks"].append({
                    "name": "OpenAPI Generation",
                    "status": "pass",
                    "details": f"Generated OpenAPI spec with {len(openapi_spec.get('paths', {}))} endpoints"
                })
                
        except Exception as e:
            results["status"] = "error"
            results["errors"].append(f"Web integration validation failed: {str(e)}")
            
        return results
    
    def validate_infra_compatibility(self) -> Dict[str, Any]:
        """
        Validate that spectra-core is compatible with infrastructure requirements.
        
        Returns:
            Dict containing validation results
        """
        results = {
            "status": "success",
            "checks": [],
            "errors": []
        }
        
        try:
            # Check Python version compatibility
            python_version = sys.version_info
            if python_version >= (3, 11):
                results["checks"].append({
                    "name": "Python Version",
                    "status": "pass",
                    "details": f"Python {python_version.major}.{python_version.minor} is compatible"
                })
            else:
                results["errors"].append(f"Python {python_version.major}.{python_version.minor} is not supported (requires 3.11+)")
            
            # Check required dependencies
            try:
                import pydantic
                import openai
                import enum
                
                results["checks"].append({
                    "name": "Core Dependencies",
                    "status": "pass",
                    "details": "All required dependencies are available"
                })
                
            except ImportError as e:
                results["errors"].append(f"Missing required dependency: {str(e)}")
            
            # Test environment variable handling
            test_env_vars = ["OPENAI_API_KEY", "ANTHROPIC_API_KEY"]
            env_status = []
            
            for var in test_env_vars:
                if os.getenv(var):
                    env_status.append(f"{var}: ✓")
                else:
                    env_status.append(f"{var}: ✗ (optional)")
            
            results["checks"].append({
                "name": "Environment Variables",
                "status": "pass",
                "details": "; ".join(env_status)
            })
            
        except Exception as e:
            results["status"] = "error"
            results["errors"].append(f"Infrastructure validation failed: {str(e)}")
            
        return results
    
    def run_full_validation(self) -> Dict[str, Any]:
        """
        Run complete ecosystem validation.
        
        Returns:
            Comprehensive validation results
        """
        full_results = {
            "timestamp": None,
            "overall_status": "success",
            "validations": {},
            "summary": {
                "total_checks": 0,
                "passed_checks": 0,
                "failed_checks": 0,
                "errors": []
            }
        }
        
        # Import datetime here to avoid issues if not available
        try:
            from datetime import datetime
            full_results["timestamp"] = datetime.now().isoformat()
        except ImportError:
            full_results["timestamp"] = "unavailable"
        
        # Run all validations
        validations = {
            "api_integration": self.validate_api_integration(),
            "web_integration": self.validate_web_integration(), 
            "infra_compatibility": self.validate_infra_compatibility()
        }
        
        full_results["validations"] = validations
        
        # Calculate summary
        for validation_name, validation_result in validations.items():
            checks = validation_result.get("checks", [])
            errors = validation_result.get("errors", [])
            
            full_results["summary"]["total_checks"] += len(checks)
            full_results["summary"]["passed_checks"] += len([c for c in checks if c.get("status") == "pass"])
            full_results["summary"]["failed_checks"] += len(errors)
            full_results["summary"]["errors"].extend(errors)
            
            if validation_result.get("status") != "success":
                full_results["overall_status"] = "error"
        
        return full_results
    
    def generate_validation_report(self, output_file: Optional[str] = None) -> str:
        """
        Generate a comprehensive validation report.
        
        Args:
            output_file: Optional file path to save report
            
        Returns:
            Report content as string
        """
        results = self.run_full_validation()
        
        report_lines = [
            "# Spectra Ecosystem Integration Validation Report",
            f"Generated: {results.get('timestamp', 'unknown')}",
            f"Overall Status: {'✅ PASS' if results['overall_status'] == 'success' else '❌ FAIL'}",
            "",
            "## Summary",
            f"- Total Checks: {results['summary']['total_checks']}",
            f"- Passed: {results['summary']['passed_checks']}",
            f"- Failed: {results['summary']['failed_checks']}",
            ""
        ]
        
        if results['summary']['errors']:
            report_lines.extend([
                "## Errors",
                ""
            ])
            for error in results['summary']['errors']:
                report_lines.append(f"- ❌ {error}")
            report_lines.append("")
        
        # Detail each validation
        for validation_name, validation_result in results['validations'].items():
            report_lines.extend([
                f"## {validation_name.replace('_', ' ').title()}",
                f"Status: {'✅ PASS' if validation_result['status'] == 'success' else '❌ FAIL'}",
                ""
            ])
            
            for check in validation_result.get('checks', []):
                status_icon = "✅" if check.get('status') == 'pass' else "❌"
                report_lines.append(f"- {status_icon} **{check['name']}**: {check.get('details', 'No details')}")
            
            if validation_result.get('errors'):
                report_lines.append("")
                for error in validation_result['errors']:
                    report_lines.append(f"  - ❌ {error}")
            
            report_lines.append("")
        
        report_content = "\n".join(report_lines)
        
        if output_file:
            Path(output_file).write_text(report_content, encoding="utf-8")
            
        return report_content


def main():
    """CLI entry point for ecosystem validation."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Validate Spectra ecosystem integration")
    parser.add_argument("--output", "-o", help="Output report file path")
    parser.add_argument("--json", action="store_true", help="Output results as JSON")
    parser.add_argument("--core-path", help="Path to spectra-core directory")
    
    args = parser.parse_args()
    
    core_path = Path(args.core_path) if args.core_path else None
    
    with EcosystemValidator(core_path) as validator:
        if args.json:
            results = validator.run_full_validation()
            output = json.dumps(results, indent=2)
        else:
            output = validator.generate_validation_report(args.output)
        
        if args.output and not args.json:
            print(f"Report saved to: {args.output}")
        else:
            print(output)
        
        # Exit with error code if validation failed
        if args.json:
            results = json.loads(output)
            if results.get('overall_status') != 'success':
                sys.exit(1)


if __name__ == "__main__":
    main()
