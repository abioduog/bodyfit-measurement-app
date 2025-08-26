"""
Test Runner for BodyFit Measurement App
Runs comprehensive test suite and generates detailed reports
"""

import subprocess
import sys
import os
import json
from datetime import datetime
import time


def run_command(command, description):
    """Run a command and return the result"""
    print(f"\n🔄 {description}")
    print(f"Command: {command}")
    
    start_time = time.time()
    try:
        result = subprocess.run(
            command.split(),
            capture_output=True,
            text=True,
            cwd="/Users/abiodunogunlabi/Documents/claude-workspace2/body-measurement-app"
        )
        end_time = time.time()
        duration = end_time - start_time
        
        if result.returncode == 0:
            print(f"✅ Success ({duration:.2f}s)")
            return True, result.stdout, result.stderr
        else:
            print(f"❌ Failed ({duration:.2f}s)")
            print(f"Error: {result.stderr}")
            return False, result.stdout, result.stderr
            
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False, "", str(e)


def check_dependencies():
    """Check if required dependencies are available"""
    print("🔍 Checking dependencies...")
    
    dependencies = ["python3", "pip3", "pytest", "docker"]
    missing = []
    
    for dep in dependencies:
        success, _, _ = run_command(f"which {dep}", f"Checking {dep}")
        if not success:
            missing.append(dep)
    
    if missing:
        print(f"❌ Missing dependencies: {missing}")
        return False
    
    print("✅ All dependencies available")
    return True


def install_test_dependencies():
    """Install Python test dependencies"""
    print("\n📦 Installing test dependencies...")
    
    test_requirements = [
        "pytest>=7.0.0",
        "pytest-asyncio>=0.21.0", 
        "httpx>=0.24.0",
        "fastapi[all]>=0.100.0",
        "Pillow>=9.0.0",
        "psutil>=5.9.0",
        "PyYAML>=6.0",
        "pytz>=2023.3"
    ]
    
    for requirement in test_requirements:
        success, stdout, stderr = run_command(
            f"pip3 install {requirement}",
            f"Installing {requirement}"
        )
        if not success:
            print(f"⚠️  Warning: Failed to install {requirement}")
    
    return True


def run_test_suite():
    """Run the complete test suite"""
    print("\n🧪 Running comprehensive test suite...")
    
    # Change to test directory
    test_dir = "/Users/abiodunogunlabi/Documents/claude-workspace2/body-measurement-app"
    os.chdir(test_dir)
    
    test_results = {}
    
    # Run different test categories
    test_commands = [
        ("pytest tests/test_api_endpoints.py -v --tb=short", "API Endpoints Tests"),
        ("pytest tests/test_nigerian_features.py -v --tb=short", "Nigerian Market Features Tests"), 
        ("pytest tests/test_ml_cv_processing.py -v --tb=short", "ML/CV Processing Tests"),
        ("pytest tests/test_performance_integration.py -v --tb=short", "Performance & Integration Tests"),
    ]
    
    for command, description in test_commands:
        print(f"\n{'='*60}")
        print(f"🔬 {description}")
        print(f"{'='*60}")
        
        success, stdout, stderr = run_command(command, description)
        
        test_results[description] = {
            "success": success,
            "stdout": stdout[:2000] if stdout else "",  # Truncate for readability
            "stderr": stderr[:1000] if stderr else "",
            "timestamp": datetime.now().isoformat()
        }
        
        if success:
            print(f"✅ {description} - PASSED")
        else:
            print(f"❌ {description} - FAILED")
            print("Error output:")
            print(stderr[:500])  # Show first 500 chars of error
    
    return test_results


def check_port_availability():
    """Check if configured ports are available"""
    print("\n🔌 Checking port availability...")
    
    import socket
    
    ports_to_check = [
        (7234, "PostgreSQL"),
        (5847, "Redis"),
        (9156, "Backend API"),
        (4156, "Frontend"),
        (8247, "Nginx HTTP"),
        (4443, "Nginx HTTPS"),
        (6582, "Prometheus"),
        (3847, "Grafana"),
        (9573, "Redis Commander")
    ]
    
    port_status = {}
    
    for port, service in ports_to_check:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        
        try:
            result = sock.connect_ex(('localhost', port))
            if result == 0:
                print(f"⚠️  Port {port} ({service}) is already in use")
                port_status[port] = "occupied"
            else:
                print(f"✅ Port {port} ({service}) is available")
                port_status[port] = "available"
        except Exception as e:
            print(f"❓ Port {port} ({service}) - Error checking: {e}")
            port_status[port] = "error"
        finally:
            sock.close()
    
    available_ports = sum(1 for status in port_status.values() if status == "available")
    total_ports = len(port_status)
    
    print(f"\n📊 Port Summary: {available_ports}/{total_ports} ports available")
    
    return port_status


def validate_configuration_files():
    """Validate configuration files"""
    print("\n📋 Validating configuration files...")
    
    config_files = [
        "docker-compose.yml",
        "backend/Dockerfile",
        "backend/.env.example",
        "backend/main.py",
        "backend/requirements.txt"
    ]
    
    config_status = {}
    
    for config_file in config_files:
        file_path = f"/Users/abiodunogunlabi/Documents/claude-workspace2/body-measurement-app/{config_file}"
        
        if os.path.exists(file_path):
            print(f"✅ {config_file} exists")
            
            # Basic validation
            try:
                with open(file_path, 'r') as f:
                    content = f.read()
                    
                # Check file is not empty
                if len(content.strip()) == 0:
                    print(f"⚠️  {config_file} is empty")
                    config_status[config_file] = "empty"
                else:
                    config_status[config_file] = "valid"
                    
                    # Specific validations
                    if config_file == "docker-compose.yml":
                        if "9156:8000" in content and "4156:3000" in content:
                            print(f"✅ {config_file} has updated ports")
                        else:
                            print(f"⚠️  {config_file} may not have updated ports")
                    
                    elif config_file == "backend/main.py":
                        if "4156" in content and "9156" in content:
                            print(f"✅ {config_file} has updated CORS origins")
                        else:
                            print(f"⚠️  {config_file} may not have updated CORS")
                            
            except Exception as e:
                print(f"❌ {config_file} - Error reading: {e}")
                config_status[config_file] = "error"
        else:
            print(f"❌ {config_file} does not exist")
            config_status[config_file] = "missing"
    
    return config_status


def generate_test_report(test_results, port_status, config_status):
    """Generate comprehensive test report"""
    print("\n📄 Generating test report...")
    
    report = {
        "test_execution": {
            "timestamp": datetime.now().isoformat(),
            "total_test_categories": len(test_results),
            "passed_categories": sum(1 for result in test_results.values() if result["success"]),
            "failed_categories": sum(1 for result in test_results.values() if not result["success"])
        },
        "port_configuration": {
            "total_ports": len(port_status),
            "available_ports": sum(1 for status in port_status.values() if status == "available"),
            "occupied_ports": sum(1 for status in port_status.values() if status == "occupied"),
            "port_details": port_status
        },
        "configuration_validation": {
            "total_files": len(config_status),
            "valid_files": sum(1 for status in config_status.values() if status == "valid"),
            "invalid_files": sum(1 for status in config_status.values() if status != "valid"),
            "file_details": config_status
        },
        "test_results": test_results,
        "recommendations": []
    }
    
    # Generate recommendations
    if report["test_execution"]["failed_categories"] > 0:
        report["recommendations"].append("Review failed test categories and address underlying issues")
    
    if report["port_configuration"]["occupied_ports"] > 0:
        report["recommendations"].append("Some ports are occupied - may need to stop conflicting services")
    
    if report["configuration_validation"]["invalid_files"] > 0:
        report["recommendations"].append("Fix configuration file issues before deployment")
    
    # Save report
    report_file = f"/Users/abiodunogunlabi/Documents/claude-workspace2/body-measurement-app/test-report-{datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
    
    try:
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        print(f"✅ Test report saved to: {report_file}")
    except Exception as e:
        print(f"❌ Failed to save report: {e}")
    
    return report


def print_summary(report):
    """Print executive summary"""
    print(f"\n{'='*80}")
    print("📊 BODYFIT TESTING EXECUTIVE SUMMARY")
    print(f"{'='*80}")
    
    print(f"🕐 Test Execution Time: {report['test_execution']['timestamp']}")
    print(f"📈 Test Categories: {report['test_execution']['passed_categories']}/{report['test_execution']['total_test_categories']} passed")
    print(f"🔌 Port Availability: {report['port_configuration']['available_ports']}/{report['port_configuration']['total_ports']} available")
    print(f"📋 Configuration Files: {report['configuration_validation']['valid_files']}/{report['configuration_validation']['total_files']} valid")
    
    # Overall status
    overall_success = (
        report['test_execution']['failed_categories'] == 0 and
        report['port_configuration']['occupied_ports'] <= 2 and  # Allow some occupied ports
        report['configuration_validation']['invalid_files'] == 0
    )
    
    if overall_success:
        print("\n🎉 OVERALL STATUS: ✅ READY FOR DEPLOYMENT")
    else:
        print("\n⚠️  OVERALL STATUS: ❌ ISSUES NEED ATTENTION")
    
    if report['recommendations']:
        print("\n🔧 RECOMMENDATIONS:")
        for i, rec in enumerate(report['recommendations'], 1):
            print(f"   {i}. {rec}")
    
    print(f"{'='*80}")


def main():
    """Main test execution function"""
    print("🚀 BodyFit Measurement App - Comprehensive Testing Suite")
    print(f"Started at: {datetime.now()}")
    
    # Step 1: Check dependencies
    if not check_dependencies():
        print("❌ Cannot proceed without required dependencies")
        return False
    
    # Step 2: Install test dependencies
    install_test_dependencies()
    
    # Step 3: Validate configuration
    config_status = validate_configuration_files()
    
    # Step 4: Check port availability
    port_status = check_port_availability()
    
    # Step 5: Run tests
    test_results = run_test_suite()
    
    # Step 6: Generate report
    report = generate_test_report(test_results, port_status, config_status)
    
    # Step 7: Print summary
    print_summary(report)
    
    print(f"\n🏁 Testing completed at: {datetime.now()}")
    return True


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n⚠️  Testing interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)