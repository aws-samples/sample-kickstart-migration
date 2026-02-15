# Minor Issues - KickStart Migration

This document tracks non-blocking issues identified during testing that could be addressed to improve user experience.

## Browser Console Errors

### 1. Missing Favicon (Low Priority)
**Error:** `GET https://dul41jnrd72uk.cloudfront.net/favicon.ico 403 (Forbidden)`

**Description:** Browser automatically requests website icon but file doesn't exist
**Impact:** Cosmetic only - missing icon in browser tab
**Solution:** Add favicon.ico file to S3 bucket root
**Status:** Open

### 2. Next.js RSC Request Failure (Medium Priority)
**Error:** `GET https://dul41jnrd72uk.cloudfront.net/reports.html.txt?_rsc=w97ye 403 (Forbidden)`

**Description:** Next.js React Server Components trying to fetch server-side data that doesn't exist in static build
**Impact:** May affect some dynamic features, but core functionality works
**Solution:** Review Next.js configuration for static export or add missing RSC endpoints
**Status:** Open

### 3. JavaScript TypeError (Medium-High Priority)
**Error:** `TypeError: e.map is not a function at page-5e6163c1f237fb63.js:1:9677`

**Description:** JavaScript code expecting an array but receiving null/undefined or non-array value
**Impact:** Could break specific page functionality
**Solution:** Investigate which API response or data loading is causing the issue, add proper null checks
**Status:** Open

## Notes
- All issues are non-blocking - core application functionality works correctly
- Issues identified during successful end-to-end testing on 2026-02-14
- Priority based on user experience impact
