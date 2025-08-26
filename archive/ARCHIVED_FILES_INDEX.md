# Archived Files Index

This directory contains files that are no longer actively used in the main project but are preserved for historical reference.

## Recently Archived (August 26, 2025)

### Documentation Files
- **TESTING_COMPLETED.md** - Comprehensive testing report from August 23, 2025
  - *Reason*: Historical testing data, superseded by current status
  - *Contains*: Port resolution fixes, testing results (82 tests)
  - *Reference*: Current status available in README.md live testing section

- **QUICK_REFERENCE.md** - Quick reference card for basic usage
  - *Reason*: Superseded by TESTER_HANDBOOK.md and NGROK_QUICK_START.md
  - *Contains*: Basic usage instructions, processing modes
  - *Reference*: Use TESTER_HANDBOOK.md for comprehensive guides

- **DEPLOYMENT_GUIDE.md** - Basic deployment instructions
  - *Reason*: Information integrated into main README.md
  - *Contains*: Docker setup, quick deployment commands
  - *Reference*: README.md contains updated deployment instructions

- **USER_TUTORIAL.html** - HTML version of user tutorial
  - *Reason*: Markdown version (USER_TUTORIAL.md) is primary documentation
  - *Contains*: Client and tailor usage instructions in HTML format
  - *Reference*: USER_TUTORIAL.md is actively maintained

### Code Files  
- **remote_measurement_capture_page_next.jsx** - React/Next.js component template
  - *Reason*: Not currently used, app runs on vanilla JS/HTML
  - *Contains*: Next.js component structure for future migration
  - *Reference*: Current frontend is app.js + index.html

- **enhanced-app.js** - Enhanced frontend application
  - *Reason*: Main app.js is the active frontend file
  - *Contains*: Alternative frontend implementation
  - *Reference*: app.js is the current active frontend

### Configuration Files
- **.env.bak** - Backup of environment variables
  - *Reason*: Backup file no longer needed
  - *Contains*: Previous environment configuration
  - *Reference*: Current .env and .env.ngrok are active configurations

## Previously Archived Files

### Testing & Reports
- **BODYFIT_COMPREHENSIVE_TEST_REPORT.md** - Original comprehensive test report
- **TESTING_SUMMARY.md** - Testing summary document  
- **test-report-20250824-003409.json** - JSON test results from August 24
- **README.md** - Archive-specific readme (different from main README.md)

### Research & Documentation
- **cloud-vision-api-research.md** - Research on Google Cloud Vision API integration

## File Recovery Instructions

To restore any archived file to active use:

```bash
# Copy file back to main directory
cp archive/FILENAME ../FILENAME

# Or move if permanently restoring
mv archive/FILENAME ../FILENAME
```

## Maintenance Notes

- Files are archived when they become redundant or are superseded by newer versions
- All archived files are preserved for historical reference and potential future use
- This index is updated each time files are archived
- Archive directory should be periodically reviewed (quarterly) for cleanup

---

**Last Updated**: August 26, 2025  
**Archived By**: Documentation cleanup process  
**Total Archived Files**: 13 files