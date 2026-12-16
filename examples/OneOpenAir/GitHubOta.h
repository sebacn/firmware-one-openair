/**
 * Firmware updates from GitHub releases (modular monitors).
 *
 * Built only when AG_GITHUB_OTA is defined (firmware/modular/indoor and outdoor platformio.ini;
 * each env names its own tag prefix and release asset). The monitor asks
 * the GitHub API for the newest release of AG_GITHUB_OTA_REPO whose tag starts with
 * AG_GITHUB_OTA_TAG_PREFIX and that carries the asset AG_GITHUB_OTA_ASSET (the firmware .bin), compares
 * its version with the running one (GIT_VERSION), and can download and install it. TLS is verified
 * against Mozilla's root certificates (GitHubCaBundle.h); the download is also checked against the
 * SHA-256 digest GitHub publishes for the asset, and the ESP image check runs before the new app is
 * activated.
 */
#ifndef _GITHUB_OTA_H_
#define _GITHUB_OTA_H_

#if defined(AG_GITHUB_OTA)
#include <Arduino.h>
#include <functional>

#ifndef AG_GITHUB_OTA_REPO
#define AG_GITHUB_OTA_REPO "sebacn/firmware-one-openair"
#endif
#ifndef AG_GITHUB_OTA_TAG_PREFIX
#define AG_GITHUB_OTA_TAG_PREFIX "indoor-v"
#endif
#ifndef AG_GITHUB_OTA_ASSET
#define AG_GITHUB_OTA_ASSET "modular-indoor-lolin-s2-mini.bin"
#endif

class GitHubOta {
public:
  struct Release {
    String tag;    /** e.g. "indoor-v1.2.0" */
    String url;    /** browser_download_url of the asset */
    String sha256; /** hex digest from GitHub ("" if not published) */
    size_t size = 0;
  };

  /** -1: a < b, 0: equal, 1: a > b. comparable is false if either is not "<prefix>X.Y.Z[...]". */
  static int compareVersions(const String &a, const String &b, bool &comparable);

  /** Ask the GitHub API for the newest matching release. */
  bool fetchLatest(Release &release);

  /** Download and install; calls progress(0..100). Returns only on failure (true = installed). */
  bool install(const Release &release, std::function<void(int)> progress);

  const String &lastError(void) const { return _error; }

private:
  String _error;
};

#endif // AG_GITHUB_OTA
#endif // _GITHUB_OTA_H_
