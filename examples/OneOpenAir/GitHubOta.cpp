#include "GitHubOta.h"

#if defined(AG_GITHUB_OTA)
#include "GitHubCaBundle.h"
#include <ArduinoJson.h>
#include <HTTPClient.h>
#include <Update.h>
#include <WiFiClientSecure.h>
#include <mbedtls/sha256.h>

static const char *USER_AGENT = "airgradient-modular-indoor-ota";

/** Version numbers after the tag prefix (or "v"): "indoor-v1.2.3-4-gabc" -> 1,2,3 with extra=true. */
static bool parseVersion(const String &s, int out[3], bool &extra) {
  String v = s;
  if (v.startsWith(AG_GITHUB_OTA_TAG_PREFIX)) {
    v = v.substring(strlen(AG_GITHUB_OTA_TAG_PREFIX));
  } else if (v.startsWith("v")) {
    v = v.substring(1);
  } else {
    return false;
  }
  int idx = 0;
  int i = 0;
  while (idx < 3) {
    int start = i;
    while (i < (int)v.length() && isDigit(v[i])) {
      i++;
    }
    if (i == start) {
      return false;
    }
    out[idx++] = v.substring(start, i).toInt();
    if (idx < 3) {
      if (i >= (int)v.length() || v[i] != '.') {
        return false;
      }
      i++;
    }
  }
  extra = i < (int)v.length(); // "-N-gHASH" (built after the tag) or "-dirty"
  return true;
}

int GitHubOta::compareVersions(const String &a, const String &b, bool &comparable) {
  int va[3], vb[3];
  bool ea = false, eb = false;
  comparable = parseVersion(a, va, ea) && parseVersion(b, vb, eb);
  if (!comparable) {
    return 0;
  }
  for (int i = 0; i < 3; i++) {
    if (va[i] != vb[i]) {
      return va[i] < vb[i] ? -1 : 1;
    }
  }
  if (ea != eb) {
    return ea ? 1 : -1; // a build after a tag counts as newer than the tag itself
  }
  return 0;
}

bool GitHubOta::fetchLatest(Release &release) {
  _error = "";
  WiFiClientSecure client;
  client.setCACertBundle(GITHUB_OTA_CA_BUNDLE);
  client.setTimeout(20);
  HTTPClient http;
  http.useHTTP10(true); // no chunked transfer: the JSON is parsed straight from the stream
  http.setUserAgent(USER_AGENT);
  http.setTimeout(20000);
  String url = String("https://api.github.com/repos/") + AG_GITHUB_OTA_REPO + "/releases?per_page=30";
  if (!http.begin(client, url)) {
    _error = "Cannot open " + url;
    return false;
  }
  http.addHeader("Accept", "application/vnd.github+json");
  int code = http.GET();
  if (code != HTTP_CODE_OK) {
    _error = "GitHub API answered " + String(code);
    http.end();
    return false;
  }

  // Keep only what is needed of each release.
  JsonDocument filter;
  filter[0]["tag_name"] = true;
  filter[0]["draft"] = true;
  filter[0]["prerelease"] = true;
  filter[0]["assets"][0]["name"] = true;
  filter[0]["assets"][0]["browser_download_url"] = true;
  filter[0]["assets"][0]["size"] = true;
  filter[0]["assets"][0]["digest"] = true;
  JsonDocument doc;
  DeserializationError err = deserializeJson(doc, http.getStream(), DeserializationOption::Filter(filter));
  http.end();
  if (err) {
    _error = String("Release list not readable: ") + err.c_str();
    return false;
  }

  // GitHub lists releases newest first by date; take the highest version instead, so a release
  // published later with a lower number never hides a higher one.
  bool found = false;
  for (JsonObject rel : doc.as<JsonArray>()) {
    String tag = rel["tag_name"] | "";
    if (rel["draft"] | false || rel["prerelease"] | false || !tag.startsWith(AG_GITHUB_OTA_TAG_PREFIX)) {
      continue;
    }
    int v[3];
    bool extra = false;
    if (!parseVersion(tag, v, extra) || extra) {
      continue; // only plain indoor-vX.Y.Z releases
    }
    bool comparable = false;
    if (found && compareVersions(tag, release.tag, comparable) <= 0) {
      continue;
    }
    for (JsonObject asset : rel["assets"].as<JsonArray>()) {
      if (String(asset["name"] | "") != AG_GITHUB_OTA_ASSET) {
        continue;
      }
      String url = asset["browser_download_url"] | "";
      if (url.length() == 0) {
        break;
      }
      release.tag = tag;
      release.url = url;
      release.size = asset["size"] | 0;
      String digest = asset["digest"] | "";
      release.sha256 = digest.startsWith("sha256:") ? digest.substring(7) : "";
      release.sha256.toLowerCase();
      found = true;
      break;
    }
  }
  if (found) {
    return true;
  }
  _error = String("No release with tag ") + AG_GITHUB_OTA_TAG_PREFIX + "* and asset " + AG_GITHUB_OTA_ASSET;
  return false;
}

bool GitHubOta::install(const Release &release, std::function<void(int)> progress) {
  _error = "";
  WiFiClientSecure client;
  client.setCACertBundle(GITHUB_OTA_CA_BUNDLE);
  client.setTimeout(30);
  HTTPClient http;
  http.setUserAgent(USER_AGENT);
  http.setTimeout(30000);
  http.setFollowRedirects(HTTPC_STRICT_FOLLOW_REDIRECTS); // github.com -> release asset storage
  if (!http.begin(client, release.url)) {
    _error = "Cannot open " + release.url;
    return false;
  }
  int code = http.GET();
  if (code != HTTP_CODE_OK) {
    _error = "Download answered " + String(code);
    http.end();
    return false;
  }
  int total = http.getSize();
  if (total <= 0 || (release.size > 0 && (size_t)total != release.size)) {
    _error = "Unexpected download size " + String(total);
    http.end();
    return false;
  }
  if (!Update.begin(total)) {
    _error = String("No room for the update: ") + Update.errorString();
    http.end();
    return false;
  }

  mbedtls_sha256_context sha;
  mbedtls_sha256_init(&sha);
  mbedtls_sha256_starts_ret(&sha, 0);
  WiFiClient *stream = http.getStreamPtr();
  static uint8_t buf[2048];
  int done = 0;
  int lastPct = -1;
  uint32_t lastData = millis();
  while (done < total && http.connected()) {
    size_t avail = stream->available();
    if (avail == 0) {
      if ((uint32_t)(millis() - lastData) > 30000) {
        break;
      }
      delay(5);
      continue;
    }
    int n = stream->readBytes(buf, min(avail, sizeof(buf)));
    if (n <= 0) {
      continue;
    }
    lastData = millis();
    mbedtls_sha256_update_ret(&sha, buf, n);
    if (Update.write(buf, n) != (size_t)n) {
      break;
    }
    done += n;
    int pct = (int)((int64_t)done * 100 / total);
    if (pct != lastPct && progress) {
      progress(pct);
      lastPct = pct;
    }
  }
  http.end();
  uint8_t digest[32];
  mbedtls_sha256_finish_ret(&sha, digest);
  mbedtls_sha256_free(&sha);

  if (done != total) {
    _error = "Download stopped at " + String(done) + " of " + String(total) + " bytes";
    Update.abort();
    return false;
  }
  if (release.sha256.length() == 64) {
    char hex[65];
    for (int i = 0; i < 32; i++) {
      sprintf(hex + 2 * i, "%02x", digest[i]);
    }
    if (release.sha256 != String(hex)) {
      _error = "SHA-256 does not match the release";
      Update.abort();
      return false;
    }
  }
  if (!Update.end(true)) { // checks the image and makes it the boot app
    _error = String("Image check failed: ") + Update.errorString();
    return false;
  }
  return true;
}

#endif // AG_GITHUB_OTA
